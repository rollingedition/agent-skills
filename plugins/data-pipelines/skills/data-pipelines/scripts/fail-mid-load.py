"""Load one file a row at a time, where row 60 holds a value that isn't a number, first without a transaction and then
inside one. The first load leaves half a file in the table, and the rolled-back one leaves none of it."""
from lib import runtime

work = runtime.apply(runtime.scratch("fail-mid-load"))

import csv  # noqa: E402

import duckdb  # noqa: E402

from lib import files  # noqa: E402

BAD_ROW = 60  # counting from 1, the change row whose value is made not a number
VALUE = 4  # the value is the fifth column, after kind, id, date and element
source = next(f for f in files.change_files() if f["end"] == "2026-10-03")
with open(source["path"], newline="") as f:
    good = list(csv.reader(f))[1:]  # row 0 is the header
bad = [list(r) for r in good]
bad[BAD_ROW - 1][VALUE] = "x"  # row 60, counting from 1, is index 59 of the list


def load(data, transaction):
    """Insert the rows one statement at a time, as a job that dies partway does. Returns the connection and any error."""
    con = duckdb.connect()
    con.execute("create table loaded (row_no integer, station varchar, element varchar, value integer)")
    if transaction:
        con.execute("begin")
    error = None
    try:
        for n, r in enumerate(data, start=1):
            con.execute("insert into loaded values (?, ?, ?, ?::integer)", [n, r[1], r[3], r[VALUE]])  # id, element
        if transaction:
            con.execute("commit")
    except duckdb.Error as err:
        error = err
        if transaction:
            con.execute("rollback")
    return con, error


for transaction in (False, True):
    con, error = load(bad, transaction)
    label = "transaction" if transaction else "no transaction"
    print(f"{label}, error at row {BAD_ROW}: {type(error).__name__}")
    print(f"{label}, rows of the file left in the table: {con.sql('select count(*) from loaded').fetchall()[0][0]}")

con, error = load(good, True)  # the good file, loaded whole, as a retry after the rollback would load it
assert error is None
print(f"good file, rows loaded: {con.sql('select count(*) from loaded').fetchall()[0][0]}")
