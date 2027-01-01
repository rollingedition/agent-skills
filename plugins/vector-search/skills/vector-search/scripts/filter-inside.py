"""Filter inside the search: the graph and the clusters reject papers while they search. Each compares the same papers as
with no filter, so its work doesn't change and a rare filter leaves short lists. The point rests on the recall of the
graph at width 64, of the clusters at 16 lists, and of the graph at width 512, where its work is nearer the clusters'."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.filters import (FILTERS, cluster_index, clusters_search, filter_mask, graph_recall, graph_search, recall_at_ten,
                         selector_batch, selector_bitmap)
from lib.graph import faiss_hnsw
from lib.ivf import probe_work

vectors = store.load_vectors()
titles = store.load_queries()["titles"]
graph = faiss_hnsw(vectors, 16, 80)
centres, sizes, clusters = cluster_index(vectors, 316)
graph_work = graph_search(graph, titles, 64)[1]
print("queries:", len(titles))
print("graph_work_unfiltered:", round(graph_work))
print("graph_512_work:", f"{round(graph_search(graph, titles, 512)[1]):,}")
print("clusters_work_titles:", f"{round(probe_work(titles, centres, sizes, 16).mean()):,}")   # rejected papers are counted too

for name, rule in FILTERS:
    mask = filter_mask(rule)
    passing = mask.nonzero()[0]
    truth = exact_top(titles, vectors, allowed=passing)[1]

    rows, work = graph_search(graph, titles, 64, selector_batch(passing))
    assert work == graph_work                           # the same walk as with no filter
    recall, short = recall_at_ten(vectors, titles, rows, truth, len(passing))
    full = (rows >= 0).all(1)                           # faiss marks an empty slot with row -1
    print(f"graph_{name}_recall_titles: {recall.mean():.3f}")
    print(f"graph_{name}_short: {short:,}")
    print(f"graph_{name}_full_with_a_miss: {int((recall[full] < 1).sum()):,} of {int(full.sum()):,}")
    print(f"graph_{name}_recall_short_lists_scanned: {np.where(full, recall, 1).mean():.3f}")   # a scan is exact
    print(f"graph_512_{name}_recall_titles: {graph_recall(graph, vectors, titles, passing, 512)[0].mean():.3f}")

    rows = clusters_search(clusters, titles, 16, selector_bitmap(mask))
    recall, short = recall_at_ten(vectors, titles, rows, truth, len(passing))
    print(f"clusters_{name}_recall_titles: {recall.mean():.3f}")
    print(f"clusters_{name}_short: {short:,}")
