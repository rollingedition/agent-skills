"""Build the old and the new environments side by side, run the planner in each, and compare the two plans line by line.
Both runs exit 0 with nothing on their error output, so only the comparison shows which lines changed."""
import tempfile
from pathlib import Path

from lib import compare, envs

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    # Each set gets its own folder, so the old environment survives the new one's build and can be run beside it.
    old_python = envs.build_env("old", envs.PINS["old"], root)
    new_python = envs.build_env("new", envs.PINS["new"], root)
    old = envs.run_in_env(old_python, "case/planner.py")
    new = envs.run_in_env(new_python, "case/planner.py")

assert old.returncode == 0 and new.returncode == 0
print("exit code, old pins:", old.returncode)
print("exit code, new pins:", new.returncode)
print("error output lines, old pins:", len(old.stderr.splitlines()))
print("error output lines, new pins:", len(new.stderr.splitlines()))
old_lines, new_lines = old.stdout.splitlines(), new.stdout.splitlines()
print("lines, old pins:", len(old_lines))
print("lines, new pins:", len(new_lines))
changed = compare.changed_lines(old_lines, new_lines)   # (position, old line, new line), counted from 1
print("changed lines:", len(changed))
print("lines that match:", len(old_lines) - len(changed))
for position, before, after in changed:
    print(f"line {position}, old pins:", before)
    print(f"line {position}, new pins:", after)
