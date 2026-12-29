"""Clean data/raw/complaints.csv into data/clean/complaints.csv.

Run it after pull_complaints and pull_mileage:
    python -m pipeline.clean_complaints

Each step is one small function that takes the table and returns a new one.
The script prints how many rows are left after each step.
"""

import html
from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/complaints.csv")
MILEAGE_FILE = Path("data/raw/mileage.csv")
CLEAN_FILE = Path("data/clean/complaints.csv")

MAX_MILES = 300_000

# Different cars that NHTSA returns alongside ours. See cars.py for why these
# are left out.
DIFFERENT_CARS = {
    "ACCORD": ["ACCORD CROSSTOUR"],
    "COROLLA": ["COROLLA IM", "COROLLA MATRIX"],
    "ELANTRA": ["ELANTRA GT", "ELANTRA TOURING"],
    "F-150": ["SUPER DUTY"],
    "FOCUS": ["FOCUS ELECTRIC", "FOCUS ENERGI"],
    "RAV4": ["RAV4 EV"],
    "SILVERADO 1500": ["SILVERADO HD", "MALIBU HYBRID"],
}


def clean_dates(df):
    """Turn the date text into real dates, and blank out impossible ones.

    Complaint dates are month first: 08/31/2016. A bad date only blanks that
    one cell. The complaint itself is still useful, so the row stays.
    """
    df = df.copy()
    for column in ["incident_date", "filed_date"]:
        df[column] = pd.to_datetime(df[column], format="%m/%d/%Y", errors="coerce")

    # A 2016 car can go on sale in 2015, but it can't break down in 1015.
    too_early = df["incident_date"].dt.year < df["year"] - 1
    # Nobody can report a problem before it happens.
    too_late = df["incident_date"] > df["filed_date"]
    df.loc[too_early | too_late, "incident_date"] = pd.NaT
    return df


def clean_text(df):
    """Turn codes like &#39; back into characters and tidy the spacing."""
    df = df.copy()
    text = df["summary"].fillna("").map(html.unescape)
    df["summary"] = text.str.split().str.join(" ")
    return df


def drop_empty(df):
    """Drop complaints with no description, since there is nothing to read."""
    return df[df["summary"] != ""]


def drop_different_cars(df):
    """Drop complaints that are really about another model."""
    wrong = pd.Series(False, index=df.index)
    for model, others in DIFFERENT_CARS.items():
        wrong |= (df["model"] == model) & df["nhtsa_model"].isin(others)
    return df[~wrong]


def drop_duplicates(df):
    """Drop complaints that were submitted twice.

    Matching text alone is not enough. NHTSA staff use the same wording for
    many different owners who call about one recall. So the car, both dates and
    the text must all match before we call it a duplicate.
    """
    keys = df[["make", "model", "year", "incident_date", "filed_date"]].copy()
    keys["text"] = df["summary"].str.lower()
    return df[~keys.duplicated()]


def clean_miles(df):
    """Blank out mileages that can't be right. The complaint itself stays.

    NHTSA writes 0 when the owner gave no mileage. Some owners typed extra
    digits (9,800,000), and some typed 105 when they meant 105,000. We can't be
    sure what they meant, so we blank those instead of guessing.
    """
    df = df.copy()
    not_given = df["miles"] <= 0
    too_high = df["miles"] > MAX_MILES
    # Under 1,000 miles is fine on a new car, but not years later.
    is_older = df["incident_date"].dt.year > df["year"] + 1
    too_low = (df["miles"] < 1_000) & is_older
    df.loc[not_given | too_high | too_low, "miles"] = float("nan")
    return df


STEPS = [
    clean_dates,
    clean_text,
    drop_empty,
    drop_different_cars,
    drop_duplicates,
    clean_miles,
]


def main():
    if not MILEAGE_FILE.exists():
        raise SystemExit("Run this first: python -m pipeline.pull_mileage")
    df = pd.read_csv(RAW_FILE, low_memory=False)
    # Like a SQL LEFT JOIN: keep every complaint, add its mileage if there is one.
    df = df.merge(pd.read_csv(MILEAGE_FILE), on="complaint_id", how="left")
    print(f"{'raw':<20} {len(df):>8,} rows")
    for step in STEPS:
        df = step(df)
        print(f"{step.__name__:<20} {len(df):>8,} rows")
    print(f"Incident dates blanked: {df['incident_date'].isna().sum()}")
    print(f"Complaints with a mileage: {df['miles'].notna().sum():,}")

    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_FILE, index=False)
    print(f"Saved {len(df):,} rows to {CLEAN_FILE}")


if __name__ == "__main__":
    main()
