"""Clean data/raw/recalls.csv into data/clean/recalls.csv.

Run it:  python -m pipeline.clean_recalls

ADIL'S PIECE. Use clean_complaints.py as the pattern.
"""

from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/recalls.csv")
CLEAN_FILE = Path("data/clean/recalls.csv")


def clean_dates(df):
    """Turn report_date into a real date.

    TODO: recall dates are DAY first (31/08/2016). Copy the pd.to_datetime line
    from clean_complaints.py, then change the column and the format.
    """
    df["report_date"] = pd.to_datetime(df["report_date"], format="%d/%m/%Y", errors="coerce")
    return df


def main():
    df = pd.read_csv(RAW_FILE)
    print(f"Raw: {len(df):,} rows")
    df = clean_dates(df)

    # These three lines check your work.
    print("Type of report_date:", df["report_date"].dtype)  # want datetime64
    print("Dates that failed:", df["report_date"].isna().sum())  # want 0
    print(df.loc[df["campaign_id"] == "16V526000", "report_date"].head(1))  # want 2016-07-11

    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_FILE, index=False)
    print(f"Saved {len(df):,} rows to {CLEAN_FILE}")


if __name__ == "__main__":
    main()
