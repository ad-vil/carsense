"""Download NHTSA recalls into data/raw/recalls.csv.

ADIL'S PIECE. Use pull_complaints.py as the pattern: same loop, different
address and different fields.

These are "recalls to check": recalls issued for a model and year. They do not
say whether one specific car was already fixed. That needs NHTSA's VIN lookup.
"""

# TODO 1: import what you need (look at the top of pull_complaints.py)

# TODO 2: write recall_to_row(record, make, model, year)
#         Print one record first to see which fields NHTSA sends.
#         Keep the campaign number, date, component, summary, consequence, remedy.

# TODO 3: write pull_recalls(cars, years)
#         The address is "/recalls/recallsByVehicle"

# TODO 4: write main() to save data/raw/recalls.csv and print the row count
