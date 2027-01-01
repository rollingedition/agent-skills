"""What does a moving window of papers do to a graph that is updated and never rebuilt? The window holds 20,000 papers, and
each of four turns removes its oldest 5,000 and adds 5,000 new ones. The result is set beside a fresh build of the same
papers, and beside a control: the same papers reached by adding all the new ones first, so that no slot is reused and
every removed paper is left in place.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.figures import save
from lib.filters import flat_index
from lib.lifecycle import beside, draw_churn, graph_points, nearest_point, report, turnover, usearch_build

WINDOW, STEP, TURNS, WIDTH = 20_000, 5_000, 4, 64    # WIDTH is usearch's default search width
END = TURNS * STEP                                   # the last window is rows END to END + WINDOW - 1
vectors = store.load_vectors()
titles = store.load_queries()["titles"]


def points(index, widths, start):
    """Recall and work at each width, over the window that starts at this row, and how many older papers came back."""
    tenth = flat_index(vectors[start:start + WINDOW]).search(titles, 10)[0][:, 9]
    return graph_points(index, widths, titles, vectors, tenth, np.arange(start))


graph = usearch_build(vectors, np.arange(WINDOW))
control = graph.copy()
turns = [points(graph, [WIDTH], 0)[0][WIDTH]]
for start in range(STEP, END + 1, STEP):
    turnover(graph, vectors, np.arange(start - STEP, start), np.arange(start + WINDOW - STEP, start + WINDOW))
    turns.append(points(graph, [WIDTH], start)[0][WIDTH])
for turn, point in enumerate(turns):
    report(f"turn_{turn}", point)
    if turn:
        print(f"turn_{turn}_recall_fall_titles: {turns[0][0] - point[0]:.3f}")

control.add(np.arange(WINDOW, END + WINDOW, dtype=np.uint64), vectors[WINDOW:END + WINDOW], threads=1, log=False)
control.remove(np.arange(END, dtype=np.uint64))      # the same 20,000 papers remain, and nothing is added afterwards
new = usearch_build(vectors, np.arange(END, END + WINDOW))
print(f"fresh_slots: {new.stats.nodes:,}")
fresh = points(new, [WIDTH], END)[0][WIDTH]
for name, index, widths in (("in_place", control, range(48, 65, 8)), ("churned", graph, range(112, 137, 8))):
    print(f"{name}_slots: {index.stats.nodes:,}")
    swept, returned = points(index, widths, END)
    if index is control:                             # the churned graph at width 64 is turn 4, printed above
        report("in_place_64", swept[WIDTH])
    beside(name, fresh, swept)
    print(f"{name}_removed_returned: {returned:,}")
print(f"churned_extra_work: {nearest_point(swept, fresh[0])[2] - fresh[1]:.0f}")       # swept is the churned graph's here
print(f"churned_work_rise_percent: {100 * (turns[-1][1] / turns[0][1] - 1):.0f}")

save(draw_churn(list(range(TURNS + 1)), *zip(*turns), *fresh), "churn-recall-and-work")
