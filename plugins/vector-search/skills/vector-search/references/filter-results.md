---
title: "Vector Search"
chapter: "Filter without losing results"
chapter_id: filter-results
book: vector-search
edition: 2027.01.3
verified: 2027-01-01
edition_code: Z7TE-BMW3
canonical: https://rollingedition.com/vector-search/filter-results
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Filter without losing results,” chapter 5 of Vector Search, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/filter-results. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Filter without losing results

By the end of this chapter you can predict how much a filter will empty a page, measure recall under a filter, and choose, for each filter, between scanning the papers that pass and searching the graph widely enough to find them.

A researcher types a title into the finder and asks for papers from one day only: 2609.22228 [cs] Assessing Adversarial Robustness of Latent Reasoning Models. The page comes back empty. Yet the collection holds 1,774 papers from that day, and one of them is 2610.06666 [cs] What Matters for Latent Reasoning with Flow Matching. Exact search ranks it 12th for this title, two places below the ten that the finder took before it looked at the date.

Under that filter, 83.8% of the title queries come back with nothing. The papers are there, and the search stops before it reaches them.

There are two repairs: scan the papers that pass, or filter inside the graph's walk with a search wide enough to find them. The second has a trap in it. A width tuned on the size of a filter alone can lose two-thirds of the right papers. Every recall here is for title queries.

## Cut the ten, and count what is left {#after-the-search}

