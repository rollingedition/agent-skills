"""Hold back the file that ends 29 November until after the build of 1 December, then compare two tables with one build
over every file: the usual shortcut's, and the touched-keys model's. The shortcut loses readings and every test passes,
but a test that compares the table with its change rows finds each one. The touched-keys model loses none."""
from lib import runtime

work = runtime.apply(runtime.scratch("skip-a-late-file"))

from lib import incremental as inc  # noqa: E402

SHORTCUT = "05-build-only-what-changed/faults/newer-than-newest"
NIGHTS = ["2026-11-29", "2026-12-01", "2026-12-30"]  # tonight (the held file's end), the build after it, and the newest


def run(work, fault=None):
    """Build on each night, with the held file out of the loads until after the 1 December build."""
    inc.start(work, fault)
    for night in NIGHTS:
        inc.load_due(night, held=inc.HELD, held_until="2026-12-01")
        nodes = inc.build(night)
    return nodes


shortcut, one, fixed = (runtime.scratch(name) for name in ("shortcut", "one-build", "touched-keys"))
nodes = run(shortcut, fault=SHORTCUT)
assert set(nodes.values()) <= {"pass", "success"}   # every model built and every test passed
print("data tests that passed:", sum(node.startswith("test.") for node in nodes))
print("unit tests that passed:", sum(node.startswith("unit_test.") for node in nodes))
inc.one_build(one)

con = inc.open_against(shortcut, one)
held_rows = inc.scalar(con, "select rows from raw.load_manifest where file_end = ?", [inc.HELD])
print("held file, change rows:", f"{held_rows:,}")
# The shortcut's own record lists the held file as built, though the model never read a row of it.
assert inc.scalar(con, "select count(*) from main.applied_files where file_end = ?", [inc.HELD]) == 1
station, day, element, changes = inc.first_lost(con)   # it has one change row, in the held file
print("followed reading:", station, day, element)
print("value in its only change row:", changes[0][3])
print("readings in the shortcut table:", f"{inc.scalar(con, 'select count(*) from main.readings'):,}")
print("readings in one build:", f"{inc.scalar(con, 'select count(*) from one.main.readings'):,}")
inc.compare(con, "shortcut")
later, most, earlier = con.sql("""select count(*) filter (t.due_on > o.due_on), max(t.due_on - o.due_on),
    count(*) filter (t.due_on < o.due_on) from main.refill_list t join one.main.refill_list o using (tank_id)""").fetchall()[0]
assert earlier == 0   # a lost reading takes burn away, so here it never brings a due date forward
print("tanks due later than in one build:", later)
print("most days later:", most)
# The missing test reads the shortcut's own warehouse, with no second build. It returns one row for each wrong reading.
print("rows returned by a test against the change rows:", inc.scalar(con, f"select count(*) from ({inc.UNLIKE_LAST_CHANGE})"))
con.close()

run(fixed)
con = inc.open_against(fixed, one)
inc.compare(con, "touched keys")
con.close()
