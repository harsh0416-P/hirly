import json
import re
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

with open(ROOT / "config/skills.json", encoding="utf-8-sig") as f:
    SKILLS = json.load(f)

ALIASES = {
    "Machine Learning": ["machine learning", "ML"],
    "Natural Language Processing": ["natural language processing", "NLP"],
    "LLM": ["LLM", "LLMs", "large language models"],
    "RAG": ["RAG", "retrieval augmented generation", "retrieval-augmented generation"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "PostgreSQL": ["PostgreSQL", "Postgres"],
    "Apache Spark": ["Apache Spark", "PySpark"],
    "GCP": ["GCP", "Google Cloud Platform"],
    "AWS": ["AWS", "Amazon Web Services"],
    "Power BI": ["Power BI", "PowerBI"],
    "NLP": ["NLP", "natural language processing"]
}

AMBIGUOUS = {
    "R": r"\bR\s+(?:programming|language)\b",
    "Go": r"\b(?:Golang|Go\s+(?:programming|language))\b",
    "Excel": r"\b(?:Microsoft Excel|MS Excel|Excel)\b",
    "Lambda": r"\b(?:AWS Lambda|Amazon Lambda)\b"
}



COMPILED_PATTERNS = {}

for category, skills in SKILLS.items():
    COMPILED_PATTERNS[category] = {}

    for skill in skills:
        if skill in AMBIGUOUS:
            pattern = re.compile(AMBIGUOUS[skill])
        else:
            aliases = ALIASES.get(skill, [skill])
            pattern = re.compile(
                r"(?<!\w)(?:" +
                "|".join(re.escape(a) for a in aliases) +
                r")(?!\w)",
                re.IGNORECASE
            )

        COMPILED_PATTERNS[category][skill] = pattern


def extract_skills(text):
    if not isinstance(text, str):
        return {}

    extracted = {}

    for category, patterns in COMPILED_PATTERNS.items():
        found = [
            skill for skill, pattern in patterns.items()
            if pattern.search(text)
        ]

        if found:
            extracted[category] = found

    return extracted


def main():
    df = pd.read_csv(ROOT / "data/processed/jobs_without_boilerplate.csv")

    results = df["skill_description"].apply(extract_skills)

    df["skills"] = results.apply(
        lambda x: json.dumps(x)
    )

    df["skill_count"] = results.apply(
        lambda x: sum(len(v) for v in x.values())
    )

    df["skill_categories"] = results.apply(
        lambda x: ", ".join(x.keys())
    )

    output = ROOT / "data/processed/jobs_with_skills.csv"
    df.to_csv(output, index=False)

    print("SKILL EXTRACTION COMPLETED")
    print("-" * 45)
    print("Dataset shape:", df.shape)
    print("Total jobs:", len(df))
    print("Jobs with skills:", (df["skill_count"] > 0).sum())
    print("Jobs without skills:", (df["skill_count"] == 0).sum())
    print("Average skills:", round(df["skill_count"].mean(), 2))
    print("Maximum skills:", df["skill_count"].max())

    print("\nSample results:")
    print(df[["job_title", "skill_count", "skills"]].head().to_string(index=False))

    print("\nSaved:", output)


if __name__ == "__main__":
    main()