**Post-filtering** is running a search first and then removing the results that fail a condition. It works with any index, but a strict condition can leave few results or none. The finder of [chapter 1](#the-filter-comes-last) filters this way, so its page depends on how many of the ten nearest papers happen to pass.

You can work out what to expect. The one day holds 1,774 of the 100,000 papers, or 1.8%. If the day of a paper has nothing to do with the question, each of the ten has a 1.8% chance of being from that day. Ten such chances leave 0.18 papers on the page on average. The chance that all ten miss is 0.982 multiplied by itself ten times, or about 84%.

Example `filter-after` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Filter after the search: the graph's ten nearest papers for each title, then each filter's cut. The point rests on how
many of the ten survive, on how many pages end up empty, and on what asking for 100 or 1,000 papers instead would do."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.filters import FILTERS, filter_mask
from lib.graph import faiss_hnsw, faiss_rows

papers, vectors, queries = store.load_papers(), store.load_vectors(), store.load_queries()
titles = queries["titles"]
masks = {name: filter_mask(rule) for name, rule in FILTERS}   # True for the papers that each filter lets through
graph = faiss_hnsw(vectors, 16, 80)                     # M 16, efConstruction 80, as in chapter 4
ten = faiss_rows(graph, titles, 64)                     # the ten nearest per title at width 64, with no filter
longer = exact_top(titles, vectors, k=1000)[0]          # the true 1,000 nearest: the most that a longer list could hold

left = masks["one_day"][ten].sum(1)                     # how many of each title's ten are from the one day
empty = np.flatnonzero(left == 0)[0]                    # the first title whose page is empty
day_rows = masks["one_day"].nonzero()[0]
best = exact_top(titles[empty:empty + 1], vectors, k=1, allowed=day_rows)[0][0, 0]   # that day's nearest paper to it
for label, row in (("opening_title", queries["title_rows"][empty]), ("opening_missed", best)):
    print(f"{label}: {papers.id[row]} [{papers.group[row]}] {papers.title[row]}")
print("opening_missed_rank:", 1 + int((vectors @ titles[empty] > vectors[best] @ titles[empty]).sum()))
print("queries:", len(titles))

for name, allowed in masks.items():
    left = allowed[ten].sum(1)
    print(f"{name}_papers:", f"{int(allowed.sum()):,}")
    print(f"{name}_left_of_ten: {left.mean():.2f}")
    print(f"{name}_share_with_none: {np.mean(left == 0):.1%}")
    for asked in (100, 1000):
        left = allowed[longer[:, :asked]].sum(1)
        print(f"{name}_share_with_none_of_{asked}: {np.mean(left == 0):.1%}")
        print(f"{name}_share_under_ten_of_{asked}: {np.mean(left < 10):.1%}")
```

Output:

```text
opening_title: 2609.22228 [cs] Assessing Adversarial Robustness of Latent Reasoning Models
opening_missed: 2610.06666 [cs] What Matters for Latent Reasoning with Flow Matching
opening_missed_rank: 12
queries: 2000
econ_papers: 709
econ_left_of_ten: 0.06
econ_share_with_none: 97.0%
econ_share_with_none_of_100: 90.3%
econ_share_under_ten_of_100: 98.8%
econ_share_with_none_of_1000: 64.6%
econ_share_under_ten_of_1000: 92.5%
one_day_papers: 1,774
one_day_left_of_ten: 0.18
one_day_share_with_none: 83.8%
one_day_share_with_none_of_100: 18.2%
one_day_share_under_ten_of_100: 100.0%
one_day_share_with_none_of_1000: 0.0%
one_day_share_under_ten_of_1000: 2.4%
one_week_papers: 10,050
one_week_left_of_ten: 1.06
one_week_share_with_none: 32.8%
one_week_share_with_none_of_100: 0.0%
one_week_share_under_ten_of_100: 40.0%
one_week_share_with_none_of_1000: 0.0%
one_week_share_under_ten_of_1000: 0.0%
cc_by_papers: 42,058
cc_by_left_of_ten: 4.29
cc_by_share_with_none: 1.1%
cc_by_share_with_none_of_100: 0.0%
cc_by_share_under_ten_of_100: 0.0%
cc_by_share_with_none_of_1000: 0.0%
cc_by_share_under_ten_of_1000: 0.0%
```

The count agrees: 0.18 papers left on average, and 83.8% of pages empty. The same count for four filters is set out below, with two more columns for what a longer list would have done: the last two cut the true 100 and the true 1,000 nearest papers instead of the ten.

| Filter and its papers | Left of ten | Empty pages | Empty after 100 | Empty after 1,000 |
| --- | --- | --- | --- | --- |
| econ, 709 papers | 0.06 | 97.0% | 90.3% | 64.6% |
| one day, 1,774 papers | 0.18 | 83.8% | 18.2% | 0.0% |
| one week, 10,050 papers | 1.06 | 32.8% | 0.0% | 0.0% |
| CC BY 4.0, 42,058 papers | 4.29 | 1.1% | 0.0% | 0.0% |

Asking for more is the usual workaround, and for the one day it nearly works. With 1,000 papers to cut from, no page is empty, and only 2.4% hold fewer than ten.

The same 1,000 leave 64.6% of the econ pages empty. By the arithmetic above, 1,000 papers should hold about seven from economics. They hold none for most titles, because economics papers lie close to one another and most titles are about something else. How long the list must be depends on where the passing papers lie as well as on how many there are, and no single length suits every filter. The filter has to act before the ten are taken.

## Scan the papers that pass {#scan-the-survivors}

If the [ten were taken too early](#after-the-search), take them later: set aside the papers that don't pass, compare the question with every one that does, and keep the best ten.

That puts two ideas together. **Pre-filtering** is applying a condition before a search ranks anything, so that only the items that meet it can take a place in the results. An **exact scan** is [exact search](#ask-in-words) over a chosen set of candidates, with no index to skip any. Its results are the true nearest, and it costs one comparison for each candidate. Here the candidates are the papers that pass.

The scan also settles what a right answer is. **Recall under a filter** is the share of a query's k nearest items, chosen only from those that pass the filter, that a search returned among its first k results. When fewer than k items pass, it is the share of all that pass. Here ten are asked for, as in [chapter 2](#recall-at-ten). Suppose that only three papers pass and a search returns two of them. Dividing by ten would give 0.2 to a search that could never have scored above 0.3, so its recall is two out of three.

A scan's [work](#inverted-file), the number of vectors that it compares with the question, is the number of papers that pass.

Example `scan-what-is-left` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Scan the papers that pass: exact search over only the papers a filter lets through. The truth under a filter is the
exact ten among those papers, and the scan reaches it by comparing the query with each of them and no others. faiss's
flat index, given a selector of the same papers, checks the scan: two routes, the same ten."""
import lib                                              # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, score_recall
from lib.filters import FILTERS, filter_mask, selector_batch

vectors = store.load_vectors()
titles = store.load_queries()["titles"]
flat = faiss.IndexFlatIP(vectors.shape[1])              # inner product, named as in every faiss constructor
flat.add(vectors)
print("queries:", len(titles))

for name, rule in FILTERS:
    if name not in ("econ", "one_day", "one_week"):
        continue
    passing = filter_mask(rule).nonzero()[0]            # the rows the filter lets through, in row order
    _, scan_scores = exact_top(titles, vectors, allowed=passing)
    selector = selector_batch(passing)                  # kept alive for the whole faiss search
    flat_scores, _ = flat.search(titles, 10, params=faiss.SearchParameters(sel=selector))   # distances, then rows
    assert np.array_equal(np.sort(scan_scores, 1), np.sort(flat_scores, 1))
    recall = score_recall(scan_scores, flat_scores[:, -1], min(10, len(passing)))
    print(f"work_{name}: {len(passing):,}")
    if name == "econ":
        print("recall_econ_titles:", f"{recall.mean():.3f}")
```

Output:

```text
queries: 2000
work_econ: 709
recall_econ_titles: 1.000
work_one_day: 1,774
work_one_week: 10,050
```

Each scan is checked against faiss's flat index limited to the same papers, and the scores agree for every title. An econ search takes 709 comparisons, fewer than the 978 that the graph of [chapter 4](#search-width) makes with no filter at all. A one-day search takes 1,774, and a one-week search takes 10,050.

So the rarer the filter, the better the scan. For the two filters that emptied most pages in the last section, the exact answer takes less than twice the comparisons of a walk. Comparisons aren't time, though, and here the difference favours the scan: it can read its vectors in order, while [a walk fetches each one from wherever it lies](#graph-against-clusters).

The scan becomes expensive as the filter widens. One week costs ten times a walk, and CC BY 4.0 would cost more than forty. For filters like those, you'd want the index to do the filtering.

## Filter inside the walk {#inside-the-index}

A graph can't leave out the papers that a filter rejects. Its [walk](#neighbour-graph) reaches a paper only through the links of another, and a rejected paper may hold the only link to one that passes. So the filter has to work during the walk.

**In-search filtering** is checking a condition while an index is being searched, so that only items that meet it can enter the results, though the search may pass through others on its way. faiss does this in [its graph search](https://raw.githubusercontent.com/facebookresearch/faiss/v1.16.1/faiss/impl/HNSW.cpp) by keeping two lists. The first is the walk's own, as wide as the search width. It takes papers whether they pass or not, it gives the next paper to open, and it alone ends the walk. The second is the answer: each paper that the walk scores goes onto it if the paper passes and is among the best ten so far.

[Chapter 4](#neighbour-graph) walked five papers by hand, and the same five show what follows. Paper A scores 1 and links to B and C. B scores 5 and links to A and D. C scores 4 and links to A and E. D scores 2, and E, the nearest, scores 7. Say that only D and E pass the filter, and that you want one paper.

At width 1, the walk starts at A, scores B and C, and moves to B. From B it scores D. D is too low for the walk's list, but it passes, so it goes onto the answer. Nothing beats B, so the walk stops and the answer is D. The page is full, and it holds the wrong paper. If only E had passed, the page would be empty.

At width 2, the walk keeps C as well, opens it, and scores E. E passes, scores higher than D, and replaces it, so the page holds the right paper. If only E had passed, width 2 would still have found it, where width 1 left the page empty. The filter was the same both times. What changed is how far the walk went.

So in faiss, a filter can neither lengthen a walk nor turn it toward the papers that pass. The walk scores the same papers as it would with no filter, and the answer is whatever happens to pass among them. A walk of 978 comparisons should meet about 17 papers from the one day, if they were scattered evenly, and about seven from economics. Seven can't fill a page of ten.

Example `filter-inside` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Filter inside the search: the graph and the clusters reject papers while they search. Each compares the same papers as
with no filter, so its work doesn't change and a rare filter leaves short lists. The point rests on the recall of the
graph at width 64, of the clusters at 16 lists, and of the graph at width 512, where its work is nearer the clusters'."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.filters import (FILTERS, cluster_index, clusters_search, filter_mask, graph_recall, graph_search, recall_at_ten,
                         selector_batch, selector_bitmap)
from lib.graph import faiss_hnsw
from lib.ivf import probe_work

vectors = store.load_vectors()
titles = store.load_queries()["titles"]
graph = faiss_hnsw(vectors, 16, 80)
centres, sizes, clusters = cluster_index(vectors, 316)
graph_work = graph_search(graph, titles, 64)[1]
print("queries:", len(titles))
print("graph_work_unfiltered:", round(graph_work))
print("graph_512_work:", f"{round(graph_search(graph, titles, 512)[1]):,}")
print("clusters_work_titles:", f"{round(probe_work(titles, centres, sizes, 16).mean()):,}")   # rejected papers are counted too

for name, rule in FILTERS:
    mask = filter_mask(rule)
    passing = mask.nonzero()[0]
    truth = exact_top(titles, vectors, allowed=passing)[1]

    rows, work = graph_search(graph, titles, 64, selector_batch(passing))
    assert work == graph_work                           # the same walk as with no filter
    recall, short = recall_at_ten(vectors, titles, rows, truth, len(passing))
    full = (rows >= 0).all(1)                           # faiss marks an empty slot with row -1
    print(f"graph_{name}_recall_titles: {recall.mean():.3f}")
    print(f"graph_{name}_short: {short:,}")
    print(f"graph_{name}_full_with_a_miss: {int((recall[full] < 1).sum()):,} of {int(full.sum()):,}")
    print(f"graph_{name}_recall_short_lists_scanned: {np.where(full, recall, 1).mean():.3f}")   # a scan is exact
    print(f"graph_512_{name}_recall_titles: {graph_recall(graph, vectors, titles, passing, 512)[0].mean():.3f}")

    rows = clusters_search(clusters, titles, 16, selector_bitmap(mask))
    recall, short = recall_at_ten(vectors, titles, rows, truth, len(passing))
    print(f"clusters_{name}_recall_titles: {recall.mean():.3f}")
    print(f"clusters_{name}_short: {short:,}")
```

Output:

```text
queries: 2000
graph_work_unfiltered: 978
graph_512_work: 4,674
clusters_work_titles: 5,598
graph_econ_recall_titles: 0.101
graph_econ_short: 1,814
graph_econ_full_with_a_miss: 160 of 186
graph_econ_recall_short_lists_scanned: 0.966
graph_512_econ_recall_titles: 0.297
clusters_econ_recall_titles: 0.251
clusters_econ_short: 1,316
graph_one_day_recall_titles: 0.552
graph_one_day_short: 191
graph_one_day_full_with_a_miss: 1,785 of 1,809
graph_one_day_recall_short_lists_scanned: 0.610
graph_512_one_day_recall_titles: 0.950
clusters_one_day_recall_titles: 0.817
clusters_one_day_short: 0
graph_one_week_recall_titles: 0.852
graph_one_week_short: 0
graph_one_week_full_with_a_miss: 1,371 of 2,000
graph_one_week_recall_short_lists_scanned: 0.852
graph_512_one_week_recall_titles: 0.992
clusters_one_week_recall_titles: 0.900
clusters_one_week_short: 0
graph_cc_by_recall_titles: 0.941
graph_cc_by_short: 0
graph_cc_by_full_with_a_miss: 688 of 2,000
graph_cc_by_recall_short_lists_scanned: 0.941
graph_512_cc_by_recall_titles: 0.996
clusters_cc_by_recall_titles: 0.932
clusters_cc_by_short: 0
```

A **short list** is a search result that holds fewer items than were asked for, although the collection has more that qualify. Out of 2,000 titles, econ leaves 1,814 short lists, and the one day leaves 191. The example also asserts that no filter changes the graph's work.

| Filter | Graph, width 64: recall | Short lists | Graph, width 512: recall | Clusters, 16 lists: recall |
| --- | --- | --- | --- | --- |
| econ | 0.101 | 1,814 | 0.297 | 0.251 |
| one day | 0.552 | 191 | 0.950 | 0.817 |
| one week | 0.852 | 0 | 0.992 | 0.900 |
| CC BY 4.0 | 0.941 | 0 | 0.996 | 0.932 |

Widening the walk helps, as it did by hand. At width 512 the graph makes 4,674 comparisons, and its one-day recall rises to 0.950.

The [clusters](#inverted-file) are filtered in the same way, inside the lists that a search opens. At their usual 16 lists they do better than the graph at width 64 on the three rarer filters, but only by comparing 5,598 vectors. The graph at width 512 compares fewer than that and is ahead under all four. The rest of the chapter therefore uses the graph.

Your code can detect a short list. faiss puts row -1 in each empty slot, so count them, and scan instead when there are any. For econ that lifts recall to 0.966. For the one day it lifts recall only to 0.610, because most of the damage there is on full pages: 1,785 of 1,809 full lists lack at least one of the true ten, as D's page did. When ten or more papers pass, a short list proves that something is missing. A full one proves nothing, and only measured recall will tell you.

## Unrelated questions walk away from the papers that pass {#related-questions}

The [last section](#inside-the-index) estimated what a walk would meet by supposing that the passing papers are scattered evenly. For the one day they nearly are: the [arithmetic](#after-the-search) that assumed it matched the count. For a subject they aren't, and then the question matters as much as the filter.

Take the hep-th filter, which passes the 1,407 papers in high-energy theory.

Example `related-or-random` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Does a question related to the filter change the answer? A title is related when its own paper is in the filter's
group; a computer-science title is not. Each set of titles runs under the real group filter, and under a random filter
that lets through as many papers. The point rests on each recall, and on how many of a title's 1,000 nearest papers pass
the filter. The figure draws random filters as a line, with computer-science titles."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top
from lib.figures import save
from lib.filters import draw_share_recall, filter_mask, graph_recall, group_rule, random_filter
from lib.graph import faiss_hnsw

papers = store.load_papers()
vectors = store.load_vectors()
queries = store.load_queries()
titles, own = queries["titles"], queries["title_rows"]
groups = papers.group.to_numpy()[own]                   # each title's own paper's group: the question's field
graph = faiss_hnsw(vectors, 16, 80)
rng = np.random.default_rng(0)
cs = titles[groups == "cs"]
points = []
LABELS = {"econ_related": (-8, -3, "right"), "econ_cs": (8, 2, "left"),   # where each dot's label sits, in points
          "hep_th_related": (0, 8, "center"), "hep_th_cs": (8, 2, "left")}

for group in ("econ", "hep-th"):
    word = group.replace("-", "_")
    real = filter_mask(group_rule(group)).nonzero()[0]         # the papers in the group
    print(f"{word}_papers: {len(real):,}")
    drawn = random_filter(len(real) / store.N, rng).nonzero()[0]   # as many papers, chosen at random
    for kind, questions in (("related", titles[groups == group]), ("cs", cs)):
        nearest = exact_top(questions, vectors, k=1000)[0]     # about as many papers as the walk compares
        for filter_kind, allowed in (("real", real), ("random", drawn)):
            recall, short, _ = graph_recall(graph, vectors, questions, allowed, 64)
            label = f"{word}_{kind}_{filter_kind}"
            print(f"{label}_questions: {len(questions):,}")
            print(f"{label}_recall_titles: {recall.mean():.3f}")
            print(f"{label}_short: {short:,}")
            print(f"{label}_passing_of_nearest_1000: {np.isin(nearest, allowed).sum(1).mean():,.1f}")
            if filter_kind == "real":
                points.append((f"{group}, {'computer science' if kind == 'cs' else kind}", len(real) / store.N, recall.mean(), len(questions),
                               LABELS[f"{word}_{kind}"]))

shares = np.geomspace(0.001, 0.5, 7)                    # random filters from 0.1% to 50% of the papers
line = [graph_recall(graph, vectors, cs, random_filter(s, rng).nonzero()[0], 64)[0].mean() for s in shares]
save(draw_share_recall(shares, line, points), "recall-by-share-let-through")
```

Output:

```text
econ_papers: 709
econ_related_real_questions: 16
econ_related_real_recall_titles: 0.838
econ_related_real_short: 1
econ_related_real_passing_of_nearest_1000: 113.4
econ_related_random_questions: 16
econ_related_random_recall_titles: 0.287
econ_related_random_short: 15
econ_related_random_passing_of_nearest_1000: 6.6
econ_cs_real_questions: 900
econ_cs_real_recall_titles: 0.115
econ_cs_real_short: 813
econ_cs_real_passing_of_nearest_1000: 3.8
econ_cs_random_questions: 900
econ_cs_random_recall_titles: 0.343
econ_cs_random_short: 798
econ_cs_random_passing_of_nearest_1000: 6.7
hep_th_papers: 1,407
hep_th_related_real_questions: 27
hep_th_related_real_recall_titles: 0.870
hep_th_related_real_short: 1
hep_th_related_real_passing_of_nearest_1000: 259.9
hep_th_related_random_questions: 27
hep_th_related_random_recall_titles: 0.493
hep_th_related_random_short: 6
hep_th_related_random_passing_of_nearest_1000: 15.0
hep_th_cs_real_questions: 900
hep_th_cs_real_recall_titles: 0.008
hep_th_cs_real_short: 899
hep_th_cs_real_passing_of_nearest_1000: 0.2
hep_th_cs_random_questions: 900
hep_th_cs_random_recall_titles: 0.510
hep_th_cs_random_short: 196
hep_th_cs_random_passing_of_nearest_1000: 14.8
figure: figures/recall-by-share-let-through.svg
```

Two kinds of question are put to it. Related ones are titles whose own paper is in hep-th. The others are computer-science titles, as from a researcher who left the filter on from an earlier search. Beside the real filter runs a random one that passes as many papers, and the same is done for econ. Each row also counts how many of the 1,000 papers nearest the title pass, since a walk at width 64 compares about that many.

| Filter and titles (questions) | Passing, of the nearest 1,000 | Recall | Random filter: passing | Random filter: recall |
| --- | --- | --- | --- | --- |
| econ, related (16) | 113.4 | 0.838 | 6.6 | 0.287 |
| econ, computer science (900) | 3.8 | 0.115 | 6.7 | 0.343 |
| hep-th, related (27) | 259.9 | 0.870 | 15.0 | 0.493 |
| hep-th, computer science (900) | 0.2 | 0.008 | 14.8 | 0.510 |

A computer-science title has about 15 papers from the random filter among its nearest 1,000, and almost none from high-energy theory: 0.2 on average. The papers that pass are in another part of the graph, and the walk is heading for the question. Its recall is 0.008, and 899 of its 900 lists are short.

A related title starts where the passing papers are, so the filter hardly gets in its way. Sixteen and 27 related titles are too few to fix a rate, but in both groups their recall is well above the random filter's.

Figure 5.1 draws both kinds against selectivity. **Selectivity** is the share of a collection that a filter passes, so a low selectivity means a filter that few items pass. Along the dashed line, random filters behave as you'd hope: the more they pass, the higher the recall. The real filters don't keep to the line. Related titles sit above it and computer-science titles below it, and hep-th, which passes twice as many papers as econ, has the lower recall of the two for computer science.

*Figure 5.1. Recall at ten against the share of papers that a filter lets through: random filters as a dashed line, subject filters as labelled dots.*

![Under real subject filters, related titles have higher recall than a random filter of the same size gives, and computer-science titles have lower](https://rollingedition.ai/books/vector-search/2027.01.3/figures/recall-by-share-let-through.svg)

A filter's selectivity is therefore half of what you need. The other half is whether the questions come from inside the filter or from outside it. A test set drawn only from economists would pass the econ filter and tell you nothing about anyone else who uses it.

## Choose a scan or a width for each filter {#a-routing-rule}

You now have two ways to run a filter. A scan is exact and costs the papers that pass. The graph costs what its width costs, and its recall has to be measured. For each filter that the finder offers, which should it use?

Size suggests an answer. Take a random filter that passes as many papers as yours, find the narrowest width at which the graph reaches the recall you want, and use the cheaper of that width and a scan. Tuning such a rule takes no questions about your filter, only its size. Tune it here on the [tuning half](#nprobe-dial) of the titles, with recall 0.9 as the bar. That bar is this chapter's own, low enough for either method to win. Then run each choice on the judging half.

Example `route-by-size` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Scan, or search inside the graph? Two rules choose for each filter. The first is tuned on a random filter that lets
through as many papers. The second is tuned on the filter itself, and holds questions from inside it and from outside it
to the same bar, recall 0.9. The point rests on how each choice does for the outside questions of the judging half."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.filters import (ONE_WEEK, filter_mask, flat_index, group_rule, interval, narrowest_width, random_filter,
                         run_route, submitted_between)
from lib.graph import faiss_hnsw

BAR = 0.9                                               # this chapter's own bar
RULES = {"math": group_rule("math"), "cs": group_rule("cs"), "quant_ph": group_rule("quant-ph"),
         "one_week": submitted_between(*ONE_WEEK)}

vectors, queries = store.load_vectors(), store.load_queries()
titles, own = queries["titles"], queries["title_rows"]
tuning, judging = store.tune_judge(len(titles))         # each rule chooses on the first half and is judged on the second
graph, flat = faiss_hnsw(vectors, 16, 80), flat_index(vectors)
rng = np.random.default_rng(0)

for name, rule in RULES.items():
    mask = filter_mask(rule)
    passing = mask.nonzero()[0]
    inside = mask[own]                                  # a question is inside when its own paper passes the filter
    alike = random_filter(len(passing) / store.N, rng).nonzero()[0]   # as many papers, drawn at random
    everyone = np.ones(len(tuning), dtype=bool)
    by_size = narrowest_width(graph, vectors, titles[tuning], alike, [everyone], BAR)
    by_kind = narrowest_width(graph, vectors, titles[tuning], passing, [inside[tuning], ~inside[tuning]], BAR)

    kinds = inside[judging]
    print(f"{name}_papers: {len(passing):,}")
    print(f"{name}_questions: {kinds.sum():,} inside, {(~kinds).sum():,} outside")
    print(f"{name}_random_recall: {run_route(by_size, graph, flat, vectors, titles[judging], alike)[0].mean():.3f}")
    for label, width in (("by_size", by_size), ("by_kind", by_kind)):
        recall, work = run_route(width, graph, flat, vectors, titles[judging], passing)
        print(f"{name}_{label}_choice: {'scan' if width is None else f'width {width}'}")
        print(f"{name}_{label}_recall_inside: {recall[kinds].mean():.3f}")
        print(f"{name}_{label}_recall_outside: {recall[~kinds].mean():.3f}")
        print(f"{name}_{label}_interval_outside: {interval(recall[~kinds])}")
        print(f"{name}_{label}_work: {round(work):,}")
```

Output:

```text
math_papers: 20,757
math_questions: 203 inside, 797 outside
math_random_recall: 0.915
math_by_size_choice: width 64
math_by_size_recall_inside: 0.929
math_by_size_recall_outside: 0.344
math_by_size_interval_outside: 0.322 to 0.367
math_by_size_work: 974
math_by_kind_choice: width 2048
math_by_kind_recall_inside: 1.000
math_by_kind_recall_outside: 0.906
math_by_kind_interval_outside: 0.893 to 0.918
math_by_kind_work: 12,441
cs_papers: 46,011
cs_questions: 455 inside, 545 outside
cs_random_recall: 0.948
cs_by_size_choice: width 64
cs_by_size_recall_inside: 0.960
cs_by_size_recall_outside: 0.530
cs_by_size_interval_outside: 0.499 to 0.559
cs_by_size_work: 974
cs_by_kind_choice: width 1024
cs_by_kind_recall_inside: 0.997
cs_by_kind_recall_outside: 0.910
cs_by_kind_interval_outside: 0.896 to 0.924
cs_by_kind_work: 7,672
quant_ph_papers: 4,246
quant_ph_questions: 48 inside, 952 outside
quant_ph_random_recall: 0.947
quant_ph_by_size_choice: width 256
quant_ph_by_size_recall_inside: 0.983
quant_ph_by_size_recall_outside: 0.347
quant_ph_by_size_interval_outside: 0.327 to 0.368
quant_ph_by_size_work: 2,772
quant_ph_by_kind_choice: scan
quant_ph_by_kind_recall_inside: 1.000
quant_ph_by_kind_recall_outside: 1.000
quant_ph_by_kind_interval_outside: 1.000 to 1.000
quant_ph_by_kind_work: 4,246
one_week_papers: 10,050
one_week_questions: 113 inside, 887 outside
one_week_random_recall: 0.935
one_week_by_size_choice: width 128
one_week_by_size_recall_inside: 0.942
one_week_by_size_recall_outside: 0.933
one_week_by_size_interval_outside: 0.926 to 0.940
one_week_by_size_work: 1,639
one_week_by_kind_choice: width 128
one_week_by_kind_recall_inside: 0.942
one_week_by_kind_recall_outside: 0.933
one_week_by_kind_interval_outside: 0.926 to 0.940
one_week_by_kind_work: 1,639
```

| Filter and its papers | Choice by size | Recall, random filter | Recall, questions inside | Recall, questions outside |
| --- | --- | --- | --- | --- |
| math, 20,757 papers | width 64 | 0.915 | 0.929 | 0.344 |
| computer science, 46,011 papers | width 64 | 0.948 | 0.960 | 0.530 |
| quantum physics, 4,246 papers | width 256 | 0.947 | 0.983 | 0.347 |
| one week, 10,050 papers | width 128 | 0.935 | 0.942 | 0.933 |

On random filters the rule keeps its word, and for one week it does too. For the three subjects it fails. A question is inside a filter when its own paper passes, and those questions clear the bar. From outside, a math search returns about a third of the papers that it should: 0.344. Being large doesn't save a filter. Computer science passes nearly half the collection, and its outside questions get 0.530.

The rule was tuned on filters whose papers are everywhere, and a subject's papers aren't. So tune on the filter itself, and make both kinds of question reach the bar separately. Averaging them would let the inside questions hide the others.

Follow that for quantum physics. The width starts at 32 and doubles. The inside questions reach 0.9 early, but the outside ones are still below it when the graph's work passes 4,246 comparisons. A scan costs exactly that and misses nothing, so the search for a width stops there, and the filter is scanned. For math the scan would cost 20,757, which leaves the graph room to go on widening until both kinds reach the bar.

| Filter | Choice by both kinds | Recall, questions inside | Recall, questions outside | Work per query; of a scan |
| --- | --- | --- | --- | --- |
| math | width 2048 | 1.000 | 0.906 | 12,441; 20,757 |
| computer science | width 1024 | 0.997 | 0.910 | 7,672; 46,011 |
| quantum physics | scan | 1.000 | 1.000 | 4,246; 4,246 |
| one week | width 128 | 0.942 | 0.933 | 1,639; 10,050 |

On titles that played no part in the tuning, every filter reaches 0.9 for both kinds of question. One week keeps the width that its size gave it, so the second rule costs nothing where the first was right.

Two of those results are close. For outside questions, the 95% [bootstrap interval](#how-many-queries-are-enough) runs from 0.893 to 0.918 for math and from 0.896 to 0.924 for computer science, and both start below the bar. If 0.9 is a promise to someone, ask for the lower end of the interval to reach it. That may take the next width up, so compare its work with the scan's again.

The price is high as well. A math search makes about 13 times the comparisons that it made at width 64, and the inside questions, which were already served, pay it too. It is still cheaper than a scan, and it is what the filter costs when anyone may ask anything.

Some engines attack that cost in the graph itself. [Qdrant](https://qdrant.tech/documentation/manage-data/indexing/) scans below a size threshold and can add links for the fields that you filter on. [Weaviate](https://docs.weaviate.io/weaviate/concepts/filtering) changes the walk, and recommends its method when a filter has "low correlation with the query vector", which is the outside question under another name. Neither is measured in this chapter. The test above applies to them unchanged: two kinds of question, one bar for each.

**Working rule:** For each filter that you offer, find the narrowest width at which questions from inside it and from outside it both reach your bar, and use the graph at that width if it makes fewer comparisons than a scan. Otherwise scan. When you have no such questions for a filter, scan it, however large it is, until you do. The size of a filter is enough only when it has nothing to do with the subject, as with a date.

## Keep permission out of the filter {#what-a-filter-is-not}

It's tempting to use the same mechanism for a different job, and hide the papers that a reader isn't allowed to see. Look at what the filter was in every example. It was an argument to one search, passed by the code that called it. Leave the argument out and the same index returns the other papers, with no error. And [inside the walk](#inside-the-index) the rejected papers were still read and scored. A filter shapes an answer, and nothing about it checks who asked.

A permission has to hold when the caller forgets it. So put the check in the layer where readers sign in, and have that layer add the condition to every search. Databases have such a layer for tables: in [*Data Governance as Code*](https://rollingedition.com/data-governance-as-code/s/narrow-by-attribute), a policy turns facts about the reader into a row filter, which the engine adds to the query. If you put one in front of an index, tune its filters as you would any other. A permission often follows a department or a subject, and those are the filters that [size alone gets wrong](#a-routing-rule).

## Run filters in service {#filters-in-service}

A choice between a scan and a width is made once, on one collection and one set of questions. Both will change, so keep what you'd need to make the choice again.

1. **Record the choice for each filter with its evidence.** Keep the width or the word "scan", the recall for inside and for outside questions, how many questions of each kind there were, and the work. Measure all of it again after any rebuild, and whenever the library or the settings change.

2. **Count the papers that pass, on a schedule.** The count is a scan's whole cost. In a growing collection, a fixed day becomes a smaller share, and a subject passes more papers every week. When a scanned filter's count rises above the work of a width that reached the bar, tune it again.

3. **Count the empty slots in each answer, by filter.** Row -1 marks them in faiss. When a list is short and more papers pass than it holds, scan for that question and log it. A filter whose short lists increase is being asked more questions from outside.

4. **Log the questions that arrive with each filter.** A title tells you its field, but a typed question doesn't, so sample some and sort them into inside and outside by hand. If the outside ones are missing from your test set, its recall describes other people's searches.

What this chapter decided:

- Under a filter, recall is measured against the exact ten among the papers that pass.
- A filter is scanned unless the graph reaches the bar for fewer comparisons, for questions from inside and from outside the filter alike.
- The bar of 0.9 on titles is the one used in this chapter, and the index target from [chapter 3](#nprobe-dial) is unchanged.
- A filter is never used as a permission.
