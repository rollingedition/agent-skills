"""Why a code keeps a title's own paper and loses its neighbours, and how deep a rescoring must go to bring them back. The
first lines set the gaps between true scores beside the spread of the code's error: a gap well above the spread survives it.
The rest is recall at ten by depth. Depth 10 rescores the codes' own ten and adds none, so its recall is the code's own."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import codes, exact, figures, store

DEPTHS = (10, 20, 50, 100, 200)

vectors, queries = store.load_vectors(), store.load_queries()
lowest, span = codes.sq8_range(vectors)
one_byte = codes.sq8_encode(vectors, lowest, span)
sample = vectors[np.random.default_rng(0).choice(len(vectors), 10_000, replace=False)]   # as in product-codes-by-hand
books = codes.pq_train(sample, 48)                    # 48 parts
product = codes.pq_encode(vectors, books)

recalls = {}
for name in ("titles", "abstracts"):                  # titles first, with titles found beside them
    batch = queries[name]
    true_rows, true_scores = exact.exact_top(batch, vectors, k=100)
    truth = true_scores[:, 9]                         # the tenth score, which a paper must reach to count as a hit
    for place, other in ((1, 2), (10, 11), (10, 100)):    # how far one place leads another, for the median query
        lead = np.median(true_scores[:, place - 1] - true_scores[:, other - 1])
        print(f"place_{place}_leads_{other}_{name}_thousands:", f"{lead / 1000:.0f}")
    error = codes.pq_estimates(batch, books, product, true_rows) - true_scores
    print(f"product_error_spread_{name}_thousands:", f"{np.median(error.std(axis=1)) / 1000:.0f}")   # within one query
    ranked = {"one_byte": (codes.sq8_candidates(batch, one_byte, lowest, span, 20), (10, 20)),
              "product": (codes.pq_candidates(batch, books, product, 200), DEPTHS)}
    for place in (1, 10):                             # is the paper at this true place among the product codes' own ten?
        kept = exact.titles_found(ranked["product"][0][:, :10], true_rows[:, place - 1]).mean()
        print(f"product_keeps_place_{place}_{name}_percent:", f"{100 * kept:.0f}")
    for label, (candidates, depths) in ranked.items():
        for depth, (rows, scores) in codes.rescore_depths(batch, vectors, candidates, depths).items():
            recalls[(label, name, depth)] = exact.score_recall(scores[:, :10], truth, 10).mean()
            print(f"{label}_depth_{depth}_recall_{name}:", f"{recalls[(label, name, depth)]:.3f}")
            if name == "titles":
                print(f"{label}_depth_{depth}_titles_found:", f"{int(exact.titles_found(rows[:, :10], queries['title_rows']).sum()):,}")

fig, ax = figures.new_figure()
for label, depths, colour in (("product", DEPTHS, figures.ACCENT), ("one_byte", DEPTHS[:2], figures.INK)):
    ax.plot(depths, [recalls[(label, "titles", depth)] for depth in depths], marker="o", color=colour)
ax.set(xscale="log", ylim=(0, 1.1), xlabel="papers rescored with the full vectors, per query", ylabel="recall at ten, titles")
ax.minorticks_off()
ax.set_xticks(DEPTHS, [str(depth) for depth in DEPTHS])
ax.text(20, 1.05, "one-byte codes", ha="left", va="bottom", color=figures.INK)
ax.text(200, 0.80, "product codes", ha="right", va="top", color=figures.ACCENT)
figures.save(fig, "recall-against-rescoring-depth")
