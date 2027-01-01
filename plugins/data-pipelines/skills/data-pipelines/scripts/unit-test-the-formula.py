"""Run the two unit tests of station_days on the chapter 3 formula, then on the chapter 4 formula. The test that expects
NULL when a value is missing fails on the old formula and passes on the new; the other passes on both. dbt test runs
them, because dbt build would skip station_days when a unit test fails."""
from lib import runtime

work = runtime.apply(runtime.scratch("unit-test-the-formula"))

from lib import project  # noqa: E402
from lib import warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
VARS = {"night": NIGHT}


def unit_tests(fault):
    """Build the project with the given fault (None for the chapter 4 project) and return each unit test's status."""
    proj = project.make_project(work, 4, fault=fault)
    w.setup(work, proj)
    con = w.connect()
    w.create_raw(con)
    w.load_sources(con, NIGHT)
    con.close()
    w.dbt(["run", "--select", "+readings"], vars=VARS)   # a unit test reads the schema of readings, so it must exist
    _, nodes, _ = w.dbt(["test", "--select", "test_type:unit"], vars=VARS)
    return {node.split(".")[-1]: status for node, status in nodes.items()}


old = unit_tests("04-test-data-and-logic/faults/unguarded-formula")
new = unit_tests(None)
for name in sorted(old):
    print(f"{name}, chapter 3 formula:", old[name])
    print(f"{name}, chapter 4 formula:", new[name])
# dbt gives a unit test that could not run the status error too. The other test passed in the same run, so this one ran.
assert old["hdd_from_both_values"] == "pass"
assert old["hdd_is_null_when_a_value_is_missing"] == "error"   # the old formula gives 0 where the test expects NULL
assert all(status == "pass" for status in new.values())
