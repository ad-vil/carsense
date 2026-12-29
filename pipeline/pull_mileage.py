"""Get the mileage for each complaint, saved to data/raw/mileage.csv.

The NHTSA API leaves mileage out, but NHTSA's bulk file has it. The file holds
every complaint since 1995, so we read it in pieces and keep only the ones in
data/raw/complaints.csv.

Run it after pull_complaints:  python -m pipeline.pull_mileage
"""

import zipfile
from pathlib import Path

import pandas as pd
import requests

URL = "https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip"
ZIP_FILE = Path("data/raw/FLAT_CMPL.zip")
COMPLAINTS_FILE = Path("data/raw/complaints.csv")
OUT_FILE = Path("data/raw/mileage.csv")

# The file has no header row. NHTSA's guide (CMPL.txt) numbers the columns from
# 1 and Python counts from 0, so ODINO (2) is 1 and MILES (18) is 17.
COLUMNS = {1: "complaint_id", 17: "miles"}


def download():
    """Download the zip once. Delete the file to get a fresh copy."""
    if ZIP_FILE.exists():
        print(f"Using the copy already in {ZIP_FILE}")
        return
    print("Downloading about 360 MB, this can take a few minutes...")
    partial = ZIP_FILE.with_suffix(".part")  # so a cut-off download is never reused
    with requests.get(URL, stream=True, timeout=60) as response:
        response.raise_for_status()
        with open(partial, "wb") as file:
            for piece in response.iter_content(chunk_size=1024 * 1024):
                file.write(piece)
    partial.replace(ZIP_FILE)


def read_mileage(file, wanted_ids):
    """Return one mileage per complaint number, for the complaints we have."""
    pieces = pd.read_csv(
        file, sep="\t", header=None, usecols=list(COLUMNS), quoting=3,  # 3 = ignore quotes
        encoding="latin-1", dtype=str, chunksize=200_000, on_bad_lines="warn",
    )
    kept = []
    for piece in pieces:
        piece = piece.rename(columns=COLUMNS)
        piece = piece.apply(pd.to_numeric, errors="coerce")
        kept.append(piece[piece["complaint_id"].isin(wanted_ids)])
    df = pd.concat(kept).astype({"complaint_id": "int64"})
    # One complaint has a row for each part it mentions, so keep one per number.
    return df.groupby("complaint_id", as_index=False)["miles"].max()


def main():
    wanted_ids = set(pd.read_csv(COMPLAINTS_FILE, usecols=["complaint_id"])["complaint_id"])
    download()
    with zipfile.ZipFile(ZIP_FILE) as archive:
        with archive.open(archive.namelist()[0]) as file:
            df = read_mileage(file, wanted_ids)
    df.to_csv(OUT_FILE, index=False)
    print(f"Found {len(df):,} of our {len(wanted_ids):,} complaints in the bulk file")
    print(f"{(df['miles'] > 0).sum():,} of them have a mileage")
    print(f"Saved {OUT_FILE}")


if __name__ == "__main__":
    main()
