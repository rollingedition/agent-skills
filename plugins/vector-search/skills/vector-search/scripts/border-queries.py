"""Which queries lose the most at a border between clusters, and one title whose paper is filed just past the lists that a
search opens. The point rests on recall by gap at nprobe 1, and on how far off the unopened papers are filed."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store

papers, vectors, queries = store.load_papers(), store.load_vectors(), store.load_queries()
titles, own_rows, abstracts = queries["titles"], queries["title_rows"], queries["abstracts"]

centres = ivf.kmeans(vectors, 316)
assigned = ivf.assign(vectors, centres)
lists = ivf.inverted_lists(assigned, len(centres))
sizes = np.bincount(assigned, minlength=len(centres))

# The gap: each abstract's best centre score minus its second best. A small gap means the query is near the border.
cs = np.sort(abstracts @ centres.T, axis=1)[:, ::-1]
gap = cs[:, 0] - cs[:, 1]
n = len(abstracts)
by_gap = np.argsort(gap, kind="stable")              # closest to the border first
groups = (("closest_tenth", by_gap[: n // 10]), ("10_to_50", by_gap[n // 10 : n // 2]),
          ("50_to_90", by_gap[n // 2 : 9 * n // 10]), ("furthest_tenth", by_gap[9 * n // 10 :]))

truth_rows, truth_scores = exact.exact_top(abstracts, vectors, k=10)
rows, scores, _ = ivf.ivf_search(abstracts, vectors, centres, lists, 1)      # one list opened per query
recall = exact.score_recall(scores, truth_scores[:, 9], 10)
for label, members in groups:
    print(f"gap_{label}_recall_abstracts:", f"{recall[members].mean():.3f}")

# A title whose own paper exact search ranks first, and whose list is not among the 16 nearest centres. The centres
# are ranked for each title the same way the search ranks them: by score, ties to the first centre.
truth_titles, _ = exact.exact_top(titles, vectors, k=10)
first = truth_titles[:, 0] == own_rows
order = np.argsort(-(titles @ centres.T), axis=1, kind="stable")
rank = np.argmax(order == assigned[own_rows][:, None], axis=1)   # 0 for the nearest centre, 16 for the 17th
unopened = first & (rank >= 16)
print("titles_like_it:", int(unopened.sum()))
places = np.sort(rank[unopened]) + 1                 # from 0-based ranks to places: the 17th nearest list is place 17
print("in_the_17th_list:", int((places == 17).sum()))
print("middle_place:", int(places[len(places) // 2]))
print("furthest_place:", int(places[-1]))

query = min(np.flatnonzero(unopened), key=lambda q: own_rows[q])  # the first such title by its row
paper = own_rows[query]
print("first_unopened:", papers.id.iloc[paper], f"[{papers.group.iloc[paper]}]", papers.title.iloc[paper])
print("list_rank_of_its_paper:", int(rank[query]) + 1)
title = titles[query:query + 1]                      # a slice of one row, because probe_work takes a batch of queries
at_16, at_17 = (int(ivf.probe_work(title, centres, sizes, nprobe)[0]) for nprobe in (16, 17))
print("comparisons_at_nprobe_16:", at_16)
print("comparisons_to_reach_it:", at_17)
print("comparisons_for_one_more_list:", at_17 - at_16)
