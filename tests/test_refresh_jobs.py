from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.dialects import postgresql
from alembic.config import Config
from alembic import command

from src.database.models import Job, JobEvent, SourceRun
from src.database.refresh_jobs import ROOT, refresh, upsert_statement

START = datetime(2026, 12, 26, tzinfo=timezone.utc)
BOARD = ("Example", "ashby")


def snapshot(hour, title="Analyst", listed=True, job_id="1"):
    now = START + timedelta(hours=hour)
    job = dict(job_id=job_id, unique_job_id=f"ashby:example:{job_id}",
               job_title=title, location="Delhi", all_locations=["Delhi"],
               work_mode="Hybrid", description="SQL", job_url="https://example.org",
               fetched_at=now, first_seen_at=now, last_seen_at=now,
               india_status="India", normalized_city="Delhi", location_evidence="city",
               is_listed=listed, is_active=listed)
    return now, {BOARD: "example"}, [(BOARD, job)]


@pytest.fixture
def db():
    engine = create_engine("sqlite://")
    with engine.begin() as conn:
        conn.exec_driver_sql("PRAGMA foreign_keys=ON")
        cfg = Config(str(ROOT / "alembic.ini"))
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "head")
        assert refresh(conn, snapshot(0))["new"] == 1
    yield engine
    engine.dispose()


def test_duplicate_and_old_runs(db):
    with db.begin() as conn:
        for hour in (0, -1):
            assert refresh(conn, snapshot(hour))["runs_skipped"] == 1
        assert conn.scalar(select(func.count()).select_from(SourceRun)) == 1


def test_unchanged_refresh(db):
    with db.begin() as conn:
        assert refresh(conn, snapshot(1))["unchanged"] == 1
        assert conn.scalar(select(func.count()).select_from(JobEvent)) == 1


def test_update_keeps_first_seen(db):
    with db.begin() as conn:
        assert refresh(conn, snapshot(1, "Senior Analyst"))["updated"] == 1
        row = conn.execute(select(Job.job_title, Job.first_seen_at, Job.last_seen_at)).one()
        assert row.job_title == "Senior Analyst"
        assert row.last_seen_at - row.first_seen_at == timedelta(hours=1)


def test_missing_job_stays_active(db):
    with db.begin() as conn:
        assert refresh(conn, snapshot(1, job_id="2"))["new"] == 1
        assert conn.scalar(select(func.count()).select_from(Job).where(Job.is_active)) == 2


def test_listing_transitions(db):
    with db.begin() as conn:
        assert refresh(conn, snapshot(1, listed=False))["closed"] == 1
        assert refresh(conn, snapshot(2))["reopened"] == 1


def test_stale_record_skipped(db):
    with db.begin() as conn:
        when, boards, _ = snapshot(1)
        assert refresh(conn, (when, boards, snapshot(-1)[2]))["stale"] == 1


def test_failure_rolls_back_run(db):
    with pytest.raises(IntegrityError):
        with db.begin() as conn:
            refresh(conn, snapshot(1, title=None))
    with db.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(SourceRun)) == 1
        assert conn.scalar(select(Job.job_title)) == "Analyst"


def test_postgresql_sql():
    sql = str(upsert_statement("postgresql").compile(dialect=postgresql.dialect()))
    assert "ON CONFLICT (source_id, job_id) DO UPDATE" in sql
    assert "first_seen_at =" not in sql
    assert "WHERE excluded.last_seen_at > jobs.last_seen_at" in sql
