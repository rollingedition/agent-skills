"""k-means written out one round at a time, on all 100,000 papers and 316 centres, and then the fields of the papers that
each list ends up holding. The point rests on the papers that change list each round, and on the lists' commonest fields."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import ivf, store

LISTS = 316
ROUNDS = 15

papers = store.load_papers()
vectors = store.load_vectors()
rng = np.random.default_rng(0)

# Start: 316 papers picked at random, their vectors rounded to whole numbers, are the first centres.
centres = np.rint(vectors[rng.choice(len(vectors), LISTS, replace=False)]).astype(np.float32)
previous = None
for rnd in range(1, ROUNDS + 1):
    # Assign: every paper goes to the centre with the highest dot product. np.argmax takes the first centre on a tie.
    assigned = (vectors @ centres.T).argmax(1)
    if previous is not None:
        print(f"moved_round_{rnd:02d}:", f"{int(np.count_nonzero(assigned != previous)):,}")
    previous = assigned

    # Update: each centre with papers moves to the mean of them, summed in float64, rescaled to length 2,000 and
    # rounded. A centre with no papers keeps its value.
    sizes = np.bincount(assigned, minlength=LISTS)
    means = np.zeros((LISTS, vectors.shape[1]), dtype=np.float64)
    for c in np.flatnonzero(sizes):
        means[c] = vectors[assigned == c].astype(np.float64).sum(0) / sizes[c]
    full = sizes > 0
    means = means[full] / np.linalg.norm(means[full], axis=1, keepdims=True) * 2000
    centres[full] = np.rint(means)                   # the centres the next round files papers under

# The lists are the papers filed under the final centres.
assigned = (vectors @ centres.T).argmax(1)
sizes = np.bincount(assigned, minlength=LISTS)
print("moved_in_last_round:", f"{int(np.count_nonzero(assigned != previous)):,}")
print("list_smallest:", int(sizes.min()))
print("list_median:", int(np.median(sizes)))
print("list_largest:", int(sizes.max()))

# lib's version updates each centre's sum only for the papers that changed list. Same centres, bit for bit.
assert np.array_equal(ivf.kmeans(vectors, LISTS, rounds=ROUNDS), centres)

# How mixed the lists are: a table of lists by fields, and the share of each list that its commonest field holds.
fields, field_of = np.unique(papers.group.to_numpy(), return_inverse=True)
counts = np.zeros((LISTS, len(fields)), dtype=int)
np.add.at(counts, (assigned, field_of), 1)               # add.at counts every repeat of a pair; counts[...] += 1 would not
share = counts.max(1) / sizes
print("lists_mostly_one_field:", int((share > 0.5).sum()))
print("lists_nine_tenths_one_field:", int((share >= 0.9).sum()))
for label, c in (("most_mixed", share.argmin()), ("largest", sizes.argmax())):
    top = np.argsort(-counts[c], kind="stable")[:3]      # stable: fields with equal counts stay in alphabetical order
    print(f"list_{label}_fields:", ", ".join(f"{fields[f]} {counts[c, f]:,}" for f in top), f"of {sizes[c]:,}")
