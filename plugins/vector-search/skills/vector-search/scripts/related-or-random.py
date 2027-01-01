"""Does a question related to the filter change the answer? A title is related when its own paper is in the filter's
group; a computer-science title is not. Each set of titles runs under the real group filter, and under a random filter
that lets through as many papers. The point rests on each recall, and on how many of a title's 1,000 nearest papers pass
the filter. The figure draws random filters as a line, with computer-science titles."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.figures import save
from lib.filters import draw_share_recall, filter_mask, graph_recall, group_rule, random_filter
from lib.graph import faiss_hnsw

papers = store.load_papers()
vectors = store.load_vectors()
queries = store.load_queries()
titles, own = queries["titles"], queries["title_rows"]
groups = papers.group.to_numpy()[own]                   # each title's own paper's group: the question's field
graph = faiss_hnsw(vectors, 16, 80)
rng = np.random.default_rng(0)
cs = titles[groups == "cs"]
points = []
LABELS = {"econ_related": (-8, -3, "right"), "econ_cs": (8, 2, "left"),   # where each dot's label sits, in points
          "hep_th_related": (0, 8, "center"), "hep_th_cs": (8, 2, "left")}

for group in ("econ", "hep-th"):
    word = group.replace("-", "_")
    real = filter_mask(group_rule(group)).nonzero()[0]         # the papers in the group
    print(f"{word}_papers: {len(real):,}")
    drawn = random_filter(len(real) / store.N, rng).nonzero()[0]   # as many papers, chosen at random
    for kind, questions in (("related", titles[groups == group]), ("cs", cs)):
        nearest = exact_top(questions, vectors, k=1000)[0]     # about as many papers as the walk compares
        for filter_kind, allowed in (("real", real), ("random", drawn)):
            recall, short, _ = graph_recall(graph, vectors, questions, allowed, 64)
            label = f"{word}_{kind}_{filter_kind}"
            print(f"{label}_questions: {len(questions):,}")
            print(f"{label}_recall_titles: {recall.mean():.3f}")
            print(f"{label}_short: {short:,}")
            print(f"{label}_passing_of_nearest_1000: {np.isin(nearest, allowed).sum(1).mean():,.1f}")
            if filter_kind == "real":
                points.append((f"{group}, {'computer science' if kind == 'cs' else kind}", len(real) / store.N, recall.mean(), len(questions),
                               LABELS[f"{word}_{kind}"]))

shares = np.geomspace(0.001, 0.5, 7)                    # random filters from 0.1% to 50% of the papers
line = [graph_recall(graph, vectors, cs, random_filter(s, rng).nonzero()[0], 64)[0].mean() for s in shares]
save(draw_share_recall(shares, line, points), "recall-by-share-let-through")
