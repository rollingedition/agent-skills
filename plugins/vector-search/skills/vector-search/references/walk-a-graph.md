---
title: "Vector Search"
chapter: "Walk a graph to the nearest papers"
chapter_id: walk-a-graph
book: vector-search
edition: 2027.01.1
verified: 2027-01-01
edition_code: BVYM-T5AD
canonical: https://rollingedition.com/vector-search/walk-a-graph
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Walk a graph to the nearest papers,” chapter 4 of Vector Search, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/walk-a-graph. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Walk a graph to the nearest papers

By the end of this chapter you can walk a small graph of papers by hand, set how widely to search a large one, and list the papers that no width can reach.

One paper in the collection is called 2609.08639 [quant-ph] Causal-Class Hierarchies in Coherence-Constrained Channel Transformation. Exact search ranks it first for its own title. Chapter 3's [clusters](#inverted-file) file that paper in the 79th nearest list to the title, far past the 16 that the book opens, so a researcher who types that title doesn't get it. Opening enough lists to reach it takes 27,029 comparisons, more than a quarter of the work of comparing every paper.

The fault is in the borders: a list ends at one, though the papers on either side may be close together. A graph index has no lists. When it is built, each paper is linked to papers near it, and a search starts at one paper and follows the links toward the question. In return for that freedom, the graph brings a loss of its own. Some papers end up with no link leading to them, and no setting of the search brings those back.

