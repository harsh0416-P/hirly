import html
import re
from datetime import datetime, timezone
from bs4 import BeautifulSoup


def clean_text(text):
    if not isinstance(text, str):
        return ""

    return re.sub(r"\s+", " ", text).strip()


def clean_html(text):
    soup = BeautifulSoup(
        html.unescape(text or ""),
        "html.parser"
    )

    for tag in soup(["script", "style"]):
        tag.decompose()

    return clean_text(soup.get_text(" ", strip=True))


def normalize_date(value):
    if not value:
        return None

    try:
        if isinstance(value, (int, float)):
            date = datetime.fromtimestamp(
                value / 1000,
                tz=timezone.utc
            )
        else:
            date = datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )

        if date.tzinfo is None:
            return None

        return date.astimezone(timezone.utc).isoformat()

    except (ValueError, TypeError, OverflowError, OSError):
        return None


def normalize_work_mode(value):
    value = str(value or "").lower()
    value = re.sub(r"[\s_-]", "", value)

    mapping = {
        "remote": "Remote",
        "hybrid": "Hybrid",
        "onsite": "On-site",
        "inoffice": "On-site"
    }

    return mapping.get(value, "Unknown")


def normalize_job(job, company, provider, token):
    job_id = str(job.get("id") or "")

    record = {
        "job_id": job_id,
        "unique_job_id": f"{provider}:{token}:{job_id}",
        "company": company,
        "provider": provider,
        "board_token": token,
        "job_title": "",
        "location": "",
        "all_locations": [],
        "country": "",
        "department": "",
        "employment_type": "",
        "work_mode": "Unknown",
        "description": "",
        "job_url": "",
        "apply_url": "",
        "published_at": None,
        "source_created_at": None,
        "updated_at": None,
        "is_listed": None,
        "fetched_at": datetime.now(timezone.utc).isoformat()
    }

    if provider == "greenhouse":

        location = (job.get("location") or {}).get("name", "")

        offices = [
            office.get("location")
            for office in job.get("offices", [])
            if office.get("location")
        ]

        record.update({
            "job_title": job.get("title", ""),
            "location": location,
            "all_locations": [location] + offices,
            "department": ", ".join(
                d["name"]
                for d in job.get("departments", [])
                if d.get("name")
            ),
            "description": clean_html(job.get("content")),
            "job_url": job.get("absolute_url", ""),
            "published_at": normalize_date(
                job.get("first_published")
            ),
            "updated_at": normalize_date(
                job.get("updated_at")
            )
        })

    elif provider == "lever":

        categories = job.get("categories") or {}

        sections = [
            job.get("descriptionPlain") or "",
            *[
                clean_text(section.get("text"))
                + " "
                + clean_html(section.get("content"))
                for section in job.get("lists", [])
            ],
            job.get("additionalPlain") or ""
        ]

        record.update({
            "job_title": job.get("text", ""),
            "location": categories.get("location", ""),
            "all_locations": categories.get("allLocations") or [],
            "country": job.get("country", ""),
            "department": categories.get("department", ""),
            "employment_type": categories.get("commitment", ""),
            "work_mode": normalize_work_mode(
                job.get("workplaceType")
            ),
            "description": clean_text(" ".join(sections)),
            "job_url": job.get("hostedUrl", ""),
            "apply_url": job.get("applyUrl", ""),
            "source_created_at": normalize_date(
                job.get("createdAt")
            )
        })

    elif provider == "ashby":

        address = job.get("address") or {}
        postal = address.get("postalAddress") or {}

        secondary = [
            item.get("location", "")
            for item in job.get("secondaryLocations", [])
            if isinstance(item, dict)
        ]

        record.update({
            "job_title": job.get("title", ""),
            "location": job.get("location", ""),
            "all_locations": secondary,
            "country": postal.get("addressCountry", ""),
            "department": job.get("department", ""),
            "employment_type": job.get("employmentType", ""),
            "work_mode": normalize_work_mode(
                job.get("workplaceType")
            ),
            "description": clean_text(
                job.get("descriptionPlain")
            ) or clean_html(job.get("descriptionHtml")),
            "job_url": job.get("jobUrl", ""),
            "apply_url": job.get("applyUrl", ""),
            "published_at": normalize_date(
                job.get("publishedAt")
            ),
            "is_listed": job.get("isListed")
        })

    else:
        raise ValueError(f"Unsupported provider: {provider}")

    record["all_locations"] = list(dict.fromkeys(
        location.strip()
        for location in [
            record["location"],
            *record["all_locations"]
        ]
        if isinstance(location, str) and location.strip()
    ))

    return record
