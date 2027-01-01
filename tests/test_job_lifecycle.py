"""Regression tests for inferred closures on isolated, synthetic job boards."""
from datetime import datetime, timedelta, timezone

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, func, select

from src.database.models import Job, JobEvent
from src.database.refresh_jobs import ROOT, refresh

BOARD = ("Demo", "lever")


def batch(hour, count=4):
    when = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(hours=hour)
    fetched = when - timedelta(seconds=15)
    rows = [(BOARD, dict(
        job_id=str(i), unique_job_id=f"lever:demo:{i}", job_title="Analyst",
        description="SQL", location="Delhi", all_locations=["Delhi"],
        normalized_city="Delhi", india_status="India", location_evidence="city",
        job_url=f"https://example.org/{i}", work_mode="Hybrid", is_active=True,
        first_seen_at=fetched, last_seen_at=fetched, fetched_at=fetched,
    )) for i in range(count)]
    return when, {BOARD: "demo"}, rows


@pytest.fixture
def conn():
    engine = create_engine("sqlite://")
    with engine.begin() as c:
        c.exec_driver_sql("PRAGMA foreign_keys=ON")
        cfg = Config(str(ROOT / "alembic.ini"))
        cfg.attributes["connection"] = c
        command.upgrade(cfg, "head")
        refresh(c, batch(0, 5))
        yield c
    engine.dispose()


def test_first_miss_after_long_delay(conn):
    result = refresh(conn, batch(48))
    assert result["pending_missing"] == 1 and result["closed"] == 0


def test_repeated_early_misses(conn):
    for hour in (1, 7, 13, 19, 24):
        assert refresh(conn, batch(hour))["closed"] == 0
    assert refresh(conn, batch(25))["inferred_closed"] == 1


def test_close_once_and_reopen(conn):
    refresh(conn, batch(1))
    assert refresh(conn, batch(25))["closed"] == 1
    assert refresh(conn, batch(25))["runs_skipped"] == 1
    assert refresh(conn, batch(26))["closed"] == 0
    assert conn.scalar(select(func.count()).select_from(Job)) == 5
    assert conn.scalar(select(func.count()).select_from(JobEvent).where(
        JobEvent.event_type == "closed")) == 1
    assert refresh(conn, batch(27, 5))["reopened"] == 1


@pytest.mark.parametrize("count", [0, 2, 3])
def test_suspicious_drop_resets_evidence(conn, count):
    refresh(conn, batch(1))
    assert refresh(conn, batch(25, count))["review_runs"] == 1
    assert refresh(conn, batch(49))["closed"] == 0


def test_return_during_grace(conn):
    refresh(conn, batch(1))
    assert refresh(conn, batch(12, 5))["reopened"] == 0
    assert refresh(conn, batch(26))["closed"] == 0


def test_stale_batch_not_counted(conn):
    refresh(conn, batch(1))
    when, sources, _ = batch(25)
    assert refresh(conn, (when, sources, batch(1)[2]))["review_runs"] == 1
    assert refresh(conn, batch(50))["closed"] == 0
