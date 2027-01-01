"""Search first, then filter: the ten best papers over all 100,000, and only then the ones under CC BY 4.0. The prose's
point rests on the count of queries that keep none, and on how far below the ten their first CC BY 4.0 paper sits."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top

CC_BY = "http://creativecommons.org/licenses/by/4.0/"

papers = store.load_papers()
vectors = store.load_vectors()
titles = store.load_queries()["titles"]
allowed = (papers.license == CC_BY).to_numpy()       # True for the papers a CC BY 4.0 filter lets through

# 50 deep, to see where the first allowed paper sits; the page shows ten.
rows, _ = exact_top(titles, vectors, k=50)
left = allowed[rows[:, :10]].sum(1)                  # the filter comes last: how many of those ten survive it
print("cc_by_left_of_ten_mean:", f"{left.mean():.2f}")
print("cc_by_queries_with_none:", int((left == 0).sum()))

below = allowed[rows[left == 0]]                     # the empty pages' 50 best: which of them the filter lets through
assert below.any(1).all()                            # each empty page had an allowed paper within the first 50
first = below.argmax(1) + 1                          # the rank of the first one; argmax finds the first True
print("first_cc_by_rank_nearest:", first.min())
print("first_cc_by_rank_deepest:", first.max())
