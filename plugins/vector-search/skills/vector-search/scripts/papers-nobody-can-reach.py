"""Papers that no link leads to on the bottom layer of the graph over all 100,000 papers. Each is searched with its own
stored vector at three widths: a paper the walk can't reach is missed at every width, though exact search finds it.
The prose's points rest on the count of such papers, on the count missed at each width, and on one paper by its ID.
A walk along every bottom-layer link shows whether the other papers can be reached. A seeded sample of 10,000 papers is
searched the same way, and only its counts print."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top
from lib.graph import faiss_hnsw

EXAMPLE_ID = "2610.20058"                            # a paper with no way in, named in the prose
WIDTHS = (16, 64, 256)                               # efSearch

papers = store.load_papers()
vectors = store.load_vectors()
graph = faiss_hnsw(vectors, 16, 80)                  # M 16 and efConstruction 80, the book's own choice

# faiss keeps a paper's bottom-layer links first, in 2M slots, padded with -1. A paper is linked to when some other
# paper lists it there: a count of zero means no way in.
neighbours = faiss.vector_to_array(graph.hnsw.neighbors)
offsets = faiss.vector_to_array(graph.hnsw.offsets).astype(np.int64)
links = neighbours[offsets[:-1, None] + np.arange(graph.hnsw.cum_nb_neighbors(1))]
no_way_in = np.flatnonzero(np.bincount(links[links >= 0], minlength=len(vectors)) == 0)
print("no_way_in:", len(no_way_in))

# Follow every bottom-layer link from the entry paper, one ring of papers at a time, until no new paper turns up.
reached = np.zeros(len(vectors), dtype=bool)
ring = np.array([graph.hnsw.entry_point])
while len(ring):
    reached[ring] = True
    ring = np.unique(links[ring])
    ring = ring[(ring >= 0) & ~reached[ring]]        # -1 is an empty slot
assert np.array_equal(np.flatnonzero(~reached), no_way_in)   # the papers never reached are those with no way in


def missed_by_own_vector(rows, width):
    """For each paper in rows, whether its own stored vector fails to return it among the ten best: a boolean array."""
    graph.hnsw.efSearch = width
    _, found = graph.search(vectors[rows], 10)
    return ~(found == rows[:, None]).any(1)


# Exact search is the check: a paper's own vector is its best match, so exact search returns every one of them.
assert (exact_top(vectors[no_way_in], vectors, k=10)[0][:, 0] == no_way_in).all()
for width in WIDTHS:
    print(f"no_way_in_missed_efSearch_{width}:", int(missed_by_own_vector(no_way_in, width).sum()))

# The example paper, by its ID.
row = int(np.flatnonzero(papers.id.to_numpy() == EXAMPLE_ID)[0])
assert row in no_way_in
print("example_no_way_in:", papers.id.iloc[row], f"[{papers.group.iloc[row]}]", papers.title.iloc[row])

# A seeded sample of 10,000 papers, searched by their own vectors: how many of them the graph misses.
sample = np.sort(np.random.default_rng(0).choice(len(vectors), 10000, replace=False))
for width in WIDTHS:
    missed = missed_by_own_vector(sample, width)
    print(f"sample_missed_efSearch_{width}:", int(missed.sum()))
print("sample_missed_efSearch_256_no_way_in:", int(np.isin(sample[missed], no_way_in).sum()))
