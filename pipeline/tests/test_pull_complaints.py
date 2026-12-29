import requests

from pipeline import pull_complaints as pc


def test_complaint_to_row_renames_fields():
    record = {"odiNumber": 123, "components": "ENGINE", "summary": "Stalled."}
    row = pc.complaint_to_row(record, "HONDA", "CIVIC", 2016)
    assert row["complaint_id"] == 123
    assert row["year"] == 2016
    assert row["crash"] is None  # a missing field becomes None, not a crash


def test_one_failed_pull_does_not_lose_the_rest(monkeypatch):
    def fake_fetch(path, make, model, year):
        if year == 2015:
            raise requests.ConnectionError("down")
        return [{"odiNumber": year}]

    monkeypatch.setattr(pc, "fetch_results", fake_fetch)
    monkeypatch.setattr(pc.time, "sleep", lambda seconds: None)
    rows, failed = pc.pull_complaints({("HONDA", "CIVIC"): ["CIVIC"]}, [2014, 2015, 2016])
    assert [r["complaint_id"] for r in rows] == [2014, 2016]
    assert failed == [("HONDA", "CIVIC", 2015)]


def test_same_complaint_under_two_names_is_kept_once(monkeypatch):
    monkeypatch.setattr(pc, "fetch_results", lambda *args: [{"odiNumber": 7}])
    monkeypatch.setattr(pc.time, "sleep", lambda seconds: None)
    rows = pc.pull_one("FORD", "F-150", 2016, ["F-150", "F-150 SUPERCAB"])
    assert len(rows) == 1


def test_nhtsa_model_comes_from_the_vehicle_product():
    record = {"products": [{"type": "Vehicle", "productModel": "328I"}]}
    assert pc.nhtsa_model(record) == "328I"
