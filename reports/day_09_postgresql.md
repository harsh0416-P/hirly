# Day 09 - PostgreSQL and job history

Hirly stores job listings in PostgreSQL and tracks changes across company board snapshots.
The primary key combines the source and provider job ID. Reposting a vacancy with a
new ID can produce a separate record.

## Local setup

Use Python 3.13 and a local PostgreSQL server. The connection module expects
hirly_app to own hirly_db on 127.0.0.1 port 5432. Enter the password when prompted
or set HIRLY_DB_PASSWORD privately. Keep credentials and collected listings out of Git.

Run these commands at the repository root with the virtual environment active.

```powershell
python -m pip install -r requirements.txt
python -m alembic upgrade head
python src/ingestion/fetch_india_market.py
python -m src.database.seed_jobs
```

Seed only an empty database. For later updates, run the fetch command again and
then run the following command after a successful fetch.

```powershell
python -m src.database.refresh_jobs
```

The fetch replaces local CSV files. Archive a snapshot first if you need the original text.
The refresh preserves the first observation, updates the latest job details and records
new, updated, closed and reopened events. It skips already processed or older runs.
Events record transitions, not complete historical copies of job descriptions.

## Observed results

The first snapshot included 212 listings. The next contained 215, including 174
classified as India. Six new IDs appeared, three went missing and one description
changed. PostgreSQL retained 218 jobs across seven boards, 14 source runs and
219 events. The historical job count includes listings missing from the latest fetch.

## Closure policy and validation

An explicit unlisted flag can deactivate a listing. For missing listings, the refresh
requires reliable absences spanning at least 24 hours. Empty, stale or suspicious
batches with more than 20% of active IDs missing trigger review. Inferred closure
is a heuristic. A listing can reopen under its existing ID.

Run python -m pytest tests/ -q with the local research datasets available.
The Day 09 suite passed 141 tests. Lifecycle tests use SQLite and synthetic
snapshots. The new inferred closure path still needs live PostgreSQL verification.
Scheduling remains a separate task.
