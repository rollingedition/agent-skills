"""Run the planner's two ordinary tests on the old pins and on the new. Both sets pass both tests, while the plan
changes on five lines: each test reads one input, and neither input changed."""
import tempfile
from pathlib import Path

from lib import compare, envs, pytests

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    pythons = {name: envs.build_env(name, envs.PINS[name], root) for name in ("old", "new")}
    for python in pythons.values():
        envs.lend_runtime(python, ["pytest"])                         # pytest from the runtime, nothing else
    runs = {name: pytests.run_pytest(python, pytests.copy_examples(root / f"tests-{name}"), ["case/test_planner.py"])
            for name, python in pythons.items()}
    plans = {name: envs.run_in_env(python, "case/planner.py") for name, python in pythons.items()}

for name, run in runs.items():
    assert run.returncode == 0, run.stdout
    print(f"tests passed, {name} pins: {pytests.tally(run.stdout).get('passed', 0)}")

assert all(plan.returncode == 0 for plan in plans.values())
changed = compare.changed_lines(plans["old"].stdout.splitlines(), plans["new"].stdout.splitlines())
print(f"changed lines in the plan, old pins against new: {len(changed)}")
