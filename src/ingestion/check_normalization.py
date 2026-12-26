import json
from pathlib import Path
from connectors.job_connectors import fetch_jobs
from connectors.job_normalizer import normalize_job

ROOT = Path(__file__).resolve().parents[2]

with open(ROOT / "config/job_sources.json", encoding="utf-8-sig") as f:
    sources = json.load(f)

records = []
failed = 0

print("HIRLY - Unified Schema Validation")
print("=" * 65)

for source in sources:

    if not source["enabled"]:
        continue

    company = source["company"]
    provider = source["provider"]
    token = source["board_token"]

    try:
        jobs = fetch_jobs(provider, token)

        normalized = [
            normalize_job(job, company, provider, token)
            for job in jobs
        ]

        records.extend(normalized)

        print(f"[SUCCESS] {company}: {len(normalized)} jobs")

    except Exception as error:
        failed += 1
        print(f"[FAILED] {company}: {error}")

print("=" * 65)
print(f"Total normalized jobs: {len(records)}")
print(f"Failed sources: {failed}")

if records:
    print(f"Unified fields: {len(records[0])}")

    ids = [job["unique_job_id"] for job in records]

    print(f"Duplicate IDs: {len(ids) - len(set(ids))}")

    for field in ["job_id", "job_title", "location", "description", "job_url"]:
        missing = sum(not job[field] for job in records)
        print(f"Missing {field}: {missing}")

    print("\nSample normalized record:")

    sample = records[0].copy()
    sample["description"] = sample["description"][:200]

    print(json.dumps(sample, indent=2, ensure_ascii=False))

if failed or not records:
    raise SystemExit(1)
