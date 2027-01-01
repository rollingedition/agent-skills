"""True overruns among each list's 100 visits, on each release, over ten training seeds and three data seeds.

The fair comparison is seed by seed: how often the new release's list catches more than the old one's.
"""
import statistics
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o

runs = [o.run(rel, d, t) for d in o.DATA_SEEDS for rel in o.RELEASES for t in o.TRAIN_SEEDS]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)
loss = {(r.data, r.release, r.train): a.loss for r, a in zip(runs, answers)}
caught = {(r.data, r.release, r.train): o.overruns(a) for r, a in zip(runs, answers)}

for data in o.DATA_SEEDS:
    lists = {rel: [caught[data, rel, t] for t in o.TRAIN_SEEDS] for rel in o.RELEASES}
    for rel in o.RELEASES:
        counts = lists[rel]
        print(f"overruns on the list, release {rel}, data seed {data}, training seeds 0 to 9:",
              f"range {min(counts)} to {max(counts)}, mean {statistics.fmean(counts):.1f}")
    old, new = lists["3.4.1"], lists["3.5.0"]
    print(f"difference of means, data seed {data}, 3.5.0 minus 3.4.1:",
          f"{statistics.fmean(new) - statistics.fmean(old):.1f}")
    assert max(old) >= min(new) and max(new) >= min(old)  # the two ranges overlap on every data seed
    gains = [b - a for a, b in zip(old, new)]  # one difference for each training seed, new minus old
    print(f"training seeds where 3.5.0 catches more, data seed {data}:", sum(gain > 0 for gain in gains))
    print(f"training seeds where 3.5.0 catches fewer, data seed {data}:", sum(gain < 0 for gain in gains))
    print(f"training seeds where 3.5.0 has the lower loss, data seed {data}:",
          sum(loss[data, "3.5.0", t] < loss[data, "3.4.1", t] for t in o.TRAIN_SEEDS))
