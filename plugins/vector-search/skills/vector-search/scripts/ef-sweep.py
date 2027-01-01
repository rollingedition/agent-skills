"""faiss's graph at five search widths, over all 2,000 title queries and all 2,000 abstract queries. The width is
chosen on the tuning half of the abstracts: the smallest width whose recall reaches 0.97 there. The chosen width is then
judged on the judging half of the abstracts. The prose's point rests on what each fourfold step in width wins and
costs, on the chosen width and its judged recall, and on the bytes that the links take."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss

from lib import store
from lib.exact import exact_top, score_recall, titles_found
from lib.graph import faiss_hnsw

TARGET = 0.97                                        # the recall the tuning half must reach
WIDTHS = (16, 32, 64, 128, 256)                      # efSearch: papers kept while a search walks the graph

vectors = store.load_vectors()
query_sets = store.load_queries()
titles, abstracts, own_rows = query_sets["titles"], query_sets["abstracts"], query_sets["title_rows"]
tuning, judging = store.tune_judge(len(abstracts))   # the even and the odd query numbers
title_tenth = exact_top(titles, vectors, k=10)[1][:, 9]          # each title's tenth exact score
abstract_tenth = exact_top(abstracts, vectors, k=10)[1][:, 9]   # each abstract's tenth exact score

index = faiss_hnsw(vectors, 16, 80)                  # M 16 and efConstruction 80, the book's own choice

recall_tuning, found, work = {}, {}, {}
for width in WIDTHS:
    index.hnsw.efSearch = width
    faiss.cvar.hnsw_stats.reset()                    # faiss counts every query-to-paper comparison a search makes
    title_found_scores, title_rows = index.search(titles, 10)
    work[width] = round(faiss.cvar.hnsw_stats.ndis / len(titles))
    abstract_found_scores, _ = index.search(abstracts, 10)
    recall_titles = score_recall(title_found_scores, title_tenth, 10).mean()
    recall_abstracts = score_recall(abstract_found_scores, abstract_tenth, 10).mean()
    recall_tuning[width] = score_recall(abstract_found_scores[tuning], abstract_tenth[tuning], 10).mean()
    print(f"efSearch_{width}_recall_titles: {recall_titles:.3f}")
    print(f"efSearch_{width}_recall_abstracts: {recall_abstracts:.3f}")
    print(f"efSearch_{width}_tuning_recall_abstracts: {recall_tuning[width]:.3f}")
    print(f"efSearch_{width}_work_titles: {work[width]:,}")
    found[width] = int(titles_found(title_rows, own_rows).sum())
    print(f"efSearch_{width}_titles_found: {found[width]:,}")

for narrow, wide in ((16, 64), (64, 256)):           # two steps, each to four times the width
    print(f"from_{narrow}_to_{wide}_titles_won: {found[wide] - found[narrow]:,}")
    print(f"from_{narrow}_to_{wide}_work_added: {work[wide] - work[narrow]:,}")

chosen = min(width for width in WIDTHS if recall_tuning[width] >= TARGET)   # the choice uses the tuning half only
index.hnsw.efSearch = chosen
judged_scores, _ = index.search(abstracts[judging], 10)                    # the judging half reports it
print("chosen_ef_search:", chosen)
print(f"judging_recall_abstracts: {score_recall(judged_scores, abstract_tenth[judging], 10).mean():.3f}")

# The saved graph is the vectors and the links, so what it holds beyond the vectors' own bytes is what the links cost.
print("link_bytes_per_paper:", round((faiss.serialize_index(index).nbytes - vectors.nbytes) / len(vectors)))
