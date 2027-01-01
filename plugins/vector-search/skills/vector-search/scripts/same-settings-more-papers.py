"""Does a graph with the same settings keep its recall as the collection grows, and what does it cost to win the loss back?
A fresh graph is built at each size from the first rows of the collection, with M 16 and efConstruction 80, and searched
at width 64. At the largest size, the search is then widened until its recall is back to the smallest size's.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import store
from lib.exact import returned_scores, score_recall
from lib.filters import flat_index
from lib.graph import faiss_hnsw, faiss_point, faiss_rows

WIDTH = 64                                           # efSearch, the same at every size
SIZES = (10_000, 20_000, 100_000)
vectors = store.load_vectors()
queries = store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]

points = {}
for size in SIZES:
    papers = vectors[:size]                          # rows 0 to size - 1: the collection at this size
    graph = faiss_hnsw(papers, 16, 80)
    flat = flat_index(papers)                        # exact search, for the true tenth score at this size
    tenth = {name: flat.search(queries[name], 10)[0][:, 9] for name in ("titles", "abstracts")}
    for name in tenth:
        recall, work = faiss_point(graph, queries[name], tenth[name], WIDTH)
        points[name, size] = recall, work
        print(f"recall_{name}_{size}: {recall:.3f}")
        print(f"work_{name}_{size}: {work:,.0f}")
    if size == SIZES[0]:
        # Few titles have their own paper in the collection yet. Are those the ones that do well?
        scores = returned_scores(titles, papers, faiss_rows(graph, titles, WIDTH))
        each, present = score_recall(scores, tenth["titles"], 10), own_rows < size
        print(f"titles_with_own_paper_{size}: {present.sum():,}")
        print(f"recall_titles_with_own_paper_{size}: {each[present].mean():.3f}")
        print(f"recall_titles_without_own_paper_{size}: {each[~present].mean():.3f}")

goal, goal_work = points["titles", SIZES[0]]
for width in range(WIDTH, 257, 16):                  # graph and tenth are the largest size's here
    recall, work = faiss_point(graph, titles, tenth["titles"], width)
    if recall >= goal:
        break
print(f"width_to_match: {width}")
print(f"recall_titles_at_that_width: {recall:.3f}")
print(f"work_titles_at_that_width: {work:,.0f}")
print(f"work_ratio_to_smallest: {work / goal_work:.1f}")
