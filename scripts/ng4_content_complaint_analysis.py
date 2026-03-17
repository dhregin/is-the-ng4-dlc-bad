import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

df = pd.read_csv(DATA_RAW_DIR / "ng4_reviewers_achievement_status.csv")

reviews = df["dlc_review_text"].str.lower()

content_keywords = [
"short",
"too short",
"lack of content",
"not enough content",
"no content",
"three missions",
"only three",
"only 3",
"just three"
]

def contains_content_complaint(text):
    if pd.isna(text):
        return False
    for k in content_keywords:
        if k in text:
            return True
    return False

df["content_complaint"] = reviews.apply(contains_content_complaint)

# achievements

df["did_trials"] = (
df["Scornful Mother of the Damned"] |
df["More Machine than Fiend"] |
df["Ultimate Challenge"]
)

df["did_abyss"] = df["Conqueror of the Abyss"]

df["did_optional_content"] = df["did_trials"] | df["did_abyss"]

df["complaint_without_optional"] = (
df["content_complaint"] &
(df["did_optional_content"] == False)
)

print("\ntotal reviewers:", len(df))

print("\nreviewers complaining about content:",
df["content_complaint"].sum())

print("\nreviewrs complaining about content without doing optional content:",
df["complaint_without_optional"].sum())

print("\npercent:",
round(df["complaint_without_optional"].sum() /
max(df["content_complaint"].sum(),1) * 100,2), "%")
subset = df[df["complaint_without_optional"]]
subset.to_csv(DATA_RAW_DIR / "ng4_content_complaint_without_optional.csv", index=False)
print("\nsaved list of those reviewers.")