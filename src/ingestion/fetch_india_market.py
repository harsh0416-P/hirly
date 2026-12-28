import json
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

from connectors.job_connectors import fetch_jobs
from connectors.job_normalizer import normalize_job
from connectors.location_intelligence import classify_location

ROOT = Path(__file__).resolve().parents[2]

CONFIG = ROOT / "config/job_sources.json"
OUTPUT = ROOT / "data/processed/india_market"

OUTPUT.mkdir(parents=True, exist_ok=True)


def main():

    with open(CONFIG, encoding="utf-8-sig") as f:
        sources = json.load(f)

    records = []
    source_results = []

    print("HIRLY - Indian Job Market Pipeline")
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

            source_results.append({
                "company": company,
                "provider": provider,
                "status": "success",
                "jobs": len(company_records)
            })

            print(f"[SUCCESS] {company}: {len(company_records)} jobs")

        except Exception as error:

            source_results.append({
                "company": company,
                "provider": provider,
                "status": "failed",
                "error": str(error)
            })

            print(f"[FAILED] {company}: {error}")

    failed = [
        source for source in source_results
        if source["status"] == "failed"
    ]

    if failed or not records:
        raise SystemExit(
            "Incomplete ingestion. Existing dataset preserved."
        )

    df = pd.DataFrame(records)

    required = [
        "job_id",
        "unique_job_id",
        "job_title",
        "location",
        "description",
        "job_url"
    ]

    for column in required:
        invalid = df[column].fillna("").astype(str).str.strip().eq("")

        if invalid.any():
            raise ValueError(
                f"Missing values in {column}: {invalid.sum()}"
            )

    duplicates = int(
        df.duplicated("unique_job_id").sum()
    )

    df = df.drop_duplicates(
        subset="unique_job_id"
    ).copy()

    df["all_locations"] = df["all_locations"].apply(
        lambda value: json.dumps(value, ensure_ascii=False)
    )

    india_df = df[
        df["india_status"] == "India"
    ].copy()

    review_df = df[
        df["india_status"].isin(["Unknown", "Review"])
    ].copy()

    df.to_csv(
        OUTPUT / "all_market_jobs.csv",
        index=False,
        encoding="utf-8-sig"
    )

    india_df.to_csv(
        OUTPUT / "india_jobs.csv",
        index=False,
        encoding="utf-8-sig"
    )

    review_df.to_csv(
        OUTPUT / "location_review.csv",
        index=False,
        encoding="utf-8-sig"
    )

    summary = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "total_jobs": len(df),
        "india_jobs": len(india_df),
        "review_jobs": len(review_df),
        "duplicates_removed": duplicates,
        "location_distribution": dict(
            Counter(df["india_status"])
        ),
        "sources": source_results
    }

    with open(
        OUTPUT / "ingestion_summary.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(summary, f, indent=4)

    print("\n" + "=" * 65)
    print(f"Total jobs: {len(df)}")
    print(f"Indian jobs: {len(india_df)}")
    print(f"Review jobs: {len(review_df)}")
    print(f"Duplicates removed: {duplicates}")
    print(f"Dataset shape: {df.shape}")
    print(f"Output directory: {OUTPUT}")
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
