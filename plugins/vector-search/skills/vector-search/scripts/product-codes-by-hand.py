"""Product codes worked by hand: each 8-number part of a paper is stored as the number of its nearest centre in that part's
codebook, so 48 bytes stand for 384 numbers. A query's estimated score for a paper adds up 48 table entries, and the
recall at ten for titles, measured on the ten that the sum ranks first with no candidate beyond them, is the price of that sum."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import codes, exact, store

PARTS = 48          # 384 numbers in 48 parts of 8
TRAINING = 10_000   # papers the codebooks learn from, drawn at random with seed 0

vectors, titles = store.load_vectors(), store.load_queries()["titles"]

# Training is k-means on each part by squared distance, as standard product quantization does: each sample part goes to its
# nearest centre, and the centre moves to the mean of its parts, so a centre ends up close to the parts it stands for.
# The search scores with the dot product, but the codebooks are trained and the codes assigned by squared distance.
rng = np.random.default_rng(0)
sample = vectors[rng.choice(len(vectors), TRAINING, replace=False)]
books = codes.pq_train(sample, PARTS, rounds=10)     # float32, shape (48, 256, 8)
print("codebook_bytes:", f"{books.size * 4:,}")
product = codes.pq_encode(vectors, books)            # uint8, shape (100000, 48): one centre number per part
print("code_bytes:", product.shape[1])

# The score table for 100 title queries: entry [query, part, centre] is the query's dot product with that part's centre.
# A paper's estimated score is the sum of the 48 entries its code names.
table = codes.pq_table(titles[:100], books)
hand_scores = codes.pq_scores(table, np.ascontiguousarray(product.T))   # (100, 100000)
hand_ten = codes.best_rows(hand_scores, 10)

# faiss's IndexPQ with the same codebooks and the same codes, so it doesn't train its own.
index = faiss.IndexPQ(384, PARTS, 8, faiss.METRIC_INNER_PRODUCT)
faiss.copy_array_to_vector(books.ravel(), index.pq.centroids)
index.is_trained = True
index.add_sa_codes(product, np.arange(len(vectors), dtype=np.int64))
faiss_ten = index.search(titles[:100], 10)[1]
print("queries_of_100_with_same_ten_as_faiss:", sum(set(a) == set(b) for a, b in zip(hand_ten, faiss_ten)))

truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]
rows = codes.pq_candidates(titles, books, product, 10)
recall = exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10)
print("recall_titles:", f"{recall.mean():.3f}")
