"""Keep the whole plan by hand: store the old pins' plan as text, then compare the new pins' plan with it, line by line.
The stored text is the whole plan: a snapshot of a part that doesn't change would pass on any pins."""
import tempfile
from pathlib import Path

from lib import compare, envs

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    old = envs.run_in_env(envs.build_env("old", envs.PINS["old"], root), "case/planner.py")
    assert old.returncode == 0, old.stderr
    snapshot = root / "plan.txt"
    snapshot.write_text(old.stdout, encoding="utf-8")                # first run: nothing was stored, so the plan is stored now
    stored = snapshot.read_text(encoding="utf-8").splitlines()

    new = envs.run_in_env(envs.build_env("new", envs.PINS["new"], root), "case/planner.py")
    assert new.returncode == 0, new.stderr
    changed = compare.changed_lines(stored, new.stdout.splitlines())  # the comparison the test would make

print(f"lines in the stored plan: {len(stored)}")
print(f"changed lines, new pins against the stored plan: {len(changed)}")
for index, _, new_text in changed:
    print(f"changed line {index}, new pins: {new_text}")
