"""Load the season through a manifest of SHA-256 hashes, then again, then once more after one file is edited in scratch.
A pass skips every file whose hash the manifest holds, so the second pass loads nothing and the third loads the edited
file alone."""
from lib import runtime

work = runtime.apply(runtime.scratch("skip-what-is-loaded"))

import csv  # noqa: E402

import duckdb  # noqa: E402

from lib import files, warehouse  # noqa: E402

SEASON = files.change_files()
assert len({f["end"] for f in SEASON}) == len(SEASON)  # each end date is one file's key, so none may repeat
print(f"files in the season: {len(SEASON)}")
print(f"distinct end dates: {len({f['end'] for f in SEASON})}")
con = duckdb.connect()
warehouse.create_raw(con)


def load_if_new(label, fs):
    """Load each file whose hash the manifest doesn't hold, and skip the rest. Prints the counts under `label`."""
    loaded, skipped = [], []
    for f in fs:
        if files.is_loaded(con, f):  # the manifest holds this end date with this hash
            skipped.append(f["file"])
        else:
            files.load_change_file(con, f)
            loaded.append(f["file"])
    print(f"{label} pass, files loaded: {len(loaded)}")
    print(f"{label} pass, files skipped: {len(skipped)}")
    print(f"{label} pass, rows in raw.reading_changes: {con.sql('select count(*) from raw.reading_changes').fetchall()[0][0]:,}")
    return loaded


load_if_new("first", SEASON)
load_if_new("second", SEASON)

# Edit one file in scratch: the file ending 3 October, with its first change row's value raised by ten tenths of a degree.
source = next(f for f in SEASON if f["end"] == "2026-10-03")
with open(source["path"], newline="") as f:
    data = list(csv.reader(f))
data[1][4] = str(int(data[1][4]) + 10)  # row 0 is the header; column 4 is the value
with open(work / source["file"], "w", newline="") as f:
    csv.writer(f).writerows(data)
edited = [dict(f, path=work / f["file"]) if f is source else f for f in SEASON]

changed = load_if_new("third", edited)
print(f"third pass, changed file: {changed[0]}")
sha, count = con.execute("select sha256, rows from raw.load_manifest where file_end = ?", [source["end"]]).fetchall()[0]
print(f"changed file, rows in the manifest: {count}")
print(f"changed file, sha256 starts with: {sha[:10]}")
