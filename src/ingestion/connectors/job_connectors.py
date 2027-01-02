import time
import requests

MAX_ATTEMPTS = 3
RETRY_DELAYS = (10, 30)
RETRY_STATUS_CODES = {408, 429, 500, 502, 503, 504}


def request_with_retry(url, **kwargs):
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = requests.get(
                url,
                timeout=30,
                **kwargs
            )

            response.raise_for_status()
            return response

        except requests.exceptions.HTTPError as error:
            if error.response.status_code not in RETRY_STATUS_CODES:
                raise

            if attempt == MAX_ATTEMPTS - 1:
                raise

            delay = RETRY_DELAYS[attempt]

            retry_after = error.response.headers.get("Retry-After")
            if retry_after and retry_after.isdigit():
                delay = max(delay, int(retry_after))

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ):
            if attempt == MAX_ATTEMPTS - 1:
                raise

            delay = RETRY_DELAYS[attempt]

        print(
            f"[RETRY] Attempt {attempt + 2}/{MAX_ATTEMPTS} "
            f"in {delay} seconds",
            flush=True
        )

        time.sleep(delay)


def fetch_greenhouse(token):
    url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs"

    response = request_with_retry(
        url,
        params={"content": "true"}
    )

    return response.json()["jobs"]


def fetch_lever(token):
    url = f"https://api.lever.co/v0/postings/{token}"

    response = request_with_retry(
        url,
        params={"mode": "json"}
    )

    return response.json()


def fetch_ashby(token):
    url = f"https://api.ashbyhq.com/posting-api/job-board/{token}"

    response = request_with_retry(url)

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
