import json
import pandas as pd
import pytest

from src.processing.extract_skills import extract_skills


def flatten(text):
    return {
        skill
        for skills in extract_skills(text).values()
        for skill in skills
    }


@pytest.mark.parametrize("text, expected", [
    ("Python and SQL experience", "Python"),
    ("Python and SQL experience", "SQL"),
    ("Experience with sklearn", "Scikit-learn"),
    ("Experience with Postgres", "PostgreSQL"),
    ("Amazon Web Services", "AWS"),
    ("Experience with PySpark", "Apache Spark"),
    ("Large language models", "LLM"),
    ("Natural language processing", "NLP"),
    ("PowerBI dashboards", "Power BI"),
    ("C++ development", "C++"),
    ("C# development", "C#"),
    ("Golang development", "Go"),
    ("R programming", "R"),
    ("AWS Lambda", "Lambda"),
    ("PYTHON programming", "Python"),
])
def test_skill_detection(text, expected):
    assert expected in flatten(text)


@pytest.mark.parametrize("text, unexpected", [
    ("leveraging business insights", "RAG"),
    ("Candidates are encouraged to apply", "RAG"),
    ("JavaScript development", "Java"),
    ("We go to the office", "Go"),
    ("No technical details provided", "R"),
    ("Mathematical lambda function", "Lambda"),
    ("SQLAlchemy development", "SQL"),
])
def test_false_positives(text, unexpected):
    assert unexpected not in flatten(text)


def test_duplicate_skills():
    result = extract_skills("Python Python PYTHON")
    assert result["Programming"] == ["Python"]


def test_empty_text():
    assert extract_skills("") == {}


def test_null_text():
    assert extract_skills(None) == {}


def test_multiple_categories():
    result = extract_skills("Python SQL AWS")
    assert "Programming" in result
    assert "Databases" in result
    assert "Cloud" in result


def test_dataset_integrity():
    df = pd.read_csv("data/processed/jobs_with_skills.csv")

    assert not df.empty
    assert df.duplicated(["company", "job_id"]).sum() == 0
    assert df["skill_count"].ge(0).all()


def test_skill_count_consistency():
    df = pd.read_csv("data/processed/jobs_with_skills.csv")

    for _, row in df.iterrows():
        skills = json.loads(row["skills"])
        assert row["skill_count"] == sum(
            len(v) for v in skills.values()
        )


def test_cleaned_descriptions():
    df = pd.read_csv("data/processed/jobs_with_skills.csv")
    assert df["skill_description"].notna().all()
    assert df["skill_description"].str.strip().ne("").all()


def test_report_consistency():
    df = pd.read_csv("data/processed/jobs_with_skills.csv")
    report = pd.read_csv("reports/skill_demand.csv")

    assert report["job_count"].sum() == df["skill_count"].sum()
    assert report["job_count"].le(len(df)).all()
