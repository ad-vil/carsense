"""One shared helper for calling the NHTSA API."""

import time

import requests

BASE_URL = "https://api.nhtsa.gov"


def fetch_results(path, make, model, year, tries=3):
    """Return the list of records NHTSA has for one car and model year.

    NHTSA answers "400 Bad Request" with an empty list when it has nothing
    under that name, so a 400 like that means "no records", not a failure.
    """
    params = {"make": make, "model": model, "modelYear": year}

    for attempt in range(1, tries + 1):
        try:
            response = requests.get(f"{BASE_URL}{path}", params=params, timeout=30)
            if response.status_code == 400 and '"results":[]' in response.text:
                return []
            response.raise_for_status()  # turn a 4xx or 5xx reply into an error
            return response.json()["results"]
        except requests.RequestException:
            if attempt == tries:
                raise  # out of tries, so let the caller see the error
            time.sleep(2 * attempt)  # wait a little longer each time
