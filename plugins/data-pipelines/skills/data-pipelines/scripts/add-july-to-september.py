"""Add July to September to a pipeline that began on 1 October, with one nightly run that is given a range, and check that
October to December and the refill list didn't move. Then count how many stations with a complete summer had a complete
autumn: the point rests on `of those, complete in October and November too`."""
from lib import runtime

work = runtime.apply(runtime.scratch("add-july-to-september"))

from lib import backfill as b  # noqa: E402
from lib import warehouse as w  # noqa: E402

b.start(work)
with w.connect() as con:
    early = con.sql("select count(*) from raw.reading_changes where day < '2026-10-01'").fetchall()[0][0]
    station_days_before = con.sql("select count(*) from main.station_days").fetchall()[0][0]
print("change rows dated before 1 October, in the book's copy:", early)
print("station-days before the backfill:", f"{station_days_before:,}")
before = b.digests()
b.backfill(b.JULY, b.SEPTEMBER)   # the nightly run, with backfill_from and backfill_to set
after = b.digests()
with w.connect() as con:
    station_days = con.sql("select count(*) from main.station_days").fetchall()[0][0]
    from_noaa = con.sql("select count(*) from main.readings where source = 'full_file'").fetchall()[0][0]
    summer = b.days_reported(con, b.JULY, b.SEPTEMBER)
    # The count stops at 30 November, because readings for December are still arriving on 30 December (chapter 6).
    autumn = b.days_reported(con, "2026-10-01", "2026-11-30")
print("station-days after the backfill:", f"{station_days:,}")
print("station-days added:", f"{station_days - station_days_before:,}")
print("readings from NOAA's full file:", f"{from_noaa:,}")
for name in ("readings, October to December", "station_days, October to December", "refill_list"):
    print(f"digest, {name}, before and after:", before[name], after[name])
    assert before[name] == after[name], name
complete = [s for s in summer if summer[s] == 92]    # a high and a low on every day from 1 July to 30 September
others = [s for s in summer if summer[s] < 92]
print("stations with a high and a low on all 92 days:", len(complete))
print("of those, complete in October and November too:", sum(autumn[s] == 61 for s in complete))
print("station with a complete summer and no complete day since:", *[s for s in complete if autumn[s] == 0])
print("stations without a complete summer:", len(others))
print("of the others, complete in October and November:", sum(autumn[s] == 61 for s in others))
