"""Reconcile chapter 5's table with NOAA's full file, reading by reading, over 1 October to 30 December, after a season of
nightly builds. Only live rows are compared, because a reading that NOAA has withdrawn isn't in its full file either. The
line that matters is `extra`, and the trace follows the two readings the table holds and the file does not, through the change files."""
from lib import runtime

work = runtime.apply(runtime.scratch("reconcile-with-the-full-file"))

from lib import nightly, project  # noqa: E402
from lib import warehouse as w  # noqa: E402

w.setup(work, project.make_project(work, 5))
con = w.connect()
w.create_raw(con)
con.close()
for night in nightly.season_plan():   # sixteen nights, in order: the table is built incrementally, as chapter 5 builds it
    con = w.connect()
    w.load_sources(con, night)
    con.close()
    ok, nodes, error = nightly.build(night)
    assert ok, error
con = w.connect()
con.execute("create temp view live as select station, day, element, value_tenths_c, qflag from main.readings where not is_deleted")
con.execute("""create temp view noaa as select station, day, element, value as value_tenths_c, qflag from raw.full_file
    where day between '2026-10-01' and '2026-12-30'""")
print("readings in the table:", f"{con.sql('select count(*) from main.readings').fetchall()[0][0]:,}")
print("soft-deleted, left out:", f"{con.sql('select count(*) from main.readings where is_deleted').fetchall()[0][0]:,}")
print("live readings:", f"{con.sql('select count(*) from live').fetchall()[0][0]:,}")
print("readings in NOAA's full file, 1 October to 30 December:", f"{con.sql('select count(*) from noaa').fetchall()[0][0]:,}")
missing, extra, different = w.compare(con, "live", "noaa", cols=("value_tenths_c", "qflag"))   # the flag decides whether a value counts
assert (missing, extra, different) == (0, 2, 0)   # the reconciliation's result, for chapter 5's table

extras = con.sql("select station, day, element from live anti join noaa using (station, day, element) order by 1, 2, 3").fetchall()
for station, day, element in extras:
    # Every change row for the reading, in load order: the file that holds it, and whether a later file touches it.
    rows = con.sql(f"""select file_end, kind, value from raw.reading_changes where station = '{station}' and day = '{day}'
        and element = '{element}' order by file_end, row_no""").fetchall()
    print(f"table holds {station}, {day}, {element}, not in the file; change rows:")
    for file_end, kind, value in rows:
        print(f"  file ending {file_end}: {kind}, value {value}")
    assert [kind for _, kind, _ in rows] == ["insert"] and rows[0][0].isoformat() == "2026-12-14"   # one insert, in the file ending 14 December
