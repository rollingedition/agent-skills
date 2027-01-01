"""Cut July to September into fourteen weekly batches. The sixth fails a data test, because we planted a wrong value in the
source, and the run stops there. The readings hold its days and the record doesn't, so the retry runs it again: the point
rests on those two counts of days."""
from lib import runtime

work = runtime.apply(runtime.scratch("resume-a-backfill"))

from lib import backfill as b, files  # noqa: E402
from lib import warehouse as w  # noqa: E402

b.start(work)
# A data test of our own, in the run's copy of the project: no reading is above 60 °C (600 tenths).
(work / "project/tests/no_reading_above_60_degrees.sql").write_text(
    "select * from {{ ref('readings') }} where not is_deleted and value_tenths_c > 600")
with w.connect() as con:
    con.execute("""update raw.full_file set value = 999
        where station = 'USC00170409' and day = '2026-08-06' and element = 'TMAX'""")
plan = b.batches()
print("batches in the backfill:", len(plan), flush=True)   # flushed, because dbt prints its failed test itself
print("days in the last batch:", b.days_in(plan[-1:]), flush=True)
try:
    b.run_batches(plan)
except RuntimeError:   # the build of the sixth batch failed, so the batches after it didn't run
    print("the run stopped at a failed batch: yes")
with w.connect() as con:
    done = b.finished(con)
    summer_days = con.sql("select count(distinct day) from main.readings where day < '2026-10-01'").fetchall()[0][0]
    files.load_full_file(con)   # the source is put right: NOAA's file, loaded whole again
print("batches finished when the run stopped:", len(done))
print("days in the finished batches:", b.days_in(done))
print("days of July to September in the readings:", summer_days)
b.calendar(plan, done, "batches-of-the-backfill")
print("batches run on the retry:", b.run_batches(plan))
with w.connect() as con:
    assert b.finished(con) == plan
resumed = b.digests()
b.start(runtime.scratch("one-run-over-92-days"))   # a second warehouse, filled by one run over the whole range
b.backfill(b.JULY, b.SEPTEMBER)
assert resumed == b.digests()   # all three tables, not the readings alone
print("equal to one run over the 92 days: yes")
