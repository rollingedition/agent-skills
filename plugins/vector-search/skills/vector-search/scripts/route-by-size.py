"""Scan, or search inside the graph? Two rules choose for each filter. The first is tuned on a random filter that lets
through as many papers. The second is tuned on the filter itself, and holds questions from inside it and from outside it
to the same bar, recall 0.9. The point rests on how each choice does for the outside questions of the judging half."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.filters import (ONE_WEEK, filter_mask, flat_index, group_rule, interval, narrowest_width, random_filter,
                         run_route, submitted_between)
from lib.graph import faiss_hnsw

BAR = 0.9                                               # this chapter's own bar
RULES = {"math": group_rule("math"), "cs": group_rule("cs"), "quant_ph": group_rule("quant-ph"),
         "one_week": submitted_between(*ONE_WEEK)}

vectors, queries = store.load_vectors(), store.load_queries()
titles, own = queries["titles"], queries["title_rows"]
tuning, judging = store.tune_judge(len(titles))         # each rule chooses on the first half and is judged on the second
graph, flat = faiss_hnsw(vectors, 16, 80), flat_index(vectors)
rng = np.random.default_rng(0)

for name, rule in RULES.items():
    mask = filter_mask(rule)
    passing = mask.nonzero()[0]
    inside = mask[own]                                  # a question is inside when its own paper passes the filter
    alike = random_filter(len(passing) / store.N, rng).nonzero()[0]   # as many papers, drawn at random
    everyone = np.ones(len(tuning), dtype=bool)
    by_size = narrowest_width(graph, vectors, titles[tuning], alike, [everyone], BAR)
    by_kind = narrowest_width(graph, vectors, titles[tuning], passing, [inside[tuning], ~inside[tuning]], BAR)

    kinds = inside[judging]
    print(f"{name}_papers: {len(passing):,}")
    print(f"{name}_questions: {kinds.sum():,} inside, {(~kinds).sum():,} outside")
    print(f"{name}_random_recall: {run_route(by_size, graph, flat, vectors, titles[judging], alike)[0].mean():.3f}")
    for label, width in (("by_size", by_size), ("by_kind", by_kind)):
        recall, work = run_route(width, graph, flat, vectors, titles[judging], passing)
        print(f"{name}_{label}_choice: {'scan' if width is None else f'width {width}'}")
        print(f"{name}_{label}_recall_inside: {recall[kinds].mean():.3f}")
        print(f"{name}_{label}_recall_outside: {recall[~kinds].mean():.3f}")
        print(f"{name}_{label}_interval_outside: {interval(recall[~kinds])}")
        print(f"{name}_{label}_work: {round(work):,}")
