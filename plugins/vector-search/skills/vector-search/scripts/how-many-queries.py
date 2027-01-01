"""How far a recall figure can be trusted at three query counts: the default graph's mean recall on the first 50, 200 and
2,000 title queries, each with a bootstrap interval. The prose's point rests on the three widths."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall

vectors = store.load_vectors()
query_sets = store.load_queries()
titles = query_sets["titles"]

truth, truth_scores = exact_top(titles, vectors, k=10)
index = faiss.IndexHNSWFlat(vectors.shape[1], 32, faiss.METRIC_INNER_PRODUCT)   # the default graph, every setting written
index.hnsw.efConstruction = 40
index.hnsw.efSearch = 16
index.add(vectors)
_, found = index.search(titles, 10)
recall = score_recall(returned_scores(titles, vectors, found), truth_scores[:, 9], 10)   # one number per title query

for size in (50, 200, 2000):
    sample = recall[:size]                           # the titles were drawn at random, so the first few are a random sample too
    rng = np.random.default_rng(0)
    draws = rng.integers(0, size, size=(10_000, size))   # 10,000 draws of `size` cards, each card put back
    means = sample[draws].mean(1)
    print(f"recall_{size}_queries:", f"{sample.mean():.3f}")
    low, high = np.percentile(means, [2.5, 97.5])    # the middle 95 per cent of the resampled means
    print(f"interval_{size}_queries:", f"{low:.3f} to {high:.3f}")
    print(f"width_{size}_queries:", f"{high - low:.3f}")
