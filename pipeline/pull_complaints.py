"""Download NHTSA owner complaints into data/raw/complaints.csv.

One car and year:  python -m pipeline.pull_complaints --make HONDA --model CIVIC --year 2016
Every car:         python -m pipeline.pull_complaints
"""

import argparse
import time
from pathlib import Path

import pandas as pd
import requests

from pipeline.cars import CARS, YEARS
from pipeline.nhtsa import fetch_results

OUT_FILE = Path("data/raw/complaints.csv")


def complaint_to_row(record, make, model, year):
    """Keep the fields we need from one complaint, under clearer names."""
    return {
        "complaint_id": record.get("odiNumber"),
        "make": make,
        "model": model,
        "year": year,
        "incident_date": record.get("dateOfIncident"),
        "filed_date": record.get("dateComplaintFiled"),
        "components": record.get("components"),
        "crash": record.get("crash"),
        "fire": record.get("fire"),
        "injuries": record.get("numberOfInjuries"),
        "deaths": record.get("numberOfDeaths"),
        "summary": record.get("summary"),
    }


def pull_complaints(cars, years):
    """Fetch every car and year. Returns the rows, and the pulls that failed."""
    rows, failed = [], []
    for make, model in cars:
        for year in years:
            try:
                records = fetch_results(
                    "/complaints/complaintsByVehicle", make, model, year
                )
            except requests.RequestException as error:
                print(f"{year} {make} {model}: FAILED ({error})")
                failed.append((make, model, year))
                continue
            print(f"{year} {make} {model}: {len(records)} complaints")
            for record in records:
                rows.append(complaint_to_row(record, make, model, year))
            time.sleep(0.5)  # be polite to a free public API
    return rows, failed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--make")
    parser.add_argument("--model")
    parser.add_argument("--year", type=int)
    args = parser.parse_args()

    if bool(args.make) != bool(args.model):
        parser.error("give --make and --model together")
    cars = [(args.make.upper(), args.model.upper())] if args.make else CARS
    years = [args.year] if args.year else YEARS

    rows, failed = pull_complaints(cars, years)
    if not rows:
        raise SystemExit("No complaints came back, so nothing was saved.")

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT_FILE, index=False)
    print(f"Saved {len(rows)} rows to {OUT_FILE}")
    if failed:
        print(f"{len(failed)} pulls failed, so this file is incomplete: {failed}")


if __name__ == "__main__":
    main()
