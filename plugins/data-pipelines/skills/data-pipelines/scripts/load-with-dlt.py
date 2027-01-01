"""Load three change files with dlt, merging each row on station, day and element, then load the oldest of them again.
The rerun leaves the row count alone and puts readings back to older values, which only comparing the contents shows."""
from lib import runtime

work = runtime.apply(runtime.scratch("load-with-dlt"))

import duckdb  # noqa: E402

from lib import dltload, files  # noqa: E402

EMPTY, *THREE = files.change_files()[:4]  # the season's first file, ending 2 October, has no rows
pipe = dltload.pipeline("changes", work)


def load(f):
    pipe.run(dltload.resource(f["path"])).raise_on_failed_jobs()


def table():
    """What the table holds: each key with its kind and value. Empty when dlt has written no table yet."""
    with duckdb.connect(str(work / "dlt" / "changes.duckdb"), read_only=True) as con:
        if not con.execute("select 1 from information_schema.tables where table_name = 'reading_changes'").fetchall():
            return {}
        rows = con.execute("select station, day, element, kind, value from raw.reading_changes").fetchall()
    return {row[:3]: row[3:] for row in rows}


load(EMPTY)
assert table() == {}  # dlt writes no table for a file with no rows
for f in THREE:
    load(f)
    print(f"change rows in file ending {f['end']}: {sum(1 for _ in dltload.rows_of(f['path']))}")
    print(f"after file ending {f['end']}, rows in table: {len(table()):,}")

before = table()
load(THREE[0])  # the oldest file again, after the two that follow it
after = table()
older = sorted(key for key in before if after[key] != before[key])
oldest = {(r["station"], r["day"], r["element"]): (r["kind"], r["value"]) for r in dltload.rows_of(THREE[0]["path"])}
assert after == before | oldest  # the oldest file's rows win, and no other row moves
print(f"rerun of file ending {THREE[0]['end']}, rows in table: {len(after):,}")
print(f"rerun, readings put back to an older value: {len(older)}")
station, day, element = older[0]
print(f"one of them: {station} {element} on {day}")
print(f"its value before the rerun, tenths of a degree: {before[older[0]][1]}")
print(f"its value after the rerun, tenths of a degree: {after[older[0]][1]}")

for f in THREE[1:]:  # the files that follow it, in load order
    load(f)
assert table() == before
print("after loading the later files again, same contents as before the rerun: yes")