The graph in this chapter is HNSW, from [the 2016 paper that introduced it](https://arxiv.org/abs/1603.09320). HNSW, short for hierarchical navigable small world, is a graph index built in layers. A search starts on a sparse top layer to get near the query quickly, and does its full walk on the bottom layer, which holds every vector. You'll walk a five-paper graph by hand, build a small HNSW graph a part at a time, and then measure the library's version on all 100,000 papers.

## Walk to a neighbour, one step at a time {#neighbour-graph}

A graph index is a vector index that links each vector to others near it. A search starts at one vector and follows the links towards the query, so it compares the query with only a small part of the collection. The toy below has five papers, A to E. It is made up for this section, so its scores are invented, but the rule it tests is the library's. Each paper has a score against one question, and a higher score means a nearer paper:

- A scores 1 and links to B and C.
- B scores 5 and links to A and D.
- C scores 4 and links to A and E.
- D scores 2 and links to B.
- E scores 7 and links to C and D.

E is the nearest paper to the question, and the only link into it comes from C.

Start the walk at A, the entry paper, and keep only one paper at a time. A **greedy walk** is a search of a graph index that always moves to the linked vector nearest the query, and stops when none is nearer. It makes few comparisons, and it can stop at a dead end short of the best answer. From A, this one scores B and C, and moves to B, the better of the two. B's links are A, which is already scored, and D, which scores 2. Nothing beats B, so the walk stops and returns B. E is never scored.

Now let the walk keep two papers. It starts at A and scores B and C. Both beat A, so A drops out and the two places hold B and C. It opens B first, meaning that it scores the papers that B links to. D scores 2, below C's 4, so D doesn't enter the list. Then it opens C. C's link to E scores 7, so E goes in and C leaves. Opening E leads to nothing new, and the walk returns E.

The second place is what let the walk leave B. B was a dead end, and C, the runner-up, was the way out. **Search width** is how many of the best vectors found so far a graph search keeps while it walks. A wider search opens more links, so it misses less and costs more. With more than one place, the walk is often called a best-first or beam search.

When should a walk stop? It stops when its list is full and the best paper that it hasn't opened scores below the worst one that it keeps. That is a bet that such a paper leads nowhere better, and the bet can lose. At width 1, C scored below B, so the walk stopped without opening C, and C was the way to E. A wider list has a lower worst score, so the walk opens more papers before it stops. That is why width finds more, and why it costs more.

The same thing happens on real papers.

Example `greedy-walk` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
"""A greedy walk over the first 5,000 papers, each linked to its 16 nearest, from paper 0 toward one abstract query.
The walk keeps the 16 best papers it has reached, opens the best one it hasn't opened yet, and stops when the best
unopened paper scores below the worst one kept. The same walk runs first at width 1. The prose's point rests on where
each walk stops, the scores the wide one takes, and how many of the true ten it returns."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top

papers = store.load_papers()
vectors = np.ascontiguousarray(store.load_vectors()[:5000])
query = store.load_queries()["abstracts"][0]

# Each paper links to its 16 nearest: the 16 best scores, ties to the lower row, and never to itself.
scores = vectors @ vectors.T
np.fill_diagonal(scores, -np.inf)
links = np.argsort(-scores, axis=1, kind="stable")[:, :16].tolist()


def walk(start, width):
    """The walk from start. Returns the papers it opened, in order, and every paper it reached with its score.

    A paper is reached once it is scored. Each step opens the best reached paper not yet opened and scores the new
    papers its links lead to. It stops when the best unopened paper scores below the worst of the width best reached."""
    reached, opened = {start: float(vectors[start] @ query)}, []
    while True:
        waiting = [p for p in reached if p not in opened]
        if not waiting:
            return opened, reached
        best = max(waiting, key=lambda p: (reached[p], -p))
        # The width-th best score reached is the worst one kept: sorted ascending, it sits width places from the end.
        if len(reached) >= width and reached[best] < sorted(reached.values())[-width]:
            return opened, reached
        opened.append(best)
        for p in links[best]:
            reached.setdefault(p, float(vectors[p] @ query))   # a paper's score is taken once, when first reached


true_ten = exact_top(query[None, :], vectors, k=10)[0][0].tolist()  # exact search over the same 5,000 papers

opened, reached = walk(0, 1)                         # width 1: only the best paper reached is kept
print("width_1_papers_opened:", len(opened))
print("width_1_in_true_ten:", "yes" if max(reached, key=reached.get) in true_ten else "no")

opened, reached = walk(0, 16)                        # search width 16: the 16 best papers reached are kept
answer = sorted(reached, key=lambda p: (-reached[p], p))[:10]      # the ten best the walk reached
print("papers_opened:", len(opened))
print("distances_taken:", len(reached))
print("never_scored:", f"{len(vectors) - len(reached):,}")
print("true_ten_found:", len(set(answer) & set(true_ten)))
for step, paper in enumerate(opened[:5], 1):         # the first five show the walk back out of a dead end
    print(f"step {step}: row {paper}, score {int(reached[paper])}")
# The missed paper's title is set in LaTeX, so this prints its id and group, not its title.
missed = next(paper for paper in true_ten if paper not in answer)
print("missed_true_rank:", true_ten.index(missed) + 1)
print("missed_paper:", papers.id.iloc[missed], f"[{papers.group.iloc[missed]}]")
```

Output:

```text
width_1_papers_opened: 2
width_1_in_true_ten: no
papers_opened: 21
distances_taken: 197
never_scored: 4,803
true_ten_found: 9
step 1: row 0, score 2573988
step 2: row 1380, score 2838747
step 3: row 1794, score 2721524
step 4: row 574, score 2933757
step 5: row 3979, score 3197875
missed_true_rank: 7
missed_paper: 2609.01561 [math]
```

This walk covers the first 5,000 papers, each linked to its 16 nearest. It starts at row 0, an arbitrary entry, and heads for the first abstract query. At width 1 it stops at the second paper that it opens, which isn't among the true ten. At width 16 it opens the same second paper, then falls back to a third with a lower score, and from there the scores climb past both.

By the time it stops, the wider walk has scored 197 papers and left 4,803 alone, and it returns 9 of the true ten. The one that it misses is ranked 7th by exact search, so the walk lost a paper from the middle of the list while finding others that score lower.

The book's own walk is `search_layer` in `lib/graph.py`. It uses heaps in place of the example's sorted lists, and two of its lines carry the rule:

```python
if len(kept) >= ef and -negative < kept[0][0]:
    break                                        # the best paper still to open scores below the worst one kept
if len(kept) < ef or s > kept[0][0]:             # a new paper is kept, and later opened, only if it beats the worst one
```

The hand-built graphs in the next section are searched with it. After that, the graphs and the searches are faiss's.

## Add two-way links and layers {#links-and-layers}

A [walk](#neighbour-graph) reaches a paper only along a link that leads to it, and linking each paper to its nearest doesn't make sure that there is one. Being among a paper's 16 nearest isn't mutual: a paper on the edge of its subject has 16 nearest papers like any other, and may be on nobody else's list. Of the first 5,000 papers, 85 are on no list at all, so no walk that starts elsewhere can find them.

Example `hnsw-by-hand` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.5.5 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
"""Ways of linking the first 5,000 papers, each searched at width 32 over 1,000 abstract queries. Links with no layers
are walked from paper 0: one-way to the 16 nearest, one-way to the 24 nearest, and two-way. Then the hand-built graph:
its bottom layer from paper 0, all of it from its own top paper, and the same build without the neighbour rule.
faiss's graph is last. The prose rests on each row's recall, work and links, and on the papers with no link in."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, score_recall
from lib.graph import build_hnsw, faiss_hnsw, search_hnsw_all, search_layer_all

WIDTH = 32
vectors = np.ascontiguousarray(store.load_vectors()[:5000])
queries = store.load_queries()["abstracts"][:1000]
tenth = exact_top(queries, vectors, k=10)[1][:, 9]   # each query's tenth exact score: the bar a paper must reach


def report(name, found, work, links=None):
    """Recall at ten on abstracts, and the work per query. A returned paper is a hit at the tenth exact score or more.
    Given links, also the mean links per paper and how many papers no link leads to: links[p] is what p links to."""
    recall = score_recall(np.einsum("qd,qkd->qk", queries, vectors[found]), tenth, 10).mean()
    print(f"{name}_recall_abstracts: {recall:.3f}\n{name}_work: {round(work / len(queries))}")
    if links is not None:
        lists = [links[paper] for paper in range(len(vectors))]
        print(f"{name}_mean_links: {np.mean([*map(len, lists)]):.1f}")
        print(f"{name}_no_link_in: {len(vectors) - len(set().union(*lists))}")


# One-way: each paper links to its 16 nearest, or to its 24 nearest, and nothing links back.
scores = vectors @ vectors.T
np.fill_diagonal(scores, -np.inf)                    # a paper is not its own neighbour
nearest = np.argsort(-scores, axis=1, kind="stable")[:, :24]
one_way = nearest[:, :16].tolist()
report("one_way_links", *search_layer_all(vectors, queries, 0, WIDTH, one_way), one_way)
report("one_way_24_links", *search_layer_all(vectors, queries, 0, WIDTH, nearest.tolist()))

# Two-way: every link is also made in reverse, so a paper that nothing pointed to gets a
# way in from every paper it points to.
two_way = [set(links) for links in one_way]
for paper, links in enumerate(one_way):
    for other in links:
        two_way[other].add(paper)
two_way = [sorted(links) for links in two_way]
report("two_way_links", *search_layer_all(vectors, queries, 0, WIDTH, two_way), two_way)

# The hand-built graph with the neighbour rule: its bottom layer from the fixed paper 0, then the whole of it.
layers, entry = build_hnsw(vectors, M=16, efc=80, rule=True)
report("bottom_layer_fixed_entry", *search_layer_all(vectors, queries, 0, WIDTH, layers[0]))
report("whole_hnsw_neighbour_rule", *search_hnsw_all(vectors, queries, layers, entry, WIDTH), layers[0])

# The same build with plain nearest links in place of the neighbour rule, in the same run.
plain, plain_entry = build_hnsw(vectors, M=16, efc=80, rule=False)
report("whole_hnsw_plain_nearest", *search_hnsw_all(vectors, queries, plain, plain_entry, WIDTH), plain[0])

# faiss's graph with the same M and efConstruction, at the same width, for comparison.
index = faiss_hnsw(vectors, 16, 80)
index.hnsw.efSearch = WIDTH
faiss.cvar.hnsw_stats.reset()                        # faiss counts every query-to-paper comparison
report("faiss_hnsw", index.search(queries, 10)[1], faiss.cvar.hnsw_stats.ndis)   # read after the search
```

Output:

```text
one_way_links_recall_abstracts: 0.941
one_way_links_work: 286
one_way_links_mean_links: 16.0
one_way_links_no_link_in: 85
one_way_24_links_recall_abstracts: 0.973
one_way_24_links_work: 363
two_way_links_recall_abstracts: 0.993
two_way_links_work: 477
two_way_links_mean_links: 23.6
two_way_links_no_link_in: 0
bottom_layer_fixed_entry_recall_abstracts: 0.989
bottom_layer_fixed_entry_work: 407
whole_hnsw_neighbour_rule_recall_abstracts: 0.989
whole_hnsw_neighbour_rule_work: 396
whole_hnsw_neighbour_rule_mean_links: 16.2
whole_hnsw_neighbour_rule_no_link_in: 0
whole_hnsw_plain_nearest_recall_abstracts: 0.986
whole_hnsw_plain_nearest_work: 392
whole_hnsw_plain_nearest_mean_links: 24.8
whole_hnsw_plain_nearest_no_link_in: 3
faiss_hnsw_recall_abstracts: 0.989
faiss_hnsw_work: 407
```

The repair is to make each link in both directions, so that a paper that nothing pointed to gets a way in from every paper it points to. With two-way links, every one of the 5,000 has a link in. Over 1,000 abstract queries at width 32, recall at ten rises from 0.941 to 0.993, for about two-thirds more [work](#inverted-file), the comparisons that each query takes.

Not all of that gain comes from the direction. Reversing the links also adds some, and a two-way paper holds 23.6 on average where a one-way paper holds 16. One-way links to the 24 nearest, about as many, reach 0.973. So the larger part of the gain is the extra links, and the rest is that they lead both ways.

HNSW then adds layers. Each paper draws a top layer at random, and most papers stay on the bottom one. A search begins on the top layer, keeps one best paper there, and moves down, so only the bottom layer gets the full walk. Because few papers sit on the upper layers, their links span longer distances, and a few comparisons bring the search close to the question before the wide walk begins. The [Primer's section on HNSW](https://rollingedition.com/primer-on-search-relevance/s/hnsw-recall-for-speed) draws the layers.

At this size the layers save little. Walking the bottom layer alone from row 0 takes 407 comparisons a query, and entering from the top takes 396, with the same recall. Layers give the walk a better start. They don't find papers that a walk along the bottom would lose.

The last part is the **neighbour rule**, which decides which links a paper gets. Suppose that a new paper may take two links, and has three candidates. P scores 9 with it, Q scores 8 and R scores 5. The two nearest are P and Q. But P and Q score 10 with each other, so they are nearer to each other than to the new paper, and a walk that reaches P finds Q without a second link. The rule therefore keeps a candidate only if it scores higher with the new paper than with every neighbour already kept. It takes P, passes over Q, and takes R, which scores only 2 with P and leads somewhere else. faiss applies the same rule in [its own build](https://raw.githubusercontent.com/facebookresearch/faiss/v1.16.1/faiss/impl/HNSW.cpp), and the HNSW paper reports that it helps most at high recall and on clustered data.

On these 5,000 papers the rule does as well with fewer links. A paper on its bottom layer holds 16.2 links on average, against 24.8 when each paper takes its plain nearest. Recall is 0.989 against 0.986, for nearly the same work. The difference in recall is small and comes from one build, so take the shorter lists as the result.

faiss's graph, built with the same settings, reaches the same recall as the hand-built one for nearly the same work: 407 comparisons a query, against 396. What you have built by hand is what the library runs.

Two settings fix a graph's shape when it is built. `M` sets how many links a paper may keep: at most M on each upper layer, and twice that on the bottom one. `efConstruction` is the width of the walk that looks for a new paper's candidates. The book's own graph uses M 16 and efConstruction 80. That is our choice, inside the range of 5 to 48 that [the HNSW paper](https://arxiv.org/pdf/1603.09320) calls reasonable for M. The [default graph](#find-a-title) of chapter 1 keeps faiss's settings, M 32 and efConstruction 40, so its figures differ from these.

## Widen the search and count what it wins {#search-width}

Once a graph is built, a search can still change one thing: the [width of its walk](#neighbour-graph), which faiss calls `efSearch`. Here the same graph of all 100,000 papers is searched at five widths, each double the last.

Example `ef-sweep` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.5.5 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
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
```

Output:

```text
efSearch_16_recall_titles: 0.868
efSearch_16_recall_abstracts: 0.893
efSearch_16_tuning_recall_abstracts: 0.895
efSearch_16_work_titles: 389
efSearch_16_titles_found: 1,845
efSearch_32_recall_titles: 0.926
efSearch_32_recall_abstracts: 0.956
efSearch_32_tuning_recall_abstracts: 0.957
efSearch_32_work_titles: 597
efSearch_32_titles_found: 1,908
efSearch_64_recall_titles: 0.964
efSearch_64_recall_abstracts: 0.986
efSearch_64_tuning_recall_abstracts: 0.986
efSearch_64_work_titles: 978
efSearch_64_titles_found: 1,946
efSearch_128_recall_titles: 0.983
efSearch_128_recall_abstracts: 0.995
efSearch_128_tuning_recall_abstracts: 0.996
efSearch_128_work_titles: 1,647
efSearch_128_titles_found: 1,964
efSearch_256_recall_titles: 0.993
efSearch_256_recall_abstracts: 0.999
efSearch_256_tuning_recall_abstracts: 0.999
efSearch_256_work_titles: 2,788
efSearch_256_titles_found: 1,976
from_16_to_64_titles_won: 101
from_16_to_64_work_added: 589
from_64_to_256_titles_won: 30
from_64_to_256_work_added: 1,810
chosen_ef_search: 64
judging_recall_abstracts: 0.986
link_bytes_per_paper: 144
```

Widening the search wins titles back, and each title costs more than the one before:

| Width | Titles found, of 2,000 | Recall, titles | Recall, abstracts | Comparisons per title |
| --- | --- | --- | --- | --- |
| 16 | 1,845 | 0.868 | 0.893 | 389 |
| 32 | 1,908 | 0.926 | 0.956 | 597 |
| 64 | 1,946 | 0.964 | 0.986 | 978 |
| 128 | 1,964 | 0.983 | 0.995 | 1,647 |
| 256 | 1,976 | 0.993 | 0.999 | 2,788 |

Going from width 16 to 64 wins 101 titles and adds 589 comparisons to every search. Going from 64 to 256, four times as wide again, wins 30 and adds 1,810. Every search pays for the wider walk, though only a few titles need it, and in the second step a title costs about ten times what it did in the first.

The width is picked in the same way as [chapter 3's lists](#nprobe-dial): the smallest setting on the sweep whose recall on the tuning half of the abstracts reaches 0.97. Width 32 falls short there, at 0.957, so the choice is 64. On the judging half, which took no part in the choice, it reaches 0.986.

On titles the same width stays under 0.97, as the table shows. The clusters fell short there too, because the target was set on abstracts alone. [Chapter 10](#tune-then-judge) repairs the target, and until then the book keeps width 64, so that its chapters can be compared.

## Set the graph against the clusters {#graph-against-clusters}

A graph and a set of clusters can be compared fairly only where they find the same share of the answers. At their reference settings they don't: on titles, the graph's recall is higher than [the clusters'](#nprobe-dial). So hold the graph at width 64, and open more lists until the clusters match it.

Example `clusters-or-graph` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
"""The graph and the clusters on the title queries, over all 100,000 papers: recall at ten against the work each search
takes. The chapter's opening title is looked up by its ID and checked: exact search ranks its paper first, the clusters
reach it only after the 79th nearest list, and the graph finds it at every width from 16 to 64. The prose's points rest
on the work each index needs for the same recall, and on the opening paper's list. The figure draws both sweeps."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.figures import ACCENT, INK, new_figure, save
from lib.graph import faiss_hnsw, faiss_point, faiss_rows, ivf_point
from lib.ivf import assign, faiss_ivf, kmeans, probe_work

papers = store.load_papers()
vectors = store.load_vectors()
queries = store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]
tenth = exact_top(titles, vectors, k=10)[1][:, 9]    # each title's tenth exact score

# The clusters: the book's own k-means, 316 centres, each paper filed under its nearest one.
# The graph: M 16, efConstruction 80.
centres = kmeans(vectors, 316)
assigned = assign(vectors, centres)
sizes = np.bincount(assigned, minlength=316)
ivf = faiss_ivf(vectors, centres, assigned)
graph = faiss_hnsw(vectors, 16, 80)
clusters = {n: ivf_point(ivf, centres, sizes, titles, tenth, n) for n in (1, 2, 4, 8, 16, 24, 32, 48, 64)}
widths = {w: faiss_point(graph, titles, tenth, w) for w in (16, 32, 64, 128, 256)}

for label, (recall, work) in (("graph_efSearch_64", widths[64]), ("clusters_nprobe_24", clusters[24])):
    print(f"{label}_recall_titles: {recall:.3f}\n{label}_work_titles: {round(work):,}")
print(f"work_ratio_titles: {clusters[24][1] / widths[64][1]:.1f}")
assert clusters[16][0] < widths[64][0] <= clusters[24][0]     # 24 lists is the first setting to match the graph

# The opening title, by its ID; the query is the title whose own paper it is.
row = int(np.flatnonzero(papers.id.to_numpy() == "2609.08639")[0])
query = int(np.flatnonzero(own_rows == row)[0])
assert exact_top(titles[[query]], vectors, k=1)[0][0, 0] == row     # exact search ranks it first
order = np.argsort(-(centres @ titles[query]), kind="stable")       # the centres nearest the title, ties to the lower
rank = int(np.flatnonzero(order == assigned[row])[0]) + 1           # its paper's list, counted from the nearest centre
print(f"opening_list_rank: {rank}")
print(f"opening_comparisons_by_clusters: {int(probe_work(titles[[query]], centres, sizes, rank)[0]):,}")
print("opening_paper:", papers.id.iloc[row], f"[{papers.group.iloc[row]}]", papers.title.iloc[row])
assert all(row in faiss_rows(graph, titles[[query]], w)[0] for w in (16, 32, 64))   # the graph finds it at each width

fig, ax = new_figure(height=3.2)
ax.plot([w for _, w in widths.values()], [r for r, _ in widths.values()], color=ACCENT, marker="o",
        label="graph, by search width")
ax.plot([w for _, w in clusters.values()], [r for r, _ in clusters.values()], color=INK, marker="s",
        label="clusters, by lists probed")
ax.set(xscale="log", xlabel="comparisons per title, log scale", ylabel="recall at ten, titles")
ax.legend(loc="lower right")
save(fig, "recall-against-work-on-titles")
```

Output:

```text
graph_efSearch_64_recall_titles: 0.964
graph_efSearch_64_work_titles: 978
clusters_nprobe_24_recall_titles: 0.966
clusters_nprobe_24_work_titles: 8,164
work_ratio_titles: 8.3
opening_list_rank: 79
opening_comparisons_by_clusters: 27,029
opening_paper: 2609.08639 [quant-ph] Causal-Class Hierarchies in Coherence-Constrained Channel Transformation
figure: figures/recall-against-work-on-titles.svg
```

The clusters do 8.3 times the graph's work for the same recall on titles. The graph reaches 0.964 at 978 comparisons a title. The first setting at which the clusters match it is 24 lists, and that takes 8,164.

*Figure 4.1. Recall at ten on titles against comparisons per title, for the graph by width and the clusters by lists probed.*

![At every recall that both lines reach, the graph's line lies to the left of the clusters', at fewer comparisons per title.](https://rollingedition.ai/books/vector-search/2027.01.1/figures/recall-against-work-on-titles.svg)

Figure 4.1 shows that the gap isn't special to one setting. Pick a recall that both lines reach and read across: the graph's line is always to the left, at less work. A cluster search has to score a whole list to find the few papers in it that matter, while a walk scores only the links of papers that already look promising.

The ratio belongs to these 316 clusters. A finer split does better: with 1,265 clusters, [chapter 3](#the-rule-of-thumb) reached the same recall on abstracts as with 316 for about a fifth less work, so the gap to the graph may be narrower.

Nor does it say that the graph answers eight times faster. The count leaves out following the links and fetching each vector from wherever it lies in memory, while a cluster's list is read in order. Time both on your own server before you choose on speed.

The researcher's title, at least, is settled. The graph returns its paper at widths 16, 32 and 64, where the clusters needed 79 lists. But at this size [exact search](#ask-in-words) still finds everything, and a graph is worth its misses only where the work that it saves matters to you.

## Find the papers with no way in {#papers-with-no-way-in}

Widening the walk works only if some link leads to the paper. A paper that no other paper links to on the bottom layer, where the full walk runs, has **no way in**.

How can there be one, when [links are made both ways](#links-and-layers)? They are made both ways, but they aren't kept both ways. When a paper joins, each neighbour that it picks links back to it. If that makes a neighbour's list too long, its links are picked again by the neighbour rule, and the link back may be dropped. The new paper still links out to that neighbour, but nothing returns. If all its neighbours do the same, the paper can lead a walk elsewhere and never be found by one.

Example `papers-nobody-can-reach` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.5.5 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
"""Papers that no link leads to on the bottom layer of the graph over all 100,000 papers. Each is searched with its own
stored vector at three widths: a paper the walk can't reach is missed at every width, though exact search finds it.
The prose's points rest on the count of such papers, on the count missed at each width, and on one paper by its ID.
A walk along every bottom-layer link shows whether the other papers can be reached. A seeded sample of 10,000 papers is
searched the same way, and only its counts print."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top
from lib.graph import faiss_hnsw

EXAMPLE_ID = "2610.20058"                            # a paper with no way in, named in the prose
WIDTHS = (16, 64, 256)                               # efSearch

papers = store.load_papers()
vectors = store.load_vectors()
graph = faiss_hnsw(vectors, 16, 80)                  # M 16 and efConstruction 80, the book's own choice

# faiss keeps a paper's bottom-layer links first, in 2M slots, padded with -1. A paper is linked to when some other
# paper lists it there: a count of zero means no way in.
neighbours = faiss.vector_to_array(graph.hnsw.neighbors)
offsets = faiss.vector_to_array(graph.hnsw.offsets).astype(np.int64)
links = neighbours[offsets[:-1, None] + np.arange(graph.hnsw.cum_nb_neighbors(1))]
no_way_in = np.flatnonzero(np.bincount(links[links >= 0], minlength=len(vectors)) == 0)
print("no_way_in:", len(no_way_in))

# Follow every bottom-layer link from the entry paper, one ring of papers at a time, until no new paper turns up.
reached = np.zeros(len(vectors), dtype=bool)
ring = np.array([graph.hnsw.entry_point])
while len(ring):
    reached[ring] = True
    ring = np.unique(links[ring])
    ring = ring[(ring >= 0) & ~reached[ring]]        # -1 is an empty slot
assert np.array_equal(np.flatnonzero(~reached), no_way_in)   # the papers never reached are those with no way in


def missed_by_own_vector(rows, width):
    """For each paper in rows, whether its own stored vector fails to return it among the ten best: a boolean array."""
    graph.hnsw.efSearch = width
    _, found = graph.search(vectors[rows], 10)
    return ~(found == rows[:, None]).any(1)


# Exact search is the check: a paper's own vector is its best match, so exact search returns every one of them.
assert (exact_top(vectors[no_way_in], vectors, k=10)[0][:, 0] == no_way_in).all()
for width in WIDTHS:
    print(f"no_way_in_missed_efSearch_{width}:", int(missed_by_own_vector(no_way_in, width).sum()))

# The example paper, by its ID.
row = int(np.flatnonzero(papers.id.to_numpy() == EXAMPLE_ID)[0])
assert row in no_way_in
print("example_no_way_in:", papers.id.iloc[row], f"[{papers.group.iloc[row]}]", papers.title.iloc[row])

# A seeded sample of 10,000 papers, searched by their own vectors: how many of them the graph misses.
sample = np.sort(np.random.default_rng(0).choice(len(vectors), 10000, replace=False))
for width in WIDTHS:
    missed = missed_by_own_vector(sample, width)
    print(f"sample_missed_efSearch_{width}:", int(missed.sum()))
print("sample_missed_efSearch_256_no_way_in:", int(np.isin(sample[missed], no_way_in).sum()))
```

Output:

```text
no_way_in: 19
no_way_in_missed_efSearch_16: 19
no_way_in_missed_efSearch_64: 19
no_way_in_missed_efSearch_256: 19
example_no_way_in: 2610.20058 [math] Primes between 8th powers?
sample_missed_efSearch_16: 31
sample_missed_efSearch_64: 12
sample_missed_efSearch_256: 7
sample_missed_efSearch_256_no_way_in: 4
```

In the book's graph, 19 of the 100,000 papers have no way in. One is 2610.20058 [math] Primes between 8th powers?. Search for it with its own stored vector, the best query that it could have, and exact search ranks it first. The graph misses it at widths 16, 64 and 256, and misses the others at every one of those widths too.

Most misses aren't like that. In a sample of 10,000 papers, each searched with its own vector, 31 are missed at width 16, and only 7 at 256. Those that came back had links leading to them, and the narrow walk stopped too early. Of those still missing, 4 have no way in.

A paper can also be cut off when it does have links in, if they all come from papers that are cut off themselves. So the example checks from the other end as well: it follows every bottom-layer link outward from the entry paper and lists what it never reaches. Here the two lists are the same.

You can run the check on any graph whose links your library lets you read. Follow the links from the entry paper, collect the papers never reached, and search for each with its own vector. That last step needs vectors of [equal length](#what-near-means), or a longer vector may outscore a paper on its own query. If the library hides its links, search for every paper by its own vector at a large width, and what stays missing is your list.

The repair doesn't have to touch the graph. Keep the list, score those papers exactly beside every walk, and merge the two results. Here that adds 19 comparisons to a search and makes every one of them findable.

**Working rule:** When a graph misses a paper that exact search finds, search for it again at a much larger width. If it comes back, the width was too small, and you can weigh what the wider search costs. If it doesn't, stop widening: look for a way in, and score the paper beside the graph if there is none.

## Build twice, get one graph? {#build-with-threads}

The [papers with no way in](#papers-with-no-way-in) depend on which links each paper happened to keep, so a list of them is good only for the graph that it came from. If you build again from the same papers, do you get the same graph? [Exact search](#whole-numbers) gives the same ten at any thread count. A build has more to go wrong, because each paper is linked to papers that joined before it, and threads that add papers side by side can finish in a different order each time.

Two libraries answer differently. The second is **usearch**, which has a graph index of its own and appears in later chapters.

Example `one-graph-or-many` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.5.5 · pyarrow 27.0.0 · usearch 2.26.6), passing in Edition 2027.01.1:

```python
"""Does building a graph twice give the same graph? The first 20,000 papers are built into faiss's graph at one, two
and four threads, and into usearch's graph three times at one build thread and three times at two. Each graph is
identified by a digest of its bytes, and the example prints whether the builds agree. The usearch
graphs also answer the title queries whose papers are among the 20,000, to see whether the answers move with the graph.
The prose's point rests on these yes-or-no lines, which the example asserts."""
import lib                                           # fixes threads and seeds before any numerical library loads

import hashlib

import faiss
import numpy as np
from usearch.index import Index

from lib import store
from lib.graph import faiss_hnsw

PAPERS = 20000
vectors = np.ascontiguousarray(store.load_vectors()[:PAPERS])


stored = store.load_queries()
titles = stored["titles"][stored["title_rows"] < PAPERS]     # the title queries whose own paper is in the graph


def digest(data):
    """The first 10 hex digits of the SHA-256 of a graph's bytes: the graph's identity in this book."""
    return hashlib.sha256(data).hexdigest()[:10]


def faiss_build(threads):
    """faiss's graph built with this many threads, identified by its serialized bytes."""
    faiss.omp_set_num_threads(threads)
    return digest(faiss.serialize_index(faiss_hnsw(vectors, 16, 80)).tobytes())


def usearch_build(threads):
    """usearch's graph built with this many build threads, identified by its serialized bytes.
    Returns that identity, and one for the ten papers that the graph returns for each title."""
    index = Index(ndim=384, metric="ip", dtype="f32", connectivity=16, expansion_add=128, expansion_search=64)
    index.add(np.arange(PAPERS, dtype=np.uint64), vectors, threads=threads, log=False)
    tens = np.sort(index.search(titles, 10, threads=1).keys, axis=1)     # by row, so only the set of ten counts
    return digest(index.save()), digest(tens.tobytes())


def yes_or_no(flag):
    return "yes" if flag else "no"


faiss_graphs = {faiss_build(threads) for threads in (1, 2, 4)}
faiss.omp_set_num_threads(lib.THREADS)               # back to the book's thread count
faiss_same = len(faiss_graphs) == 1
assert faiss_same
print("faiss_same_graph_at_1_2_4_threads:", yes_or_no(faiss_same))

one_thread = [usearch_build(1) for _ in range(3)]
two_threads = [usearch_build(2) for _ in range(3)]
for name, builds, repeats in (("one_thread", one_thread, True), ("two_threads", two_threads, False)):
    same_graph, same_tens = (len(set(part)) == 1 for part in zip(*builds))
    assert same_graph == same_tens == repeats        # with two build threads, the answers move with the graph
    print(f"usearch_same_with_{name}:", yes_or_no(same_graph))
    print(f"usearch_same_tens_with_{name}:", yes_or_no(same_tens))
```

Output:

```text
faiss_same_graph_at_1_2_4_threads: yes
usearch_same_with_one_thread: yes
usearch_same_tens_with_one_thread: yes
usearch_same_with_two_threads: no
usearch_same_tens_with_two_threads: no
```

Each graph is built over the first 20,000 papers and identified by a digest of its bytes, so two builds with one digest are the same graph. faiss gives one graph whether it builds with one, two or four threads. usearch gives one graph three times over with one thread, and with two threads its three builds aren't all the same.

The difference reaches the reader. The three one-thread graphs return the same ten papers for every title, and the two-thread graphs don't agree on every one of them. A recall measured on one two-thread build is therefore a figure for that build, and the next may return different papers.

faiss repeats because of how it adds papers, not by luck. Its [source at 1.16.1](https://raw.githubusercontent.com/facebookresearch/faiss/v1.16.1/faiss/impl/HNSW.h) says that `add()` uses only a deterministic build without locks. According to the [changelog](https://raw.githubusercontent.com/facebookresearch/faiss/v1.16.1/CHANGELOG.md), release 1.15.1 brought that build in and removed the older one, which used locks. A graph built with an earlier release carries no such promise.

## Run a graph index in service {#graphs-in-service}

A graph that worked on the day it was built can lose papers later without any change to the code that searches it. Four records would show it.

1. **List the papers with no way in, at every build.** Recall can't show them: 19 papers in 100,000 are too few to move an average, and each is lost to any search that doesn't start on it. Record their IDs beside the graph, and make the list again after any change to the collection, the library or the settings. The counts in this chapter hold for this collection only.

2. **Write the query set beside every recall.** At width 64 the graph reaches 0.964 on titles and 0.986 on abstracts. Record both, since either one alone would describe a different index.

3. **Record the library's version, the build threads and the graph's digest.** Build twice at each upgrade and compare the digests. If they differ, every measurement needs the digest of the graph that it was made on.

4. **Budget memory for the links.** They take 144 bytes a paper here, beside 1,536 for the vector, and `M` fixes that when the graph is built. Record the size of the saved index as well as its work. [Chapter 6](#where-the-bytes-go) adds up the rest.

What this chapter decided:

- The book's own graph uses M 16 and efConstruction 80, and is searched at width 64 until chapter 10 repairs the target.
- faiss builds every graph of 100,000 papers. usearch is used at 50,000 or fewer, always with one build thread.
- Two indexes are compared by their work at equal recall, on one named query set.
- Width repairs a walk that stopped too early. It can't repair a missing link, so those papers are listed and scored beside the graph.
