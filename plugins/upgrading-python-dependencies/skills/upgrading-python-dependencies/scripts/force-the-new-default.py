"""Force the new default on 3.4.1 and compare it with 3.5.0, over three data seeds and ten training seeds.

The proof is "fits with bit-identical raw scores"; the control shows what the same comparison finds with no forcing.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import envs, overrun as o

# Runs on each release: a tiny fit that sets nothing, then the threshold that its saved settings hold.
SETTINGS = """
import json
import numpy as np
import xgboost as xgb
booster = xgb.train({}, xgb.DMatrix(np.array([[0.0], [1.0]]), label=[0, 1]), num_boost_round=1)
settings = json.loads(booster.save_config())
print(settings["learner"]["gradient_booster"]["tree_train_param"]["max_cat_to_onehot"])
"""

grid = [(data, train) for data in o.DATA_SEEDS for train in o.TRAIN_SEEDS]
runs = ([o.run("3.4.1", d, t, **o.NEW_DEFAULT_ON_OLD) for d, t in grid]
        + [o.run("3.5.0", d, t) for d, t in grid]
        + [o.run("3.4.1", o.MAIN_DATA_SEED, 0)])  # control: 3.4.1 with no forcing
with tempfile.TemporaryDirectory() as root:
    models = o.Models(Path(root))
    for release in o.RELEASES:
        saved = envs.run_with_flags(models.python[release], [], ["-c", SETTINGS])
        saved.check_returncode()
        print(f"max_cat_to_onehot in the saved settings, release {release}:", saved.stdout.strip())
    answers = models.fits(runs)

n = len(grid)
forced, new, control = answers[:n], answers[n:2 * n], answers[-1]
assert all(o.identical(a, b) for a, b in zip(forced, new))  # every pair of fits, to the last bit
for data in o.DATA_SEEDS:
    rows = [i for i, (d, _) in enumerate(grid) if d == data]
    print(f"fits with bit-identical raw scores, data seed {data}, training seeds 0 to 9:",
          f"{sum(o.identical(forced[i], new[i]) for i in rows)} of {len(rows)}")
    print(f"rows differing at four decimals, data seed {data}, training seeds 0 to 9:",
          sum(o.differing_rows(forced[i], new[i]) for i in rows))
    print(f"fits with the top 100 unchanged, data seed {data}, training seeds 0 to 9:",
          f"{sum(o.changed(forced[i], new[i]) == 0 for i in rows)} of {len(rows)}")
print("fits compared, all data seeds and training seeds:", n)
print("control, 3.4.1 with no forcing, rows differing at four decimals, data seed 11, training seed 0:",
      o.differing_rows(control, new[grid.index((o.MAIN_DATA_SEED, 0))]))
