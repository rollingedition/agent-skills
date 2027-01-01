"""What each byte buys: the recall at ten of the title queries for each code, by the bytes a paper takes, alone and after the
best 100 candidates are rescored with the full vectors. Product codes at 48 and 64 parts, trained on 10,000 papers for 10
rounds, against RaBitQ at 1, 2 and 4 bits. The figure draws the same points."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import binary, codes, exact, figures, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]
rng = np.random.default_rng(0)
sample = vectors[rng.choice(len(vectors), 10_000, replace=False)]    # the codebooks' training papers, drawn with seed 0


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


def alone_and_rescored(candidates):
    """Recall of the first ten candidates, and of the first ten after the best 100 are sorted by their exact score."""
    rescored = codes.rescore_depths(titles, vectors, candidates[:, :100], [100])[100][0]
    return recall(candidates[:, :10]), recall(rescored[:, :10])


def show(label, size, alone, rescored):
    """The bytes a paper takes beside the recall of the code, alone and after rescoring."""
    print(f"{label}_bytes: {size}")
    print(f"{label}_recall_alone_titles: {alone:.3f}")
    print(f"{label}_recall_rescored_100_titles: {rescored:.3f}")


points = {"product codes": [], "RaBitQ codes": []}
for parts in (48, 64):
    books = codes.pq_train(sample, parts, rounds=10)  # 64 parts of 6 numbers each; 48 parts of 8
    product = codes.pq_encode(vectors, books)         # one byte a part: the codes take `parts` bytes a paper
    alone, rescored = alone_and_rescored(codes.pq_candidates(titles, books, product, 100))
    show(f"product_{parts}", product.shape[1], alone, rescored)
    points["product codes"].append((product.shape[1], alone, rescored))
for bits in (1, 2, 4):
    index = binary.faiss_rabitq(vectors, nb_bits=bits, qb=4)     # faiss's default query quantization
    alone, rescored = alone_and_rescored(index.search(titles, 100)[1])
    show(f"rabitq_{bits}bit", index.sa_code_size(), alone, rescored)
    points["RaBitQ codes"].append((index.sa_code_size(), alone, rescored))

figures.save(binary.bytes_figure(points), "recall-against-bytes")
