---
title: "Vector Search"
chapter: "Measure what a search misses"
chapter_id: measure-misses
book: vector-search
edition: 2027.01.3
verified: 2027-01-01
edition_code: Z7TE-BMW3
canonical: https://rollingedition.com/vector-search/measure-misses
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Measure what a search misses,” chapter 2 of Vector Search, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/measure-misses. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Measure what a search misses

By the end of this chapter you can say how much of a result list an index misses, on two kinds of query, and how far to trust the figure.

The title that opened [chapter 1](#find-a-title) lost more than its own paper. Exact search has ten papers for that title, and the default graph, which is faiss's [graph index](#neighbour-graph) at its default settings apart from the metric, returned 6 of them. Chapter 1 counted this title as one loss, and nothing for the other papers that went missing with it. It also counted a title as found once its own paper came back, whatever filled the other nine places. For 268 of the titles that it called found, the graph returned fewer than nine of the ten papers that exact search did.

Then there's the researcher who pastes in the abstract of a paper that isn't in the collection, to see what has been written near it. No paper of its own is there to find, so chapter 1's count can't score that search at all.

This chapter measures all ten places, first for titles and then for abstracts. After that it turns on the measurement itself, and asks whether the index and the reference rank by the same rule, whether the reference gives the same answer every time, and how many queries a figure needs.

## The true ten, and the rule for ties {#ground-truth}

[Exact search](#ask-in-words) gives you the list to compare with, but it leaves one case open: two papers can have the same score. Suppose that four papers score 9, 7, 7 and 5, that they sit in rows 40, 3, 12 and 8 of the table, and that you keep the best two. Row 40 takes the first place, and nothing in the scores says which 7 takes the second. One library may keep row 3 and another row 12, and then two searches that are both right return different lists.

So the book fixes the choice: on a tie, the paper in the lower row comes first, and here that's row 3. Ground truth is the set of right answers that a system's output is scored against. For a vector index, it is the list of true nearest neighbours of each query, found by exact search. In this book that list is ten papers long, with ties broken by row, and we also call it the true ten.

You can see how often the rule matters by running exact search twice. NumPy follows the rule. faiss's flat index, which also compares every paper, breaks ties in an order of its own.

Example `exact-ground-truth` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""The ground truth: exact search in NumPy gives each title's ten best papers, ties broken by row. faiss's flat index,
which also compares every paper, gives the same scores, but can break a tie in another order. The prose's point rests
on the tie count and the two agreement counts."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, titles_found

vectors = store.load_vectors()
query_sets = store.load_queries()
titles, own_rows = query_sets["titles"], query_sets["title_rows"]

# Eleven papers per title, so a tie at the tenth place shows; the true ten are the first ten of these.
exact, exact_scores = exact_top(titles, vectors, k=11)
truth = exact[:, :10]
# In a list sorted best first, two neighbouring scores that are equal are a tie inside the top eleven.
tied = (exact_scores[:, 1:] == exact_scores[:, :-1]).any(1)
print("queries_with_tie_in_top_eleven:", int(tied.sum()))
print("titles_found_exact:", int(titles_found(truth, own_rows).sum()))

flat = faiss.IndexFlatIP(vectors.shape[1])           # exact, in faiss: inner product with every paper
flat.add(vectors)
flat_scores, flat_rows = flat.search(titles, 10)
# The scores agree query by query, as sorted lists: the same ten best scores, whatever order a tie came back in.
assert np.array_equal(np.sort(flat_scores, 1), np.sort(exact_scores[:, :10], 1))
print("faiss_flat_same_order:", int((flat_rows == truth).all(1).sum()))
print("faiss_flat_same_set:", int((np.sort(flat_rows, 1) == np.sort(truth, 1)).all(1).sum()))

# The query whose ten differ: each list kept a different paper of the same score, at the tenth place.
for query in np.flatnonzero((np.sort(flat_rows, 1) != np.sort(truth, 1)).any(1)):
    numpy_row = int(np.setdiff1d(truth[query], flat_rows[query])[0])    # NumPy's pick: the lower row of the tie
    faiss_row = int(np.setdiff1d(flat_rows[query], truth[query])[0])    # faiss's pick: the higher row
    assert numpy_row < faiss_row                                         # the tie rule each library uses
    print("set_differs_numpy_row:", numpy_row)
    print("set_differs_faiss_row:", faiss_row)
    print("set_differs_tied_score:", int(exact_scores[query, 9]))
```

Output:

```text
queries_with_tie_in_top_eleven: 3
titles_found_exact: 1997
faiss_flat_same_order: 1997
faiss_flat_same_set: 1999
set_differs_numpy_row: 50004
set_differs_faiss_row: 79433
set_differs_tied_score: 3219119
```

Ties are rare, and they can still change a list. The two searches agree on every score, and only 3 of the 2,000 titles have a tie among their first eleven papers. For one of those, the tie falls between places ten and eleven. Rows 50004 and 79433 have the same score, NumPy keeps the lower, and faiss keeps the higher. Neither list is wrong. If you charged faiss with a miss there, you'd be measuring the tie rule and not the search, so the [next section](#recall-at-ten) counts hits by score.

## Recall at ten: how much of the list came back {#recall-at-ten}

Count one title by hand before you read any average. This is chapter 1's opening title again, with its [true ten](#ground-truth) beside the ten that the default graph returned. A star marks each paper that is in both lists.

Example `recall-by-hand` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Recall at ten, counted by hand for one title and then for all 2,000: the true ten beside the ten that the default graph
returned. The prose's point rests on how many of the first lost title's true ten came back, and on how many titles have
their own paper found while fewer than nine of their true ten are."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall, titles_found
from lib.graph import faiss_hnsw, faiss_rows

papers = store.load_papers()
vectors = store.load_vectors()
query_sets = store.load_queries()
titles, own_rows = query_sets["titles"], query_sets["title_rows"]

truth, truth_scores = exact_top(titles, vectors, k=10)
found = faiss_rows(faiss_hnsw(vectors, 32, 40), titles, 16)     # the default graph: M 32, efConstruction 40, efSearch 16
graph_scores = returned_scores(titles, vectors, found)          # each returned paper's dot product with its title

# The first lost title by row, the one that opens chapter 1. A star marks a paper that the other list holds too.
own_found = titles_found(found, own_rows)
lost = np.flatnonzero(titles_found(truth, own_rows) & ~own_found)
query = lost[np.argmin(own_rows[lost])]
for place in range(10):
    true_row, graph_row = truth[query, place], found[query, place]
    true_mark = "*" if true_row in found[query] else " "
    graph_mark = "*" if graph_row in truth[query] else " "
    print(f"{place + 1:2}  truth {papers.id[true_row]} {truth_scores[query, place]:.0f} {true_mark}"
          f"  graph {papers.id[graph_row]} {graph_scores[query, place]:.0f} {graph_mark}")
print("first_title_true_ten_returned:", int(np.isin(truth[query], found[query]).sum()))

# A returned paper is a hit when its score is at least the true tenth score, so a tie at that place is never charged.
recall = score_recall(graph_scores, truth_scores[:, 9], 10)
print("recall_titles:", f"{recall.mean():.3f}")
print("queries_below_nine_in_ten_titles:", int((recall < 0.9).sum()))
print("own_paper_found_but_below_nine_in_ten:", int((own_found & (recall < 0.9)).sum()))
print("queries_with_none_titles:", int((recall == 0).sum()))

none = np.flatnonzero(recall == 0)
query = none[np.argmin(own_rows[none])]              # the first by row of the titles that got none of their true ten
assert truth[query, 0] == own_rows[query]            # exact search ranks its own paper first
print("first_title_with_none:", papers.title[own_rows[query]])
print("graph_first_for_it:", papers.title[found[query, 0]])
```

Output:

```text
 1  truth 2609.01662 3681013    graph 2611.12295 3352908 *
 2  truth 2611.12295 3352908 *  graph 2610.30671 3341066 *
 3  truth 2610.30671 3341066 *  graph 2610.07117 3329051 *
 4  truth 2610.07117 3329051 *  graph 2610.15666 3328212 *
 5  truth 2610.15666 3328212 *  graph 2611.13732 3304434 *
 6  truth 2609.35476 3324387    graph 2610.42021 3299275 *
 7  truth 2611.06653 3320394    graph 2610.16895 3297498
 8  truth 2609.34782 3307737    graph 2611.04522 3297250
 9  truth 2611.13732 3304434 *  graph 2611.17549 3295510
10  truth 2610.42021 3299275 *  graph 2609.34384 3294651
first_title_true_ten_returned: 6
recall_titles: 0.917
queries_below_nine_in_ten_titles: 374
own_paper_found_but_below_nine_in_ten: 268
queries_with_none_titles: 8
first_title_with_none: AGI Maze Prediction Datasets: A Compact Benchmark for Learning World Dynamics with Transformers
graph_first_for_it: Temporal Graph Learning of Wearable Actigraphy and Sleep Traces for Modelling Adolescent Crystallized Intelligence
```

Count the stars on the left, and you get 6. The title's own paper heads that column without one. The last four papers on the right have no star either, and each scores lower than every paper that the graph missed. The graph filled the page all the same, with papers from farther away.

That count, out of ten, is the measure. **Recall at k**, for a vector index, is the share of a query's k true nearest neighbours that a search returned among its first k results. It shows what an index lost against exact search. At a tie for tenth place, any of the tied papers counts: the code gives a hit to each returned paper that scores at least as high as the true tenth.

Some titles do far worse. Take `AGI Maze Prediction Datasets: A Compact Benchmark for Learning World Dynamics with Transformers`. Exact search ranks that paper first for its own title. The graph returns none of the true ten, and its first answer is `Temporal Graph Learning of Wearable Actigraphy and Sleep Traces for Modelling Adolescent Crystallized Intelligence`. Someone who asked about training models on mazes gets a paper about readings from wearable sensors. In all, 8 of the 2,000 titles come back with nothing from their true ten.

The average gives no hint of them. Over all 2,000 titles, the default graph's recall is 0.917, which sounds as if every page had about nine of its ten papers. In fact most pages have all ten or nine, and 374 have fewer.

Recall is not relevance. The Primer's [recall@k](https://rollingedition.com/primer-on-search-relevance/s/count-relevant-in-top-k) counts products that judges marked relevant. Ours counts the papers that score nearest the query, whether or not they'd help the person who asked. An index with a recall of 1.000 has lost nothing that exact search would have shown, and that is all it says.

## Two query sets: titles and abstracts {#two-query-sets}

Every query so far has been a title, and [recall on titles](#recall-at-ten) says nothing about the researcher who pastes in an abstract. So the book keeps two query sets. The title queries are chapter 1's 2,000 titles, each with its own paper in the collection. The abstract queries are 2,000 later papers, each embedded from its title and abstract as the collection's papers are. None of them is in the collection, so they have no paper of their own to find, and recall is the measure that both sets share.

What does the default graph score on each?

Example `titles-against-abstracts` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""The same default graph on both query sets: recall at ten for each query, from the titles and from the abstracts. The
prose's point rests on the two means and on the queries below nine in ten. The figure draws each set's recalls sorted
from the worst, so the queries that got none of their true ten show as a tail along the bottom."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall, titles_found
from lib.figures import ACCENT, INK, new_figure, save

vectors = store.load_vectors()
query_sets = store.load_queries()
own_rows = query_sets["title_rows"]

index = faiss.IndexHNSWFlat(vectors.shape[1], 32, faiss.METRIC_INNER_PRODUCT)   # the default graph, every setting written
index.hnsw.efConstruction = 40
index.hnsw.efSearch = 16
index.add(vectors)

recalls = {}
for name in ("titles", "abstracts"):                 # titles first, as the book always reports them
    queries = query_sets[name]
    truth, truth_scores = exact_top(queries, vectors, k=10)
    _, found = index.search(queries, 10)
    recalls[name] = score_recall(returned_scores(queries, vectors, found), truth_scores[:, 9], 10)
    print(f"recall_{name}:", f"{recalls[name].mean():.3f}")
    if name == "titles":                             # an abstract has no paper in the collection, so no title count
        print("titles_found_titles:", int(titles_found(found, own_rows).sum()))
    print(f"queries_below_nine_in_ten_{name}:", int((recalls[name] < 0.9).sum()))
    print(f"queries_with_none_{name}:", int((recalls[name] == 0).sum()))

# Each set sorted from its worst query, so the bottom-left is the queries that got few or none of their true ten.
fig, ax = new_figure(height=2.6)
rank = np.arange(1, len(recalls["titles"]) + 1)
ax.plot(rank, np.sort(recalls["titles"]), color=ACCENT, label="titles")
ax.plot(rank, np.sort(recalls["abstracts"]), color=INK, label="abstracts")
ax.set(xlim=(1, len(rank)), ylim=(-0.03, 1.03), yticks=[0, 0.5, 1.0], xlabel="queries, from the worst to the best",
       ylabel="recall at ten")
ax.legend(loc="lower right")
save(fig, "titles-against-abstracts")
```

Output:

```text
recall_titles: 0.917
titles_found_titles: 1882
queries_below_nine_in_ten_titles: 374
queries_with_none_titles: 8
recall_abstracts: 0.946
queries_below_nine_in_ten_abstracts: 250
queries_with_none_abstracts: 2
figure: figures/titles-against-abstracts.svg
```

It misses more on titles. Recall is 0.917 on titles and 0.946 on abstracts, so a team that tested with abstracts alone would promise more than a researcher typing a title gets. We haven't measured the cause, so we report the difference and don't explain it.

The gap is widest among the worst queries. 374 titles get fewer than nine of their true ten, against 250 abstracts, and 8 titles get none, against 2. Figure 2.1 sorts each set from its worst query to its best. Both lines start at zero and end flat at 1.0, and the titles' line takes longer to climb.

*Figure 2.1. Recall at ten for 2,000 title queries and 2,000 abstract queries, sorted from the worst.*

![Two lines of recall at ten, one for titles and one for abstracts, each sorted from its worst query: both climb from 0 to 1, and the titles line climbs later](https://rollingedition.ai/books/vector-search/2027.01.3/figures/titles-against-abstracts.svg)

A recall without its query set is half a figure, so this book names the set each time. [Chapter 3](#nprobe-dial) shows what happens to a setting that was chosen on one set and used on the other.

## Same measure: does the index score what the truth scores? {#same-measure}

[Chapter 1](#find-a-title) had to tell the default graph to use the inner product, because faiss's constructor measures squared distance unless told otherwise. Suppose that someone had left that out. Would the figures have shown it?

Squared distance takes the difference between two vectors at each position, squares it and adds up the results. When all the papers have the same length, it ranks them as the dot product does. When they don't, it counts a paper's extra length against it. Take the query (10, 0) and two papers, (8, 7) and (7, 6). Their dot products with the query are 80 and 70, so the first is nearer. Their squared distances are 4 + 49 = 53 and 9 + 36 = 45, so the second is nearer. The first paper is the longer one, and squared distance charged it for that.

The collection's vectors are far closer in length than those two. To the nearest whole number, the shortest is 1,999 long and the longest 2,001, a difference that comes from [rounding their numbers](#the-collection). To see whether so little can matter, run exact search by squared distance and score its lists against the truth. It skips no paper, so whatever it misses is the measure's doing.

Example `wrong-metric-by-default` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Exact search by squared L2 distance, scored against the dot-product truth. Every vector is about the same length, so the
two measures should nearly agree, and the queries where their top tens differ are where the measure, not the index,
costs recall. The prose's point rests on the two recalls and the count of queries whose top tens differ."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall, titles_found

vectors = store.load_vectors()
query_sets = store.load_queries()
own_rows = query_sets["title_rows"]

# Each vector's length, to the nearest whole number: all near 2,000, so the two measures should rank nearly alike.
lengths = np.linalg.norm(vectors.astype(np.float64), axis=1)
print("shortest_vector_length:", f"{int(np.rint(lengths.min())):,}")
print("longest_vector_length:", f"{int(np.rint(lengths.max())):,}")

# Exact search in squared L2 distance. IndexFlatL2 has no dot product, and the smaller distance comes first.
flat = faiss.IndexFlatL2(vectors.shape[1])
flat.add(vectors)
for name in ("titles", "abstracts"):
    queries = query_sets[name]
    truth, truth_scores = exact_top(queries, vectors, k=10)      # the dot-product truth
    _, by_distance = flat.search(queries, 10)
    recall = score_recall(returned_scores(queries, vectors, by_distance), truth_scores[:, 9], 10)
    differ = (np.sort(by_distance, 1) != np.sort(truth, 1)).any(1)   # the two top tens are not the same set
    print(f"recall_{name}:", f"{recall.mean():.3f}")
    print(f"queries_that_differ_{name}:", f"{int(differ.sum()):,}")
    # The first place, compared on its own: the nearest paper under the two measures, query by query.
    print(f"top_paper_differs_{name}:", f"{int((by_distance[:, 0] != truth[:, 0]).sum()):,}")
    if name == "titles":
        print("titles_found_l2:", f"{int(titles_found(by_distance, own_rows).sum()):,}")
```

Output:

```text
shortest_vector_length: 1,999
longest_vector_length: 2,001
recall_titles: 0.993
queries_that_differ_titles: 134
top_paper_differs_titles: 0
titles_found_l2: 1,997
recall_abstracts: 0.993
queries_that_differ_abstracts: 144
top_paper_differs_abstracts: 17
```

It's enough to change the ten for 134 of the 2,000 title queries, and for 144 of the abstract queries. For 17 of the abstracts, even the first paper is a different one.

The usual figures don't give it away. Recall is 0.993 on titles and 0.993 on abstracts, which most reviewers would pass, and the count of titles found is 1,997, the same as with the dot product. Put an index on top of this mistake, and you'd blame the index for misses that none of its settings can repair. Some engines have no dot product to offer, and [chapter 9](#one-file-search-too) uses one.

**Working rule:** Before you read an index's recall, run exact search with the index's own measure and score it against the truth. If it comes to less than 1.000, the two measures differ, so change the index's. Where the engine gives you no choice, print that figure beside the index's recall, so nobody tunes the index to win back what the measure lost.

## Whole numbers: the same scores in any order {#whole-numbers}

A reference also has to give the same answer every time, and with ordinary decimal vectors that isn't certain. A computer keeps a fixed number of significant digits, so an addition can round, and what it rounds away depends on what was added before. Suppose that it kept two significant digits. Start at 1.0 and add 0.04 twice, and each addition rounds back to 1.0. Add the two small numbers first, and 0.08 plus 1.0 rounds to 1.1. A dot product here adds 384 products, and a library may add them in whatever order suits the processor.

[Chapter 1](#the-collection) rounded the vectors to whole numbers to rule this out. Each product is then a whole number, and no running total goes above the two lengths multiplied together, about 4 million. A 32-bit float holds every whole number up to about 16.7 million. Nothing is ever rounded, so every order gives the same score.

The example tests that claim directly. It scores one title against all 100,000 papers twice, adding the 384 products from first to last and then from last to first. It does so with the whole numbers, and again with the same vectors divided by 2,000, which makes them decimals. It also runs faiss's flat index on one, two and four threads.

Example `same-answer-any-thread-count` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.3:

```python
"""Two ways to change the order of the work, and what each does to exact search: more threads, and the 384 products of a dot
product added from last to first. The prose's point rests on the two counts of scores that change with the order, none
with whole numbers and most with decimals, and on the tie that decimals break."""
import lib                                           # fixes threads and seeds before any numerical library loads

import hashlib

import faiss
import numpy as np
from threadpoolctl import threadpool_limits

from lib import store
from lib.exact import exact_top

vectors = store.load_vectors()
titles = store.load_queries()["titles"]

flat = faiss.IndexFlatIP(vectors.shape[1])
flat.add(vectors)
hashes = []
for threads in (1, 2, 4):
    with threadpool_limits(limits=threads):          # BLAS and OpenMP both, the threads faiss may use
        faiss.omp_set_num_threads(threads)
        _, rows = flat.search(titles, 10)
    hashes.append(hashlib.sha256(rows.tobytes()).hexdigest()[:10])     # the ten rows of every title, in order
assert hashes == hashes[:1] * 3, hashes              # the same answer at every thread count
print("top_ten_hash:", hashes[0])


def dot_forward_and_backward(title, papers):
    """The dot product of one title with every paper, summed from the first dimension to the last and from the last to
    the first. np.cumsum adds one term at a time, left to right, so the order is the order of the array. np.sum and the
    matrix product may group the additions in blocks that depend on the processor, so they are not used here."""
    products = papers * title                        # 384 float32 products for each paper
    # cumsum, not sum: a running total, one term at a time, so its order is ours and not the processor's
    forward = np.cumsum(products, axis=1, dtype=np.float32)[:, -1]
    backward = np.cumsum(products[:, ::-1], axis=1, dtype=np.float32)[:, -1]
    return forward, backward


top, top_scores = exact_top(titles, vectors, k=11)
query = np.flatnonzero(top_scores[:, 9] == top_scores[:, 10])[0]    # the title whose tenth and eleventh papers tie
tenth, eleventh = top[query, 9], top[query, 10]
for name, scale in (("whole_numbers", 1), ("decimals", 2000)):      # divided by 2,000, the vectors are decimals
    title, scaled = titles[query] / np.float32(scale), vectors / np.float32(scale)
    forward, backward = dot_forward_and_backward(title, scaled)
    print(f"scores_changed_{name}:", f"{int((forward != backward).sum()):,}")
    print(f"largest_change_{name}:", f"{np.abs(forward - backward).max():.7f}")
    for scores in (forward, backward):               # whole numbers keep the tie, and decimals break it
        assert (scores[tenth] == scores[eleventh]) == (scale == 1)
```

Output:

```text
top_ten_hash: 1b52fb812a
scores_changed_whole_numbers: 0
largest_change_whole_numbers: 0.0000000
scores_changed_decimals: 90,195
largest_change_decimals: 0.0000012
```

Reversing the order changes 0 of the whole-number scores and 90,195 of the 100,000 decimal ones. Each change is tiny, 0.0000012 at most, and few lists would show it. But this is the title whose tenth and eleventh papers [tie](#ground-truth), and in decimals they no longer do, in either order. Rounding has settled which paper is tenth, before the tie rule can apply.

The threads make no difference either: the ten papers for every title come back the same, in the same order, at all three counts. That check couldn't have made the case alone, because more threads needn't change the order of the additions. Whether a graph comes out the same on several threads is another question, and [chapter 4](#build-with-threads) takes it up.

Other people's exact searches do go wrong in this way. A 2026 preprint, [arXiv 2611.22474](https://arxiv.org/abs/2611.22474), ran 20 library and database configurations on queries built to provoke rounding and overflow, and each configuration returned a wrong top ten for at least one query that applied to it. It gives no rate for ordinary data. Neither error can reach the truth in this book, because its sums are exact. If your vectors are decimals, we recommend computing the truth in 64-bit floats, which round far less.

## How many queries are enough? {#how-many-queries-are-enough}

The default graph's [recall on titles](#recall-at-ten) is 0.917, but only 2,000 titles were asked, and the collection has 100,000. Another 2,000 would have held a few more of the bad ones, or a few fewer, and given a slightly different figure. So beside the figure you want to know how far off it could be from the luck of the draw.

You could find out by drawing another 2,000 titles, and another, and watching the recall move. Usually you have only the queries you have. The bootstrap lets those stand in for the rest. Ours were drawn from the collection at random, so good and bad titles should turn up among them about as often as they do in the whole collection.

Write each title's recall on a card, and put the 2,000 cards in a hat. Draw one, note it, put it back, and go on until you've noted 2,000. Because each card goes back, some come up twice and some never, so the mean of the draw lands a little away from 0.917, as another sample's would. Do all of that 10,000 times, sort the 10,000 means, and cut off the lowest 2.5 per cent and the highest 2.5 per cent. The range that's left is the bootstrap interval. A bootstrap interval is a range for a figure measured on a sample, found by redrawing the sample many times, with repeats, working out the figure again each time and keeping the middle of those results, usually 95 per cent. It estimates how far another sample could have moved the figure. *Evaluating LLM Applications* covers [the bootstrap](https://rollingedition.com/evaluating-llm-applications/s/bootstrap-over-items) in full.

To see what the number of queries buys, suppose that we had stopped after 50 titles, or after 200:

Example `how-many-queries` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""How far a recall figure can be trusted at three query counts: the default graph's mean recall on the first 50, 200 and
2,000 title queries, each with a bootstrap interval. The prose's point rests on the three widths."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, returned_scores, score_recall

vectors = store.load_vectors()
query_sets = store.load_queries()
titles = query_sets["titles"]

truth, truth_scores = exact_top(titles, vectors, k=10)
index = faiss.IndexHNSWFlat(vectors.shape[1], 32, faiss.METRIC_INNER_PRODUCT)   # the default graph, every setting written
index.hnsw.efConstruction = 40
index.hnsw.efSearch = 16
index.add(vectors)
_, found = index.search(titles, 10)
recall = score_recall(returned_scores(titles, vectors, found), truth_scores[:, 9], 10)   # one number per title query

for size in (50, 200, 2000):
    sample = recall[:size]                           # the titles were drawn at random, so the first few are a random sample too
    rng = np.random.default_rng(0)
    draws = rng.integers(0, size, size=(10_000, size))   # 10,000 draws of `size` cards, each card put back
    means = sample[draws].mean(1)
    print(f"recall_{size}_queries:", f"{sample.mean():.3f}")
    low, high = np.percentile(means, [2.5, 97.5])    # the middle 95 per cent of the resampled means
    print(f"interval_{size}_queries:", f"{low:.3f} to {high:.3f}")
    print(f"width_{size}_queries:", f"{high - low:.3f}")
```

Output:

```text
recall_50_queries: 0.912
interval_50_queries: 0.860 to 0.956
width_50_queries: 0.096
recall_200_queries: 0.927
interval_200_queries: 0.907 to 0.947
width_200_queries: 0.040
recall_2000_queries: 0.917
interval_2000_queries: 0.910 to 0.924
width_2000_queries: 0.013
```

Fifty titles leave the answer wide open. Their interval runs from 0.860 to 0.956, so the graph might be losing one paper in seven, or fewer than one in twenty. With all 2,000, it runs from 0.910 to 0.924.

Narrowing it gets expensive. As a rule, you need four times as many queries to halve the width. Going from 200 titles to 2,000 takes ten times as many, and the width falls to about a third, from 0.040 to 0.013. With as few as 50, treat the interval itself as rough, because one or two very bad titles more or fewer would change its width.

An interval covers the luck of which titles were drawn, and nothing else. It doesn't tell you about abstracts, about another build of the graph or about next year's collection.

**Working rule:** Put the interval beside any recall that a decision rests on. If you need recall to clear a bar, ask enough queries that the whole interval is above it. To compare two indexes, don't check whether their intervals overlap. Ask both the same queries, take the difference for each query, and put the interval on that, as [chapter 10](#gate-a-change) does.

## When recall misleads {#when-recall-misleads}

A recall can be right and still mislead whoever reads it. On this collection it did so in four ways, and a fifth waits for the day the collection changes. Each has something to record beside the figure:

- **The average hides the worst pages.** A recall of 0.917 on titles includes 8 titles that got [nothing from their true ten](#recall-at-ten). Record how many queries got none.
- **One query set speaks for everyone.** The default graph scores 0.946 on abstracts. Keep [a set for each way](#two-query-sets) that people search, and record its name with its figure.
- **Index and truth measure different things.** Exact search by squared distance reached only 0.993 on titles. Record [the measure](#same-measure) that each one uses.
- **Too few queries carry three decimals.** Fifty titles gave 0.912, with an interval 0.096 wide. Record [the count and the interval](#how-many-queries-are-enough).
- **The truth is out of date.** Ground truth belongs to the papers it was computed over. Add a month of papers without computing it again, and a paper that arrived since isn't in anyone's true ten, so an index that never returns it is charged with nothing. Record which papers the truth covers, and compute it again when they change.

The chapter settled four things that the rest of the book relies on:

- The truth is exact search by dot product, with ties broken by row.
- A returned paper is a hit when it scores at least as high as the true tenth.
- Each recall names its query set, and titles come first.
- An interval comes from 10,000 draws over the queries that were asked.

An average tells you how the index does on the whole. The researcher at the desk gets one page, so keep the count of the worst pages beside it.
