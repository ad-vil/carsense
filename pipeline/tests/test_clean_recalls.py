import pandas as pd

from pipeline import clean_recalls as cr


def test_only_hd_only_recalls_are_dropped():
    df = pd.DataFrame(
        {
            "model": "SILVERADO 1500",
            "summary": [
                "Certain Chevrolet Silverado HD vehicles",
                "Certain Chevrolet Silverado HD and Silverado LD vehicles",
                "Certain Chevrolet Silverado trucks",
                "Certain aftermarket seat covers",
            ],
        }
    )
    assert cr.drop_hd_only(df).index.tolist() == [1, 2, 3]


def test_dates_are_read_day_first():
    df = cr.clean_dates(pd.DataFrame({"report_date": ["11/07/2016"]}))
    assert df["report_date"][0] == pd.Timestamp(2016, 7, 11)
