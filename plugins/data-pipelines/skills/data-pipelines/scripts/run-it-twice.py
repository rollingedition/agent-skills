"""Run the rough build twice on the same warehouse, as a nightly job runs again after a failure, and print what each
run leaves behind. Nothing clears the first run's rows, so the second run loads every file again."""
from lib import runtime

work = runtime.apply(runtime.scratch("run-it-twice"))

from lib import rough  # noqa: E402

NIGHT = "2026-11-29"
for run in (1, 2):
    con, nodes = rough.build(work, NIGHT)
    inserts = con.sql("select count(*) from raw.reading_changes where kind = 'insert'").fetchall()[0][0]
    listed, called = con.sql("select count(*), count(*) filter (where is_called) from main.rough_refill_list").fetchall()[0]
    gallons, rows = con.sql("select gallons_burned, station_day_rows from main.rough_refill_list where tank_id = 'T179'").fetchall()[0]
    print(f"run {run}, models built: {len(nodes)}")
    print(f"run {run}, insert rows in raw.reading_changes: {inserts:,}")
    print(f"run {run}, tanks called: {called} of {listed}")
    print(f"run {run}, T179 station-day rows: {rows:,}")
    print(f"run {run}, T179 gallons burned: {gallons:,.1f}")
    con.close()
