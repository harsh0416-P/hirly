import pandas as pd
from src.processing.extract_skills import extract_skills

df = pd.read_csv("data/processed/jobs_without_boilerplate.csv")

def get_skills(text):
    result = extract_skills(text)
    return {s for group in result.values() for s in group}

before = df["description"].apply(get_skills)
after = df["skill_description"].apply(get_skills)

print("BEFORE VS AFTER CLEANING")
print("-" * 45)

for skill in ["AI Agents", "Python", "SQL", "RAG",
              "Machine Learning", "AWS", "Forecasting",
              "Generative AI", "LLM", "Docker"]:

    old = sum(skill in x for x in before)
    new = sum(skill in x for x in after)

    print(f"{skill:20} {old:4} -> {new:4} | Removed: {old-new}")

print("\nEmpty descriptions:",
      df["skill_description"].fillna("").str.strip().eq("").sum())

print("Previous skill matches:", sum(map(len, before)))
print("Current skill matches:", sum(map(len, after)))

print("\nCoinbase AI Agents remaining:",
      sum("AI Agents" in x for x in after[df["company"] == "Coinbase"]))
