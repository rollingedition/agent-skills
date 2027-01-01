"""The codes, tuned by the same rule on the same halves. The setting is the rescoring depth, and the sweep starts at 20,
because ten rescored candidates are the same ten papers. The codes' own ten are printed first, with no rescoring. For
codes inside clusters the setting is nprobe, at the depth that the codes alone were given."""
import lib                                            # fixes threads and seeds before any numerical library loads

from lib import codes, gate, store

DESIGNS = ("sq8", "rabitq", "sq8_in_lists")
vectors = store.load_vectors()
Q = store.load_queries()
sets = {"titles": Q["titles"], "abstracts": Q["abstracts"]}
tune, judge = store.tune_judge(len(Q["titles"]))
truth = {n: gate.truth_scores(q[tune], vectors) for n, q in sets.items()}
judging = {n: q[judge] for n, q in sets.items()}
judging_truth = {n: gate.truth_scores(q, vectors) for n, q in judging.items()}
built = gate.build_designs(vectors, DESIGNS)

lo, span, one_byte = built["sq8"]
for n, queries in sets.items():
    alone = codes.sq8_candidates(queries[tune], one_byte, lo, span, 10)          # the first ten by code score
    print(f"sq8_alone_tuning_{n}: {gate.recall(alone, vectors, queries[tune], truth[n]).mean():.3f}")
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
