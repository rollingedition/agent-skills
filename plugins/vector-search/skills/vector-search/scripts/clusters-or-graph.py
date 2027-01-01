"""The graph and the clusters on the title queries, over all 100,000 papers: recall at ten against the work each search
takes. The chapter's opening title is looked up by its ID and checked: exact search ranks its paper first, the clusters
reach it only after the 79th nearest list, and the graph finds it at every width from 16 to 64. The prose's points rest
on the work each index needs for the same recall, and on the opening paper's list. The figure draws both sweeps."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.figures import ACCENT, INK, new_figure, save
from lib.graph import faiss_hnsw, faiss_point, faiss_rows, ivf_point
from lib.ivf import assign, faiss_ivf, kmeans, probe_work

papers = store.load_papers()
vectors = store.load_vectors()
queries = store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]
tenth = exact_top(titles, vectors, k=10)[1][:, 9]    # each title's tenth exact score

# The clusters: the book's own k-means, 316 centres, each paper filed under its nearest one.
# The graph: M 16, efConstruction 80.
centres = kmeans(vectors, 316)
assigned = assign(vectors, centres)
sizes = np.bincount(assigned, minlength=316)
ivf = faiss_ivf(vectors, centres, assigned)
graph = faiss_hnsw(vectors, 16, 80)
clusters = {n: ivf_point(ivf, centres, sizes, titles, tenth, n) for n in (1, 2, 4, 8, 16, 24, 32, 48, 64)}
widths = {w: faiss_point(graph, titles, tenth, w) for w in (16, 32, 64, 128, 256)}

for label, (recall, work) in (("graph_efSearch_64", widths[64]), ("clusters_nprobe_24", clusters[24])):
    print(f"{label}_recall_titles: {recall:.3f}\n{label}_work_titles: {round(work):,}")
print(f"work_ratio_titles: {clusters[24][1] / widths[64][1]:.1f}")
assert clusters[16][0] < widths[64][0] <= clusters[24][0]     # 24 lists is the first setting to match the graph

# The opening title, by its ID; the query is the title whose own paper it is.
row = int(np.flatnonzero(papers.id.to_numpy() == "2609.08639")[0])
query = int(np.flatnonzero(own_rows == row)[0])
assert exact_top(titles[[query]], vectors, k=1)[0][0, 0] == row     # exact search ranks it first
order = np.argsort(-(centres @ titles[query]), kind="stable")       # the centres nearest the title, ties to the lower
rank = int(np.flatnonzero(order == assigned[row])[0]) + 1           # its paper's list, counted from the nearest centre
print(f"opening_list_rank: {rank}")
print(f"opening_comparisons_by_clusters: {int(probe_work(titles[[query]], centres, sizes, rank)[0]):,}")
print("opening_paper:", papers.id.iloc[row], f"[{papers.group.iloc[row]}]", papers.title.iloc[row])
assert all(row in faiss_rows(graph, titles[[query]], w)[0] for w in (16, 32, 64))   # the graph finds it at each width

fig, ax = new_figure(height=3.2)
ax.plot([w for _, w in widths.values()], [r for r, _ in widths.values()], color=ACCENT, marker="o",
        label="graph, by search width")
ax.plot([w for _, w in clusters.values()], [r for r, _ in clusters.values()], color=INK, marker="s",
        label="clusters, by lists probed")
ax.set(xscale="log", xlabel="comparisons per title, log scale", ylabel="recall at ten, titles")
ax.legend(loc="lower right")
save(fig, "recall-against-work-on-titles")
