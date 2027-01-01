"""Blurred or lost: one-bit codes with no rescoring, against two graphs, on the title queries. For each search, the share of
the true ten that it returns at each place, where the true ten is exact search's, and the comparisons it makes per query.
The lines for the title's own paper in true first place show which titles each search loses. The last
three set the lead of the first and the tenth paper beside the spread of the codes' error, as rescore-depth does."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import binary, exact, graph, store

queries = store.load_queries()
vectors, titles, own_rows = store.load_vectors(), queries["titles"], queries["title_rows"]
truth_rows, truth_scores = exact.exact_top(titles, vectors)
own_is_first = truth_rows[:, 0] == own_rows          # the title's own paper is in first place in exact search
exact_finds = exact.titles_found(truth_rows, own_rows)
print(f"titles_found_exact: {int(exact_finds.sum()):,}")


def report(label, found, work):
    """Titles found, recall at ten, the share of the true ten returned at each place, and the work per query."""
    recall = exact.score_recall(exact.returned_scores(titles, vectors, found), truth_scores[:, 9], 10).mean()
    print(f"titles_found_{label}: {int(exact.titles_found(found, own_rows).sum()):,}")
    print(f"recall_{label}_titles: {recall:.3f}")
    lost = exact_finds & ~exact.titles_found(found, own_rows)            # exact search finds the title, this search doesn't
    print(f"titles_lost_{label}: {int(lost.sum()):,}")
    print(f"own_first_among_lost_{label}: {int((lost & own_is_first).sum()):,}")
    returned = (found[:, None, :] == truth_rows[:, :, None]).any(2)      # (2000, 10): is each true place returned?
    for place in (1, 2, 5, 10):
        # Place 1 is column 0: the column of true place p is p - 1, so the share counts the titles whose true p-th paper came back.
        print(f"{label}_returned_at_place_{place}: {returned[:, place - 1].mean():.3f}")
    print(f"work_{label}_per_query: {work:,.0f}")


def graph_search(index, width):
    """The ten rows a graph returns for each title at one search width, and the comparisons per query that faiss counts.
    The counter is reset first, so the count is this search alone."""
    index.hnsw.efSearch = width
    faiss.cvar.hnsw_stats.reset()
    rows = index.search(titles, 10)[1]
    return rows, faiss.cvar.hnsw_stats.ndis / len(titles)


# Every code is compared with the query, so the codes' work is the whole collection, whatever the bytes.
codes_index = binary.faiss_rabitq(vectors, nb_bits=1, qb=4)
report("codes", codes_index.search(titles, 10)[1], len(vectors))

# faiss's defaults: 32 links, efConstruction 40, searched at width 16.
report("default_graph", *graph_search(graph.faiss_hnsw(vectors, 32, 40), 16))

# The book's graph: 16 links, efConstruction 80, searched at width 64.
report("book_graph", *graph_search(graph.faiss_hnsw(vectors, 16, 80), 64))

# The error is measured with the query kept whole, on each title's best 100 papers.
best_rows, best_scores = exact.exact_top(titles, vectors, k=100)
for place in (1, 10):
    lead = np.median(best_scores[:, place - 1] - best_scores[:, place])      # place p is column p - 1
    print(f"place_{place}_leads_{place + 1}_thousands: {lead / 1000:.0f}")
error = binary.rabitq_estimates(titles, vectors, binary.centre_of(vectors), best_rows) - best_scores
print(f"codes_error_spread_thousands: {np.median(error.std(axis=1)) / 1000:.0f}")      # within one query
