"""Move one package at a time and compare each plan with the plan it started from, then check the moves against the full
upgrade. The last two counts agree when single moves account for every line that the new pins change."""
from lib import envs, planlines  # first: fixes threads and seeds

import tempfile
from pathlib import Path

HELD = "python-dateutil 4.0.0 alone, with holidays at 0.111"
MOVES = {  # what moves: (its environment, the one it is compared with, its column in the figure)
    "holidays 0.111 alone": ("h111", "old", "holidays\n0.111"),
    "phonenumbers 9.0.46 alone": ("o-phone", "old", "phonenumbers\n9.0.46"),
    "sqlglot 30.36.0 alone": ("o-sqlglot-36", "old", "sqlglot\n30.36.0"),
    "cachetools 8.0.0 alone": ("o-cache", "old", "cachetools\n8.0.0"),
    # holidays 0.109 requires python-dateutil below 3, so this move starts from holidays 0.111.
    HELD: ("h111-d4", "h111", "python-dateutil\n4.0.0, with\nholidays 0.111"),
}

with tempfile.TemporaryDirectory() as root:
    plans = planlines.run_plans(["old", "new", "h111-tz", *(env for env, _, _ in MOVES.values())], Path(root))

changes = {}
for move, (env, base, _) in MOVES.items():
    changes[move] = planlines.changed(plans[base], plans[env])
    print(f"changed lines, {move}:", len(changes[move]))
    for name, before, after in changes[move]:
        print(f"  {name}, before: {before}")
        print(f"  {name}, after:  {after}")

# python-dateutil 4.0.0 brings tzdata in, so tzdata is also added by itself, beside the old python-dateutil.
print("changed lines, tzdata 2026.6 added alone, with holidays at 0.111:",
      len(planlines.changed(plans["h111"], plans["h111-tz"])))

upgrade = {name: after for name, _, after in planlines.changed(plans["old"], plans["new"])}
# A move reproduces a line when it gives the new pins' line character for character, not only a different line.
reproduced = {name: [move for move, moved in changes.items() if (name, line) in [(n, after) for n, _, after in moved]]
              for name, line in upgrade.items()}
print("changed lines, old pins against new pins:", len(upgrade))
print("of those, reproduced by exactly one move:", sum(len(moves) == 1 for moves in reproduced.values()))
planlines.draw_causes(planlines.causes(plans["old"], changes), {move: column for move, (_, _, column) in MOVES.items()},
                      "changed-lines-by-package")
