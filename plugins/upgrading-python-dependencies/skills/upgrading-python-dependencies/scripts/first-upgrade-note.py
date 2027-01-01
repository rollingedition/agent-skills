"""Run the planner in both environments, draw the visits field by field with the cells that differ marked, and print
the counts the upgrade note states. A cell is one field of one visit; the note's items are the five lines of the decision."""
import tempfile
from collections import Counter
from pathlib import Path

from lib import compare, envs
from lib.figures import save
from lib.visits import GRID, draw_grid, visit_grid

# The five lines of the decision, each tagged as the note tags it: a decision, a better option, a condition, or an open question.
NOTE = [
    ("take it, on one condition", "decision"),
    ("two phone numbers that dispatch can use", "better"),
    ("Bazaar's visit goes back to Mar 23 by hand", "condition"),
    ("which SQL Server does the accountant run?", "open question"),
    ("what should happen to a visit whose local time doesn't exist?", "open question"),
]

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    old = envs.run_in_env(envs.build_env("old", envs.PINS["old"], root), "case/planner.py")
    new = envs.run_in_env(envs.build_env("new", envs.PINS["new"], root), "case/planner.py")
assert old.returncode == 0 and new.returncode == 0
old_lines, new_lines = old.stdout.splitlines(), new.stdout.splitlines()
labels, cells = visit_grid(old_lines, new_lines)           # one row per visit, one column per field in GRID

fig = draw_grid(labels, cells)
save(fig, "plan-by-field")

by_field = Counter(name for flags in cells for name, differs in zip(GRID, flags) if differs)
print("plan lines, old pins:", len(old_lines))
print("changed lines:", len(compare.changed_lines(old_lines, new_lines)))
print("cells in the grid:", sum(len(flags) for flags in cells))
print("changed cells:", sum(by_field.values()))
for name in GRID:
    if by_field[name]:
        print(f"changed cells, {name}:", by_field[name])
print("conditions:", sum(kind == "condition" for _, kind in NOTE))
print("open questions:", sum(kind == "open question" for _, kind in NOTE))
