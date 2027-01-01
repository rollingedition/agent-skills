"""Five checks against four changes, a cell for each pair. The two version rules compare numbers alone, so their cells say
held or let through. The other three look at the change: caught, missed, or not run where the book has nothing to run.
No cell says whether the new result is right. The checks are in lib/check_grid.py."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import check_grid

CHANGES = [  # (column, package, old release, new release)
    ("cachetools 7.3.3 to 8.0.0", "cachetools", "7.3.3", "8.0.0"),
    ("holidays 0.109 to 0.111", "holidays", "0.109", "0.111"),
    ("DuckDB 1.5.2 to 2.0.0", "duckdb", "1.5.2", "2.0.0"),
    ("DuckDB 2.0.0 to 2.0.1", "duckdb", "2.0.0", "2.0.1"),
]
CHECKS = ["major-release rule", "patch-merge rule", "interface diff", "warnings as errors", "output check"]

grid, lines = {}, []
with tempfile.TemporaryDirectory() as root:
    sets = check_grid.build_sets(Path(root))
    for column, package, old, new in CHANGES:
        cells, text = check_grid.run_column(column, package, old, new, sets, Path(root))
        grid.update({(check, column): cell for check, cell in cells.items()})
        lines += text

cells = [grid[(check, column)] for check in CHECKS for column, *_ in CHANGES]
print(f"cells in the grid: {len(cells)}")
for state in ("held", "let through", "caught", "missed", "not run"):
    print(f"{state}: {cells.count(state)}")
for line in lines:
    print(line)
for check in CHECKS:
    for column, *_ in CHANGES:
        print(f"{check}, {column}: {grid[(check, column)]}")
