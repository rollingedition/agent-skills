"""Build station_days with a planted join to a seasons table in which 1 October belongs to two seasons, and run the test on
the key (station, day). The line to read is the keys that appear more than once: 135, one for each station with a live
reading on 1 October. The same test passes on the chapter 4 model, which has no such join."""
from lib import runtime

work = runtime.apply(runtime.scratch("test-the-grain"))

from lib import project  # noqa: E402
from lib import warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
VARS = {"night": NIGHT}


def check(fault, label):
    """Build station_days with the given fault (None for none), run the key test, and print what the table holds."""
    proj = project.make_project(work, 4, fault=fault)
    w.setup(work, proj)
    con = w.connect()
    w.create_raw(con)
    w.load_sources(con, NIGHT)
    con.close()
    w.dbt(["run", "--select", "+station_days"], vars=VARS)   # the models only; the test is run next
    _, nodes, _ = w.dbt(["test", "--select", "station_day_key_is_unique"], vars=VARS)
    con = w.connect()
    rows = con.sql("select count(*) from main.station_days").fetchall()[0][0]
    keys = con.sql("select count(*) from (select station, day from main.station_days group by station, day)").fetchall()[0][0]
    repeated = con.sql("""select count(*) from (select station, day from main.station_days
        group by station, day having count(*) > 1)""").fetchall()[0][0]
    first_day = con.sql("select count(*) from main.station_days where day = date '2026-10-01'").fetchall()[0][0]
    con.close()
    print(f"{label}, station-days rows:", f"{rows:,}")
    print(f"{label}, distinct station and day:", f"{keys:,}")
    print(f"{label}, station-days on 1 October:", first_day)
    print(f"{label}, keys that appear more than once:", repeated)
    print(f"{label}, test status:", list(nodes.values())[0])
    return repeated


planted = check("04-test-data-and-logic/faults/repeated-join", "planted join")
clean = check(None, "chapter 4 model")
assert planted == 135       # the test returns a row for each repeated key, so the count is the number of failing rows
assert clean == 0
