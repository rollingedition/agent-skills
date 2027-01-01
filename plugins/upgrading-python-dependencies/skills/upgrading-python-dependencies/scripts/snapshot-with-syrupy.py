"""Hold the plan as a syrupy snapshot. On the new pins the test fails, and pytest's default diff leaves out the
line that is wrong for the company, Bazaar's. -vv shows all five changed lines, and one --snapshot-update accepts them."""
import tempfile
from pathlib import Path

from lib import envs, pytests

TEST = "case/test_plan_snapshot.py"
with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    pythons = {name: envs.build_env(name, envs.PINS[name], root) for name in ("old", "new")}
    for python in pythons.values():
        envs.lend_runtime(python, ["pytest", "syrupy"])               # from the runtime
    project = pytests.copy_examples(root / "project")                 # one copy: each run finds what the last one stored

    def run(name, *flags):
        return pytests.run_pytest(pythons[name], project, [TEST, *flags]).stdout

    def snapshots(output, result):
        return pytests.tally(output).get(f"snapshot {result}", 0)

    print("old pins, first run, snapshots failed:", snapshots(run("old"), "failed"))
    print("old pins, --snapshot-update, snapshots generated:", snapshots(run("old", "--snapshot-update"), "generated"))
    print("old pins, next run, snapshots passed:", snapshots(run("old"), "passed"))

    failed = run("new")
    short = pytests.removed_lines(failed)                             # what pytest shows by default
    whole = pytests.removed_lines(run("new", "-vv"))                  # what it shows with -vv
    print("new pins, snapshots failed:", snapshots(failed, "failed"))
    print("new pins, stored lines in the default diff:", len(short))
    print("new pins, stored lines in the diff with -vv:", len(whole))
    for line in whole[len(short):]:                                   # the default diff is the start of the whole one
        print("left out of the default diff:", line)

    print("new pins, --snapshot-update, snapshots updated:", snapshots(run("new", "--snapshot-update"), "updated"))
    print("new pins, next run, snapshots passed:", snapshots(run("new"), "passed"))
