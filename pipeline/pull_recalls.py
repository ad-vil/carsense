"""Download NHTSA recalls into data/raw/recalls.csv.

These are "recalls to check": recalls issued for a model and year. They do not
say whether one specific car was already fixed. That needs NHTSA's VIN lookup.
"""

import time
from pathlib import Path

import pandas as pd

from pipeline.cars import CARS, YEARS
from pipeline.nhtsa import fetch_results

OUT_FILE = Path("data/raw/recalls.csv")


def recall_to_row(record, make, model, year):
    """Keep the fields we need from one recall, under clearer names."""
    return {
        "campaign_id": record.get("NHTSACampaignNumber"),
        "make": make,
        "model": model,
        "year": year,
        "report_date": record.get("ReportReceivedDate"),
        "component": record.get("Component"),
        "summary": record.get("Summary"),
        "consequence": record.get("Consequence"),
        "remedy": record.get("Remedy"),
        "park_it": record.get("parkIt"),
    }


def pull_recalls(cars, years):
    """Fetch recalls for every car and year, keeping each recall once per car and year."""
    all_rows = []
    for (make, model), names in cars.items():
        for year in years:
            rows = {}
            for name in names:
                records = fetch_results("/recalls/recallsByVehicle", make, name, year)
                for record in records:
                    rows[record["NHTSACampaignNumber"]] = recall_to_row(record, make, model, year)
                time.sleep(0.3)  # be polite to a free public API
            print(f"{year} {make} {model}: {len(rows)} recalls")
            all_rows.extend(rows.values())
    return all_rows


def main():
    rows = pull_recalls(CARS, YEARS)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT_FILE, index=False)
    print(f"Saved {len(rows)} rows to {OUT_FILE}")


if __name__ == "__main__":
    main()