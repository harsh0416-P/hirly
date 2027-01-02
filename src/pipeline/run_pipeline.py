import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]


def run_step(name, arguments):
    print(f"\n[START] {name}", flush=True)

    start = time.monotonic()

    subprocess.run(
        [sys.executable, *arguments],
        cwd=ROOT,
        check=True
    )

    duration = time.monotonic() - start

    print(f"[SUCCESS] {name}: {duration:.2f}s", flush=True)


def main():
    start = time.monotonic()

    print("=" * 60, flush=True)
    print("HIRLY - AUTOMATED JOB PIPELINE", flush=True)
    print("Started:", datetime.now(timezone.utc).isoformat())
    print("=" * 60, flush=True)

    try:
        run_step(
            "Live Job Ingestion",
            ["src/ingestion/fetch_india_market.py"]
        )

        run_step(
            "PostgreSQL Refresh",
            ["-m", "src.database.refresh_jobs"]
        )

    except subprocess.CalledProcessError as error:
        print(f"\n[FAILED] Exit code: {error.returncode}")
        return 1

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print(f"Total duration: {time.monotonic() - start:.2f}s")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
