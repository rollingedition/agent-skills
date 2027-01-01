"""One search of the inverted file worked by hand, for a title about modular curves, with one list opened and then 16. The
point rests on its comparisons and on how many of its true ten come back; faiss then repeats the search on every abstract."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store

QUERY = 1437                                         # a math title whose true ten are spread over several lists

papers, vectors, queries = store.load_papers(), store.load_vectors(), store.load_queries()
title, own_row, abstracts = queries["titles"][QUERY], queries["title_rows"][QUERY], queries["abstracts"]
computer_science = papers.group.to_numpy() == "cs"
print("title:", f"[{papers.group.iloc[own_row]}]", papers.title.iloc[own_row])
print("computer_science_papers:", f"{int(computer_science.sum()):,}")

centres = ivf.kmeans(vectors, 316)
assigned = ivf.assign(vectors, centres)
lists = ivf.inverted_lists(assigned, len(centres))   # for each centre, the rows of the papers filed under it

true_ten = exact.exact_top(title[None], vectors)[0][0]          # [None] makes a batch of one; [0][0] is its row numbers
print("lists_holding_its_true_ten:", len(np.unique(assigned[true_ten])))
nearest = np.argsort(-(centres @ title), kind="stable")         # step 1: score every centre; a tie goes to the first
for nprobe in (1, 16):
    opened = np.concatenate([lists[c] for c in nearest[:nprobe]])     # step 2: open the lists of the nearest centres
    scores = vectors[opened] @ title                                  # step 3: score every paper on those lists
    first_ten = opened[np.lexsort((opened, -scores))[:10]]            # best score first; the lower row wins a tie
    print(f"papers_on_lists_nprobe_{nprobe}:", f"{len(opened):,}")
    print(f"work_nprobe_{nprobe}:", f"{len(centres) + len(opened):,}")
    print(f"true_ten_found_nprobe_{nprobe}:", f"{len(np.intersect1d(first_ten, true_ten)):,}")
print("computer_science_compared_nprobe_16:", int(computer_science[opened].sum()))

# The same three steps for every abstract, in lib. Recall is against the tenth score of exact search, column 9.
rows, scores, work = ivf.ivf_search(abstracts, vectors, centres, lists, 16)
tenth = exact.exact_top(abstracts, vectors)[1][:, 9]
print("recall_abstracts:", f"{exact.score_recall(scores, tenth, 10).mean():.3f}")
print("work_abstracts:", f"{round(work.mean()):,}")
print("work_cheapest_abstract:", f"{int(work.min()):,}")
print("work_costliest_abstract:", f"{int(work.max()):,}")

# faiss on the same centres and lists. It puts the larger row first on a tie, so its ten are sorted again by score, then
# by the lower row, before they are compared.
index = ivf.faiss_ivf(vectors, centres, assigned)
index.nprobe = 16
faiss_rows = index.search(abstracts, 10)[1]
order = np.lexsort((faiss_rows, -exact.returned_scores(abstracts, vectors, faiss_rows)), axis=1)
assert np.array_equal(np.take_along_axis(faiss_rows, order, 1), rows)
