"""Backfill July to September, then compare every live reading with NOAA's full file, month by month, and say where each
came from. Only October to December is a check, because the summer was copied from that file. Last, delete one reading from
the table alone: it comes back with the next backfill of its day."""
from lib import runtime

work = runtime.apply(runtime.scratch("check-the-backfill"))

from lib import backfill as b, nightly  # noqa: E402
from lib import warehouse as w  # noqa: E402

ERASED = "from main.readings where station = 'USC00170409' and day = '2026-07-05' and element = 'TMAX'"


def count(sql):
    with w.connect() as con:
        return con.sql(f"select count(*) {sql}").fetchall()[0][0]


b.start(work)
b.backfill(b.JULY, b.SEPTEMBER)
print("live readings in the table:", f"{count('from main.readings where not is_deleted'):,}")
print("readings in NOAA's full file:", f"{count('from raw.full_file'):,}")
with w.connect() as con:
    print("last day in NOAA's full file:", con.sql("select max(day) from raw.full_file").fetchall()[0][0])
    rows = b.by_month(con)
for month, live, from_file, from_changes, missing, extra, different in rows:
    print(f"{month}: live {live:,}, from NOAA's full file {from_file:,}, from change rows {from_changes:,}, "
          f"missing {missing}, extra {extra}, different {different}")
    assert (missing, extra, different) == (0, 0, 0), month
autumn = [row for row in rows if row[0] >= "2026-10"]
print("readings from change rows, October to December:", f"{sum(row[3] for row in autumn):,}")
print("readings from NOAA's full file, October to December:", sum(row[2] for row in autumn))
assert count(ERASED) == 1
with w.connect() as con:
    con.execute(f"delete {ERASED}")   # an erasure in the warehouse, and not in the source
nightly.run_night(b.NIGHT)            # a plain night, with no range
print("the erased reading's rows after a plain night:", count(ERASED))
b.backfill("2026-07-05", "2026-07-05")
print("the erased reading's rows after a backfill of its day:", count(ERASED))
