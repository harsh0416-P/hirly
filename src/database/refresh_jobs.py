"""Refresh Hirly from a validated local snapshot. No network calls to job boards."""
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, insert, select, text, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from src.database.models import Job, JobEvent, JobSource, SourceRun
from src.database.seed_jobs import ROOT, read_snapshot, verify_schema

PRESERVE = {"source_id", "job_id", "unique_job_id", "first_seen_at"}
IGNORE_CHANGES = PRESERVE | {"last_seen_at", "fetched_at", "updated_at"}


def utc(value):
    # SQLite returns the UTC timestamps without their time zone.
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def upsert_statement(dialect):
    make_insert = {"postgresql": pg_insert, "sqlite": sqlite_insert}[dialect]
    table = Job.__table__
    stmt = make_insert(table)
    return stmt.on_conflict_do_update(
        index_elements=[table.c.source_id, table.c.job_id],
        set_={col.name: stmt.excluded[col.name]
              for col in table.columns if col.name not in PRESERVE},
        where=stmt.excluded.last_seen_at > table.c.last_seen_at,
    )


MISSING_GRACE = timedelta(hours=24)


def reconcile_missing(conn, sid, run_at, incoming, previous, result):
    """Infer inactivity only from consecutive reliable snapshots of this board."""
    if previous is None:
        return
    seen = {row["job_id"] for row in incoming}
    active = conn.execute(select(Job.job_id, Job.last_seen_at).where(
        Job.source_id == sid, Job.is_active.is_(True)
    )).all()
    missing = [row for row in active if row.job_id not in seen]
    # Flag suspicious batches so later runs cannot count them as evidence.
    if (not incoming or any(j["fetched_at"] <= utc(previous) for j in incoming)
            or len(missing) * 5 > len(active)):
        conn.execute(update(SourceRun).where(
            SourceRun.source_id == sid, SourceRun.run_at == run_at
        ).values(status="partial"))
        result["review_runs"] += 1
        result["pending_missing"] += len(missing)
        return
    if not missing:
        return

    # fetched_at is measured before run_at. Use a completed baseline run
    # followed by at least two absent observations spanning 24 hours.
    history = conn.execute(select(SourceRun.run_at, SourceRun.status, SourceRun.job_count)
        .where(SourceRun.source_id == sid, SourceRun.run_at < run_at)
        .order_by(SourceRun.run_at.desc()))
    baseline = None
    found_old_miss = False
    for prior in history:
        if found_old_miss:
            baseline = utc(prior.run_at)
            break
        if prior.status != "success" or not prior.job_count:
            break
        if run_at - utc(prior.run_at) >= MISSING_GRACE:
            found_old_miss = True
    history.close()

    expired = [row.job_id for row in missing
               if baseline is not None and utc(row.last_seen_at) <= baseline]
    result["pending_missing"] += len(missing) - len(expired)
    if expired:
        conn.execute(update(Job).where(
            Job.source_id == sid, Job.job_id.in_(expired)
        ).values(is_active=False))
        conn.execute(insert(JobEvent), [
            dict(source_id=sid, job_id=jid, run_at=run_at, event_type="closed")
            for jid in expired
        ])
        result["closed"] += len(expired)
        result["inferred_closed"] += len(expired)


def refresh(conn, snapshot):
    """Call within engine.begin(). Keep historical rows when listings disappear."""
    verify_schema(conn)
    run_at, boards, jobs = snapshot
    if conn.dialect.name == "postgresql":
        conn.execute(text("LOCK TABLE job_sources, jobs, source_runs, job_events "
                          "IN SHARE ROW EXCLUSIVE MODE NOWAIT"))
    statement = upsert_statement(conn.dialect.name)
    groups = defaultdict(list)
    for key, job in jobs:
        if job["fetched_at"] > run_at:
            raise ValueError("A job timestamp is later than the snapshot")
        groups[key].append(job)
    result = Counter(runs_added=0, runs_skipped=0, new=0, updated=0,
                     unchanged=0, closed=0, reopened=0, stale=0,
                     pending_missing=0, inferred_closed=0, review_runs=0)
    for key, token in boards.items():
        company, provider = key
        source = conn.execute(select(JobSource.id, JobSource.company).where(
            JobSource.provider == provider, JobSource.board_token == token
        )).one_or_none()
        if source is None:
            sid = conn.execute(insert(JobSource).values(
                provider=provider, board_token=token, company=company
            )).inserted_primary_key[0]
        else:
            if source.company != company:
                raise ValueError("Board belongs to a different company")
            sid = source.id
        latest = conn.scalar(select(func.max(SourceRun.run_at)).where(
            SourceRun.source_id == sid))
        if latest is not None and utc(latest) >= run_at:
            result["runs_skipped"] += 1
            continue

        conn.execute(insert(SourceRun).values(source_id=sid, run_at=run_at,
                     status="success", job_count=len(groups[key])))
        result["runs_added"] += 1
        reconcile_missing(conn, sid, run_at, groups[key], latest, result)
        if not groups[key]:
            continue

        current = {row["job_id"]: row for row in conn.execute(
            select(Job.__table__).where(Job.source_id == sid,
                Job.job_id.in_([j["job_id"] for j in groups[key]]))
        ).mappings()}
        changes, events = [], []
        for job in groups[key]:
            row = dict(job, source_id=sid)
            old = current.get(row["job_id"])
            if old is None:
                event = "new"
            elif utc(old["last_seen_at"]) >= row["last_seen_at"]:
                result["stale"] += 1
                continue
            elif old["is_active"] != row["is_active"]:
                event = "reopened" if row["is_active"] else "closed"
            elif any(utc(old[k]) != row[k] for k in row if k not in IGNORE_CHANGES):
                event = "updated"
            else:
                event = "unchanged"
            changes.append(row)
            result[event] += 1
            if event != "unchanged":
                events.append(dict(source_id=sid, job_id=row["job_id"],
                                   run_at=run_at, event_type=event))
        if changes:
            conn.execute(statement, changes)
        if events:
            conn.execute(insert(JobEvent), events)
    return dict(result)


def main():
    from src.database.connection import get_engine

    registry = json.loads((ROOT / "config/job_sources.json").read_text(encoding="utf-8-sig"))
    snapshot = read_snapshot(ROOT / "data/processed/india_market", registry)
    print("Snapshot UTC:", snapshot[0].isoformat())
    engine = get_engine()
    try:
        with engine.begin() as conn:
            result = refresh(conn, snapshot)
            counts = {table.__tablename__: conn.scalar(select(func.count()).select_from(table))
                      for table in (JobSource, SourceRun, Job, JobEvent)}
    finally:
        engine.dispose()
    print("Refresh:", result)
    print("Table counts:", counts)


if __name__ == "__main__":
    main()
