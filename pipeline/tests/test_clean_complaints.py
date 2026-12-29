import pandas as pd

from pipeline import clean_complaints as cc


def make_df(**changes):
    row = {
        "make": "HONDA", "model": "CIVIC", "nhtsa_model": "CIVIC", "year": 2016,
        "incident_date": "08/31/2016", "filed_date": "09/02/2016", "summary": "Stalled.",
    }
    return pd.DataFrame([{**row, **changes}])


def test_dates_are_read_month_first():
    df = cc.clean_dates(make_df(incident_date="03/04/2016"))
    assert df["incident_date"][0] == pd.Timestamp(2016, 3, 4)


def test_impossible_dates_are_blanked_but_the_row_stays():
    for bad in ["01/01/1015", "12/31/2014", "09/03/2016"]:  # the last is after filing
        df = cc.clean_dates(make_df(incident_date=bad))
        assert len(df) == 1
        assert pd.isna(df["incident_date"][0])


def test_text_codes_and_spacing_are_fixed():
    df = cc.clean_text(make_df(summary="CAN&#39;T   STOP "))
    assert df["summary"][0] == "CAN'T STOP"


def test_missing_description_is_dropped():
    assert len(cc.drop_empty(cc.clean_text(make_df(summary=None)))) == 0


def test_different_car_is_dropped():
    df = make_df(model="COROLLA", nhtsa_model="COROLLA MATRIX")
    assert len(cc.drop_different_cars(df)) == 0


def test_same_text_filed_on_another_day_is_not_a_duplicate():
    df = pd.concat([make_df(), make_df(), make_df(filed_date="09/09/2016")])
    assert len(cc.drop_duplicates(cc.clean_dates(df.reset_index(drop=True)))) == 2


def test_impossible_mileage_is_blanked():
    # miles, incident date, should it be kept?
    cases = [
        (0, "08/31/2016", False),
        (9_800_000, "08/31/2016", False),
        (105, "08/31/2020", False),  # a four-year-old car, probably 105,000
        (105, "08/31/2016", True),  # a new car
        (105_000, "08/31/2020", True),
    ]
    for miles, date, keep in cases:
        df = make_df(miles=miles, incident_date=date, filed_date="12/01/2020")
        df = cc.clean_miles(cc.clean_dates(df))
        assert df["miles"].notna()[0] == keep
