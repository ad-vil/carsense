# CarSense

An AI copilot for used cars. It reads real owner complaints to show what usually breaks on a car, and checks repair quotes for overpriced items.

CarSense gives estimates, not a mechanic's inspection.

## Layout

| Folder | What it holds |
| --- | --- |
| `pipeline/` | Scripts that download and clean the NHTSA data |
| `backend/` | FastAPI app (not started) |
| `frontend/` | Next.js site (not started) |
| `data/` | Downloaded and cleaned files, not committed |

## Setup on Windows (PowerShell)

```powershell
git clone https://github.com/ad-vil/carsense.git
cd carsense
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Run it

```powershell
# one car, to try it out
.venv\Scripts\python -m pipeline.pull_complaints --make HONDA --model CIVIC --year 2016

# every car in pipeline/cars.py, 2010 to 2020 (takes about 5 minutes)
.venv\Scripts\python -m pipeline.pull_complaints

# recalls for every car (takes about 15 to 20 minutes)
.venv\Scripts\python -m pipeline.pull_recalls

# mileage for each complaint (downloads about 360 MB, run after pull_complaints)
.venv\Scripts\python -m pipeline.pull_mileage

# clean the downloaded files (a few seconds)
.venv\Scripts\python -m pipeline.clean_complaints
.venv\Scripts\python -m pipeline.clean_recalls

# tests
.venv\Scripts\python -m pytest
```

## Data source

[NHTSA datasets and APIs](https://www.nhtsa.gov/nhtsa-datasets-and-apis), public U.S. government data. Recalls are looked up by make, model and year, so they are "recalls to check", not proof that a specific car is unrepaired.

## Row counts

| Step | Complaints | Recalls | Date |
| --- | --- | --- | --- |
| Raw pull, 18 cars, 2010 to 2020 | 150,848 | 1,308 | 2026-12-29 |
| After cleaning | 150,431 | 1,303 | 2026-12-29 |

After cleaning, 87,106 complaints (58%) have a mileage. Most complaints filed since 2022 do not.
