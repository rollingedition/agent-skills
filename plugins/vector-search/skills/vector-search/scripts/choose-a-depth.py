"""The rescoring depth for one-bit codes, chosen on the tuning half and judged on the judging half: the smallest depth in the
sweep 10, 20, 50, 100 and 200 whose recall at ten on the even abstract queries reaches 0.97. The odd queries, abstracts and
titles, then give the judged recall that the choice is reported with."""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import binary, codes, exact, store

TARGET = 0.97
DEPTHS = (10, 20, 50, 100, 200)
queries = store.load_queries()
vectors, titles, own_rows, abstracts = store.load_vectors(), queries["titles"], queries["title_rows"], queries["abstracts"]
tuning, judging = store.tune_judge(len(abstracts))   # even and odd query numbers, the same for both sets
index = binary.faiss_rabitq(vectors, nb_bits=1, qb=4)
abstract_tenth = exact.exact_top(abstracts, vectors)[1][:, 9]
title_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(query_set, tenth, rows, half):
    """Recall at ten on one half of a query set, where rows holds the papers each query returned, first ten used."""
    scores = exact.returned_scores(query_set[half], vectors, rows[half, :10])
    return exact.score_recall(scores, tenth[half], 10).mean()


abstract_rows = codes.rescore_depths(abstracts, vectors, index.search(abstracts, 200)[1], DEPTHS)
title_rows = codes.rescore_depths(titles, vectors, index.search(titles, 200)[1], DEPTHS)
tuning_recall = {depth: recall(abstracts, abstract_tenth, abstract_rows[depth][0], tuning) for depth in DEPTHS}
for depth in DEPTHS:
    print(f"tuning_abstracts_depth_{depth}: {tuning_recall[depth]:.3f}")
chosen = next(depth for depth in DEPTHS if tuning_recall[depth] >= TARGET)   # the smallest depth that reaches the target
print("chosen_depth:", chosen)

print("judged_recall_abstracts:", f"{recall(abstracts, abstract_tenth, abstract_rows[chosen][0], judging):.3f}")
print("judged_recall_titles:", f"{recall(titles, title_tenth, title_rows[chosen][0], judging):.3f}")
print("judged_titles_found:", f"{int(exact.titles_found(title_rows[chosen][0][judging, :10], own_rows[judging]).sum()):,}")
