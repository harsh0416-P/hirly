import json
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

df = pd.read_csv(ROOT / "data/processed/jobs_with_skills.csv")

skill_counter = Counter()
category_counter = Counter()

for value in df["skills"]:
    skills = json.loads(value)

    for category, items in skills.items():
        category_counter[category] += 1
        skill_counter.update(set(items))

demand = pd.DataFrame(
    skill_counter.most_common(),
    columns=["skill", "job_count"]
)

demand["demand_percentage"] = (
    demand["job_count"] / len(df) * 100
).round(2)

categories = pd.DataFrame(
    category_counter.most_common(),
    columns=["category", "job_count"]
)

categories["demand_percentage"] = (
    categories["job_count"] / len(df) * 100
).round(2)

output = ROOT / "reports"
figures = output / "figures"

figures.mkdir(parents=True, exist_ok=True)

demand.to_csv(output / "skill_demand.csv", index=False)
categories.to_csv(output / "skill_category_demand.csv", index=False)

print("=" * 50)
print("SKILL DEMAND ANALYSIS")
print("=" * 50)

print("\nTop 20 Technical Skills:")
print(demand.head(20).to_string(index=False))

print("\nCategory Demand:")
print(categories.to_string(index=False))

print("\nUnique Skills Detected:", len(demand))
print("Total Skill Mentions:", demand["job_count"].sum())

plt.figure(figsize=(12, 8))

top = demand.head(20).sort_values("job_count")

plt.barh(top["skill"], top["job_count"], color="#10B981")
plt.title("Top 20 Technical Skills in Job Listings")
plt.xlabel("Number of Job Listings")
plt.tight_layout()
plt.savefig(figures / "top_20_skills.png", dpi=200)
plt.close()

plt.figure(figsize=(12, 6))

categories = categories.sort_values("job_count")

plt.barh(categories["category"], categories["job_count"], color="#3B82F6")
plt.title("Technical Skill Category Demand")
plt.xlabel("Number of Job Listings")
plt.tight_layout()
plt.savefig(figures / "skill_category_demand.png", dpi=200)
plt.close()

print("\nReports and charts generated successfully!")
