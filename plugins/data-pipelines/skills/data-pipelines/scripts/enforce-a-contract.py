"""Refuse a changed type, then compare a failing data test at each severity, on the night of 29 November. The lines to
read are refill_list, which is skipped at error and built at warn, and the wrong rows, which stay in the table either way."""
import json
from pathlib import Path

from lib import runtime

work = runtime.apply(runtime.scratch("enforce-a-contract"))

from lib import project  # noqa: E402
from lib import warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
VARS = {"night": NIGHT}
MODEL = "model.data_pipelines."


def load(fault):
    """Lay the project down with the given fault, and load the raw tables for the night."""
    proj = project.make_project(work, 4, fault=fault)
    w.setup(work, proj)
    con = w.connect()
    w.create_raw(con)
    w.load_sources(con, NIGHT)
    con.close()
    return proj


# The contract is checked before the table is written, so station_days is never built with the wrong type.
load("04-test-data-and-logic/faults/text-for-a-number")
ok, nodes, _ = w.dbt(["build"], vars=VARS)
results = json.loads(Path(work, "target", "run_results.json").read_text())["results"]
message = [r["message"] for r in results if r["unique_id"] == MODEL + "station_days"][0]
print("text for a number, station_days:", nodes[MODEL + "station_days"])
mismatch = next(line for line in message.splitlines() if line.startswith("| high_f"))   # dbt lists each column that differs
print("text for a number, mismatch:", " ".join(mismatch.split()))
print("text for a number, refill_list:", nodes[MODEL + "refill_list"])
assert not ok and "enforced contract" in message

# The chapter 3 formula, with the missing-value test at each severity. The unit tests are left out, because a failing
# one would stop station_days before the data test could run.
for severity in ["error", "warn"]:
    proj = load("04-test-data-and-logic/faults/unguarded-formula")
    test_file = proj / "tests" / "hdd_null_iff_value_missing.sql"
    test_file.write_text(f"{{{{ config(severity='{severity}') }}}}\n" + test_file.read_text())   # this copy only
    ok, nodes, _ = w.dbt(["build", "--exclude", "test_type:unit"], vars=VARS)
    con = w.connect()
    wrong = con.sql("""select count(*) from main.station_days
        where hdd65 = 0 and (high_f is null or low_f is null)""").fetchall()[0][0]
    con.close()
    print(f"severity {severity}, the test:", nodes["test.data_pipelines.hdd_null_iff_value_missing"])
    print(f"severity {severity}, refill_list:", nodes[MODEL + "refill_list"])
    print(f"severity {severity}, wrong rows left in station_days:", wrong)
    assert ok == (severity == "warn")   # at error the build fails; at warn it succeeds
