"""Load the first complete Day 08 snapshot. Never overwrite existing job history."""
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from alembic.runtime.migration import MigrationContext
from sqlalchemy import func, insert, inspect, select, text

from src.database.models import Base, Job, JobEvent, JobSource, SourceRun

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ("company", "provider", "board_token")


def timestamp(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError("Expected a timestamp with a time zone")
    return instant.astimezone(timezone.utc)


def read_snapshot(folder, registry):
    summary = json.loads((folder / "ingestion_summary.json").read_text(encoding="utf-8-sig"))
    run_at = timestamp(summary["run_at"])
    boards = {}
    for item in registry:
        if item["enabled"]:
            key = (item["company"], item["provider"])
            if key in boards:
                raise ValueError("Ambiguous board in source registry")
            boards[key] = item["board_token"]

    counts = Counter()
    ids = set()
    locations = Counter()
    jobs = []
    with (folder / "all_market_jobs.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = set(Job.__table__.columns.keys()) - {
            "source_id", "first_seen_at", "last_seen_at", "is_active"
        }
        expected = fields.union(SOURCE)
        if set(reader.fieldnames or []) != expected or len(reader.fieldnames) != len(expected):
            raise ValueError("CSV headers differ from the Day 08 schema")
        for line, raw in enumerate(reader, 2):
            if None in raw or None in raw.values():
                raise ValueError(f"Invalid CSV width at record {line}")
            job = {k: v if v.strip() else None for k, v in raw.items()}
            company, provider, token = (job.pop(k) for k in SOURCE)
            key = (company, provider)
            if not token or token != boards.get(key):
                raise ValueError(f"Unknown job source at record {line}")
            counts[key] += 1
            uid = job["unique_job_id"]
            if uid in ids or not job["job_id"] or uid != f"{provider}:{token}:{job['job_id']}":
                raise ValueError(f"Duplicate or inconsistent ID at record {line}")
            ids.add(uid)
            for name in fields:
                if job[name] is None and not Job.__table__.c[name].nullable:
                    raise ValueError(f"Empty {name} at record {line}")
            for name in ("fetched_at", "published_at", "source_created_at", "updated_at"):
                if job[name] is not None:
                    job[name] = timestamp(job[name])
            places = json.loads(job["all_locations"])
            if not isinstance(places, list) or not all(isinstance(p, str) for p in places):
                raise ValueError(f"Invalid locations at record {line}")
            job["all_locations"] = places
            listed = {None: None, "True": True, "False": False}[job["is_listed"]]
            job.update(is_listed=listed, is_active=listed is not False,
                       first_seen_at=job["fetched_at"], last_seen_at=job["fetched_at"])
            locations[job["india_status"]] += 1
            jobs.append((key, job))

    results = summary["sources"]
    reported = {(s["company"], s["provider"]): s["jobs"] for s in results
                if s["status"] == "success"}
    if (len(reported) != len(results) or set(reported) != set(boards)
            or any(counts[k] != n for k, n in reported.items())):
        raise ValueError("Source failure or inconsistent per-source counts")
    if (not jobs or len(jobs) != summary["total_jobs"]
            or dict(locations) != summary["location_distribution"]
            or locations["India"] != summary["india_jobs"]
            or locations["Review"] + locations["Unknown"] != summary["review_jobs"]):
        raise ValueError("CSV totals differ from the ingestion summary")
    return run_at, boards, jobs


def verify_schema(conn):
    if conn.dialect.name == "postgresql":
        db, role = conn.execute(text("SELECT current_database(), current_user")).one()
        if (db, role) != ("hirly_db", "hirly_app"):
            raise RuntimeError("Expected hirly_app connected to hirly_db")
    if MigrationContext.configure(conn).get_current_revision() != "0001":
        raise RuntimeError("Expected migration 0001. Check python -m alembic current.")
    inspector = inspect(conn)
    for table in Base.metadata.sorted_tables:
        if not inspector.has_table(table.name) or (
            {col["name"] for col in inspector.get_columns(table.name)} != set(table.c.keys())
        ):
            raise RuntimeError(f"Missing or unexpected columns in {table.name}")


def seed(conn, snapshot):
    """Run within engine.begin(). A failure rolls back the whole import."""
    verify_schema(conn)
    run_at, boards, jobs = snapshot
    if conn.dialect.name == "postgresql":
        conn.execute(text("LOCK TABLE job_sources, jobs, source_runs, job_events "
                          "IN SHARE ROW EXCLUSIVE MODE NOWAIT"))
    if any(conn.execute(select(t).limit(1)).first() is not None
           for t in Base.metadata.sorted_tables):
        raise RuntimeError("Hirly already contains data. Initial import skipped. No changes made.")

    counts = Counter(key for key, _ in jobs)
    source_ids = {}
    for key, token in boards.items():
        company, provider = key
        result = conn.execute(insert(JobSource).values(
            company=company, provider=provider, board_token=token))
        sid = result.inserted_primary_key[0]
        source_ids[key] = sid
        conn.execute(insert(SourceRun).values(
            source_id=sid, run_at=run_at, status="success", job_count=counts[key]))

    rows = [dict(job, source_id=source_ids[key]) for key, job in jobs]
    conn.execute(insert(Job), rows)
    conn.execute(insert(JobEvent), [
        dict(source_id=row["source_id"], job_id=row["job_id"],
             run_at=run_at, event_type="new") for row in rows
    ])
    expected = {"job_sources": len(boards), "source_runs": len(boards),
                "jobs": len(rows), "job_events": len(rows)}
    actual = {t.name: conn.scalar(select(func.count()).select_from(t))
              for t in Base.metadata.sorted_tables}
    if actual != expected:
        raise RuntimeError("Table count mismatch. Import cancelled.")
    distribution = dict(conn.execute(
        select(Job.india_status, func.count()).group_by(Job.india_status)
    ).all())
    if distribution != dict(Counter(row["india_status"] for row in rows)):
        raise RuntimeError("Location count mismatch. Import cancelled.")
    return actual, distribution


def main():
    from src.database.connection import get_engine

    folder = ROOT / "data" / "processed" / "india_market"
    registry = json.loads((ROOT / "config" / "job_sources.json").read_text(encoding="utf-8-sig"))
    snapshot = read_snapshot(folder, registry)
    print(f"Validated {len(snapshot[2])} listings from {len(snapshot[1])} sources.")
    engine = get_engine()
    try:
        with engine.begin() as conn:
            counts, locations = seed(conn, snapshot)
    finally:
        engine.dispose()
    print("Migration 0001 verified. Import committed.")
    print("Table counts:", counts)
    print("Locations:", locations)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc
