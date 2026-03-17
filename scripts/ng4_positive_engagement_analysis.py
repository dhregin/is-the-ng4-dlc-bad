import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

df = pd.read_csv(DATA_RAW_DIR / "ng4_reviewers_achievement_status.csv")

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

# time 2 normalize k ty luv u baibai
for ach in achievements:
    df[ach] = df[ach].astype(str).str.lower().map({
        "true": True,
        "false": False
    }).fillna(False)

df["any_dlc_achievement"] = df[achievements].any(axis=1)


positive = df[df["dlc_recommended"] == True]
negative = df[df["dlc_recommended"] == False]

print("\ntotal positive reviewers:", len(positive))
print("total negative reviewers:", len(negative))

print("\n=== positive reviewers ===")

pos_zero = positive[positive["any_dlc_achievement"] == False]

print("positive reviewers with zero dlc achievements:", len(pos_zero))
print("Percent:",
round(len(pos_zero)/len(positive)*100,2),"%")

print("\n=== negative reviewers ===")

neg_zero = negative[negative["any_dlc_achievement"] == False]

print("negative reviewers with zero dlc achievements:", len(neg_zero))
print("Percent:",
round(len(neg_zero)/len(negative)*100,2),"%")