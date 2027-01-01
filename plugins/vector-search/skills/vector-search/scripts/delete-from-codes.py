"""A tenth of the papers withdrawn from four faiss indexes of codes. Two find a paper by its position, and two keep a
number for each paper. Every code is scored in every search of the first three, so a delete leaves no path to break. What
can go wrong is the number under which a paper answers."""
import lib                                            # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import binary, codes, gate, ivf, store


def one_byte_index():
    """faiss's one-byte codes, with the range of each number learned from every paper."""
    index = faiss.IndexScalarQuantizer(384, faiss.ScalarQuantizer.QT_8bit, faiss.METRIC_INNER_PRODUCT)
    index.train(vectors)
    return index


vectors = store.load_vectors()
Q = store.load_queries()
titles = Q["titles"][store.tune_judge(len(Q["titles"]))[1]]
indexes = {"one_byte": one_byte_index(), "one_byte_numbered": faiss.IndexIDMap2(one_byte_index()),
           "one_bit": binary.faiss_rabitq(vectors), "one_byte_in_lists": gate.codes_in_lists(vectors, ivf.kmeans(vectors, 316))}
indexes["one_byte"].add(vectors)
indexes["one_byte_numbered"].add_with_ids(vectors, np.arange(len(vectors)))
indexes["one_byte_in_lists"].nprobe = 32

last = len(vectors) - 1
withdrawn = np.random.default_rng(0).choice(last, 10_000, replace=False)      # any papers but the last one
print(f"last_paper: {last}")
for name, index in indexes.items():
    index.remove_ids(withdrawn)
    print(f"{name}_papers_left: {index.ntotal:,}")
    print(f"{name}_last_paper_answers_as: {index.search(vectors[last:], 1)[1][0, 0]}")
candidates = indexes["one_byte_numbered"].search(titles, gate.PICKED["sq8_depth"])[1]
rows = codes.rerank(titles, vectors, candidates)[0][:, :10]
truth = gate.truth_scores(titles, vectors, allowed=np.setdiff1d(np.arange(len(vectors)), withdrawn))
print(f"withdrawn_papers_returned: {np.isin(rows, withdrawn).sum()}")
print(f"recall_titles_after: {gate.recall(rows, vectors, titles, truth).mean():.3f}")
