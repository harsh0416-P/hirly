import pandas as pd
import re

df = pd.read_csv("data/processed/jobs_with_skills.csv")

for skill in ["AI Agents", "Forecasting", "Python", "RAG"]:
    print("\n" + "=" * 60)
    print("VALIDATING:", skill)
    print("=" * 60)

    pattern = re.compile(re.escape(skill), re.IGNORECASE)

    matches = df[df["description"].str.contains(
        pattern, na=False
    )]

    print("\nCompany distribution:")
    print(matches["company"].value_counts())

    for _, row in matches.head(5).iterrows():
        match = pattern.search(row["description"])
        start = max(0, match.start() - 100)
        end = min(len(row["description"]), match.end() + 100)

        print("\nJob:", row["job_title"])
        print("Company:", row["company"])
        print("Context:", row["description"][start:end])
