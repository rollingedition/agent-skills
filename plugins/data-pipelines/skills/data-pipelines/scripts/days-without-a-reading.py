"""Count the tank-days on the night of 29 November that have no reading, and what the list rests on. Then give each
tank the average of its station's degree days over 1 October to 29 November on its missing days, and see which tanks
the list would call. The average is a measure of doubt, not part of the pipeline: the list is printed as built."""
from lib import runtime

work = runtime.apply(runtime.scratch("days-without-a-reading"))

from lib import project, refill  # noqa: E402
from lib import warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
proj = project.make_project(work, 4)
w.setup(work, proj)
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()
w.dbt(["build"], vars={"night": NIGHT})

con = w.connect()
tanks = con.sql("select tank_id, days_counted, days_without_reading, is_called from main.refill_list").fetchall()
hdd = {(s, d): h for s, d, h in con.sql("select station, day, hdd65 from main.station_days").fetchall()}
# station_days starts on 1 October, so this average covers 1 October to the night.
average = dict(con.sql("select station, avg(hdd65) from main.station_days where hdd65 is not null group by station").fetchall())
by_month = dict(con.sql("select month(day), avg(hdd65) from main.station_days group by month(day)").fetchall())
books = con.sql("select tank_id, station, k_factor, filled_on from raw.dealer_tanks where removed_on is null").fetchall()
con.close()
called = {tank for tank, _, _, is_called in tanks if is_called}
counted, without = sum(row[1] for row in tanks), sum(row[2] for row in tanks)
unread = {tank: days for tank, days, gaps, _ in tanks if gaps == days}   # no reading on any of the tank's days
assert all(gaps > 0 for _, _, gaps, is_called in tanks if not is_called)   # every tank not called has a gap
print("tanks on the books:", len(tanks))
print("tank-days counted:", f"{counted:,}")
print("tank-days without a reading:", f"{without:,}")
print("share of tank-days without a reading:", f"{without / counted:.1%}")
print("days without a reading under called tanks:", sum(gaps for tank, _, gaps, _ in tanks if tank in called))
print("tanks called as built:", len(called))
print("mean degree days in October:", f"{by_month[10]:.1f}")
print("mean degree days in November:", f"{by_month[11]:.1f}")

as_built, _ = refill.called_by_hand(hdd, average, books, NIGHT)
with_average, no_average = refill.called_by_hand(hdd, average, books, NIGHT, fill=True)
assert as_built == called and as_built <= with_average   # the hand arithmetic matches the list, and the average only adds
assert sorted(unread) == sorted(no_average)   # the tanks with no average are the ones with no reading at all
print("tanks called with the station's average:", len(with_average))
print("called only because of the average:", len(with_average - as_built))
print("tanks with no average to fill from:", ", ".join(sorted(no_average)))
print("days without a reading under those tanks:", sum(unread.values()))
print("uncalled as built, called with the average:", ", ".join(sorted(with_average - as_built)))
