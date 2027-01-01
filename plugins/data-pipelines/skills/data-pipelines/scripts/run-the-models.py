"""Build the chapter's four models for the night of 29 November 2026 and print the rows of the three after staging. Each
grain is checked by an assert, so a key that appears twice in a model fails the run. The rough list from chapter 1 is built
in its own folder, to compare the tanks it calls with the tanks this list calls."""
from lib import runtime

work = runtime.apply(runtime.scratch("run-the-models"))

from lib import nightly, project, rough, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"

rough_con, _ = rough.build(runtime.scratch("rough-list"), NIGHT)
rough_called = {tank for (tank,) in rough_con.sql("select tank_id from main.rough_refill_list where is_called").fetchall()}
rough_con.close()

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

def count(sql):
    return con.sql(sql).fetchall()[0][0]

for node, status in nodes.items():
    print(f"{node}: {status}")
readings = count("select count(*) from main.readings")
print(f"readings rows: {readings:,}")
print("readings deleted:", count("select count(*) from main.readings where is_deleted"))
assert count("select count(*) from (select station, day, element from main.readings group by all having count(*) > 1)") == 0
station_days = count("select count(*) from main.station_days")
print(f"station_days rows: {station_days:,}")
assert count("select count(*) from (select station, day from main.station_days group by all having count(*) > 1)") == 0
tanks = count("select count(*) from main.refill_list")
print(f"refill_list rows: {tanks:,}")
assert count("select count(distinct tank_id) from main.refill_list") == tanks
ours = {tank for (tank,) in con.sql("select tank_id from main.refill_list where is_called").fetchall()}
print("called, this list:", len(ours))
print("called by the rough list only:", len(rough_called - ours))
print("called by this list only:", len(ours - rough_called))
assert not ours - rough_called   # no tank joins the list
