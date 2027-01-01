"""Try the way back: 3.5.0 with max_cat_to_onehot=4, beside 3.5.0's own default, each against 3.4.1.

The recipe changes fewer visits than the default does, and still doesn't return the old list or the old loss.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o

setups = [("3.4.1", {}), ("3.5.0", {}), ("3.5.0", o.RECIPE)]
# The same pair with no L2 penalty: another model, fitted only to find what the recipe leaves different.
setups += [("3.4.1", {"reg_lambda": 0}), ("3.5.0", {"reg_lambda": 0, **o.RECIPE})]
runs = [o.run(release, data, 0, **settings) for data in o.DATA_SEEDS for release, settings in setups]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)

matches = 0
for i, data in enumerate(o.DATA_SEEDS):
    old, default, recipe, old_free, recipe_free = answers[5 * i:5 * i + 5]  # five setups for each data seed
    matches += o.identical(old_free, recipe_free)
    assert recipe.loss > default.loss  # on every set, the recipe fits worse than the new default
    where = f"data seed {data}, training seed 0:"
    print("loss, release 3.4.1,", where, f"{old.loss:.3f}")
    print("loss, release 3.5.0,", where, f"{default.loss:.3f}")
    print("loss, release 3.5.0 with the recipe,", where, f"{recipe.loss:.3f}")
    print("rows differing at four decimals, with the recipe,", where, o.differing_rows(old, recipe))
    print("visits changed, without the recipe,", where, o.changed(old, default))
    print("visits changed, with the recipe,", where, o.changed(old, recipe))
print("fits with bit-identical raw scores, recipe on 3.5.0 and reg_lambda 0 on both, training seed 0:",
      f"{matches} of {len(o.DATA_SEEDS)}")
