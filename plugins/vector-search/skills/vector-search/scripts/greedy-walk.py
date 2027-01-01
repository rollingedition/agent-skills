"""A greedy walk over the first 5,000 papers, each linked to its 16 nearest, from paper 0 toward one abstract query.
The walk keeps the 16 best papers it has reached, opens the best one it hasn't opened yet, and stops when the best
unopened paper scores below the worst one kept. The same walk runs first at width 1. The prose's point rests on where
each walk stops, the scores the wide one takes, and how many of the true ten it returns."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top

papers = store.load_papers()
vectors = np.ascontiguousarray(store.load_vectors()[:5000])
query = store.load_queries()["abstracts"][0]

# Each paper links to its 16 nearest: the 16 best scores, ties to the lower row, and never to itself.
scores = vectors @ vectors.T
np.fill_diagonal(scores, -np.inf)
links = np.argsort(-scores, axis=1, kind="stable")[:, :16].tolist()


def walk(start, width):
    """The walk from start. Returns the papers it opened, in order, and every paper it reached with its score.

    A paper is reached once it is scored. Each step opens the best reached paper not yet opened and scores the new
    papers its links lead to. It stops when the best unopened paper scores below the worst of the width best reached."""
    reached, opened = {start: float(vectors[start] @ query)}, []
    while True:
        waiting = [p for p in reached if p not in opened]
        if not waiting:
            return opened, reached
        best = max(waiting, key=lambda p: (reached[p], -p))
        # The width-th best score reached is the worst one kept: sorted ascending, it sits width places from the end.
        if len(reached) >= width and reached[best] < sorted(reached.values())[-width]:
            return opened, reached
        opened.append(best)
        for p in links[best]:
            reached.setdefault(p, float(vectors[p] @ query))   # a paper's score is taken once, when first reached


true_ten = exact_top(query[None, :], vectors, k=10)[0][0].tolist()  # exact search over the same 5,000 papers

opened, reached = walk(0, 1)                         # width 1: only the best paper reached is kept
print("width_1_papers_opened:", len(opened))
print("width_1_in_true_ten:", "yes" if max(reached, key=reached.get) in true_ten else "no")

opened, reached = walk(0, 16)                        # search width 16: the 16 best papers reached are kept
answer = sorted(reached, key=lambda p: (-reached[p], p))[:10]      # the ten best the walk reached
print("papers_opened:", len(opened))
print("distances_taken:", len(reached))
print("never_scored:", f"{len(vectors) - len(reached):,}")
print("true_ten_found:", len(set(answer) & set(true_ten)))
for step, paper in enumerate(opened[:5], 1):         # the first five show the walk back out of a dead end
    print(f"step {step}: row {paper}, score {int(reached[paper])}")
# The missed paper's title is set in LaTeX, so this prints its id and group, not its title.
missed = next(paper for paper in true_ten if paper not in answer)
print("missed_true_rank:", true_ten.index(missed) + 1)
print("missed_paper:", papers.id.iloc[missed], f"[{papers.group.iloc[missed]}]")
