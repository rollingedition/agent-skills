"""Rank the visits by the average score of ten fits, and see how far that list moves with the seeds and the upgrade.

Each release gets two averaged lists that share no training seed. Compare "between its two averaged lists", which
only the seeds can cause, with "between releases".
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before numpy and xgboost load
import numpy as np
from lib import overrun as o

GROUPS = {"0 to 9": range(10), "10 to 19": range(10, 20)}  # two sets of training seeds with none in common
runs = [o.run(rel, d, t) for d in o.DATA_SEEDS for rel in o.RELEASES for t in range(20)]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)
got = {(r.data, r.release, r.train): a for r, a in zip(runs, answers)}


def averaged_list(data, release, seeds):
    """The 100 visits with the highest average score, as a set."""
    mean = np.mean([got[data, release, t].scores for t in seeds], axis=0)
    return set(np.argsort(-mean, kind="stable")[:100].tolist())  # stable: a tie goes to the lower visit number


for data in o.DATA_SEEDS:
    labels = got[data, "3.4.1", 0].labels  # 1 where the visit overran; the same for every fit on this data seed
    lists = {(rel, name): averaged_list(data, rel, seeds) for rel in o.RELEASES for name, seeds in GROUPS.items()}
    for rel in o.RELEASES:
        first, second = (lists[rel, name] for name in GROUPS)
        print(f"visits changed between its two averaged lists, release {rel}, data seed {data}:", len(first - second))
    print(f"visits changed between releases, averaged lists, data seed {data}, training seeds 0 to 9:",
          len(lists["3.4.1", "0 to 9"] - lists["3.5.0", "0 to 9"]))
    for (rel, name), visits in lists.items():
        print(f"overruns on the averaged list, release {rel}, data seed {data}, training seeds {name}:",
              int(labels[sorted(visits)].sum()))
