"""Ordinary days and weeks for a check on live searches, drawn from the judging half's titles for the clusters at nprobe
32. Nothing is wrong in them. The same clusters at nprobe 16 then stand in for an index that has got worse. Places are
counted in whole numbers, ten for each search."""
import lib                                            # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import gate, store

SEARCHES, DAYS, LIMIT = 50, 7, 0.02     # a day's searches, the days pooled, and the fall in recall that rings
vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
titles = Q["titles"][judge]
truth = gate.truth_scores(titles, vectors)
built = gate.build_designs(vectors, ("clusters_316",))["clusters_316"]
lost = {}                                             # places lost of ten, for each title
for nprobe in (32, 16):
    rows = gate.search("clusters_316", built, titles, vectors, setting=nprobe)
    lost[nprobe] = 10 - np.rint(10 * gate.recall(rows, vectors, titles, truth)).astype(int)
    print(f"recall_at_{nprobe}: {1 - lost[nprobe].mean() / 10:.3f}")
record = lost[32].mean()                              # the value on the day of the build


def draw(places, searches):
    """The places lost in each of 20,000 samples of searches, drawn with replacement."""
    return places[np.random.default_rng(0).integers(0, len(places), size=(20_000, searches))].sum(1)


def rings(places, searches, limit):
    """The share of 20,000 samples whose recall is below the record by more than the limit."""
    return (draw(places, searches) > searches * (record + 10 * limit) + 1e-6).mean()


print(f"places_lost_on_an_average_day: {record * SEARCHES:.1f}")
low, high = np.percentile(draw(lost[32], SEARCHES), [10, 90])
print(f"places_lost_on_eight_days_in_ten: {low:.0f} to {high:.0f}")
print(f"places_lost_in_an_average_week: {record * SEARCHES * DAYS:.0f}")
print(f"places_lost_that_ring_in_a_week: {(record + 10 * LIMIT) * SEARCHES * DAYS:.0f}")
print(f"ordinary_days_below_the_record: {100 * rings(lost[32], SEARCHES, 0):.0f}%")
print(f"ordinary_days_past_the_limit: {100 * rings(lost[32], SEARCHES, LIMIT):.1f}%")
print(f"ordinary_weeks_past_the_limit_of_20000: {20_000 * rings(lost[32], SEARCHES * DAYS, LIMIT):.0f}")
print(f"worse_weeks_past_the_limit: {100 * rings(lost[16], SEARCHES * DAYS, LIMIT):.1f}%")
