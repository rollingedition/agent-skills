"""Scan the papers that pass: exact search over only the papers a filter lets through. The truth under a filter is the
exact ten among those papers, and the scan reaches it by comparing the query with each of them and no others. faiss's
flat index, given a selector of the same papers, checks the scan: two routes, the same ten."""
import lib                                              # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, score_recall
from lib.filters import FILTERS, filter_mask, selector_batch

vectors = store.load_vectors()
titles = store.load_queries()["titles"]
flat = faiss.IndexFlatIP(vectors.shape[1])              # inner product, named as in every faiss constructor
flat.add(vectors)
print("queries:", len(titles))

for name, rule in FILTERS:
    if name not in ("econ", "one_day", "one_week"):
        continue
    passing = filter_mask(rule).nonzero()[0]            # the rows the filter lets through, in row order
    _, scan_scores = exact_top(titles, vectors, allowed=passing)
    selector = selector_batch(passing)                  # kept alive for the whole faiss search
    flat_scores, _ = flat.search(titles, 10, params=faiss.SearchParameters(sel=selector))   # distances, then rows
    assert np.array_equal(np.sort(scan_scores, 1), np.sort(flat_scores, 1))
    recall = score_recall(scan_scores, flat_scores[:, -1], min(10, len(passing)))
    print(f"work_{name}: {len(passing):,}")
    if name == "econ":
        print("recall_econ_titles:", f"{recall.mean():.3f}")
