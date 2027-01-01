"""The record to keep beside an index, for one-byte codes rescored at 20: what was indexed, with what, at which setting, and
what it scored with and without a filter. Every value is measured in this run, and the digest is compared with that of a
second build."""
import lib                                            # fixes threads and seeds before any numerical library loads

import hashlib

import faiss
import numpy as np

from lib import codes, exact, filters, gate, store
from lib.question import REPO, REVISION

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
sets = {"titles": Q["titles"][judge], "abstracts": Q["abstracts"][judge]}
own = Q["title_rows"][judge]


def build():
    """One-byte codes: the range of each number, then a code for each paper."""
    lo, span = codes.sq8_range(vectors)
    return lo, span, codes.sq8_encode(vectors, lo, span)


def digest(built):
    """The first 10 hex digits of a SHA-256 over the range and the codes. The same digest means the same index."""
    return hashlib.sha256(b"".join(part.tobytes() for part in built)).hexdigest()[:10]


built = build()
assert digest(built) == digest(build()), "a second build gave other codes"
print(f"papers: {len(vectors):,}")
print(f"embedding_model: {REPO} at revision {REVISION[:7]}")
print(f"libraries: faiss {faiss.__version__}, numpy {np.__version__}")
print(f"design: one-byte codes, {gate.PICKED['sq8_depth']} candidates rescored")
print(f"index_digest: {digest(built)}")
for n, queries in sets.items():
    rows = gate.search("sq8", built, queries, vectors)
    print(f"recall_{n}: {gate.recall(rows, vectors, queries, gate.truth_scores(queries, vectors)).mean():.3f}")
    if n == "titles":
        print(f"titles_found_of_{len(own)}: {exact.titles_found(rows, own).sum()}")
mask = filters.filter_mask(filters.group_rule("math"))
inside, titles = mask[own], sets["titles"]
rows = gate.search("sq8", built, titles, vectors, mask=mask)
under = gate.recall(rows, vectors, titles, gate.truth_scores(titles, vectors, np.flatnonzero(mask)), int(mask.sum()))
print(f"recall_math_filter: inside {under[inside].mean():.3f}, outside {under[~inside].mean():.3f}")
print("weekly_limit: a fall of 0.02 in recall, over a week of 50 live searches a day")
