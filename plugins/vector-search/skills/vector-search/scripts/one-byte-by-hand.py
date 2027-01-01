"""One byte a number, worked by hand: each number's cell is floor((x - lowest) / span x 255), so a paper keeps 384 bytes, not
1,536. The codes are the same as faiss's 8-bit scalar quantizer. The recall at ten for titles is the cost, measured on the ten
codes return, with no candidate beyond those ten scored."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import codes, exact, store

vectors, queries = store.load_vectors(), store.load_queries()
titles, own_rows, abstracts = queries["titles"], queries["title_rows"], queries["abstracts"]

lowest, span = codes.sq8_range(vectors)              # per number: the lowest value over all papers, and the span
assert (span > 0).all()                              # a constant number would divide by zero
one_byte = codes.sq8_encode(vectors, lowest, span)   # uint8, shape (100000, 384): each number's cell
print("full_bytes_per_vector:", vectors.shape[1] * 4)
print("bytes_per_vector:", one_byte.shape[1])

# faiss's 8-bit quantizer, with the same measure: the dot product. Its trainer finds the same lowest value and span.
index = faiss.IndexScalarQuantizer(384, faiss.ScalarQuantizer.QT_8bit, faiss.METRIC_INNER_PRODUCT)
index.train(vectors)
faiss_codes = index.sa_encode(vectors).reshape(one_byte.shape)
print("codes_identical_percent:", int(round(100 * np.mean(one_byte == faiss_codes))))
assert np.array_equal(one_byte, faiss_codes)

# Each query ranks every paper by its estimated score, keeps the ten best, and those ten are scored with the full vectors.
for name, batch in (("titles", titles), ("abstracts", abstracts)):
    truth_tenth = exact.exact_top(batch, vectors)[1][:, 9]
    rows = codes.sq8_candidates(batch, one_byte, lowest, span, 10)
    recall = exact.score_recall(exact.returned_scores(batch, vectors, rows), truth_tenth, 10)
    print(f"recall_{name}:", f"{recall.mean():.3f}")
    if name == "titles":
        found = exact.titles_found(rows, own_rows).sum()
        print("titles_found:", f"{int(found):,}")
