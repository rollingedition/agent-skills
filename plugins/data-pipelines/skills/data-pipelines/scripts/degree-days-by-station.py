"""Work out the degree days of one station for 1 to 7 October 2026 twice: from the change files by hand, and from
station_days in the model. The two columns agree on every day, which the assert checks."""
from lib import runtime

work = runtime.apply(runtime.scratch("degree-days-by-station"))

import csv  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from lib import files, nightly, project, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
STATION = "USC00170409"
FIRST, LAST = date(2026, 10, 1), date(2026, 10, 7)

# By hand: each change row replaces the one before it for its station, day and element, and a delete leaves no value.
# Files apply by end date and rows by their order in the file, so the last row read is the one that stands.
latest = {}
for f in files.change_files():
    if f["end"] > NIGHT:
        continue
    with open(f["path"], newline="") as fh:
        for row in csv.DictReader(fh):
            if row["id"] != STATION:
                continue
            day = date.fromisoformat(f"{row['date'][:4]}-{row['date'][4:6]}-{row['date'][6:]}")
            latest[(day, row["element"])] = None if row["kind"] == "delete" else int(row["value"])
# No reading of this week has a quality flag, so the hand calculation doesn't look for one.
by_hand = {}
for day in (FIRST + timedelta(days=i) for i in range(7)):
    high = latest[(day, "TMAX")] / 10 * 9 / 5 + 32      # tenths of a degree Celsius to degrees Fahrenheit
    low = latest[(day, "TMIN")] / 10 * 9 / 5 + 32
    by_hand[day] = max(0, 65 - (high + low) / 2)        # degree days against a 65 F base

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

model = {day: hdd for day, hdd in con.execute(
    "select day, hdd65 from main.station_days where station = ? and day between ? and ? order by day",
    [STATION, FIRST, LAST]).fetchall()}
for day in sorted(by_hand):
    print(f"{day.isoformat()}, degree days by hand: {by_hand[day]:.2f}, from the model: {model[day]:.2f}")
    assert abs(by_hand[day] - model[day]) < 1e-9
print("days in the model:", len(model))
print("degree days, 1 to 7 October, by hand:", f"{sum(by_hand.values()):.2f}")
