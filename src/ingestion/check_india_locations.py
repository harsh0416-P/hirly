import json
from collections import Counter
from pathlib import Path

from connectors.job_connectors import fetch_jobs
from connectors.job_normalizer import normalize_job
from connectors.location_intelligence import classify_location

ROOT = Path(__file__).resolve().parents[2]

with open(ROOT / "config/job_sources.json", encoding="utf-8-sig") as f:
    sources = json.load(f)

records = []
failed = 0

print("HIRLY - India Location Intelligence")
print("=" * 65)

for source in sources:
    if not source["enabled"]:
        continue

    company = source["company"]
    provider = source["provider"]
    token = source["board_token"]

    try:
        jobs = fetch_jobs(provider, token)
        company_records = []

        for job in jobs:
            record = normalize_job(
                job, company, provider, token
            )

            record.update(classify_location(record))
            company_records.append(record)

        records.extend(company_records)

        counts = Counter(
            job["india_status"]
            for job in company_records
        )

        print(f"{company}: {dict(counts)}")

    except Exception as error:
        failed += 1
        print(f"[FAILED] {company}: {error}")

print("\n" + "=" * 65)
print(f"Total jobs: {len(records)}")
print(f"Failed sources: {failed}")

status_counts = Counter(
    job["india_status"] for job in records
)

print("\nLocation classification:")

for status, count in status_counts.most_common():
    print(f"{status}: {count}")

india_jobs = [
    job for job in records
    if job["india_status"] == "India"
]

city_counts = Counter(
    job["normalized_city"] for job in india_jobs
)

print("\nIndian city distribution:")

for city, count in city_counts.most_common():
    print(f"{city}: {count}")

print("\nLocations requiring review:")

for job in records:
    if job["india_status"] in {"Unknown", "Review"}:
        print(
            job["company"],
            "|", job["location"],
            "|", job["country"],
            "|", job["india_status"]
        )

if failed or not records:
    raise SystemExit(1)
