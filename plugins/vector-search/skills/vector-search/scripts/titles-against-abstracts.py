"""The same default graph on both query sets: recall at ten for each query, from the titles and from the abstracts. The
prose's point rests on the two means and on the queries below nine in ten. The figure draws each set's recalls sorted
from the worst, so the queries that got none of their true ten show as a tail along the bottom."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall, titles_found
from lib.figures import ACCENT, INK, new_figure, save

vectors = store.load_vectors()
query_sets = store.load_queries()
own_rows = query_sets["title_rows"]

index = faiss.IndexHNSWFlat(vectors.shape[1], 32, faiss.METRIC_INNER_PRODUCT)   # the default graph, every setting written
index.hnsw.efConstruction = 40
index.hnsw.efSearch = 16
index.add(vectors)

recalls = {}
for name in ("titles", "abstracts"):                 # titles first, as the book always reports them
    queries = query_sets[name]
    truth, truth_scores = exact_top(queries, vectors, k=10)
    _, found = index.search(queries, 10)
    recalls[name] = score_recall(returned_scores(queries, vectors, found), truth_scores[:, 9], 10)
    print(f"recall_{name}:", f"{recalls[name].mean():.3f}")
    if name == "titles":                             # an abstract has no paper in the collection, so no title count
        print("titles_found_titles:", int(titles_found(found, own_rows).sum()))
    print(f"queries_below_nine_in_ten_{name}:", int((recalls[name] < 0.9).sum()))
    print(f"queries_with_none_{name}:", int((recalls[name] == 0).sum()))

# Each set sorted from its worst query, so the bottom-left is the queries that got few or none of their true ten.
fig, ax = new_figure(height=2.6)
rank = np.arange(1, len(recalls["titles"]) + 1)
ax.plot(rank, np.sort(recalls["titles"]), color=ACCENT, label="titles")
ax.plot(rank, np.sort(recalls["abstracts"]), color=INK, label="abstracts")
ax.set(xlim=(1, len(rank)), ylim=(-0.03, 1.03), yticks=[0, 0.5, 1.0], xlabel="queries, from the worst to the best",
       ylabel="recall at ten")
ax.legend(loc="lower right")
save(fig, "titles-against-abstracts")
