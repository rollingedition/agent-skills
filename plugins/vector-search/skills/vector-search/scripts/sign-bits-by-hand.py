"""A sign code worked by hand: a paper keeps one bit for each number, whether the number is above zero, so 384 numbers take 48
bytes. One title's paper is found by counting the bits that differ; the recall of the first ten, and after rescoring 100,
are the lines the prose rests on, and faiss's binary index agrees with the count."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import binary, codes, exact, store

queries = store.load_queries()
vectors, titles, own_rows = store.load_vectors(), queries["titles"], queries["title_rows"]
paper_bits = binary.sign_bits(vectors)               # uint8 (100000, 48): one bit a number, packed
title_bits = binary.sign_bits(titles)
print("code_bytes:", paper_bits.shape[1])

# One title by hand: the bits of its code that differ from each paper's code, counted, then the ten with fewest, ties to the lower row.
differ = np.unpackbits(paper_bits ^ title_bits[0], axis=1).sum(axis=1)
by_hand = np.lexsort((np.arange(len(vectors)), differ))[:10]
print("nearest_paper_bits_differing:", differ[by_hand[0]])

# faiss's binary index counts the same bits. Each distance is the count, so the two lists agree in distance, whatever
# order a tie is given in.
index = faiss.IndexBinaryFlat(384)                   # 384 bits; the distance is the Hamming count, so it takes no metric
index.add(paper_bits)
faiss_distances = index.search(title_bits, 10)[0]
ranked = binary.hamming_rank(title_bits, paper_bits, 10)
ranked_distances = np.sort(np.stack([np.unpackbits(paper_bits[ranked[q]] ^ title_bits[q], axis=1).sum(1)
                                     for q in range(len(titles))]), axis=1)
assert (np.sort(faiss_distances, axis=1) == ranked_distances).all()
print("same_distances_as_faiss_binary_index: yes")

truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


print("recall_alone_titles:", f"{recall(ranked):.3f}")
candidates = binary.hamming_rank(title_bits, paper_bits, 100)
rescored = codes.rescore_depths(titles, vectors, candidates, [100])[100][0]   # the 100 nearest, sorted by exact score
print("recall_depth_100_titles:", f"{recall(rescored[:, :10]):.3f}")
