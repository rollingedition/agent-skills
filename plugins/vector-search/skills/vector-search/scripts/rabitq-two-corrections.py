"""RaBitQ by hand over the 100,000 papers and 2,000 titles: the first correction alone, then both. The correlation shows why
the first alone ranks worse than no correction: it is large for the papers whose product with the centre is small. faiss's
index gives the hand version's answers when it keeps the query whole, and its recall with the query cut to one bit a number
shows what the query's own precision is worth."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import binary, exact, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
centre = binary.centre_of(vectors)                   # RaBitQ's centre: the mean of the papers it encodes
truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


_, scale, own = binary.rabitq_parts(vectors, centre)        # the two numbers stored with each paper's bits
print("scale_and_own_product_correlation:", f"{np.corrcoef(scale, own)[0, 1]:.3f}")

first = binary.rabitq_hand(titles, vectors, centre, corrections=1)
both = binary.rabitq_hand(titles, vectors, centre, corrections=2)
print("recall_first_correction_titles:", f"{recall(first):.3f}")
print("recall_both_titles:", f"{recall(both):.3f}")

index = binary.faiss_rabitq(vectors, nb_bits=1, qb=0)       # qb = 0: the query is not rounded
whole = index.search(titles, 10)[1]
# faiss adds in float32 and the hand version in float64, so a near-tie at the tenth place may fall the other way.
same = np.mean([set(a) == set(b) for a, b in zip(both, whole)])
assert same >= 0.99, "the hand version and faiss disagree on more than one title in a hundred"
print("recall_faiss_query_whole_titles:", f"{recall(whole):.3f}")
index.qb = 1                                                # a setting of the search: the papers' codes stay as they are
print("recall_faiss_query_cut_to_one_bit_titles:", f"{recall(index.search(titles, 10)[1]):.3f}")
