"""Recall at ten, counted by hand for one title and then for all 2,000: the true ten beside the ten that the default graph
returned. The prose's point rests on how many of the first lost title's true ten came back, and on how many titles have
their own paper found while fewer than nine of their true ten are."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall, titles_found
from lib.graph import faiss_hnsw, faiss_rows

papers = store.load_papers()
vectors = store.load_vectors()
query_sets = store.load_queries()
titles, own_rows = query_sets["titles"], query_sets["title_rows"]

truth, truth_scores = exact_top(titles, vectors, k=10)
found = faiss_rows(faiss_hnsw(vectors, 32, 40), titles, 16)     # the default graph: M 32, efConstruction 40, efSearch 16
graph_scores = returned_scores(titles, vectors, found)          # each returned paper's dot product with its title

# The first lost title by row, the one that opens chapter 1. A star marks a paper that the other list holds too.
own_found = titles_found(found, own_rows)
lost = np.flatnonzero(titles_found(truth, own_rows) & ~own_found)
query = lost[np.argmin(own_rows[lost])]
for place in range(10):
    true_row, graph_row = truth[query, place], found[query, place]
    true_mark = "*" if true_row in found[query] else " "
    graph_mark = "*" if graph_row in truth[query] else " "
    print(f"{place + 1:2}  truth {papers.id[true_row]} {truth_scores[query, place]:.0f} {true_mark}"
          f"  graph {papers.id[graph_row]} {graph_scores[query, place]:.0f} {graph_mark}")
print("first_title_true_ten_returned:", int(np.isin(truth[query], found[query]).sum()))

# A returned paper is a hit when its score is at least the true tenth score, so a tie at that place is never charged.
recall = score_recall(graph_scores, truth_scores[:, 9], 10)
print("recall_titles:", f"{recall.mean():.3f}")
print("queries_below_nine_in_ten_titles:", int((recall < 0.9).sum()))
print("own_paper_found_but_below_nine_in_ten:", int((own_found & (recall < 0.9)).sum()))
print("queries_with_none_titles:", int((recall == 0).sum()))

none = np.flatnonzero(recall == 0)
query = none[np.argmin(own_rows[none])]              # the first by row of the titles that got none of their true ten
assert truth[query, 0] == own_rows[query]            # exact search ranks its own paper first
print("first_title_with_none:", papers.title[own_rows[query]])
print("graph_first_for_it:", papers.title[found[query, 0]])
