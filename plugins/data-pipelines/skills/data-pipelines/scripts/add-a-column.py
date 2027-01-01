"""Adds last_file_end to readings, an incremental model, and builds 30 December with it. The count of rows left empty is the
point. After a full refresh none is empty, and the count of different dates shows that the values are each row's own."""
from lib import runtime

work = runtime.apply(runtime.scratch("add-a-column"))

from pathlib import Path  # noqa: E402

from lib import change as c, nightly  # noqa: E402

path = c.build_nights(Path(work), c.season_nights()[:-1])    # the season up to 29 December, before the column exists
c.switch_project(Path(work), c.LAST_FILE_END)                # the model that appends the column
c.build_night()                                              # 30 December, incremental: only the rows its file touches

COUNT = "select count(*) from main.readings"
OTHERS = "select * exclude (last_file_end) from main.readings"
NEWEST = f"select station, day, element from main.readings where last_file_end = date '{c.NIGHT}'"
print("readings:", f"{c.read(path, COUNT)[0][0]:,}")
print("rows left empty by the incremental build:", f"{c.read(path, COUNT + ' where last_file_end is null')[0][0]:,}")
print("rows filled by the incremental build:", c.read(path, COUNT + " where last_file_end is not null")[0][0])
others, newest = c.digest(path, OTHERS), c.digest(path, NEWEST)

ok, _, error = nightly.build(c.NIGHT, full_refresh=True)     # no range: this warehouse has no backfill to keep
assert ok, error
print("rows left empty by a full refresh:", c.read(path, COUNT + " where last_file_end is null")[0][0])
print("different dates after a full refresh:", c.read(path, "select count(distinct last_file_end) from main.readings")[0][0])
assert c.digest(path, OTHERS) == others                      # the refresh changes no other column
assert c.digest(path, NEWEST) == newest                      # and it dates 30 December the rows that the build had filled
