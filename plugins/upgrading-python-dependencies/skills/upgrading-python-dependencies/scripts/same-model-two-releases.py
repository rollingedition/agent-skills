"""The company's model on two XGBoost releases: the same visits, the same settings, only the release differs.

The line to read is "visits changed": how many of the 100 visits on the old list are not on the new one.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o

with tempfile.TemporaryDirectory() as root:
    old, new = o.Models(Path(root)).fits([o.run("3.4.1", o.MAIN_DATA_SEED, 0), o.run("3.5.0", o.MAIN_DATA_SEED, 0)])

print("xgboost version, environment for 3.4.1:", old.version)
print("xgboost version, environment for 3.5.0:", new.version)
print("loss, release 3.4.1, data seed 11, training seed 0:", f"{old.loss:.3f}")
print("loss, release 3.5.0, data seed 11, training seed 0:", f"{new.loss:.3f}")
print("rows in the test set, data seed 11:", len(old.scores))
print("rows differing at four decimals, data seed 11, training seed 0:", o.differing_rows(old, new))
print("visits changed, data seed 11, training seed 0:", o.changed(old, new))
# The visits that are on one of the two lists and not on both: those that left and those that came in.
print("visits with a different decision, data seed 11, training seed 0:", len(set(old.top) ^ set(new.top)))
left = [rank for rank, visit in enumerate(old.top, start=1) if visit not in new.top]  # ranks on the old list
print("best old rank among the changed visits, data seed 11, training seed 0:", min(left))
print("changed visits from old ranks 1 to 50, data seed 11, training seed 0:", sum(rank <= 50 for rank in left))
print("changed visits from old ranks 91 to 100, data seed 11, training seed 0:", sum(rank > 90 for rank in left))
print("gap at rank 100, release 3.4.1, data seed 11, training seed 0:", f"{old.gap:.4f}")
print("gap at rank 100, release 3.5.0, data seed 11, training seed 0:", f"{new.gap:.4f}")
