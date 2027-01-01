"""Offline checks for the first Hirly import. No network or credentials needed."""
import csv
import json
from datetime import datetime, timezone

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, func, select
from sqlalchemy.exc import IntegrityError

from src.database.models import Base, Job, JobEvent
from src.database.seed_jobs import read_snapshot, seed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def engine():
    db = create_engine("sqlite://")
    config = Config(str(ROOT / "alembic.ini"))
    with db.begin() as conn:
        conn.exec_driver_sql("PRAGMA foreign_keys=ON")
        config.attributes["connection"] = conn
        command.upgrade(config, "head")
    yield db
    db.dispose()


@pytest.fixture
def snapshot(tmp_path):
    stamp = datetime(2026, 12, 26, tzinfo=timezone.utc).isoformat()
    board = {"company": "Example", "provider": "lever"}
    registry = [dict(board, board_token="demo", enabled=True)]
    row = dict(board, board_token="demo", job_id="007", unique_job_id="lever:demo:007",
               location="Bangalore", all_locations='["Bangalore"]', normalized_city="Bengaluru",
               india_status="India", location_evidence="City", country="IN", job_title="Analyst",
               department="", employment_type="", work_mode="Hybrid", description="SQL",
               job_url="https://example.com/007", apply_url="", is_listed="",
               fetched_at=stamp, published_at="", source_created_at="", updated_at="")
    with (tmp_path / "all_market_jobs.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=row.keys())
        writer.writeheader()
        writer.writerow(row)
    summary = dict(run_at=stamp, total_jobs=1, india_jobs=1, review_jobs=0,
                   location_distribution={"India": 1}, sources=[dict(board, jobs=1, status="success")])
    (tmp_path / "ingestion_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    return read_snapshot(tmp_path, registry)


def test_missing_migration(snapshot):
    with create_engine("sqlite://").begin() as conn:
        with pytest.raises(RuntimeError, match="migration 0001"):
            seed(conn, snapshot)


def test_seed_preserves_types(engine, snapshot):
    with engine.begin() as conn:
        counts, locations = seed(conn, snapshot)
        assert counts == {"jobs": 1, "job_events": 1, "job_sources": 1, "source_runs": 1}
        assert locations == {"India": 1}
        assert conn.execute(select(Job.job_id, Job.all_locations, Job.is_listed)).one() == (
            "007", ["Bangalore"], None)
        assert conn.scalar(select(JobEvent.event_type)) == "new"


def test_seed_cannot_overwrite_existing_data(engine, snapshot):
    with engine.begin() as conn:
        seed(conn, snapshot)
    with pytest.raises(RuntimeError, match="already contains data"):
        with engine.begin() as conn:
            seed(conn, snapshot)
    with engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(Job)) == 1


def test_invalid_job_rolls_back_sources(engine, snapshot):
    snapshot[2][0][1]["india_status"] = "invalid"
    with pytest.raises(IntegrityError):
        with engine.begin() as conn:
            seed(conn, snapshot)
    with engine.connect() as conn:
        for table in Base.metadata.sorted_tables:
            assert conn.scalar(select(func.count()).select_from(table)) == 0


def test_incomplete_snapshot_rejected(tmp_path, snapshot):
    summary = tmp_path / "ingestion_summary.json"
    data = json.loads(summary.read_text(encoding="utf-8"))
    data["total_jobs"] = 2
    summary.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="totals"):
        read_snapshot(tmp_path, [dict(company="Example", provider="lever",
                                      board_token="demo", enabled=True)])
