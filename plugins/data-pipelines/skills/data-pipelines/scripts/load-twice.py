"""Load the files up to 29 November twice by appending, then twice by replacing, and print the insert rows after each run.
Appending doubles the table on the second run. Replacing leaves it as the first run did, and the digests show the rows agree."""
from lib import runtime

work = runtime.apply(runtime.scratch("load-twice"))

import duckdb  # noqa: E402

from lib import files, warehouse  # noqa: E402

TO_LOAD = [f for f in files.change_files() if f["end"] <= "2026-11-29"]
DIGEST = "select file_end, kind, station, day, element, value, qflag from raw.reading_changes"


def append(con, f):
    """Add one file's rows. Nothing removes the rows an earlier run loaded for the same file."""
    con.execute("""
        insert into raw.reading_changes
        select ?::date, row_number() over (), kind, id, strptime(date, '%Y%m%d')::date, element, value::int,
               mflag, qflag, sflag, obs_time
        from read_csv(?, header=true, all_varchar=true)
        """, [f["end"], str(f["path"])])


def run(name, how):
    """Two runs of the load on one warehouse. Prints each run's counts and returns each run's digest."""
    con = duckdb.connect()
    warehouse.create_raw(con)
    digests = []
    for run_no in (1, 2):
        for f in TO_LOAD:
            how(con, f)
        inserts = con.sql("select count(*) from raw.reading_changes where kind = 'insert'").fetchall()[0][0]
        rows = con.sql("select count(*) from raw.reading_changes").fetchall()[0][0]
        digests.append(warehouse.digest(con, DIGEST))
        print(f"{name}, run {run_no}, insert rows in raw.reading_changes: {inserts:,}")
        print(f"{name}, run {run_no}, all rows in raw.reading_changes: {rows:,}")
    con.close()
    return digests


run("append", append)
digests = run("replace", files.load_change_file)
assert digests[0] == digests[1]  # the second replacement leaves the rows the first one did
print("replace, second run equals the first: yes")
