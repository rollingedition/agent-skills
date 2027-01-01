"""Do cluster centres learned from one field still serve the collection once other fields join? The old centres are learned
from the computer-science papers alone, the fresh ones from all 100,000, and every paper is filed under each. For math
titles and for computer-science titles, the old centres' work is set beside the fresh ones' at the nearest recall.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.filters import flat_index
from lib.graph import ivf_point
from lib.ivf import assign, faiss_ivf, kmeans
from lib.lifecycle import beside, report

LISTS = 316
NPROBES = (6, 7, 8, 12, 14, 16, 20, 22, 24, 32)      # close enough together to pair settings at nearly equal recall
vectors = store.load_vectors()
queries = store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]
groups = store.load_papers().group.values
tenth = flat_index(vectors).search(titles, 10)[0][:, 9]    # exact: the score of each title's true tenth paper

indexes = {}
for name, learned_from in (("old", vectors[groups == "cs"]), ("fresh", vectors)):
    centres = kmeans(learned_from, LISTS)
    assigned = assign(vectors, centres)              # every paper is filed, whichever papers the centres came from
    sizes = np.bincount(assigned, minlength=LISTS)
    math = np.sort(np.bincount(assigned[groups == "math"], minlength=LISTS))[::-1]
    print(f"{name}_largest_list: {sizes.max():,}")
    print(f"{name}_lists_holding_half_of_math: {np.searchsorted(np.cumsum(math), math.sum() / 2) + 1:,}")
    indexes[name] = faiss_ivf(vectors, centres, assigned), centres, sizes

for group in ("math", "cs"):
    asked = groups[own_rows] == group                # the titles whose own paper is in this field
    print(f"{group}_titles: {asked.sum():,}")
    old, fresh = ({n: ivf_point(*index, titles[asked], tenth[asked], n) for n in NPROBES} for index in indexes.values())
    if group == "math":
        report("math_old_nprobe_8", old[8])          # the same nprobe on each side, which isn't the same recall
        report("math_fresh_nprobe_8", fresh[8])
    for nprobe in (16, 32) if group == "math" else (16,):
        beside(f"{group}_{nprobe}", fresh[nprobe], old)
