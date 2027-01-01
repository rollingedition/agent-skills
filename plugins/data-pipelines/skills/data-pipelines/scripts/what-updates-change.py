"""Sort each update row by the row before it for the same reading. An update that follows an insert changes a value or
only a flag; an update that follows another update is a second change to the same reading. The prose's point rests on
the split between `after an insert, value changed` and `after an insert, only a flag changed`."""
from lib import runtime

work = runtime.apply(runtime.scratch("what-updates-change"))

from lib import moves  # noqa: E402

con = moves.load_every_file(work)
# Each row beside the row before it for the same reading, in load order: the file's end date, then the row's place in it.
# "is distinct from" counts a flag that appears or goes as a change; with <>, a comparison with NULL would drop out.
con.execute("""create temp table updates as select *, value is distinct from before_value as new_value,
        sflag is distinct from before_sflag as new_sflag, qflag is distinct from before_qflag as new_qflag
    from (select *, lag(kind) over win as after_kind, lag(value) over win as before_value,
            lag(sflag) over win as before_sflag, lag(qflag) over win as before_qflag
        from raw.reading_changes
        window win as (partition by station, day, element order by file_end, row_no))
    where kind = 'update'""")


def show(label, where):
    count = con.sql(f"select count(*) from updates where {where}").fetchall()[0][0]
    print(f"{label}: {count:,}")
    return count


FLAG_ONLY = "after_kind = 'insert' and not new_value"
show("update rows", "true")
show("updates after an insert", "after_kind = 'insert'")
show("after an insert, value changed", "after_kind = 'insert' and new_value")
show("after an insert, only a flag changed", FLAG_ONLY)
show("flag-only updates, source flag changed", f"{FLAG_ONLY} and new_sflag")
flips = show("flag-only updates, quality flag changed", f"{FLAG_ONLY} and new_qflag")
cleared = show("quality flag cleared, flag-only updates", f"{FLAG_ONLY} and new_qflag and qflag is null")
newly_set = show("quality flag set, flag-only updates", f"{FLAG_ONLY} and new_qflag and before_qflag is null")
assert flips == cleared + newly_set   # none of them swaps one quality flag for another
show("value changes, quality flag set", "after_kind = 'insert' and new_value and qflag is not null")
second = show("updates after another update", "after_kind = 'update'")
assert second == show("after another update, value changed", "after_kind = 'update' and new_value")
