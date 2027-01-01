"""Edit a change file that the table was built from: raise one reading's value and drop another reading's row. The load
takes the edit, and the next build doesn't. Marking the file as not built brings the new value in and leaves the dropped
reading; a full refresh puts both right."""
from lib import runtime

work = runtime.apply(runtime.scratch("edit-a-loaded-file"))

from lib import files, incremental as inc, warehouse as w  # noqa: E402

NIGHT, EDITED = "2026-11-29", "2026-11-14"  # tonight, and the end date of the file we edit
inc.start(runtime.scratch("season"))
inc.load_due(NIGHT)
inc.build(NIGHT)
con = w.connect()
raised, dropped = inc.sent_once(con, EDITED)   # two readings with no change row in any other file
file = inc.edited_copy(work, EDITED, raised, dropped)
assert not files.is_loaded(con, file)          # the hash differs, so the load takes the file again
files.load_change_file(con, file)
# An end date that was loaded tonight and is already in applied_files belongs to an edited file.
already_built = inc.scalar(con, "select file_end from main.applied_files where file_end = ?", [file["end"]])
print("loaded again, and already in applied_files:", already_built)
ONE_READING = "where station = ? and day = ? and element = ?"
print("raised reading, value in the edited file:", inc.scalar(con, f"select value from raw.reading_changes {ONE_READING}", raised))


def build_and_show(label, **options):
    """Build the night, then print what the table has for the two readings, and what the test against change rows returns."""
    nodes = inc.build(NIGHT, **options)
    assert set(nodes.values()) <= {"pass", "success"}   # every test passes, whatever the table holds
    con = w.connect()
    print(f"{label}, raised reading:", inc.scalar(con, f"select value_tenths_c from main.readings {ONE_READING}", raised))
    print(f"{label}, rows for the dropped reading:", inc.scalar(con, f"select count(*) from main.readings {ONE_READING}", dropped))
    print(f"{label}, readings unlike their change rows:", inc.scalar(con, f"select count(*) from ({inc.UNLIKE_LAST_CHANGE})"))
    return con


con.close()
con = build_and_show("next build")
con.execute("delete from main.applied_files where file_end = ?", [EDITED])   # so the next build finds the file's keys
con.close()
build_and_show("file marked as not built").close()
build_and_show("full refresh", full_refresh=True).close()
