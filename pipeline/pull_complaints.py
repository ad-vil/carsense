"""Download NHTSA owner complaints into data/raw/complaints.csv.

One car and year:  python -m pipeline.pull_complaints --make HONDA --model CIVIC --year 2016
                   (saves to complaints_sample.csv instead)
Every car:         python -m pipeline.pull_complaints
"""

import argparse
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

from pipeline.cars import CARS, YEARS
from pipeline.nhtsa import fetch_results

OUT_FILE = Path("data/raw/complaints.csv")
SAMPLE_FILE = Path("data/raw/complaints_sample.csv")
WORKERS = 6  # pulls running at the same time


def nhtsa_model(record):
    """The exact model on the complaint, such as 328I for a 3 Series."""
    for product in record.get("products") or []:
        if product.get("type") == "Vehicle":
            return product.get("productModel")
    return None


def complaint_to_row(record, make, model, year):
    """Keep the fields we need from one complaint, under clearer names."""
    return {
        "complaint_id": record.get("odiNumber"),
        "make": make,
        "model": model,
        "nhtsa_model": nhtsa_model(record),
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


def pull_one(make, model, year, names):
    """Fetch one car and year under every name, keeping each complaint once.

    NHTSA returns the same F-150 complaints for "REGULAR CAB" and "SUPERCAB",
    so we key the rows by complaint number to avoid counting them twice.
    """
    rows = {}
    for name in names:
        records = fetch_results("/complaints/complaintsByVehicle", make, name, year)
        for record in records:
            rows[record["odiNumber"]] = complaint_to_row(record, make, model, year)
        time.sleep(0.3)  # be polite to a free public API
    return list(rows.values())


def try_pull(job):
    """Pull one car and year. Returns None for the rows if NHTSA fails."""
    make, model, year, names = job
    try:
        rows = pull_one(make, model, year, names)
    except requests.RequestException as error:
        print(f"{year} {make} {model}: FAILED ({error})")
        return job, None
    print(f"{year} {make} {model}: {len(rows)} complaints")
    return job, rows


def pull_complaints(cars, years):
    """Fetch every car and year. Returns the rows, and the pulls that failed."""
    jobs = [
        (make, model, year, names)
        for (make, model), names in cars.items()
        for year in years
    ]
    rows, failed = [], []
    # Most of the time is spent waiting on NHTSA, so run a few pulls at once.
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for (make, model, year, _), found in pool.map(try_pull, jobs):
            if found is None:
                failed.append((make, model, year))
            else:
                rows.extend(found)
    return rows, failed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--make")
    parser.add_argument("--model")
    parser.add_argument("--year", type=int)
    args = parser.parse_args()

    if bool(args.make) != bool(args.model):
        parser.error("give --make and --model together")
    cars = CARS
    if args.make:
        car = (args.make.upper(), args.model.upper())
        cars = {car: CARS.get(car, [car[1]])}
    years = [args.year] if args.year else YEARS

    rows, failed = pull_complaints(cars, years)
    if not rows:
        raise SystemExit("No complaints came back, so nothing was saved.")

    # A partial pull goes to its own file so it can't replace the full dataset.
    out_file = SAMPLE_FILE if args.make or args.year else OUT_FILE
    out_file.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_file, index=False)
    print(f"Saved {len(rows)} rows to {out_file}")
    if failed:
        print(f"{len(failed)} pulls failed, so this file is incomplete: {failed}")


if __name__ == "__main__":
    main()
