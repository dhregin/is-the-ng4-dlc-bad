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

for ach in achievements:
    df[ach] = df[ach].astype(str).str.lower().map({
        "true": True,
        "false": False
    }).fillna(False)

df["any_achievement"] = df[achievements].any(axis=1)

# likely private if no achievements and no playtime visible should be few enough to manually review but will I? WILL I?
###future me here, it turns out I would not manually check this lol saw the comment and it made me laugh though IT IS WHAT IT IS
df["likely_private_profile"] = (
    (df["any_achievement"] == False) &
    ((df["base_playtime_forever"].isna()) | (df["base_playtime_forever"] == 0))
)

print("\n=== Estimated Private Profiles ===")

private = df["likely_private_profile"].sum()

print("Likely private profiles:", private)
print("Total reviewers:", len(df))
print("Percent private:", round(private/len(df)*100,2),"%")

print("\n=== Non-private reviewers ===")
print(len(df)-private)