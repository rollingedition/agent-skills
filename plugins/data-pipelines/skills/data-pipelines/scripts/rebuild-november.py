"""Damage November in three ways, rebuild it alone with the backfill's range, and compare with the clean build. The point
rests on `after the rebuild`: every reading of the month is right again, the invented one included, and no day outside
November moved at any step."""
from lib import runtime

work = runtime.apply(runtime.scratch("rebuild-november"))

from lib import backfill as b  # noqa: E402
from lib import warehouse as w  # noqa: E402


def november(moment):
    """Print November's live readings against NOAA's full file, and return the month's row."""
    with w.connect() as con:
        row = next(r for r in b.by_month(con) if r[0] == "2026-11")
        invented = con.sql("select is_deleted from main.readings where station = 'USC00000000'").fetchall()
    for name, count in zip(("missing", "extra", "different"), row[4:]):
        print(f"{name}, {moment}:", count)
    return row, invented


b.start(work)
clean = b.digests()
with w.connect() as con:
    station = con.sql("select min(station) from main.readings where day between '2026-11-01' and '2026-11-30'").fetchall()[0][0]
    # One station's values, one withdrawn reading marked live again, and one reading that no source holds.
    print("November readings changed by five degrees:", b.plant_november(con, station))
november("before the rebuild")
damaged = b.digests()
b.backfill(*b.NOVEMBER)
rebuilt = b.digests()
(_, live, from_file, from_changes, *unlike), invented = november("after the rebuild")
print("November readings from change rows, after the rebuild:", f"{from_changes:,}")
print("November readings from NOAA's full file, after the rebuild:", from_file)
assert unlike == [0, 0, 0] and invented == [(True,)]   # the invented reading stays as a row, marked deleted
for name in ("readings", "station_days", "refill_list"):   # only a run builds the last two, so the damage never reaches them
    print(f"digest, {name}, clean, damaged, rebuilt:", clean[name], damaged[name], rebuilt[name])
    assert rebuilt[name] == clean[name], name
outside = "readings, outside November"
assert clean[outside] == damaged[outside] == rebuilt[outside]
print("outside November, unchanged throughout: yes")
