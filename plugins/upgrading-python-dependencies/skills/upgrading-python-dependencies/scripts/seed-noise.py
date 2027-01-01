"""Visits changed when only the training seed changes, on each release, beside the visits that the upgrade changes.

Compare "visits changed between releases" at training seed 0 with the two ranges printed above it.
"""
import statistics
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o
from lib.figures import ACCENT, INK, new_figure, save

runs = [o.run(rel, d, t) for d in o.DATA_SEEDS for rel in o.RELEASES for t in o.TRAIN_SEEDS]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)
got = {(r.data, r.release, r.train): a for r, a in zip(runs, answers)}

for data in o.DATA_SEEDS:
    moves = {rel: [o.changed(got[data, rel, 0], got[data, rel, t]) for t in o.TRAIN_SEEDS[1:]] for rel in o.RELEASES}
    release_moves = [o.changed(got[data, "3.4.1", t], got[data, "3.5.0", t]) for t in o.TRAIN_SEEDS]
    for rel in o.RELEASES:
        print(f"visits changed from seed 0's list, release {rel}, data seed {data}, training seeds 1 to 9:",
              f"range {min(moves[rel])} to {max(moves[rel])}, mean {statistics.fmean(moves[rel]):.1f}")
        lists = [set(got[data, rel, t].top) for t in o.TRAIN_SEEDS]
        print(f"visits on all ten lists, release {rel}, data seed {data}:", len(set.intersection(*lists)))
        print(f"visits on at least one of the ten lists, release {rel}, data seed {data}:", len(set.union(*lists)))
    print(f"visits changed between releases, data seed {data}, training seed 0:", release_moves[0])
    print(f"visits changed between releases, data seed {data}, training seeds 0 to 9:",
          f"range {min(release_moves)} to {max(release_moves)}, mean {statistics.fmean(release_moves):.1f}")

# Figure, main data seed: one dot per training seed for each release, and the release change as a square.
main = o.MAIN_DATA_SEED
rows = {"3.5.0 against 3.4.1, seed 0": 0, "3.5.0 against its seed 0": 1, "3.4.1 against its seed 0": 2}
fig, ax = new_figure()
for rel, row in (("3.5.0", 1), ("3.4.1", 2)):
    for t in o.TRAIN_SEEDS[1:]:
        ax.scatter(o.changed(got[main, rel, 0], got[main, rel, t]), row + (t - 5) * 0.05, color=INK, s=28, zorder=3)
change = o.changed(got[main, "3.4.1", 0], got[main, "3.5.0", 0])
ax.scatter(change, rows["3.5.0 against 3.4.1, seed 0"], marker="s", color=ACCENT, s=46, zorder=3)
ax.annotate(f"{change} at seed 0", (change, 0), xytext=(change + 1.5, 0), va="center", color=ACCENT)
ax.set_yticks(list(rows.values()), labels=list(rows.keys()))
ax.set_ylim(-0.5, 2.5)
ax.set_xlim(20, 45)
ax.set_xlabel("visits changed, of 100 (data seed 11)")
ax.set_title("Square: the release change at seed 0.\nDot: one other training seed, same release.",
             fontsize=9, color=INK, loc="left")
save(fig, "seed-noise")
