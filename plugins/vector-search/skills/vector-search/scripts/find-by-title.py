"""Exact search and faiss's graph at its defaults, over the same 100,000 papers, each asked for the ten best papers of the
2,000 title queries. A title query has found its paper when that paper is among the ten; the lost papers are the ones
exact search found and the graph didn't. The prose's point rests on titles_lost and lost_ranked_first_by_exact."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, titles_found
from lib.figures import ACCENT, INK, MUTED, new_figure, save

papers = store.load_papers()
vectors = store.load_vectors()
query_sets = store.load_queries()
# 2,000 title queries, and the row of each one's own paper.
titles, own_rows = query_sets["titles"], query_sets["title_rows"]

exact, _ = exact_top(titles, vectors, k=10)          # scores every paper for each title, as ask-a-question does for one

# faiss's graph at its defaults, every setting written out. The metric is named: a graph given none measures squared
# distance and ranks the papers differently. Chapter 4 opens M, efConstruction and efSearch.
index = faiss.IndexHNSWFlat(vectors.shape[1], 32, faiss.METRIC_INNER_PRODUCT)   # M: links kept per paper
index.hnsw.efConstruction = 40                       # candidates considered while each paper is added
index.hnsw.efSearch = 16                             # candidates kept while a search walks the graph
index.add(vectors)
faiss.cvar.hnsw_stats.reset()                        # faiss counts every query-to-paper comparison a graph search makes
_, found_rows = index.search(titles, 10)
found_exact, found_index = titles_found(exact, own_rows), titles_found(found_rows, own_rows)
assert not (found_index & ~found_exact).any()        # the graph finds no title that exact search misses

lost = found_exact & ~found_index                    # found by exact search and not by the graph
exact_count, index_count = int(found_exact.sum()), int(found_index.sum())
print("titles_found_exact:", f"{exact_count:,}")
print("titles_found_index:", f"{index_count:,}")
print("titles_lost:", int(lost.sum()))
print("lost_ranked_first_by_exact:", int((exact[lost, 0] == own_rows[lost]).sum()))
print("compared_per_title:", round(faiss.cvar.hnsw_stats.ndis / len(titles)))

# The first lost title by row, and the paper that the graph returned first in its place.
query = min(np.flatnonzero(lost), key=lambda q: own_rows[q])
# Exact search's first paper is missing from the graph's results, and its second leads them.
assert exact[query, 0] == own_rows[query] and found_rows[query, 0] == exact[query, 1]
for label, row in (("first_lost", own_rows[query]), ("graph_first_instead", found_rows[query, 0])):
    print(f"{label}:", papers.id.iloc[row], f"[{papers.group.iloc[row]}]", papers.title.iloc[row])

# Two dots on an axis that starts at 1,800, not zero, so the distance between them is the gap.
fig, ax = new_figure(height=1.7)
ax.plot([index_count, exact_count], [0, 0], color=MUTED, linewidth=1.4, zorder=2)
ax.scatter([index_count, exact_count], [0, 0], color=[ACCENT, INK], s=40, zorder=3)
for count, name in ((index_count, "default graph"), (exact_count, "exact search")):
    ax.annotate(f"{name}\n{count:,}", (count, 0), xytext=(0, -9), textcoords="offset points", ha="center", va="top")
ax.annotate(f"{exact_count - index_count} titles lost", ((index_count + exact_count) / 2, 0), xytext=(0, 8),
            textcoords="offset points", ha="center", va="bottom", color=MUTED)
ax.set(yticks=[], xlim=(1800, 2040), ylim=(-0.7, 0.4), xticks=[1800, 1850, 1900, 1950, 2000],
       xlabel="titles found, of 2,000 (the axis starts at 1,800)")
save(fig, "titles-found-by-default-graph")
