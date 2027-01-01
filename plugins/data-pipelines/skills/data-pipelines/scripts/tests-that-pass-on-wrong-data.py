"""Build the night of 29 November with the formula from chapter 3, then run the eight usual tests on it: they all pass.
The count printed after them, of station-days given a 0 for a missing value, is the point, because none of the eight
reads hdd65."""
from lib import runtime

work = runtime.apply(runtime.scratch("tests-that-pass-on-wrong-data"))

from lib import project  # noqa: E402
from lib import warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
VARS = {"night": NIGHT}
proj = project.make_project(work, 4, fault="04-test-data-and-logic/faults/unguarded-formula")
w.setup(work, proj)
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()

# The unit tests and the two tests this chapter adds are left out of this build: a failing unit test stops its model,
# and the two new tests are run on their own below.
_, nodes, _ = w.dbt(["build", "--exclude", "test_type:unit", "gallons_within_holding",
                     "hdd_null_iff_value_missing"], vars=VARS)
tests = {node.split(".")[2]: status for node, status in nodes.items() if node.startswith("test.")}
for name, status in tests.items():
    print(f"{name}:", status)
print("tests that ran:", len(tests))
assert all(status == "pass" for status in tests.values())   # all pass on the wrong table

con = w.connect()
# station_days sets aside a value that NOAA flagged, so a high or a low can be empty although its reading arrived.
wrong, flagged = con.sql("""select count(*), count(*) filter (where (station, day) in (select (station, day)
    from main.readings where not is_deleted and qflag is not null)) from main.station_days
    where hdd65 = 0 and (high_f is null or low_f is null)""").fetchall()[0]
print("station-days given 0 with a value missing:", wrong)
print("of those, no reading there:", wrong - flagged)
print("of those, a reading set aside for its quality flag:", flagged)
gaps, called = con.sql("select sum(days_without_reading), count(*) filter (where is_called) from main.refill_list").fetchall()[0]
print("tank-days without a reading on this build:", f"{gaps:,}")
print("tanks called on this build:", called)
# The first of them, in date order, so the printed row is the same on every run.
station, day, high_f, low_f, hdd65 = con.sql("""select station, day, high_f, low_f, hdd65 from main.station_days
    where hdd65 = 0 and (high_f is null or low_f is null) order by day, station limit 1""").fetchall()[0]
print("first of them:", station, "on", day)
print("first of them, high in degrees F:", round(high_f, 1))
print("first of them, low:", "missing" if low_f is None else low_f)   # no low: missing, and not a zero
print("first of them, hdd65:", hdd65)
# DuckDB skips the NULL and returns the 0, so the formula's NULL never becomes a NULL.
print("greatest(0, NULL) in DuckDB:", con.sql("select greatest(0, null)").fetchall()[0][0])
con.close()

# The new test is run on the same tables: it returns one row for each station-day that breaks the rule.
_, nodes, _ = w.dbt(["test", "--select", "hdd_null_iff_value_missing"], vars=VARS)
print("hdd_null_iff_value_missing:", list(nodes.values())[0])
assert list(nodes.values())[0] == "fail"
