---
title: "Vector Search"
chapter: "Keep the index true as papers arrive, change and leave"
chapter_id: keep-index-true
book: vector-search
edition: 2027.01.2
verified: 2027-01-01
edition_code: CDGV-F60S
canonical: https://rollingedition.com/vector-search/keep-index-true
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Keep the index true as papers arrive, change and leave,” chapter 8 of Vector Search, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/keep-index-true. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Keep the index true as papers arrive, change and leave

By the end of this chapter you can say what growth, deletes, revisions and turnover each cost an index, and tell from a weekly check when a rebuild pays.

Nobody changed a setting in the finder, and it got worse. When the collection had 10,000 papers, the graph's recall on titles was 0.986. At 100,000 papers and the same search width it's 0.964, and each search does more work for it. Nothing was logged, because nothing failed.

Growth is one way for this to happen, and there are others. Papers from other fields join. Papers are withdrawn, and authors send revisions. A finder that shows only recent papers drops its oldest every week. This chapter measures what each of those does to an index.

The obvious measure of a change is the recall before it and after it, and that comparison misleads. Take an index of a few papers that returns two for each question. For one question the nearest two are P and Q, but the index has a fault and never finds Q. It returns P and R, so its recall is 0.5. Then Q is withdrawn. The nearest two of the papers left are P and R, the index returns P and R again, and its recall is 1.0. The fault is still there. The answer didn't change either. What moved was the truth that it's scored against.

