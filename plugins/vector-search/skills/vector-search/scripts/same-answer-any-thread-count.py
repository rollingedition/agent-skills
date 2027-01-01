"""Two ways to change the order of the work, and what each does to exact search: more threads, and the 384 products of a dot
product added from last to first. The prose's point rests on the two counts of scores that change with the order, none
with whole numbers and most with decimals, and on the tie that decimals break."""
import lib                                           # fixes threads and seeds before any numerical library loads

import hashlib

import faiss
import numpy as np
from threadpoolctl import threadpool_limits

from lib import store
from lib.exact import exact_top

vectors = store.load_vectors()
titles = store.load_queries()["titles"]

flat = faiss.IndexFlatIP(vectors.shape[1])
flat.add(vectors)
hashes = []
for threads in (1, 2, 4):
    with threadpool_limits(limits=threads):          # BLAS and OpenMP both, the threads faiss may use
        faiss.omp_set_num_threads(threads)
        _, rows = flat.search(titles, 10)
    hashes.append(hashlib.sha256(rows.tobytes()).hexdigest()[:10])     # the ten rows of every title, in order
assert hashes == hashes[:1] * 3, hashes              # the same answer at every thread count
print("top_ten_hash:", hashes[0])


def dot_forward_and_backward(title, papers):
    """The dot product of one title with every paper, summed from the first dimension to the last and from the last to
    the first. np.cumsum adds one term at a time, left to right, so the order is the order of the array. np.sum and the
    matrix product may group the additions in blocks that depend on the processor, so they are not used here."""
    products = papers * title                        # 384 float32 products for each paper
    # cumsum, not sum: a running total, one term at a time, so its order is ours and not the processor's
    forward = np.cumsum(products, axis=1, dtype=np.float32)[:, -1]
    backward = np.cumsum(products[:, ::-1], axis=1, dtype=np.float32)[:, -1]
    return forward, backward


top, top_scores = exact_top(titles, vectors, k=11)
query = np.flatnonzero(top_scores[:, 9] == top_scores[:, 10])[0]    # the title whose tenth and eleventh papers tie
tenth, eleventh = top[query, 9], top[query, 10]
for name, scale in (("whole_numbers", 1), ("decimals", 2000)):      # divided by 2,000, the vectors are decimals
    title, scaled = titles[query] / np.float32(scale), vectors / np.float32(scale)
    forward, backward = dot_forward_and_backward(title, scaled)
    print(f"scores_changed_{name}:", f"{int((forward != backward).sum()):,}")
    print(f"largest_change_{name}:", f"{np.abs(forward - backward).max():.7f}")
    for scores in (forward, backward):               # whole numbers keep the tie, and decimals break it
        assert (scores[tenth] == scores[eleventh]) == (scale == 1)
