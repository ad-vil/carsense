"""Clean data/raw/recalls.csv into data/clean/recalls.csv.

Run it:  python -m pipeline.clean_recalls
"""

from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/recalls.csv")
CLEAN_FILE = Path("data/clean/recalls.csv")


def clean_dates(df):
    """Turn report_date into a real date. Recall dates are day first: 31/08/2016."""
    df["report_date"] = pd.to_datetime(df["report_date"], format="%d/%m/%Y", errors="coerce")
    return df


def drop_hd_only(df):
    """Drop Silverado recalls that only cover the bigger HD trucks.

    NHTSA files some under plain "SILVERADO", so they come back for the 1500.
    We only drop a recall when every "Silverado" in its text is followed by
    "HD". If the text is unclear we keep it, because showing one extra recall
    is safer than hiding a real one.
    """
    text = df["summary"].fillna("")
    mentions = text.str.count(r"(?i)silverado")
    hd_mentions = text.str.count(r"(?i)silverado hd\b")
    hd_only = (
        (df["model"] == "SILVERADO 1500") & (mentions > 0) & (mentions == hd_mentions)
    )
    return df[~hd_only]


def main():
    df = pd.read_csv(RAW_FILE)
    print(f"Raw: {len(df):,} rows")
    df = clean_dates(df)
    df = drop_hd_only(df)
    print(f"After dropping HD-only recalls: {len(df):,} rows")

    # These three lines check your work.
    print("Type of report_date:", df["report_date"].dtype)  # want datetime64
    print("Dates that failed:", df["report_date"].isna().sum())  # want 0
    print(df.loc[df["campaign_id"] == "16V526000", "report_date"].head(1))  # want 2016-07-11

    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_FILE, index=False)
    print(f"Saved {len(df):,} rows to {CLEAN_FILE}")


if __name__ == "__main__":
    main()
