"""How many lists to open: faiss's inverted file on the 316 centres at nprobe 1 to 64. The point rests on the setting
picked on the tuning abstracts, and on what that setting then scores on the judging half of each set."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store
from lib.figures import ACCENT, INK, new_figure, save

TARGET = 0.97                                        # the recall that the pick must reach on the tuning abstracts
NPROBES = (1, 2, 4, 8, 16, 32, 64)

vectors, queries = store.load_vectors(), store.load_queries()
centres = ivf.kmeans(vectors, 316)
assigned = ivf.assign(vectors, centres)
sizes = np.bincount(assigned, minlength=len(centres))
index = ivf.faiss_ivf(vectors, centres, assigned)

recall, work = {}, {}
for name in ("titles", "abstracts"):
    tenth = exact.exact_top(queries[name], vectors)[1][:, 9]       # exact search's tenth score; at or above it is a hit
    for nprobe in NPROBES:
        index.nprobe = nprobe
        rows = index.search(queries[name], 10)[1]
        recall[name, nprobe] = exact.score_recall(exact.returned_scores(queries[name], vectors, rows), tenth, 10)
        work[name, nprobe] = ivf.probe_work(queries[name], centres, sizes, nprobe).mean()   # centres counted too
        print(f"recall_{name}_nprobe_{nprobe}: {recall[name, nprobe].mean():.3f}")
        print(f"work_{name}_nprobe_{nprobe}: {work[name, nprobe]:,.0f}")
        if name == "titles":
            print(f"titles_found_nprobe_{nprobe}:", f"{int(exact.titles_found(rows, queries['title_rows']).sum()):,}")

# The pick reads the tuning half (even positions) of the abstracts and nothing else.
tuning, judging = store.tune_judge(len(queries["abstracts"]))
chosen = min(nprobe for nprobe in NPROBES if recall["abstracts", nprobe][tuning].mean() >= TARGET)
print("chosen_nprobe:", chosen)
for nprobe in (chosen // 2, chosen):                 # the sweep doubles, so half the pick is the setting just below it
    print(f"tuning_recall_abstracts_nprobe_{nprobe}: {recall['abstracts', nprobe][tuning].mean():.3f}")
for name in ("abstracts", "titles"):
    print(f"judged_recall_{name}: {recall[name, chosen][judging].mean():.3f}")

# Work grows by nearly a factor of two at each step, so its axis is logarithmic. Each line is named beside its nprobe 4
# point, on the side away from the other line.
fig, ax = new_figure()
for name, colour, side, offset in (("titles", ACCENT, "left", (8, -10)), ("abstracts", INK, "right", (-8, 4))):
    ax.plot([work[name, n] for n in NPROBES], [recall[name, n].mean() for n in NPROBES], marker="o", color=colour)
    ax.annotate(name, (work[name, 4], recall[name, 4].mean()), xytext=offset, textcoords="offset points", ha=side,
                color=colour)
ax.set(xscale="log", xlabel="work per query, vectors compared (log scale)", ylabel="recall at ten")
save(fig, "probe-sweep")
