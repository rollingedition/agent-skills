"""What happens when codebooks are trained again and the papers keep their old codes. A code is a list of entry numbers, so
it means something only with the codebooks that made it. The first pair of recalls is the accident: no error is raised, and
the answers are gone. Before the retraining, recall is as rescore-depth prints it. A fingerprint kept beside the codes is what notices."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import codes, exact, store

DEPTHS = (10, 200)                                   # the codes' own ten, and the deepest list of rescore-depth

vectors, queries = store.load_vectors(), store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]
tenth = exact.exact_top(titles, vectors)[1][:, 9]


def train(seed):
    """Codebooks from 10,000 papers drawn with this seed, as in product-codes-by-hand, which uses seed 0."""
    sample = vectors[np.random.default_rng(seed).choice(len(vectors), 10_000, replace=False)]
    return codes.pq_train(sample, 48, seed=seed)


old_books, new_books = train(0), train(1)
old_codes = codes.pq_encode(vectors, old_books)
made_with = codes.fingerprint(old_books)             # recorded beside the codes when they are made
new_codes = codes.pq_encode(vectors, new_books)      # every paper encoded again, from its full vector

for label, books, stored in (("only_codebooks_replaced", new_books, old_codes),
                             ("codebooks_and_codes_replaced", new_books, new_codes)):
    rescored = codes.rescore_depths(titles, vectors, codes.pq_candidates(titles, books, stored, 200), DEPTHS)
    for depth, (rows, scores) in rescored.items():
        print(f"{label}_depth_{depth}_recall_titles:", f"{exact.score_recall(scores[:, :10], tenth, 10).mean():.3f}")
    print(f"{label}_depth_200_titles_found:", int(exact.titles_found(rows[:, :10], own_rows).sum()))

print("old_codes_match_old_codebooks:", "yes" if codes.fingerprint(old_books) == made_with else "no")
print("old_codes_match_new_codebooks:", "yes" if codes.fingerprint(new_books) == made_with else "no")
