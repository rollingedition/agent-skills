"""How many lists to build: 158, 316 and 1,265, compared first at one nprobe and then at the recall each has to reach. The
point rests on the work at the smallest nprobe that reaches the target on the tuning abstracts, for each count."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store

TARGET = 0.97                                        # the recall that each count must reach on the tuning abstracts

vectors, queries = store.load_vectors(), store.load_queries()
tuning, judging = store.tune_judge(len(queries["abstracts"]))
# Exact search's tenth score for each query: a returned paper that scores at least this much is a hit.
tenth = {name: exact.exact_top(queries[name], vectors)[1][:, 9] for name in ("titles", "abstracts")}


def search(index, name, nprobe):
    """The rows that faiss returns for one query set at one nprobe, and the recall of each query."""
    index.nprobe = nprobe
    rows = index.search(queries[name], 10)[1]
    return rows, exact.score_recall(exact.returned_scores(queries[name], vectors, rows), tenth[name], 10)


for lists in (158, 316, 1265):                       # half the square root of 100,000, the root itself, and four times it
    centres = ivf.kmeans(vectors, lists)
    assigned = ivf.assign(vectors, centres)
    sizes = np.bincount(assigned, minlength=lists)
    index = ivf.faiss_ivf(vectors, centres, assigned)
    # Open one more list at a time until the tuning half of the abstracts reaches the target.
    needed = next(n for n in range(1, lists + 1) if search(index, "abstracts", n)[1][tuning].mean() >= TARGET)
    rows, titles = search(index, "titles", needed)
    print(f"lists_{lists}_nprobe_16_recall_abstracts: {search(index, 'abstracts', 16)[1].mean():.3f}")
    print(f"lists_{lists}_at_target_nprobe:", needed)
    print(f"lists_{lists}_at_target_judged_recall_abstracts: {search(index, 'abstracts', needed)[1][judging].mean():.3f}")
    print(f"lists_{lists}_at_target_recall_titles: {titles.mean():.3f}")
    print(f"lists_{lists}_at_target_titles_found:", f"{int(exact.titles_found(rows, queries['title_rows']).sum()):,}")
    for label, nprobe in (("nprobe_16", 16), ("at_target", needed)):
        work = ivf.probe_work(queries["abstracts"], centres, sizes, nprobe).mean()     # the centres are counted too
        print(f"lists_{lists}_{label}_work_abstracts: {work:,.0f}")
