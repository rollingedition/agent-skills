"""The clusters and the graph, tuned on the even-numbered queries and read on the odd-numbered. Each takes the smallest
setting whose recall reaches 0.97 on both query sets of the tuning half, and only that setting is read on the judging
half."""
import lib                                            # fixes threads and seeds before any numerical library loads

from lib import exact, gate, store

DESIGNS = ("clusters_316", "clusters_1265", "graph")
vectors = store.load_vectors()
Q = store.load_queries()
sets = {"titles": Q["titles"], "abstracts": Q["abstracts"]}
tune, judge = store.tune_judge(len(Q["titles"]))
truth = {n: gate.truth_scores(q[tune], vectors) for n, q in sets.items()}
judging = {n: q[judge] for n, q in sets.items()}
judging_truth = {n: gate.truth_scores(q, vectors) for n, q in judging.items()}
built = gate.build_designs(vectors, DESIGNS)

for name in DESIGNS:
    table = gate.tune_table(name, built[name], vectors, sets, tune, truth, gate.SWEEPS[name])
    for setting, titles, abstracts in table:
        print(f"{name}_{setting}_tuning_titles: {titles.mean():.3f}")
        print(f"{name}_{setting}_tuning_abstracts: {abstracts.mean():.3f}")
    pick = gate.smallest_setting(table)
    assert pick == gate.PICKED[gate.KNOB[name]], (name, pick)     # every later example searches at these settings
    print(f"pick_{name}: {pick}")
    for n, queries in judging.items():
        rows = gate.search(name, built[name], queries, vectors, setting=pick)
        print(f"judging_{name}_{n}: {gate.recall(rows, vectors, queries, judging_truth[n]).mean():.3f}")
