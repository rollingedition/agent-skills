"""Filter after the search: the graph's ten nearest papers for each title, then each filter's cut. The point rests on how
many of the ten survive, on how many pages end up empty, and on what asking for 100 or 1,000 papers instead would do."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.filters import FILTERS, filter_mask
from lib.graph import faiss_hnsw, faiss_rows

papers, vectors, queries = store.load_papers(), store.load_vectors(), store.load_queries()
titles = queries["titles"]
masks = {name: filter_mask(rule) for name, rule in FILTERS}   # True for the papers that each filter lets through
graph = faiss_hnsw(vectors, 16, 80)                     # M 16, efConstruction 80, as in chapter 4
ten = faiss_rows(graph, titles, 64)                     # the ten nearest per title at width 64, with no filter
longer = exact_top(titles, vectors, k=1000)[0]          # the true 1,000 nearest: the most that a longer list could hold

left = masks["one_day"][ten].sum(1)                     # how many of each title's ten are from the one day
empty = np.flatnonzero(left == 0)[0]                    # the first title whose page is empty
day_rows = masks["one_day"].nonzero()[0]
best = exact_top(titles[empty:empty + 1], vectors, k=1, allowed=day_rows)[0][0, 0]   # that day's nearest paper to it
for label, row in (("opening_title", queries["title_rows"][empty]), ("opening_missed", best)):
    print(f"{label}: {papers.id[row]} [{papers.group[row]}] {papers.title[row]}")
print("opening_missed_rank:", 1 + int((vectors @ titles[empty] > vectors[best] @ titles[empty]).sum()))
print("queries:", len(titles))

for name, allowed in masks.items():
    left = allowed[ten].sum(1)
    print(f"{name}_papers:", f"{int(allowed.sum()):,}")
    print(f"{name}_left_of_ten: {left.mean():.2f}")
    print(f"{name}_share_with_none: {np.mean(left == 0):.1%}")
    for asked in (100, 1000):
        left = allowed[longer[:, :asked]].sum(1)
        print(f"{name}_share_with_none_of_{asked}: {np.mean(left == 0):.1%}")
        print(f"{name}_share_under_ten_of_{asked}: {np.mean(left < 10):.1%}")
