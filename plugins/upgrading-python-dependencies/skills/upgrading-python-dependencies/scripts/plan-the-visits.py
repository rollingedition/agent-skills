"""Build the old environment, run the planner in it, and print the plan it makes for the quarter: the visit lines and
the report's SQL. The count of lines is the figure the chapter's comparison starts from."""
import tempfile
from pathlib import Path

from lib import envs

with tempfile.TemporaryDirectory() as root:
    python = envs.build_env("old", envs.PINS["old"], Path(root))   # the old pins and their dependencies, nothing else
    run = envs.run_in_env(python, "case/planner.py")               # the planner's runner, run by that environment's Python

assert run.returncode == 0, run.stderr
plan = run.stdout.splitlines()
visits = [line for line in plan if not line.startswith("SELECT")]  # the report's SQL is the plan's last line
print("lines in the plan, old pins:", len(plan))
print("visits in the plan, old pins:", len(visits))
for line in plan:
    print(line)
