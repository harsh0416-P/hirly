import json
from pathlib import Path
from connectors.job_connectors import fetch_jobs

ROOT = Path(__file__).resolve().parents[2]

with open(ROOT / "config/job_sources.json", encoding="utf-8-sig") as f:
    sources = json.load(f)

total_jobs = 0
successful = 0
failed = 0

print("HIRLY - Multi-Provider Connector Test")
print("=" * 65)

for source in sources:
    if not source["enabled"]:
        continue

    company = source["company"]
    provider = source["provider"]
    token = source["board_token"]

    try:
        jobs = fetch_jobs(provider, token)

        print(f"[SUCCESS] {company} ({provider}): {len(jobs)} jobs")

        total_jobs += len(jobs)
        successful += 1

    except Exception as error:
        print(f"[FAILED] {company}: {error}")
        failed += 1

print("=" * 65)
print(f"Successful sources: {successful}")
print(f"Failed sources: {failed}")
print(f"Total jobs: {total_jobs}")
