"""Run the old pins twice, under two hash seeds, and compare the two plans line by line.
Nothing has been moved, so no line should differ. If one does, no moved package is to blame."""
from lib import compare, envs  # first: fixes threads and seeds

import os
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as root:
    python = envs.build_env("old", envs.PINS["old"], Path(root))
    runs = {}
    for seed in ("0", "1"):
        os.environ["PYTHONHASHSEED"] = seed
        runs[seed] = envs.run_in_env(python, "case/planner.py")
    os.environ["PYTHONHASHSEED"] = "0"

first, second = runs["0"], runs["1"]
assert first.returncode == 0 and second.returncode == 0
first_lines, second_lines = first.stdout.splitlines(), second.stdout.splitlines()
print("lines in the plan:", len(first_lines))
print("changed lines, seed 0 against seed 1:", len(compare.changed_lines(first_lines, second_lines)))
