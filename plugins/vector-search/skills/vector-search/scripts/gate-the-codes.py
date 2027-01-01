"""The codes through the same gate, from two starting points: the university's graph and exact search. Only the old design
differs between the two halves of the output, and with it what a reader stands to lose."""
import lib                                            # fixes threads and seeds before any numerical library loads

from lib import gate, store

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
sets = {"titles": Q["titles"][judge], "abstracts": Q["abstracts"][judge]}
own = Q["title_rows"][judge]
truth = {n: gate.truth_scores(q, vectors) for n, q in sets.items()}
built = gate.build_designs(vectors, ("graph", "sq8", "rabitq"))


def measure(design, setting=None):
    """One value for each question and each clause."""
    rows = {n: gate.search(design, built[design], q, vectors, setting=setting) for n, q in sets.items()}
    return gate.clauses(rows, vectors, sets, own, truth)


before = {"graph": measure("graph", 64), "exact": measure("exact")}
after = {"one_byte_20": measure("sq8", 20), "one_bit_100": measure("rabitq", 100), "one_bit_200": measure("rabitq", 200)}
for start, old in before.items():
    for change, new in after.items():
        label = f"{start}_to_{change}"
        intervals = {clause: gate.paired_interval(old[clause], new[clause]) for clause in gate.MARGIN}
        for clause, (mean, low, _) in intervals.items():
            print(f"{label}_{clause}_mean: {mean:+.4f}")
            print(f"{label}_{clause}_low: {low:+.4f}")
        lost, gained = gate.found_changes(old["titles_found"], new["titles_found"])
        print(f"{label}_lost: {lost}")
        print(f"{label}_gained: {gained}")
        print(f"{label}_failed_clauses: {', '.join(gate.verdict(intervals)[1]) or 'none'}")
changed = sum(int((before["exact"][c] != after["one_byte_20"][c]).sum()) for c in gate.MARGIN)
print(f"questions_changed_exact_to_one_byte_20: {changed}")
