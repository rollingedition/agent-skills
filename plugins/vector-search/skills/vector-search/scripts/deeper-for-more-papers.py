"""How the rescoring depth grows with the collection. At three sizes, product codes are trained and made afresh, and the
depth is the smallest step of 50 whose recall on the tuning abstracts reaches the book's target. A depth that was enough for
one size falls short at the next, though nothing about the codes got worse."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import codes, exact, store

TARGET = 0.97                                        # chapter 3's target, on the tuning half of the abstracts
DEPTHS = tuple(range(50, 401, 50))

vectors, abstracts = store.load_vectors(), store.load_queries()["abstracts"]
tune, judge = store.tune_judge(len(abstracts))
shuffled = np.random.default_rng(0).permutation(len(vectors))    # each smaller collection is part of the next

for size in (25_000, 50_000, 100_000):
    papers = vectors[np.sort(shuffled[:size])]
    sample = papers[np.random.default_rng(0).choice(size, 10_000, replace=False)]
    books = codes.pq_train(sample, 48)
    tenth = exact.exact_top(abstracts, papers)[1][:, 9]
    candidates = codes.pq_candidates(abstracts, books, codes.pq_encode(papers, books), DEPTHS[-1])
    rescored = codes.rescore_depths(abstracts, papers, candidates, DEPTHS)
    recall = {depth: exact.score_recall(scores[:, :10], tenth, 10) for depth, (_, scores) in rescored.items()}
    chosen = next(depth for depth in DEPTHS if recall[depth][tune].mean() >= TARGET)
    print(f"papers_{size}_depth_100_tuning_recall_abstracts:", f"{recall[100][tune].mean():.3f}")
    print(f"papers_{size}_depth_200_tuning_recall_abstracts:", f"{recall[200][tune].mean():.3f}")
    print(f"papers_{size}_depth_at_target:", chosen)
    print(f"papers_{size}_at_target_tuning_recall_abstracts:", f"{recall[chosen][tune].mean():.3f}")
    print(f"papers_{size}_at_target_judging_recall_abstracts:", f"{recall[chosen][judge].mean():.3f}")
