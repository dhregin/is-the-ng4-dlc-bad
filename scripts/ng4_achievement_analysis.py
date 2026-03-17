import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

INPUT_CSV = DATA_RAW_DIR / "ng4_reviewers_achievement_status.csv"

df = pd.read_csv(INPUT_CSV)

print("\n=== Columns ===")
print(df.columns.tolist())

print("\n=== Total Rows ===")
print(len(df))

#dedupe by steamid
if "steamid" in df.columns:
    df = df.drop_duplicates(subset=["steamid"]).copy()

print("\n=== Unique Reviewers ===")
print(len(df))

# visibility / readable status
if "achievement_page_status" in df.columns:
    print("\n=== Achievement Page Status ===")
    print(df["achievement_page_status"].value_counts(dropna=False).to_string())

    readable = df[df["achievement_page_status"] == "ok"].copy()
else:
    print("\nNo achievement_page_status column found. Using all rows.")
    readable = df.copy()

print(f"\nReadable/public achievement pages: {len(readable)} / {len(df)}")

achievement_cols = [
    "ach_pursuit_of_duty",
    "ach_life_dedicated_to_duty",
    "ach_the_two_masters",
    "ach_way_of_the_new_master_ninja",
    "ach_scornful_mother_of_the_damned",
    "ach_more_machine_than_fiend",
    "ach_ultimate_challenge",
    "ach_conqueror_of_the_abyss",
]

existing_achievement_cols = [c for c in achievement_cols if c in readable.columns]

# booleans, booleans everywhere they said.
for col in existing_achievement_cols:
    readable[col] = readable[col].astype(str).str.lower().map({
        "true": True,
        "false": False,
        "nan": False,
        "none": False
    }).fillna(False)

if existing_achievement_cols:
    readable["visible_dlc_achievement_count"] = readable[existing_achievement_cols].sum(axis=1)

    readable["has_any_visible_dlc_achievement"] = readable["visible_dlc_achievement_count"] > 0
    readable["cleared_any_story_chapter"] = (
        readable.get("ach_pursuit_of_duty", False)
        | readable.get("ach_life_dedicated_to_duty", False)
        | readable.get("ach_the_two_masters", False)
    )
    readable["cleared_all_three_story_chapters"] = readable.get("ach_the_two_masters", False)
    readable["completed_master_ninja_story"] = readable.get("ach_way_of_the_new_master_ninja", False)
    readable["completed_any_boss_trial"] = (
        readable.get("ach_scornful_mother_of_the_damned", False)
        | readable.get("ach_more_machine_than_fiend", False)
    )
    readable["completed_any_ex_trial"] = readable.get("ach_ultimate_challenge", False)
    readable["completed_abyssal_road"] = readable.get("ach_conqueror_of_the_abyss", False)

    print("\n=== achievement Counts Among Readable/Public Profiles ===")
    for col in existing_achievement_cols:
        count = int(readable[col].sum())
        pct = round(count / len(readable) * 100, 2) if len(readable) else 0
        print(f"{col}: {count} / {len(readable)} ({pct}%)")

    print("\n=== engagement Summary Among Readable/Public Profiles ===")
    summary_cols = [
        "has_any_visible_dlc_achievement",
        "cleared_any_story_chapter",
        "cleared_all_three_story_chapters",
        "completed_master_ninja_story",
        "completed_any_boss_trial",
        "completed_any_ex_trial",
        "completed_abyssal_road",
    ]

    for col in summary_cols:
        count = int(readable[col].sum())
        pct = round(count / len(readable) * 100, 2) if len(readable) else 0
        print(f"{col}: {count} / {len(readable)} ({pct}%)")

    zero_ach = readable[readable["has_any_visible_dlc_achievement"] == False].copy()
    print(f"\nreadable/public reviewers with ZERO visible dlc achievements: {len(zero_ach)} / {len(readable)}")
    zero_ach.to_csv(DATA_RAW_DIR / "ng4_negative_reviewers_zero_visible_dlc_achievements.csv", index=False)
    readable.to_csv(DATA_RAW_DIR / "ng4_negative_reviewers_readable_achievement_pages.csv", index=False)

    if "base_review_status" in readable.columns:
        print("\n=== any visible dlc Achievement by Base review ===")
        ctab = pd.crosstab(
            readable["base_review_status"],
            readable["has_any_visible_dlc_achievement"],
            margins=True
        )
        print(ctab.to_string())

        print("\n=== cleared all 3 Story Chapters by base review ===")
        ctab2 = pd.crosstab(
            readable["base_review_status"],
            readable["cleared_all_three_story_chapters"],
            margins=True
        )
        print(ctab2.to_string())

print("\nsaved:")
print(" - ng4_negative_reviewers_zero_visible_dlc_achievements.csv")
print(" - ng4_negative_reviewers_readable_achievement_pages.csv")