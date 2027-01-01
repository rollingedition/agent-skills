"""Exact search by squared L2 distance, scored against the dot-product truth. Every vector is about the same length, so the
two measures should nearly agree, and the queries where their top tens differ are where the measure, not the index,
costs recall. The prose's point rests on the two recalls and the count of queries whose top tens differ."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall, titles_found

vectors = store.load_vectors()
query_sets = store.load_queries()
own_rows = query_sets["title_rows"]

# Each vector's length, to the nearest whole number: all near 2,000, so the two measures should rank nearly alike.
lengths = np.linalg.norm(vectors.astype(np.float64), axis=1)
print("shortest_vector_length:", f"{int(np.rint(lengths.min())):,}")
print("longest_vector_length:", f"{int(np.rint(lengths.max())):,}")

# Exact search in squared L2 distance. IndexFlatL2 has no dot product, and the smaller distance comes first.
flat = faiss.IndexFlatL2(vectors.shape[1])
flat.add(vectors)
for name in ("titles", "abstracts"):
    queries = query_sets[name]
    truth, truth_scores = exact_top(queries, vectors, k=10)      # the dot-product truth
    _, by_distance = flat.search(queries, 10)
    recall = score_recall(returned_scores(queries, vectors, by_distance), truth_scores[:, 9], 10)
    differ = (np.sort(by_distance, 1) != np.sort(truth, 1)).any(1)   # the two top tens are not the same set
    print(f"recall_{name}:", f"{recall.mean():.3f}")
    print(f"queries_that_differ_{name}:", f"{int(differ.sum()):,}")
    # The first place, compared on its own: the nearest paper under the two measures, query by query.
    print(f"top_paper_differs_{name}:", f"{int((by_distance[:, 0] != truth[:, 0]).sum()):,}")
    if name == "titles":
        print("titles_found_l2:", f"{int(titles_found(by_distance, own_rows).sum()):,}")
