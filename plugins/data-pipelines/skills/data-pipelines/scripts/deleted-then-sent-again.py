"""Follow each delete row to the reading's next row, to see whether NOAA sends the reading again. The lines that matter are
`sent again by the next row` and `not sent again`. A reading can be withdrawn more than once, so there are more delete
rows than readings withdrawn; the trace follows one that NOAA withdrew twice and sent back twice."""
from lib import runtime

work = runtime.apply(runtime.scratch("deleted-then-sent-again"))

from lib import files  # noqa: E402
from lib import warehouse as w  # noqa: E402

w.setup(work, work)   # no dbt here, so the project folder is not needed
con = w.connect()
w.create_raw(con)
for f in files.change_files():
    files.load_change_file(con, f)
# Each row beside the row after it, for the same reading, in load order.
con.execute("""create temp table ordered as select *,
    lead(kind) over win as next_kind, lead(file_end) over win as next_file, lead(value) over win as next_value,
    lag(value) over win as before_value
    from raw.reading_changes
    window win as (partition by station, day, element order by file_end, row_no)""")
deletes, back, back_same, gone, days_out = con.sql("""select count(*), count(*) filter (where next_kind = 'insert'),
    count(*) filter (where next_kind = 'insert' and next_value is not distinct from before_value),
    count(*) filter (where next_kind is null),
    median(date_diff('day', file_end, next_file)) from ordered where kind = 'delete'""").fetchall()[0]
still_out = con.sql("""select count(*) from (select station, day, element, last(kind order by file_end, row_no) as final
    from raw.reading_changes group by station, day, element) where final = 'delete'""").fetchall()[0][0]
assert deletes == back + gone and gone == still_out   # every delete is followed by an insert, or is the reading's last row
print("delete rows:", f"{deletes:,}")
print("readings withdrawn at least once:", f"{con.sql("select count(distinct (station, day, element)) from ordered where kind = 'delete'").fetchall()[0][0]:,}")
print("sent again by the next row:", f"{back:,}")
print("sent again with the value it had:", f"{back_same:,}")
print("not sent again:", f"{gone:,}")
print("median days out before it came back:", f"{days_out:g}")
print("readings whose last row is a delete:", f"{still_out:,}")

# One reading, withdrawn and sent again: station, day and element, then every row for it in load order.
rows = con.sql("""select file_end, kind, value from raw.reading_changes
    where station = 'USC00170409' and day = '2026-11-19' and element = 'TMAX' order by file_end, row_no""").fetchall()
print("reading USC00170409 on 19 November, TMAX, rows in load order:")
for file_end, kind, value in rows:
    print(f"  file ending {file_end}: {kind}, value {value}")
