import pandas as pd
import requests
import time
from bs4 import BeautifulSoup
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

# choose ur dataset *fighting game music plays*
df = pd.read_csv(DATA_RAW_DIR / "ng4_all_dlc_reviews_crossmatched_with_base.csv")

steamids = df["steamid"].unique()


ACHIEVEMENTS = [
"The Pursuit of Duty",
"A Life Dedicated to Duty",
"The Two Masters",
"Way of the New Master Ninja",
"Scornful Mother of the Damned",
"More Machine than Fiend",
"Ultimate Challenge",
"Conqueror of the Abyss"
]


results = []


for steamid in steamids:

    print("checking achievements for:", steamid)

    url = f"https://steamcommunity.com/profiles/{steamid}/stats/2627260/achievements"

    try:
        r = requests.get(url, timeout=10)
    except:
        continue

    if r.status_code != 200:
        continue

    soup = BeautifulSoup(r.text, "html.parser")

    text = soup.get_text().lower()

    row = {"steamid": steamid}

    for ach in ACHIEVEMENTS:
        row[ach] = ach.lower() in text

    results.append(row)

    time.sleep(0.2)


ach_df = pd.DataFrame(results)

merged = df.merge(ach_df, on="steamid", how="left")

merged.to_csv(DATA_RAW_DIR / "ng4_reviewers_achievement_status.csv", index=False)

print("saved achievement dataset.")