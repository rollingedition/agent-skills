"""What does a delete cost each search afterwards? A graph of 20,000 papers loses 10%, 30% and then 60% of them at random. At
each share it is set beside a fresh build of the papers left, at nearly equal recall. After the last delete the library's
own link removal is tried on the graph, and clusters with the same papers removed are compared in the same way.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.filters import flat_index, selector_batch
from lib.lifecycle import (beside, cluster_index, cluster_points, faiss_graph_remove, graph_points, nearest_point, report,
                           usearch_build)

PAPERS, SHARES = 20_000, (10, 30, 60)                # percent removed, each including the one before
WIDTHS = tuple(range(24, 81, 8))                     # close enough together to pair widths at nearly equal recall
vectors = store.load_vectors()[:PAPERS]
titles = store.load_queries()["titles"]
rows = np.arange(PAPERS)
leaving = np.random.default_rng(0).choice(PAPERS, PAPERS * SHARES[-1] // 100, replace=False)

graph = usearch_build(vectors, rows)
before = graph_points(graph, [64], titles, vectors, flat_index(vectors).search(titles, 10)[0][:, 9], [])[0][64]
report("before_at_64", before)
returned = 0
for share in SHARES:
    gone = leaving[:PAPERS * share // 100]
    graph.remove(gone.astype(np.uint64))             # the ones already removed are passed over
    left = np.setdiff1d(rows, gone)
    # the true ten are of the papers left
    asked = titles, vectors, flat_index(vectors[left]).search(titles, 10)[0][:, 9], gone
    fresh, _ = graph_points(usearch_build(vectors, left), (32, 64, 96), *asked)
    changed, back = graph_points(graph, WIDTHS, *asked)
    returned += back
    beside(f"removed_{share}", fresh[64], changed)
for width in (32, 96):                               # the largest share, beside a narrower and a wider fresh search
    print(f"removed_60_work_ratio_at_fresh_{width}: {nearest_point(changed, fresh[width][0])[2] / fresh[width][1]:.1f}")
report("removed_60_at_64", changed[64])
print(f"work_rise_percent: {100 * (changed[64][1] / before[1] - 1):.0f}")
print(f"removed_returned: {returned}")
graph.remove(np.array([], dtype=np.uint64), compact=True, threads=1)     # cuts the links to every removed paper
report("links_cut_at_64", graph_points(graph, [64], *asked)[0][64])

clusters, centres = cluster_index(vectors, rows, 141)     # about the square root of 20,000
clusters.remove_ids(selector_batch(np.sort(gone)))        # the papers leave their lists, and the centres stay
new, new_centres = cluster_index(vectors, left, 89)       # about the square root of 8,000; its ids are positions in left
beside("clusters", cluster_points(new, new_centres, [16], left, *asked)[0][16],
       cluster_points(clusters, centres, (16, 18, 20, 22, 24), rows, *asked)[0])
print(f"faiss_graph_remove: {faiss_graph_remove(vectors)}")
