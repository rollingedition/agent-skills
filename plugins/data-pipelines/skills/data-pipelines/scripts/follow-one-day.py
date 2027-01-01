"""Follow one day of tank T179's station, 4 October 2026, from its change rows to the refill list built for 29 November.
The point rests on the change rows, readings and station-days lines: many rows go in, and one station-day comes out."""
from lib import runtime

work = runtime.apply(runtime.scratch("follow-one-day"))

from lib import nightly, project, rough, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
DAY = "where station = 'USW00004743' and day = date '2026-10-04'"   # T179's station

def one(con, sql):
    return con.sql(sql).fetchall()[0]

rough_con, _ = rough.build(runtime.scratch("rough-list"), NIGHT)
pairs, = one(rough_con, f"select count(*) from main.rough_station_days {DAY}")
rough_gallons, = one(rough_con, "select gallons_burned from main.rough_refill_list where tank_id = 'T179'")
rough_con.close()

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, _, error = nightly.build(NIGHT)
assert ok, error
con = w.connect()

for kind, rows in con.sql(f"""select kind, count(*) from main.stg_reading_changes {DAY} and element = 'TMAX'
        group by kind order by kind""").fetchall():
    print(f"change rows for the high, {kind}: {rows}")
print("change rows, high and low:", *one(con, f"select count(*) from main.stg_reading_changes {DAY}"))
print("readings:", *one(con, f"select count(*) from main.readings {DAY}"))
print("station-days:", *one(con, f"select count(*) from main.station_days {DAY}"))
print("station-day rows in the rough list's table:", pairs)
high, low, hdd = one(con, f"select high_f, low_f, hdd65 from main.station_days {DAY}")
print(f"high in F: {high:.2f}")
print(f"low in F: {low:.2f}")
print(f"degree days: {hdd:.2f}")
gallons, = one(con, "select gallons_burned from main.refill_list where tank_id = 'T179'")
print(f"T179's gallons on the rough list: {rough_gallons:.1f}")
print(f"T179's gallons on this list: {gallons:.1f}")

# A key whose last row is a delete also has an older row, which would stand again if deletes were dropped before ranking.
withdrawn, returning = one(con, """select count(*), count(*) filter (where exists (from main.stg_reading_changes c
    where c.kind <> 'delete' and (c.station, c.day, c.element) = (r.station, r.day, r.element)))
    from main.readings r where is_deleted""")
assert returning == withdrawn
print("withdrawn readings that dropping the deletes would bring back:", returning)
