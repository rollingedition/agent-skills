"""Ways of linking the first 5,000 papers, each searched at width 32 over 1,000 abstract queries. Links with no layers
are walked from paper 0: one-way to the 16 nearest, one-way to the 24 nearest, and two-way. Then the hand-built graph:
its bottom layer from paper 0, all of it from its own top paper, and the same build without the neighbour rule.
faiss's graph is last. The prose rests on each row's recall, work and links, and on the papers with no link in."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, score_recall
from lib.graph import build_hnsw, faiss_hnsw, search_hnsw_all, search_layer_all

WIDTH = 32
vectors = np.ascontiguousarray(store.load_vectors()[:5000])
queries = store.load_queries()["abstracts"][:1000]
tenth = exact_top(queries, vectors, k=10)[1][:, 9]   # each query's tenth exact score: the bar a paper must reach


def report(name, found, work, links=None):
    """Recall at ten on abstracts, and the work per query. A returned paper is a hit at the tenth exact score or more.
    Given links, also the mean links per paper and how many papers no link leads to: links[p] is what p links to."""
    recall = score_recall(np.einsum("qd,qkd->qk", queries, vectors[found]), tenth, 10).mean()
    print(f"{name}_recall_abstracts: {recall:.3f}\n{name}_work: {round(work / len(queries))}")
    if links is not None:
        lists = [links[paper] for paper in range(len(vectors))]
        print(f"{name}_mean_links: {np.mean([*map(len, lists)]):.1f}")
        print(f"{name}_no_link_in: {len(vectors) - len(set().union(*lists))}")


# One-way: each paper links to its 16 nearest, or to its 24 nearest, and nothing links back.
scores = vectors @ vectors.T
np.fill_diagonal(scores, -np.inf)                    # a paper is not its own neighbour
nearest = np.argsort(-scores, axis=1, kind="stable")[:, :24]
one_way = nearest[:, :16].tolist()
report("one_way_links", *search_layer_all(vectors, queries, 0, WIDTH, one_way), one_way)
report("one_way_24_links", *search_layer_all(vectors, queries, 0, WIDTH, nearest.tolist()))

# Two-way: every link is also made in reverse, so a paper that nothing pointed to gets a
# way in from every paper it points to.
two_way = [set(links) for links in one_way]
for paper, links in enumerate(one_way):
    for other in links:
        two_way[other].add(paper)
two_way = [sorted(links) for links in two_way]
report("two_way_links", *search_layer_all(vectors, queries, 0, WIDTH, two_way), two_way)

# The hand-built graph with the neighbour rule: its bottom layer from the fixed paper 0, then the whole of it.
layers, entry = build_hnsw(vectors, M=16, efc=80, rule=True)
report("bottom_layer_fixed_entry", *search_layer_all(vectors, queries, 0, WIDTH, layers[0]))
report("whole_hnsw_neighbour_rule", *search_hnsw_all(vectors, queries, layers, entry, WIDTH), layers[0])

# The same build with plain nearest links in place of the neighbour rule, in the same run.
plain, plain_entry = build_hnsw(vectors, M=16, efc=80, rule=False)
report("whole_hnsw_plain_nearest", *search_hnsw_all(vectors, queries, plain, plain_entry, WIDTH), plain[0])

# faiss's graph with the same M and efConstruction, at the same width, for comparison.
index = faiss_hnsw(vectors, 16, 80)
index.hnsw.efSearch = WIDTH
faiss.cvar.hnsw_stats.reset()                        # faiss counts every query-to-paper comparison
report("faiss_hnsw", index.search(queries, 10)[1], faiss.cvar.hnsw_stats.ndis)   # read after the search
