"""Each design at the setting that tuning chose, on the judging half: what it finds, what it compares for each query, and
what it holds besides the full vectors. Comparisons are averaged over each query set apart."""
import lib                                            # fixes threads and seeds before any numerical library loads

from lib import exact, gate, store

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
sets = {"titles": Q["titles"][judge], "abstracts": Q["abstracts"][judge]}
own = Q["title_rows"][judge]
truth = {n: gate.truth_scores(q, vectors) for n, q in sets.items()}
built = gate.build_designs(vectors)
print(f"full_vectors_mb: {len(vectors) * gate.FULL_BYTES / 1e6:.1f}")

for name in gate.DESIGNS:
    rows = {n: gate.search(name, built[name], q, vectors) for n, q in sets.items()}
    print(f"{name}_titles_found_of_1000: {exact.titles_found(rows['titles'], own).sum()}")
    for n, queries in sets.items():
        print(f"{name}_recall_{n}: {gate.recall(rows[n], vectors, queries, truth[n]).mean():.3f}")
        compared = gate.work(name, built[name], queries)
        print(f"{name}_work_{n}: {compared.mean():,.0f}")
    size = gate.index_bytes(name, built[name], vectors)
    print(f"{name}_index_bytes: {size}")
    print(f"{name}_index_mb: {size / 1e6:.1f}")
print(f"sq8_vectors_rescored: {gate.PICKED['sq8_depth']}")
print(f"rabitq_vectors_rescored: {gate.PICKED['rabitq_depth']}")
print(f"clusters_316_largest_list: {built['clusters_316'][1].max()}")
print(f"clusters_316_costliest_abstract: {gate.work('clusters_316', built['clusters_316'], sets['abstracts']).max():,}")
print(f"graph_digest: {gate.digest(built['graph'])}")
print(f"graph_papers_no_way_in: {gate.papers_no_way_in(built['graph'])}")
