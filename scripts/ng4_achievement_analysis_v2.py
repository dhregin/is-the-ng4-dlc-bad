import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

df = pd.read_csv(DATA_RAW_DIR / "ng4_reviewers_achievement_status.csv")

print("\ntotal reviewers:", len(df))

achievements = [
"The Pursuit of Duty",
"A Life Dedicated to Duty",
"The Two Masters",
"Way of the New Master Ninja",
"Scornful Mother of the Damned",
"More Machine than Fiend",
"Ultimate Challenge",
"Conqueror of the Abyss"
]

# still "boolean" around, heh
for ach in achievements:
    df[ach] = df[ach].astype(str).str.lower().map({
        "true": True,
        "false": False
    }).fillna(False)

print("\n=== Individual Achievement Counts ===")

for ach in achievements:
    count = df[ach].sum()
    pct = round(count / len(df) * 100, 2)
    print(f"{ach}: {count} / {len(df)} ({pct}%)")


# story completion
df["cleared_any_story_chapter"] = (
df["The Pursuit of Duty"] |
df["A Life Dedicated to Duty"] |
df["The Two Masters"]
)

df["cleared_all_story"] = df["The Two Masters"]

df["completed_trials"] = (
df["Scornful Mother of the Damned"] |
df["More Machine than Fiend"] |
df["Ultimate Challenge"]
)

df["completed_abyss"] = df["Conqueror of the Abyss"]

df["any_dlc_achievement"] = df[achievements].any(axis=1)

print("\n=== DLC engagement sum ===")

metrics = [
"any_dlc_achievement",
"cleared_any_story_chapter",
"cleared_all_story",
"completed_trials",
"completed_abyss"
]

for m in metrics:
    count = df[m].sum()
    pct = round(count / len(df) * 100, 2)
    print(f"{m}: {count} / {len(df)} ({pct}%)")


zero = df[df["any_dlc_achievement"] == False]

print("\nreviewers with zero dlc achievements:", len(zero))

# also compare base sentiment

print("\n=== crosscheck: Base Game Sentiment vs dlc engagement ===")

ct = pd.crosstab(df["base_review_status"], df["any_dlc_achievement"])
print(ct)