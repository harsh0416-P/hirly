import re
import pandas as pd
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

df = pd.read_csv(ROOT / "data/processed/enriched_jobs.csv")


def split_sentences(text):
    return re.split(r"(?<=[.!?])\s+", str(text))


def normalize(text):
    return re.sub(r"\s+", " ", text).strip().lower()


boilerplate = {}

for company, group in df.groupby("company"):
    counter = Counter()

    for description in group["description"]:
        sentences = {
            normalize(s)
            for s in split_sentences(description)
            if len(s.split()) >= 8
        }

        counter.update(sentences)

    threshold = max(5, len(group) * 0.5)

    boilerplate[company] = {
        sentence
        for sentence, count in counter.items()
        if count >= threshold and not sentence.startswith("utilizes generative ai responsibly") and not sentence.startswith("utilizes generative ai responsibly")
    }

    print(f"\n{company}")
    print("Total jobs:", len(group))
    print("Repeated sentences:", len(boilerplate[company]))


def remove_boilerplate(row):
    sentences = split_sentences(row["description"])

    return " ".join(
        sentence for sentence in sentences
        if normalize(sentence) not in boilerplate[row["company"]]
    )


df["skill_description"] = df.apply(
    remove_boilerplate, axis=1
)

df["removed_words"] = (
    df["description"].str.split().str.len()
    - df["skill_description"].str.split().str.len()
)

output = ROOT / "data/processed/jobs_without_boilerplate.csv"

df.to_csv(output, index=False)

print("\nBOILERPLATE REMOVAL COMPLETED")
print("Total jobs:", len(df))
print("Jobs affected:", (df["removed_words"] > 0).sum())
print("Total words removed:", df["removed_words"].sum())
print("Average words removed:", round(df["removed_words"].mean(), 2))
print("Saved:", output)


