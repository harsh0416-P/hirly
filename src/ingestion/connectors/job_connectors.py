import requests


def fetch_greenhouse(token):
    url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs"

    response = requests.get(
        url,
        params={"content": "true"},
        timeout=30
    )
    response.raise_for_status()

    return response.json()["jobs"]


def fetch_lever(token):
    url = f"https://api.lever.co/v0/postings/{token}"

    response = requests.get(
        url,
        params={"mode": "json"},
        timeout=30
    )
    response.raise_for_status()

    return response.json()


def fetch_ashby(token):
    url = f"https://api.ashbyhq.com/posting-api/job-board/{token}"

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    return response.json()["jobs"]


CONNECTORS = {
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
    "ashby": fetch_ashby
}


def fetch_jobs(provider, token):
    if provider not in CONNECTORS:
        raise ValueError(f"Unsupported provider: {provider}")

    jobs = CONNECTORS[provider](token)

    if not isinstance(jobs, list):
        raise ValueError("Invalid API response: expected a list")

    if not all(isinstance(job, dict) for job in jobs):
        raise ValueError("Invalid job records")

    return jobs
