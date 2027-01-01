"""Does building a graph twice give the same graph? The first 20,000 papers are built into faiss's graph at one, two
and four threads, and into usearch's graph three times at one build thread and three times at two. Each graph is
identified by a digest of its bytes, and the example prints whether the builds agree. The usearch
graphs also answer the title queries whose papers are among the 20,000, to see whether the answers move with the graph.
The prose's point rests on these yes-or-no lines, which the example asserts."""
import lib                                           # fixes threads and seeds before any numerical library loads

import hashlib

import faiss
import numpy as np
from usearch.index import Index

from lib import store
from lib.graph import faiss_hnsw

PAPERS = 20000
vectors = np.ascontiguousarray(store.load_vectors()[:PAPERS])


stored = store.load_queries()
titles = stored["titles"][stored["title_rows"] < PAPERS]     # the title queries whose own paper is in the graph


def digest(data):
    """The first 10 hex digits of the SHA-256 of a graph's bytes: the graph's identity in this book."""
    return hashlib.sha256(data).hexdigest()[:10]


def faiss_build(threads):
    """faiss's graph built with this many threads, identified by its serialized bytes."""
    faiss.omp_set_num_threads(threads)
    return digest(faiss.serialize_index(faiss_hnsw(vectors, 16, 80)).tobytes())


def usearch_build(threads):
    """usearch's graph built with this many build threads, identified by its serialized bytes.
    Returns that identity, and one for the ten papers that the graph returns for each title."""
    index = Index(ndim=384, metric="ip", dtype="f32", connectivity=16, expansion_add=128, expansion_search=64)
    index.add(np.arange(PAPERS, dtype=np.uint64), vectors, threads=threads, log=False)
    tens = np.sort(index.search(titles, 10, threads=1).keys, axis=1)     # by row, so only the set of ten counts
    return digest(index.save()), digest(tens.tobytes())


def yes_or_no(flag):
    return "yes" if flag else "no"


faiss_graphs = {faiss_build(threads) for threads in (1, 2, 4)}
faiss.omp_set_num_threads(lib.THREADS)               # back to the book's thread count
faiss_same = len(faiss_graphs) == 1
assert faiss_same
print("faiss_same_graph_at_1_2_4_threads:", yes_or_no(faiss_same))

one_thread = [usearch_build(1) for _ in range(3)]
two_threads = [usearch_build(2) for _ in range(3)]
for name, builds, repeats in (("one_thread", one_thread, True), ("two_threads", two_threads, False)):
    same_graph, same_tens = (len(set(part)) == 1 for part in zip(*builds))
    assert same_graph == same_tens == repeats        # with two build threads, the answers move with the graph
    print(f"usearch_same_with_{name}:", yes_or_no(same_graph))
    print(f"usearch_same_tens_with_{name}:", yes_or_no(same_tens))
