import io

from pipeline import pull_mileage as pm


def line(complaint_id, miles):
    fields = [""] * 51
    fields[1], fields[17] = str(complaint_id), str(miles)
    fields[19] = 'He said "stop'  # a stray quote must not swallow the next line
    return "\t".join(fields)


def test_reads_one_mileage_per_wanted_complaint():
    text = "\n".join([line(7, 50000), line(7, 50000), line(8, 0), line(9, 123)])
    df = pm.read_mileage(io.BytesIO(text.encode("latin-1")), {7, 8})
    assert dict(zip(df["complaint_id"], df["miles"])) == {7: 50000, 8: 0}
