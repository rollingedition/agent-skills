"""Backfill July to September in three batches, then run a full refresh with no range. It succeeds and drops the summer,
while the record still lists the batches, so a retry runs none of them. A full refresh that takes its range from the record
gives every reading back."""
from lib import runtime

work = runtime.apply(runtime.scratch("refresh-after-a-backfill"))

from lib import backfill as b, nightly  # noqa: E402
from lib import warehouse as w  # noqa: E402


def count(table):
    with w.connect() as con:
        return con.sql(f"select count(*) from main.{table}").fetchall()[0][0]


b.start(work)
plan = b.batches(days=31)   # 31 days from 1 July: July, August, and September's 30
b.run_batches(plan)
print("readings after the backfill:", f"{count('readings'):,}")
backfilled = b.digests()

ok, _, error = nightly.build(b.NIGHT, full_refresh=True)   # no range: built again from the change files alone
assert ok, error
print("readings after a full refresh without the range:", f"{count('readings'):,}")
print("station-days after it:", f"{count('station_days'):,}")
print("batches the record still lists:", count("finished_batches"))
print("batches a retry runs:", b.run_batches(plan))

first, last = b.full_refresh()   # the range comes from the record: its earliest start to its latest end
print(f"range taken from the record: {first} to {last}")
print("readings after a full refresh with the range:", f"{count('readings'):,}")
assert b.digests() == backfilled   # the readings, the station-days and the refill list
print("equal to the backfilled tables: yes")
