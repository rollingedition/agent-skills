"""The same designs under a filter that nobody tuned them for: only math papers may be returned, and each design keeps the
setting it has without a filter. Title queries are split by whether their own paper is in math."""
import lib                                            # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, filters, gate, store

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
titles = Q["titles"][judge]
mask = filters.filter_mask(filters.group_rule("math"))
allowed = np.flatnonzero(mask)
inside = mask[Q["title_rows"][judge]]                 # inside: the title's own paper passes the filter
truth = exact.exact_top(titles, vectors, allowed=allowed)[1]
print(f"papers_that_pass: {len(allowed):,}")
print(f"inside_titles: {inside.sum()}")
print(f"outside_titles: {(~inside).sum()}")
built = gate.build_designs(vectors)
for name in gate.DESIGNS:
    rows = gate.search(name, built[name], titles, vectors, mask=mask)
    recall, short = filters.recall_at_ten(vectors, titles, rows, truth, len(allowed))
    print(f"{name}_recall_inside: {recall[inside].mean():.3f}")
    print(f"{name}_recall_outside: {recall[~inside].mean():.3f}")
    print(f"{name}_short_answers: {short}")