So where it can be, a changed index is set beside a **fresh build**, which is a second index of the same kind, made from exactly the papers that remain and scored against the same true answers. Any difference between the two is what the changes did. Because recall can be bought with work, the two are compared as [chapter 4](#graph-against-clusters) compared the graph with the clusters: by the work each needs for the same recall.

## Growing with the same settings {#more-papers}

Start with the change that leaves no old index to blame. In this run each size of the collection gets a graph of its own, built from nothing with M 16 and efConstruction 80, the settings from [chapter 4](#links-and-layers), and searched at width 64.

Example `same-settings-more-papers` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
"""Does a graph with the same settings keep its recall as the collection grows, and what does it cost to win the loss back?
A fresh graph is built at each size from the first rows of the collection, with M 16 and efConstruction 80, and searched
at width 64. At the largest size, the search is then widened until its recall is back to the smallest size's.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import store
from lib.exact import returned_scores, score_recall
from lib.filters import flat_index
from lib.graph import faiss_hnsw, faiss_point, faiss_rows

WIDTH = 64                                           # efSearch, the same at every size
SIZES = (10_000, 20_000, 100_000)
vectors = store.load_vectors()
queries = store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]

points = {}
for size in SIZES:
    papers = vectors[:size]                          # rows 0 to size - 1: the collection at this size
    graph = faiss_hnsw(papers, 16, 80)
    flat = flat_index(papers)                        # exact search, for the true tenth score at this size
    tenth = {name: flat.search(queries[name], 10)[0][:, 9] for name in ("titles", "abstracts")}
    for name in tenth:
        recall, work = faiss_point(graph, queries[name], tenth[name], WIDTH)
        points[name, size] = recall, work
        print(f"recall_{name}_{size}: {recall:.3f}")
        print(f"work_{name}_{size}: {work:,.0f}")
    if size == SIZES[0]:
        # Few titles have their own paper in the collection yet. Are those the ones that do well?
        scores = returned_scores(titles, papers, faiss_rows(graph, titles, WIDTH))
        each, present = score_recall(scores, tenth["titles"], 10), own_rows < size
        print(f"titles_with_own_paper_{size}: {present.sum():,}")
        print(f"recall_titles_with_own_paper_{size}: {each[present].mean():.3f}")
        print(f"recall_titles_without_own_paper_{size}: {each[~present].mean():.3f}")

goal, goal_work = points["titles", SIZES[0]]
for width in range(WIDTH, 257, 16):                  # graph and tenth are the largest size's here
    recall, work = faiss_point(graph, titles, tenth["titles"], width)
    if recall >= goal:
        break
print(f"width_to_match: {width}")
print(f"recall_titles_at_that_width: {recall:.3f}")
print(f"work_titles_at_that_width: {work:,.0f}")
print(f"work_ratio_to_smallest: {work / goal_work:.1f}")
```

Output:

```text
recall_titles_10000: 0.986
work_titles_10000: 749
recall_abstracts_10000: 0.996
work_abstracts_10000: 717
titles_with_own_paper_10000: 195
recall_titles_with_own_paper_10000: 0.992
recall_titles_without_own_paper_10000: 0.985
recall_titles_20000: 0.978
work_titles_20000: 824
recall_abstracts_20000: 0.994
work_abstracts_20000: 793
recall_titles_100000: 0.964
work_titles_100000: 978
recall_abstracts_100000: 0.986
work_abstracts_100000: 961
width_to_match: 144
recall_titles_at_that_width: 0.986
work_titles_at_that_width: 1,802
work_ratio_to_smallest: 2.4
```

| Papers | Titles: recall, comparisons | Abstracts: recall, comparisons |
| --- | --- | --- |
| 10,000 | 0.986, 749 | 0.996, 717 |
| 20,000 | 0.978, 824 | 0.994, 793 |
| 100,000 | 0.964, 978 | 0.986, 961 |

Ten times the papers take far less than ten times the comparisons, which is what a graph is for. The price is in the other number. Recall falls on both sets of questions, and it falls at every step.

Could the titles' own papers be the cause? Each title belongs to a paper, and at 10,000 papers only 195 of the 2,000 titles have theirs in the collection. Those titles reach 0.992, and the others 0.985, so the titles' own papers don't explain the fall. The abstracts belong to no paper in the collection, and they fall too.

What stayed still is the width. A search at width 64 keeps its best 64 papers as it walks, whether it walks among 10,000 or 100,000, so the same number is a smaller allowance in a larger place. That suggests the repair, and it works. At 100,000 papers, width 144 brings titles back to 0.986, for 1,802 comparisons. That's 2.4 times what the same recall cost at 10,000 papers. Building the graph again would win nothing back, since nothing has happened to this one since it was built.

**Working rule:** Measure recall again as the collection grows, at the width you serve. If it falls below your target and papers have only been added, widen the search first. If papers have also been removed or replaced, build one fresh graph and compare, as [the weekly check](#drift-in-service) does.

## What a changed mix does to the centres {#a-changed-mix}

Imagine that the finder had opened for computer science alone, with clusters whose 316 centres were learned from those papers. Later the other fields joined, and each of their papers was filed under the nearest of those centres. Nothing about this fails. Every paper has a nearest centre, however far away it is.

The trouble is how many papers share one. Picture three centres among the computer-science papers, and a thousand math papers arriving together, all off to one side. Whichever centre is nearest to that side is the nearest for all of them, so its list takes the whole thousand and the other two take none. A math question then has to compare a thousand papers to open a single list. Centres learned from all the papers would have put several among the math papers, and split them.

Example `a-new-mix-of-fields` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0 · usearch 2.26.6), passing in Edition 2027.01.2:

```python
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
```

Output:

```text
old_largest_list: 12,394
old_lists_holding_half_of_math: 1
fresh_largest_list: 699
fresh_lists_holding_half_of_math: 27
math_titles: 422
math_old_nprobe_8_recall_titles: 0.936
math_old_nprobe_8_work: 21,790
math_fresh_nprobe_8_recall_titles: 0.843
math_fresh_nprobe_8_work: 3,008
math_16_fresh_recall_titles: 0.928
math_16_fresh_work: 5,602
math_16_setting: 7
math_16_recall_titles: 0.930
math_16_work: 20,489
math_16_work_ratio: 3.7
math_32_fresh_recall_titles: 0.977
math_32_fresh_work: 10,751
math_32_setting: 16
math_32_recall_titles: 0.974
math_32_work: 28,787
math_32_work_ratio: 2.7
cs_titles: 900
cs_16_fresh_recall_titles: 0.938
cs_16_fresh_work: 5,846
cs_16_setting: 22
cs_16_recall_titles: 0.936
cs_16_work: 6,645
cs_16_work_ratio: 1.1
```

The real papers do the same. Under the old centres, the number of lists that it takes to hold half of the math papers is 1. Under centres learned from every paper it's 27. The largest list has 12,394 papers with the old centres, and 699 with the fresh ones.

Recall gives no warning of this. At `nprobe` 8, math titles reach 0.936 with the old centres and 0.843 with the fresh ones, so the old centres look better. They get there with 21,790 comparisons for each title, against 3,008.

The table compares the two at nearly the same recall, on the 422 math titles and the 900 from computer science.

| Titles from | Fresh centres: `nprobe`, recall, comparisons | Old centres: `nprobe`, recall, comparisons | Old work over fresh |
| --- | --- | --- | --- |
| Math | 16, 0.928, 5,602 | 7, 0.930, 20,489 | 3.7 |
| Math | 32, 0.977, 10,751 | 16, 0.974, 28,787 | 2.7 |
| Computer science | 16, 0.938, 5,846 | 22, 0.936, 6,645 | 1.1 |

The field that joined pays 2.7 to 3.7 times as much for the same recall. The field that the centres were learned from pays 1.1 times, so the people who opened the finder, and who test it with their own questions, are the last to notice.

**Working rule:** When a field joins, look at the largest list before you look at recall. If that list has grown much faster than the collection, learn the centres again from every paper, and compare the two sets at equal recall. If it hasn't, keep the centres you have.

## What a delete leaves in the graph {#deletes}

A withdrawn paper must stop appearing in answers. For clusters that's simple, because the paper can be taken out of its list. In a graph, other papers may be reached only [through the links of that one](#papers-with-no-way-in). faiss's HNSW graph doesn't offer a delete at all, and the attempt in the example below is refused. usearch, which [chapter 4](#build-with-threads) introduced as the second graph library, does offer one. It leaves the paper where it is and marks it.

A tombstone is a mark that says an item has been deleted while its record stays in place. It suits records that are costly, or unsafe, to remove at once. In a graph index, a search can still pass through a marked vector to reach others, but leaves it out of the results.

To see what that does to a walk, go back to the [five papers of chapter 4](#neighbour-graph). Their scores against the question are A 1, B 5, C 4, D 2 and E 7. A links to B and C, B to A and D, C to A and E, D to B, and E to C and D. A walk that starts at A and keeps one paper scores B and C and moves to B. From there it sees only D, which is worse, so it stops. It has scored four papers, and it returns B without ever finding E.

Remove B, leave its tombstone, and walk again:

1. The walk scores B and C. B is marked, so it can't take the one place in the list, and C takes it.
2. B still has the best score of the papers waiting, so the walk opens B first. It scores D, which is worse than C.
3. It opens C, scores E at 7, and returns E.

The walk scored B, opened it and followed its link to D, all for a paper that it can't return. That's the cost. But B no longer filled the list, so the walk didn't stop there, and it reached a better answer than before. A tombstone adds work, and the recall that you measure can go up.

usearch's source follows the same steps. A removal marks the slot that holds the paper as free and erases its key, and leaves the vector and its links alone ([index_dense.hpp, lines 1666 to 1674](https://github.com/unum-cloud/USearch/blob/v2.26.6/include/usearch/index_dense.hpp#L1666-L1674)). The search queues each new neighbour that scores well enough, and only then checks whether it may enter the answer list ([index.hpp, lines 4776 to 4782](https://github.com/unum-cloud/USearch/blob/v2.26.6/include/usearch/index.hpp#L4776-L4782)). [FreshDiskANN](https://arxiv.org/abs/2105.09613), a design for graphs that change, treats deleted points in the same way in its section 4.2. A filter in faiss does the reverse: the papers that it rejects still fill the walk's list, so in [chapter 5](#inside-the-index) a filter couldn't make a walk longer. In usearch it can.

Example `delete-and-search` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0 · usearch 2.26.6), passing in Edition 2027.01.2:

```python
"""What does a delete cost each search afterwards? A graph of 20,000 papers loses 10%, 30% and then 60% of them at random. At
each share it is set beside a fresh build of the papers left, at nearly equal recall. After the last delete the library's
own link removal is tried on the graph, and clusters with the same papers removed are compared in the same way.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.filters import flat_index, selector_batch
from lib.lifecycle import (beside, cluster_index, cluster_points, faiss_graph_remove, graph_points, nearest_point, report,
                           usearch_build)

PAPERS, SHARES = 20_000, (10, 30, 60)                # percent removed, each including the one before
WIDTHS = tuple(range(24, 81, 8))                     # close enough together to pair widths at nearly equal recall
vectors = store.load_vectors()[:PAPERS]
titles = store.load_queries()["titles"]
rows = np.arange(PAPERS)
leaving = np.random.default_rng(0).choice(PAPERS, PAPERS * SHARES[-1] // 100, replace=False)

graph = usearch_build(vectors, rows)
before = graph_points(graph, [64], titles, vectors, flat_index(vectors).search(titles, 10)[0][:, 9], [])[0][64]
report("before_at_64", before)
returned = 0
for share in SHARES:
    gone = leaving[:PAPERS * share // 100]
    graph.remove(gone.astype(np.uint64))             # the ones already removed are passed over
    left = np.setdiff1d(rows, gone)
    # the true ten are of the papers left
    asked = titles, vectors, flat_index(vectors[left]).search(titles, 10)[0][:, 9], gone
    fresh, _ = graph_points(usearch_build(vectors, left), (32, 64, 96), *asked)
    changed, back = graph_points(graph, WIDTHS, *asked)
    returned += back
    beside(f"removed_{share}", fresh[64], changed)
for width in (32, 96):                               # the largest share, beside a narrower and a wider fresh search
    print(f"removed_60_work_ratio_at_fresh_{width}: {nearest_point(changed, fresh[width][0])[2] / fresh[width][1]:.1f}")
report("removed_60_at_64", changed[64])
print(f"work_rise_percent: {100 * (changed[64][1] / before[1] - 1):.0f}")
print(f"removed_returned: {returned}")
graph.remove(np.array([], dtype=np.uint64), compact=True, threads=1)     # cuts the links to every removed paper
report("links_cut_at_64", graph_points(graph, [64], *asked)[0][64])

clusters, centres = cluster_index(vectors, rows, 141)     # about the square root of 20,000
clusters.remove_ids(selector_batch(np.sort(gone)))        # the papers leave their lists, and the centres stay
new, new_centres = cluster_index(vectors, left, 89)       # about the square root of 8,000; its ids are positions in left
beside("clusters", cluster_points(new, new_centres, [16], left, *asked)[0][16],
       cluster_points(clusters, centres, (16, 18, 20, 22, 24), rows, *asked)[0])
print(f"faiss_graph_remove: {faiss_graph_remove(vectors)}")
```

Output:

```text
before_at_64_recall_titles: 0.981
before_at_64_work: 868
removed_10_fresh_recall_titles: 0.983
removed_10_fresh_work: 858
removed_10_setting: 64
removed_10_recall_titles: 0.985
removed_10_work: 934
removed_10_work_ratio: 1.1
removed_30_fresh_recall_titles: 0.985
removed_30_fresh_work: 822
removed_30_setting: 56
removed_30_recall_titles: 0.986
removed_30_work: 1,012
removed_30_work_ratio: 1.2
removed_60_fresh_recall_titles: 0.990
removed_60_fresh_work: 754
removed_60_setting: 48
removed_60_recall_titles: 0.990
removed_60_work: 1,346
removed_60_work_ratio: 1.8
removed_60_work_ratio_at_fresh_32: 1.7
removed_60_work_ratio_at_fresh_96: 1.9
removed_60_at_64_recall_titles: 0.994
removed_60_at_64_work: 1,643
work_rise_percent: 89
removed_returned: 0
links_cut_at_64_recall_titles: 0.913
links_cut_at_64_work: 392
clusters_fresh_recall_titles: 0.974
clusters_fresh_work: 1,570
clusters_setting: 22
clusters_recall_titles: 0.973
clusters_work: 1,441
clusters_work_ratio: 0.9
faiss_graph_remove: refused
```

Here a usearch graph of 20,000 papers loses some of them at random, up to 60%. Its figures aren't those of the faiss graph of the same size in [the first section](#more-papers), since the two libraries build different graphs. Read at one width, the largest delete looks like a gain. Recall at width 64 goes from 0.981 to 0.994. The work goes from 868 comparisons to 1,643, which is the cost that the recall figure hides. The fair comparison is with a fresh build of the papers left, at the same recall.

| Removed | Fresh build at width 64: recall, comparisons | After the delete: width, recall, comparisons | Work over fresh |
| --- | --- | --- | --- |
| 10% | 0.983, 858 | 64, 0.985, 934 | 1.1 |
| 30% | 0.985, 822 | 56, 0.986, 1,012 | 1.2 |
| 60% | 0.990, 754 | 48, 0.990, 1,346 | 1.8 |

A small share of tombstones costs little, and a large one nearly doubles the work. At 60% the ratio is 1.7 beside a fresh search at width 32, and 1.9 beside one at width 96. The number of removed papers that came back, over every search, is 0.

Cutting the detours out sounds like the repair. usearch's `remove` takes `compact=True`, which deletes the links that lead to removed papers and puts nothing in their place. In the toy, that leaves D with no link to follow. On the real graph it takes recall at width 64 from 0.994 to 0.913. The work falls as well, to 392 comparisons, because the walk runs out of links to follow.

Compaction is rewriting stored data without the parts that are deleted or out of date, so that reads stop paying for them. [Open Table Formats](https://rollingedition.com/open-table-formats/s/compaction) does it to files. For this graph, the form that keeps recall is a rebuild from the papers that remain. usearch's [Python reference](https://unum-cloud.github.io/USearch/python/reference.html) suggests marking entries deleted when an index is extremely large, and recommends rebuilding in other cases.

Clusters owe nothing here. With the same 60% taken out of their lists, the old clusters at `nprobe` 22 reach recall 0.973, beside 0.974 for fresh ones at `nprobe` 16, and do 0.9 times their work. The papers left at random, so the centres still fit those that stayed. A delete that empties one subject would be closer to the [changed mix](#a-changed-mix). One trap remains in faiss: its flat and code indexes shift the row number of every paper after a deleted one. The faiss guide to [special operations on indexes](https://github.com/facebookresearch/faiss/wiki/Special-operations-on-indexes) says so, and `IndexIDMap2` avoids it by storing each paper's number.

**Working rule:** After each batch of deletes, record the share of the graph's slots that hold removed papers. In usearch that's `1 - len(index) / index.stats.nodes`. Leave a small share alone. Plan a rebuild before it reaches the share at which the extra work is more than you'd pay, and don't cut the links instead.

## Replacing a revised paper {#revised-papers}

A revision is a delete and an add together. The paper is the same, so it keeps its row number, but its text has changed and so has its vector. What could go wrong is that the finder shows the paper twice, or goes on matching it by words that its authors have taken out. The collection has no revisions' vectors, so in this run the paper's own title query stands in for the new one.

Example `replace-a-revised-paper` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0 · usearch 2.26.6), passing in Edition 2027.01.2:

```python
"""What happens to a paper's old vector when it is deleted, and when its revision is added? One paper is removed and added
back under its own row number. The number of slots in the graph, the number of papers, and whether the saved index still
contains the old vector are printed at each step. A revision's embedding isn't in the collection, so the paper's own title
query stands in for the new vector.
"""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.lifecycle import usearch_build, usearch_search

PAPERS = 20_000
vectors = store.load_vectors()[:PAPERS]
queries = store.load_queries()
titles, own_rows = queries["titles"], queries["title_rows"]
k = int(np.flatnonzero(own_rows < PAPERS)[0])        # the first title whose own paper is among the 20,000
row, revised = int(own_rows[k]), titles[k:k + 1]
key = np.array([row], dtype=np.uint64)
paper = store.load_papers().iloc[row]
print(f"revised_paper: {paper.id} [{paper.group}] {paper.title}")


def show(step):
    """The graph's slots, its papers, and whether the old vector's bytes are in the index as it would be saved."""
    print(f"{step}_slots: {index.stats.nodes:,}")
    print(f"{step}_papers: {len(index):,}")
    print(f"{step}_old_vector_saved: {'yes' if vectors[row].tobytes() in index.save() else 'no'}")


index = usearch_build(vectors, np.arange(PAPERS))
show("built")
index.remove(key)
show("removed")
index.add(key, revised, threads=1, log=False)        # it takes the freed slot
show("replaced")

found = usearch_search(index, revised, 64)[0][0]
print(f"new_vector_first: {'yes' if found[0] == row else 'no'}")
print(f"times_returned: {(found == row).sum()}")
try:
    index.add(key, revised, threads=1, log=False)    # the same row again, with no remove first
except RuntimeError:
    print("added_twice: refused")
```

Output:

```text
revised_paper: 2609.22228 [cs] Assessing Adversarial Robustness of Latent Reasoning Models
built_slots: 20,000
built_papers: 20,000
built_old_vector_saved: yes
removed_slots: 20,000
removed_papers: 19,999
removed_old_vector_saved: yes
replaced_slots: 20,000
replaced_papers: 20,000
replaced_old_vector_saved: no
new_vector_first: yes
times_returned: 1
added_twice: refused
```

| Step | Slots in the graph | Papers | Old vector in the saved index |
| --- | --- | --- | --- |
| Built | 20,000 | 20,000 | yes |
| Paper removed | 20,000 | 19,999 | yes |
| New vector added | 20,000 | 20,000 | no |

After the removal the slot is a tombstone, with the old vector still in it. The add doesn't put a new slot beside it. It takes the freed one ([index_dense.hpp, lines 2197 to 2201](https://github.com/unum-cloud/USearch/blob/v2.26.6/include/usearch/index_dense.hpp#L2197-L2201)), writes the new vector over the old, and links it again ([lines 2232 to 2234](https://github.com/unum-cloud/USearch/blob/v2.26.6/include/usearch/index_dense.hpp#L2232-L2234)). A search for the new vector then finds the paper first, and the number of times it appears among the ten is 1.

Adding the paper without removing it first is refused, because usearch takes one entry for each key unless you ask for more. So a revised paper can't be there twice. It can be missing, if the removal ran and the add that should have followed didn't.

The middle row matters to anyone who has to delete a paper for good, for a legal or a privacy request. A removal hides the paper from searches, and its vector stays in memory, and in every file that the index is saved to, until another paper takes the slot. To erase it, build a new index from the papers that remain, then destroy the old index, its saved files and their backups, along with the paper's text and vector wherever else you store them.

**Working rule:** After each batch of revisions, compare the number of papers in the index with the number before. If it has fallen, find the rows that were removed and never added back, and add them. Then search for a sample of the new vectors, and check that each finds its own paper.

## A moving window of papers {#churn}

A finder of recent papers never stops changing: every week some papers arrive and as many leave. Churn is the steady replacement of a collection's items, some arriving as others leave. The collection can stay the same size while an index that is updated in place, and never rebuilt, can get worse at searching it.

In this run the finder keeps a window of 20,000 papers. Each turn removes the oldest 5,000 and adds the next 5,000 to the same graph, and after four turns not one of the first papers is left. That's 20,000 removals, more than in the delete. What would you expect the graph to look like? If removals are what cost, the work should have climbed, and recall should be as good as ever.

Example `turn-over-the-collection` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0 · usearch 2.26.6), passing in Edition 2027.01.2:

```python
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
```

Output:

```text
turn_0_recall_titles: 0.981
turn_0_work: 868
turn_1_recall_titles: 0.966
turn_1_work: 872
turn_1_recall_fall_titles: 0.015
turn_2_recall_titles: 0.960
turn_2_work: 886
turn_2_recall_fall_titles: 0.021
turn_3_recall_titles: 0.955
turn_3_work: 905
turn_3_recall_fall_titles: 0.026
turn_4_recall_titles: 0.953
turn_4_work: 901
turn_4_recall_fall_titles: 0.028
fresh_slots: 20,000
in_place_slots: 40,000
in_place_64_recall_titles: 0.984
in_place_64_work: 1,564
in_place_fresh_recall_titles: 0.981
in_place_fresh_work: 865
in_place_setting: 56
in_place_recall_titles: 0.981
in_place_work: 1,420
in_place_work_ratio: 1.6
in_place_removed_returned: 0
churned_slots: 20,000
churned_fresh_recall_titles: 0.981
churned_fresh_work: 865
churned_setting: 128
churned_recall_titles: 0.981
churned_work: 1,499
churned_work_ratio: 1.7
churned_removed_returned: 0
churned_extra_work: 634
churned_work_rise_percent: 4
figure: figures/churn-recall-and-work.svg
```

It's the other way round. Work at width 64 has risen by 4%. Recall has gone from 0.981 to 0.953. To see why the delete was no guide, the run reaches the same 20,000 papers by a second route. It adds all the arrivals first and removes the old papers afterwards, so that nothing is added after a removal.

| Graph of the last window | Slots | At width 64: recall, comparisons | Comparisons for the fresh build's recall | Over fresh |
| --- | --- | --- | --- | --- |
| Fresh build | 20,000 | 0.981, 865 | 865 | 1 |
| Removed papers left in place | 40,000 | 0.984, 1,564 | 1,420, at width 56 | 1.6 |
| Churned, slots reused | 20,000 | 0.953, 901 | 1,499, at width 128 | 1.7 |

The second row is the delete again: recall holds, and the work nearly doubles. The third has no removed papers in it at all. Each arrival took a slot that a removal had freed, as the [revised paper](#revised-papers) did, so there are as many slots as papers and no detours to walk. What it has lost is recall.

So removed papers left in place cost work, and slots reused cost recall. By the time each graph gives the fresh build's recall, the two bills are much the same size. They arrive on different meters, though, and someone who watches only one of the two will miss the other.

Why reuse costs recall wasn't measured here. The source does show something that could matter. When an arrival takes a slot, usearch clears that slot's own links and makes new ones, but it leaves the links that other papers have to it ([index.hpp, lines 3431 to 3435](https://github.com/unum-cloud/USearch/blob/v2.26.6/include/usearch/index.hpp#L3431-L3435)). Those links were chosen because the old paper was near. They now lead to the paper that replaced it, wherever that is.

Figure 8.1 follows the churned graph turn by turn. The dashed line is the fresh build of the last window. In the top panel recall falls most at the first turn and by less at each turn after it, and ends well below that line. In the bottom panel the work stays close to its own dashed line.

*Figure 8.1. Recall at ten on titles and work per query over four quarter-turnovers, for the churned graph and a fresh build of the same papers.*

![The churned graph's recall at ten on titles falls over four quarter-turnovers, below a dashed line for a fresh build of the same papers, while its work per query rises slightly.](https://rollingedition.ai/books/vector-search/2027.01.2/figures/churn-recall-and-work.svg)

**Working rule:** Where papers arrive as others leave, count the papers replaced since the last build as well as the share removed. The share goes back to zero each time the slots are filled, and the count doesn't. Watch recall for the first and work for the second.

## What to record in service {#drift-in-service}

A fresh build settles whether an index has gone stale, and building one every week only to ask is wasteful. The check below builds nothing until there's a reason to.

**The weekly check.** Keep one fixed set of titles. On the day of a build, and every week after it, find each title's true ten by exact search over the current papers, then search the index at the width you serve. Write down the recall and the comparisons for each title. Decide in advance how far each may move from its value on the day of the build. Suppose the limits are a fall of 0.02 in recall and a rise of 20% in work. Those two are only for this example: yours depend on what your readers would notice and what your servers can carry. This is what the check would have said in the last two runs, which start from the same graph:

| What happened since the build | Recall | Comparisons | Limit crossed | What to do |
| --- | --- | --- | --- | --- |
| Nothing: the day of the build | 0.981 | 868 | none | keep it |
| One turn of the window | 0.966 | 872 | none: recall is down 0.015 | keep it |
| Two turns | 0.960 | 886 | recall, down 0.021 | build fresh and compare |
| 60% removed, none added | 0.994 | 1,643 | work, up 89% | build fresh and compare |

A crossed limit is a reason to build one fresh index, and it isn't yet a reason to serve it. Growth lowers recall and raises work too, and in [the first section](#more-papers) the graph that had fallen was itself a fresh build. So set the two side by side, at the recall you serve:

- **The fresh build needs less work for that recall, by more than you accept:** serve it. After four turns, the churned graph needs 634 more comparisons a search than the fresh one. A rebuild pays when that saving, over all the searches until the next one, is worth more than the build. Comparisons don't measure a build, so time both on your own machine.
- **The two are about the same:** the collection has changed, and the index hasn't. Widen the search, and write down the new values as the ones to compare with.

Beside the check, record these:

1. **The share of slots removed, and the papers replaced since the last build.** Do it after every batch. A rising share warns of work, and a rising count warns of recall. When either passes the value that it had at your last useful rebuild, run the check that day.

2. **Removed papers that come back.** Search the sample for them after each batch. The churned graph returned 0. If you ever find one, stop serving that index and rebuild it, because it's a fault and no setting will tune it away.

3. **The largest cluster list.** Compare its size with its size at the build, and with the growth of the collection. If it's growing much faster, learn the centres again from every paper.

4. **The embedding model and its version.** Write them beside the index. If either changes, embed every paper again and build a new index, because scores between vectors from two models mean nothing.

5. **Papers that must be erased, each with its deadline.** Being removed doesn't take one off this list. Only a rebuild does, once the old index and its copies are destroyed.

What this chapter decided:

- A changed index is judged against a fresh build of the same papers, by the work each needs for the same recall.
- usearch 2.26.6 is the library for deletes and churn, on 20,000 papers, with one build thread.
- The weekly check watches recall and work together, since some changes show in only one of them.
- A crossed limit leads to one fresh build. If that needs less work for the same recall, serve it; if not, widen the search.
