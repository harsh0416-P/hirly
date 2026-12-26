import json
import pytest

from pathlib import Path
from unittest.mock import patch

from src.ingestion.connectors.job_connectors import fetch_jobs
from src.ingestion.connectors.job_normalizer import (
    normalize_job,
    normalize_date,
    normalize_work_mode,
    clean_html
)
from src.ingestion.connectors.location_intelligence import (
    classify_location
)


ROOT = Path(__file__).resolve().parents[1]


# 1. Source registry tests

def test_source_registry():
    with open(
        ROOT / "config/job_sources.json",
        encoding="utf-8-sig"
    ) as f:
        sources = json.load(f)

    assert len(sources) >= 7

    for source in sources:
        assert source["company"]
        assert source["board_token"]
        assert source["provider"] in {
            "greenhouse", "lever", "ashby"
        }
        assert isinstance(source["enabled"], bool)


def test_unique_sources():
    with open(
        ROOT / "config/job_sources.json",
        encoding="utf-8-sig"
    ) as f:
        sources = json.load(f)

    keys = [
        (s["provider"], s["board_token"])
        for s in sources
    ]

    assert len(keys) == len(set(keys))


# 2. API connector tests

@pytest.mark.parametrize(
    "provider,payload",
    [
        ("greenhouse", {"jobs": [{"id": 1}]}),
        ("lever", [{"id": "abc"}]),
        ("ashby", {"jobs": [{"id": "xyz"}]})
    ]
)
def test_api_connectors(provider, payload):
    with patch(
        "src.ingestion.connectors.job_connectors.requests.get"
    ) as mock_get:

        mock_get.return_value.json.return_value = payload

        jobs = fetch_jobs(provider, "test")

        assert len(jobs) == 1
        assert isinstance(jobs[0], dict)

        mock_get.return_value.raise_for_status.assert_called_once()


def test_unsupported_provider():
    with pytest.raises(ValueError):
        fetch_jobs("unknown", "test")


def test_invalid_api_response():
    with patch(
        "src.ingestion.connectors.job_connectors.requests.get"
    ) as mock_get:

        mock_get.return_value.json.return_value = {
            "invalid": True
        }

        with pytest.raises(ValueError):
            fetch_jobs("lever", "test")


# 3. Normalization tests

def test_greenhouse_normalization():
    job = {
        "id": 123,
        "title": "Data Analyst",
        "location": {"name": "Bengaluru, India"},
        "content": "&lt;p&gt;Python and SQL&lt;/p&gt;",
        "absolute_url": "https://example.com/job"
    }

    record = normalize_job(
        job, "Example", "greenhouse", "example"
    )

    assert record["job_id"] == "123"
    assert record["job_title"] == "Data Analyst"
    assert record["description"] == "Python and SQL"
    assert record["unique_job_id"] == "greenhouse:example:123"
    assert len(record) == 20


def test_lever_normalization():
    job = {
        "id": "abc",
        "text": "Data Scientist",
        "categories": {
            "location": "Bangalore",
            "department": "Analytics"
        },
        "country": "IN",
        "workplaceType": "hybrid",
        "descriptionPlain": "Machine Learning",
        "lists": [
            {
                "text": "Requirements",
                "content": "<li>Python</li>"
            }
        ],
        "hostedUrl": "https://example.com/job"
    }

    record = normalize_job(
        job, "Example", "lever", "example"
    )

    assert record["job_title"] == "Data Scientist"
    assert record["country"] == "IN"
    assert record["work_mode"] == "Hybrid"
    assert "Python" in record["description"]


def test_ashby_normalization():
    job = {
        "id": "xyz",
        "title": "AI Engineer",
        "location": "Bengaluru",
        "address": {
            "postalAddress": {
                "addressCountry": "India"
            }
        },
        "workplaceType": "OnSite",
        "descriptionPlain": "Build AI agents",
        "isListed": True,
        "jobUrl": "https://example.com/job"
    }

    record = normalize_job(
        job, "Example", "ashby", "example"
    )

    assert record["country"] == "India"
    assert record["work_mode"] == "On-site"
    assert record["is_listed"] is True


def test_html_cleaning():
    assert clean_html("<p>Python</p>") == "Python"


def test_html_script_removal():
    assert clean_html(
        "<p>SQL</p><script>alert(1)</script>"
    ) == "SQL"


@pytest.mark.parametrize(
    "value,expected",
    [
        ("remote", "Remote"),
        ("Hybrid", "Hybrid"),
        ("OnSite", "On-site"),
        ("in-office", "On-site"),
        (None, "Unknown")
    ]
)
def test_work_mode(value, expected):
    assert normalize_work_mode(value) == expected


def test_date_normalization():
    assert normalize_date(
        "2026-12-16T11:10:34-05:00"
    ) == "2026-12-16T16:10:34+00:00"


def test_epoch_date():
    assert normalize_date(
        1704067200000
    ) == "2024-01-01T00:00:00+00:00"


def test_invalid_date():
    assert normalize_date("invalid") is None


# 4. Location intelligence tests

@pytest.mark.parametrize(
    "location,country,status,city",
    [
        ("Bangalore", "", "India", "Bengaluru"),
        ("Bengaluru-VTP, India", "", "India", "Bengaluru"),
        ("Gurgaon", "", "India", "Gurugram"),
        ("Bombay", "", "India", "Mumbai"),
        ("Vijaywada", "", "India", "Vijayawada"),
        ("Remote - India", "", "India", "Remote (India)"),
        ("Remote - USA", "", "Outside India", "Unknown"),
        ("Egypt", "", "Outside India", "Unknown"),
        ("Johannesburg", "", "Outside India", "Unknown"),
        ("Vietnam", "", "Outside India", "Unknown"),
        ("Remote", "", "Unknown", "Unknown"),
        ("Remote", "IN", "India", "Remote (India)"),
        ("Bengaluru", "US", "Review", "Bengaluru"),
        ("Navi Mumbai", "", "India", "Navi Mumbai")
    ]
)
def test_location_classification(
    location, country, status, city
):
    result = classify_location({
        "location": location,
        "country": country
    })

    assert result["india_status"] == status
    assert result["normalized_city"] == city


def test_multiple_locations():
    result = classify_location({
        "location": "Bengaluru",
        "all_locations": ["Bengaluru", "Chennai"]
    })

    assert result["india_status"] == "India"
    assert result["normalized_city"] == "Bengaluru, Chennai"


def test_missing_location():
    result = classify_location({})

    assert result["india_status"] == "Unknown"
