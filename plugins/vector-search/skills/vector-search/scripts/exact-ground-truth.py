"""The ground truth: exact search in NumPy gives each title's ten best papers, ties broken by row. faiss's flat index,
which also compares every paper, gives the same scores, but can break a tie in another order. The prose's point rests
on the tie count and the two agreement counts."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, titles_found

vectors = store.load_vectors()
query_sets = store.load_queries()
titles, own_rows = query_sets["titles"], query_sets["title_rows"]

# Eleven papers per title, so a tie at the tenth place shows; the true ten are the first ten of these.
exact, exact_scores = exact_top(titles, vectors, k=11)
truth = exact[:, :10]
# In a list sorted best first, two neighbouring scores that are equal are a tie inside the top eleven.
tied = (exact_scores[:, 1:] == exact_scores[:, :-1]).any(1)
print("queries_with_tie_in_top_eleven:", int(tied.sum()))
print("titles_found_exact:", int(titles_found(truth, own_rows).sum()))

flat = faiss.IndexFlatIP(vectors.shape[1])           # exact, in faiss: inner product with every paper
flat.add(vectors)
flat_scores, flat_rows = flat.search(titles, 10)
# The scores agree query by query, as sorted lists: the same ten best scores, whatever order a tie came back in.
assert np.array_equal(np.sort(flat_scores, 1), np.sort(exact_scores[:, :10], 1))
print("faiss_flat_same_order:", int((flat_rows == truth).all(1).sum()))
print("faiss_flat_same_set:", int((np.sort(flat_rows, 1) == np.sort(truth, 1)).all(1).sum()))

# The query whose ten differ: each list kept a different paper of the same score, at the tenth place.
for query in np.flatnonzero((np.sort(flat_rows, 1) != np.sort(truth, 1)).any(1)):
    numpy_row = int(np.setdiff1d(truth[query], flat_rows[query])[0])    # NumPy's pick: the lower row of the tie
    faiss_row = int(np.setdiff1d(flat_rows[query], truth[query])[0])    # faiss's pick: the higher row
    assert numpy_row < faiss_row                                         # the tie rule each library uses
    print("set_differs_numpy_row:", numpy_row)
    print("set_differs_faiss_row:", faiss_row)
    print("set_differs_tied_score:", int(exact_scores[query, 9]))
