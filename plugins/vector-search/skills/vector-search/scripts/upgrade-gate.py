"""Two changes from the graph that the university runs, through a gate of three clauses: clusters at nprobe 24, which was
the plan, and at 32, which tuning chose. Every clause compares the two designs question by question on the judging half,
and the titles that changed hands are counted in both directions."""
import lib                                            # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import figures, gate, store

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
sets = {"titles": Q["titles"][judge], "abstracts": Q["abstracts"][judge]}
own = Q["title_rows"][judge]
truth = {n: gate.truth_scores(q, vectors) for n, q in sets.items()}
built = gate.build_designs(vectors, ("graph", "clusters_316"))


def measure(design, setting):
    """One value for each question and each clause."""
    rows = {n: gate.search(design, built[design], q, vectors, setting=setting) for n, q in sets.items()}
    return gate.clauses(rows, vectors, sets, own, truth)


old, panels = measure("graph", 64), []
print(f"graph_titles_found: {old['titles_found'].sum()}")
for nprobe in (24, 32):
    new = measure("clusters_316", nprobe)
    intervals = {clause: gate.paired_interval(old[clause], new[clause]) for clause in gate.MARGIN}
    lost, gained = gate.found_changes(old["titles_found"], new["titles_found"])
    print(f"nprobe_{nprobe}_titles_found: {new['titles_found'].sum()}")
    print(f"nprobe_{nprobe}_lost: {lost}")
    print(f"nprobe_{nprobe}_gained: {gained}")
    for clause, bounds in intervals.items():
        for part, value in zip(("mean", "low", "high"), bounds):
            print(f"nprobe_{nprobe}_{clause}_{part}: {value:+.4f}")
    print(f"nprobe_{nprobe}_failed_clauses: {', '.join(gate.verdict(intervals)[1]) or 'none'}")
    panels.append((f"graph at width 64 to clusters at nprobe {nprobe}", intervals))
    if nprobe == 24:                                  # the first title by row that only the graph finds
        first = np.flatnonzero(old["titles_found"] & ~new["titles_found"])[0]
        print(f"first_lost_title: {store.load_papers().title[own[first]]}")
figures.save(gate.gate_figure(panels, "the graph at width 64"), "upgrade-gate")
