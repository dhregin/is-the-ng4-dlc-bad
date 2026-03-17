import time
import requests
import pandas as pd
from urllib.parse import quote
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = BASE_DIR / "data" / "raw"

BASE_APPID = 2627260
DLC_APPID = 4191490
SLEEP_SECONDS = 1.0
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; review-analysis-script/1.0)"
}

def fetch_all_reviews(appid: int, review_type: str = "all") -> list[dict]:
    """
    Fetch all reviews for a Steam app using cursor pagination.
    review_type: 'all', 'positive', or 'negative'
    """
    all_reviews = []
    cursor = "*"
    page = 1

    while True:
        url = f"https://store.steampowered.com/appreviews/{appid}"
        params = {
            "json": 1,
            "filter": "recent",
            "language": "all",
            "day_range": 365,
            "review_type": review_type,
            "purchase_type": "all",
            "num_per_page": 100,
            "cursor": cursor,
        }

        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        if data.get("success") != 1:
            raise RuntimeError(f"Steam API did not return success=1 for app {appid}")

        batch = data.get("reviews", [])
        print(f"App {appid} | page {page} | fetched {len(batch)} reviews")

        if not batch:
            break

        all_reviews.extend(batch)
        cursor = data.get("cursor")
        if not cursor:
            break

        page += 1
        time.sleep(SLEEP_SECONDS)

    return all_reviews


def normalize_reviews(raw_reviews: list[dict], prefix: str) -> pd.DataFrame:
    """
    we hate flat tires but we love flat data ykwis
    """
    rows = []
    seen_recommendation_ids = set()

    for r in raw_reviews:
        recommendation_id = r.get("recommendationid")
        if recommendation_id in seen_recommendation_ids:
            continue
        seen_recommendation_ids.add(recommendation_id)

        author = r.get("author", {}) or {}

        rows.append({
            "steamid": str(author.get("steamid")) if author.get("steamid") is not None else None,
            f"{prefix}_recommendationid": recommendation_id,
            f"{prefix}_recommended": r.get("voted_up"),
            f"{prefix}_review_text": r.get("review"),
            f"{prefix}_language": r.get("language"),
            f"{prefix}_timestamp_created": r.get("timestamp_created"),
            f"{prefix}_timestamp_updated": r.get("timestamp_updated"),
            f"{prefix}_votes_up": r.get("votes_up"),
            f"{prefix}_votes_funny": r.get("votes_funny"),
            f"{prefix}_comment_count": r.get("comment_count"),
            f"{prefix}_steam_purchase": r.get("steam_purchase"),
            f"{prefix}_received_for_free": r.get("received_for_free"),
            f"{prefix}_written_during_early_access": r.get("written_during_early_access"),
            f"{prefix}_num_games_owned": author.get("num_games_owned"),
            f"{prefix}_num_reviews": author.get("num_reviews"),
            f"{prefix}_playtime_forever": author.get("playtime_forever"),
            f"{prefix}_playtime_last_two_weeks": author.get("playtime_last_two_weeks"),
            f"{prefix}_playtime_at_review": author.get("playtime_at_review"),
            f"{prefix}_last_played": author.get("last_played"),
        })

    df = pd.DataFrame(rows)

    # dupeprot
    if not df.empty:
        updated_col = f"{prefix}_timestamp_updated"
        df = (
            df.sort_values(updated_col, ascending=False)
              .drop_duplicates(subset=["steamid"], keep="first")
              .reset_index(drop=True)
        )

    return df

def label_base_review(value):
    if pd.isna(value):
        return "No Base Review"
    if value is True:
        return "Positive Base Review"
    if value is False:
        return "Negative Base Review"
    return "Unknown"

def main():
    print("Downloading dlc reviews...")
    dlc_raw = fetch_all_reviews(DLC_APPID, review_type="all")
    print(f"Total dlc reviews fetched: {len(dlc_raw)}")

    print("\ndownloading base game reviews...")
    base_raw = fetch_all_reviews(BASE_APPID, review_type="all")
    print(f"total base game reviews fetched: {len(base_raw)}")

    dlc_df = normalize_reviews(dlc_raw, "dlc")
    base_df = normalize_reviews(base_raw, "base")

    print(f"\nunique DLC reviewers: {len(dlc_df)}")
    print(f"unique base reviewers: {len(base_df)}")

    merged = dlc_df.merge(base_df, on="steamid", how="left")
    merged["base_review_status"] = merged["base_recommended"].apply(label_base_review)
    negative_dlc = merged[merged["dlc_recommended"] == False].copy()

    stats = (
        negative_dlc["base_review_status"]
        .value_counts(dropna=False)
        .rename_axis("group")
        .reset_index(name="count")
    )

    total_negative_dlc = len(negative_dlc)
    stats["pct"] = (stats["count"] / total_negative_dlc * 100).round(2)

    print("\n=== negative dlc reviewers cross-match ===")
    print(stats.to_string(index=False))
    pos_base_neg_dlc = negative_dlc[negative_dlc["base_review_status"] == "Positive Base Review"]
    neg_base_neg_dlc = negative_dlc[negative_dlc["base_review_status"] == "Negative Base Review"]
    no_base_neg_dlc = negative_dlc[negative_dlc["base_review_status"] == "No Base Review"]

    print("\nCounts:")
    print(f"Negative DLC reviewers: {len(negative_dlc)}")
    print(f"  -> also negative on base: {len(neg_base_neg_dlc)}")
    print(f"  -> positive on base, negative on DLC: {len(pos_base_neg_dlc)}")
    print(f"  -> no base review: {len(no_base_neg_dlc)}")
    merged.to_csv(DATA_RAW_DIR / "ng4_all_dlc_reviews_crossmatched_with_base.csv", index=False)
    negative_dlc.to_csv(DATA_RAW_DIR / "ng4_negative_dlc_reviewers_crossmatched.csv", index=False)
    stats.to_csv(DATA_RAW_DIR / "ng4_negative_dlc_summary_stats.csv", index=False)
    print("\nSaved:")
    print(" - ng4_all_dlc_reviews_crossmatched_with_base.csv")
    print(" - ng4_negative_dlc_reviewers_crossmatched.csv")
    print(" - ng4_negative_dlc_summary_stats.csv")

    cols_of_interest = [
        "steamid",
        "dlc_recommended",
        "base_recommended",
        "base_review_status",
        "dlc_playtime_at_review",
        "base_playtime_at_review",
        "dlc_language",
        "base_language",
        "dlc_timestamp_created",
        "base_timestamp_created",
        "dlc_review_text",
        "base_review_text",
    ]

    existing_cols = [c for c in cols_of_interest if c in negative_dlc.columns]
    pos_base_neg_dlc[existing_cols].to_csv(
        DATA_RAW_DIR / "ng4_positive_base_negative_dlc_users.csv",
        index=False
    )
    print(" - ng4_positive_base_negative_dlc_users.csv")


if __name__ == "__main__":
    main()