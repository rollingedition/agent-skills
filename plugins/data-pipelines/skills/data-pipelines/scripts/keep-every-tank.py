"""Count the tanks on the night of 29 November 2026 two ways: with an inner join to station_days, which keeps only the
tanks that have a station-day to join, and with the left join refill_list uses, which keeps every tank on the books.
The two tanks the inner join drops are the two a list built that way would lose without a sign. T240's line shows the
same gap on a tank that is not called."""
from lib import runtime

work = runtime.apply(runtime.scratch("keep-every-tank"))

from lib import nightly, project, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

def tanks(sql):
    return {tank for (tank,) in con.sql(sql).fetchall()}

on_books = tanks("select tank_id from raw.dealer_tanks where removed_on is null")
inner = tanks(f"""select distinct t.tank_id from raw.dealer_tanks t
    join main.station_days s on s.station = t.station and s.day between t.filled_on and date '{NIGHT}'
    where t.removed_on is null""")
listed = tanks("select tank_id from main.refill_list")
print("tanks on the books:", len(on_books))
print("tanks with a station-day, inner join:", len(inner))
print("tanks on the list, left join:", len(listed))
print("on the books but not in the inner join:", ", ".join(sorted(on_books - inner)))
assert listed == on_books
days, without, gallons, called = con.sql("""select days_counted, days_without_reading, gallons_burned, is_called
    from main.refill_list where tank_id = 'T065'""").fetchall()[0]
print(f"T065, days counted: {days}")
print(f"T065, days without a reading: {without}")
print(f"T065, gallons burned: {gallons:.1f}")
assert without == days and not called   # no reading on any of its days, so no burn, and no call
# T240 is the tank nearest the call point among those not called.
tank, days, without, gallons = con.sql("""select tank_id, days_counted, days_without_reading, gallons_burned
    from main.refill_list where not is_called order by gallons_burned desc limit 1""").fetchall()[0]
assert tank == "T240"
print(f"T240, days counted: {days}")
print(f"T240, days without a reading: {without}")
print(f"T240, gallons burned: {gallons:.1f}")
