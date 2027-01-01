"""Build chapter 6's table on 14 December, then on 19 December, when the file ending 19 December covers the file ending 14
December. Four readings become deleted between the two builds, and the line that matters is the cause printed beside each:
two have NOAA's own delete rows, and two were held only by the superseded file. The last build, for 30 December, is
compared with NOAA's full file."""
from lib import runtime

work = runtime.apply(runtime.scratch("replace-a-superseded-file"))

from lib import moves  # noqa: E402
from lib import warehouse as w  # noqa: E402

moves.start(work, 6)
moves.build_night("2026-12-14")
with w.connect() as con:
    before = moves.deleted(con)
print("deleted readings, built on 14 December:", len(before))

# This build loads the file ending 19 December, so it rebuilds the keys of that file and of the file whose status changes.
moves.build_night("2026-12-19")
with w.connect() as con:
    new_file, old_file = moves.keys_in_file(con, "2026-12-19"), moves.keys_in_file(con, "2026-12-14")
    withdrawn = moves.keys_in_file(con, "2026-12-19", kind="delete")   # the readings that NOAA's own delete rows name
    superseded = con.sql("select file_end from main.applied_files where is_superseded").fetchall()
    after = moves.deleted(con)
print("keys in the new file or the superseded one:", f"{len(new_file | old_file):,}")
print("keys in the superseded file only:", len(old_file - new_file))
print("superseded files, ending:", ", ".join(end.isoformat() for (end,) in superseded))
print("deleted readings, built on 19 December:", len(after))
assert before <= after   # nothing came back between the two builds, so the difference is the readings newly deleted
for station, day, element in sorted(after - before):
    own = (station, day, element) in withdrawn
    cause = "NOAA's delete row in the file ending 19 December" if own else "held only by the superseded file"
    print(f"{station}, {day}, {element}: {cause}")
assert after - before - withdrawn == old_file - new_file   # the rest are exactly the keys that no other file holds
print("withdrawn by NOAA's delete rows:", len((after - before) & withdrawn))
print("held only by the superseded file:", len(after - before - withdrawn))

moves.build_night("2026-12-30")
with w.connect() as con:
    rows, gone = con.sql("select count(*), count(*) filter (where is_deleted) from main.readings").fetchall()[0]
    print("readings in the table, 30 December:", f"{rows:,}")
    print("deleted, left out of the comparison:", gone)
    print("live readings:", f"{rows - gone:,}")
    assert moves.reconcile(con) == (0, 0, 0)   # the value and the quality flag, on live rows, as in the last example
