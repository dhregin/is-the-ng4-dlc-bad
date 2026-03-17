import pandas as pd
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

df = pd.read_csv(DATA_RAW_DIR / "ng4_reviewers_achievement_status.csv")

reviews = df["dlc_review_text"].fillna("").str.lower()

content_patterns = [
r"\bshort\b",
r"too short",
r"very short",
r"lack of content",
r"not enough content",
r"little content",
r"only three",
r"3 missions",
r"three missions",
r"only 3",
r"just three",
r"only one",
r"one mission",
]

value_patterns = [
r"not worth",
r"worth the price",
r"too expensive",
r"for the price",
r"price",
]

def match_patterns(text, patterns):
    for p in patterns:
        if re.search(p, text):
            return True
    return False

df["content_quantity_complaint"] = reviews.apply(lambda x: match_patterns(x, content_patterns))
df["value_complaint"] = reviews.apply(lambda x: match_patterns(x, value_patterns))

df["content_related_complaint"] = (
df["content_quantity_complaint"] |
df["value_complaint"]
)

# the good content :(
df["did_trials"] = (
df["Scornful Mother of the Damned"] |
df["More Machine than Fiend"] |
df["Ultimate Challenge"]
)

df["did_abyss"] = df["Conqueror of the Abyss"]

df["did_optional_content"] = df["did_trials"] | df["did_abyss"]

df["complaint_without_optional"] = (
df["content_related_complaint"] &
(df["did_optional_content"] == False)
)

print("\ntotal reviewers:", len(df))

print("\ncontent quantity complaints:",
df["content_quantity_complaint"].sum())

print("\nvalue complaints:",
df["value_complaint"].sum())

print("\nany content/value complaint:",
df["content_related_complaint"].sum())

print("\ncomplaints without any optional content:",
df["complaint_without_optional"].sum())

print("\npercent of complaint group:",
round(
df["complaint_without_optional"].sum() /
max(df["content_related_complaint"].sum(),1) * 100,
2
), "%")

subset = df[df["complaint_without_optional"]]

subset.to_csv(DATA_RAW_DIR / "ng4_content_complaint_without_optional_v2.csv", index=False)

print("\nsaved subset of those reviewers.")