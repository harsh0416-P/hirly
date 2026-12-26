import json
from connectors.job_connectors import fetch_jobs

sources = [
    ("Groww", "greenhouse", "groww"),
    ("Meesho", "lever", "meesho"),
    ("Sarvam AI", "ashby", "sarvam")
]

for company, provider, token in sources:
    print("\n" + "=" * 65)
    print(f"Company: {company}")
    print(f"Provider: {provider}")
    print("=" * 65)

    jobs = fetch_jobs(provider, token)

    if not jobs:
        print("No jobs available")
        continue

    job = jobs[0]

    print("\nAvailable fields:")

    for key, value in job.items():
        print(f"{key}: {type(value).__name__}")

    print("\nSample job record:")

    for key, value in job.items():
        text = json.dumps(value, ensure_ascii=False)

        if len(text) > 300:
            text = text[:300] + "..."

        print(f"{key}: {text}")

print("\nAPI inspection completed.")
