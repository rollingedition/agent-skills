"""What happens to a paper's old vector when it is deleted, and when its revision is added? One paper is removed and added
back under its own row number. The number of slots in the graph, the number of papers, and whether the saved index still
contains the old vector are printed at each step. A revision's embedding isn't in the collection, so the paper's own title
query stands in for the new vector.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.lifecycle import usearch_build, usearch_search

PAPERS = 20_000
vectors = store.load_vectors()[:PAPERS]
queries = store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]
k = int(np.flatnonzero(own_rows < PAPERS)[0])        # the first title whose own paper is among the 20,000
row, revised = int(own_rows[k]), titles[k:k + 1]
key = np.array([row], dtype=np.uint64)
paper = store.load_papers().iloc[row]
print(f"revised_paper: {paper.id} [{paper.group}] {paper.title}")


def show(step):
    """The graph's slots, its papers, and whether the old vector's bytes are in the index as it would be saved."""
    print(f"{step}_slots: {index.stats.nodes:,}")
    print(f"{step}_papers: {len(index):,}")
    print(f"{step}_old_vector_saved: {'yes' if vectors[row].tobytes() in index.save() else 'no'}")


index = usearch_build(vectors, np.arange(PAPERS))
show("built")
index.remove(key)
show("removed")
index.add(key, revised, threads=1, log=False)        # it takes the freed slot
show("replaced")

found = usearch_search(index, revised, 64)[0][0]
print(f"new_vector_first: {'yes' if found[0] == row else 'no'}")
print(f"times_returned: {(found == row).sum()}")
try:
    index.add(key, revised, threads=1, log=False)    # the same row again, with no remove first
except RuntimeError:
    print("added_twice: refused")
