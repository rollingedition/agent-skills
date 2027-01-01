"""Two ways to train the 64-byte product code of recall-for-bytes better. The first learns its codebooks from 30,000
papers, three times as many. The second keeps the 10,000 papers and first learns a rotation, which shares the variation
out among the parts. The recall of each is printed alone and after rescoring 100, over the same 2,000 titles."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import codes, exact, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]
PARTS = 64


def draw(count):
    """Training papers drawn at random with seed 0: at 10,000, the same ones as in recall-for-bytes."""
    return vectors[np.random.default_rng(0).choice(len(vectors), count, replace=False)]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


def show(label, sample, stored, asked):
    """Train on the sample, encode the stored vectors, and print the recall for the asked ones."""
    books = codes.pq_train(sample, PARTS, rounds=10)
    candidates = codes.pq_candidates(asked, books, codes.pq_encode(stored, books), 100)
    rescored = codes.rescore_depths(titles, vectors, candidates, [100])[100][0]      # always with the full vectors
    print(f"{label}_recall_alone_titles: {recall(candidates[:, :10]):.3f}")
    print(f"{label}_recall_rescored_100_titles: {recall(rescored[:, :10]):.3f}")


show("three_times_the_papers", draw(30_000), vectors, titles)
rotation = codes.learn_rotation(draw(10_000), PARTS)
# The papers and the titles turn together, so every dot product between them stays what it was.
show("learned_rotation", codes.rotate(draw(10_000), rotation), codes.rotate(vectors, rotation), codes.rotate(titles, rotation))
