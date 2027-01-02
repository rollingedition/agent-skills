---
title: "Vector Search"
chapter: "Search only the nearest clusters"
chapter_id: nearest-clusters
book: vector-search
edition: 2027.01.4
verified: 2027-01-01
edition_code: 8EY5-35ZH
canonical: https://rollingedition.com/vector-search/nearest-clusters
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Search only the nearest clusters,” chapter 3 of Vector Search, Edition 2027.01.4, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/nearest-clusters. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Search only the nearest clusters

By the end of this chapter you can sort a collection into clusters, search only the few nearest to a question, and choose how many to open on one set of queries while reporting on another.

A mathematician types a title about modular curves of prime level into the finder. Before exact search answers, it compares that title with all 46,011 computer science papers in the collection, and with every paper on galaxies and proteins too. Almost all of that is waste, and a person could say so at a glance. The finder can't, because [a score](#what-near-means) exists only once the comparison has been made.

So the sorting has to happen before anyone asks. If papers that point the same way are filed together in advance, a search can compare the title with one stand-in for each group, and open only the groups whose stand-ins score well. The risk is as plain as the gain: a paper in a group that stays shut is never compared, and the finder won't say that it was skipped. This chapter builds such an index, then measures both sides of that bargain.

## Where clusters come from {#k-means-by-hand}

Nobody has to name the groups. Picture six papers as dots on a sheet, three towards the left edge and three towards the right, and two centres dropped at random, both among the dots on the left. File each dot under the centre nearest to it. One centre gets a dot or two on the left, and the other gets the rest, including everything on the right. Now move each centre to the middle of its own dots. The second centre is pulled to the right, so when the dots are filed again, the ones on the left that it had taken go over to the first centre. File, move, and repeat, and the two centres drift apart until each sits among three dots.

That loop is called k-means. K-means is an algorithm that sorts points into a chosen number of groups. It files each point under its nearest centre, moves each centre to the mean of its points, and repeats until little changes, which keeps each group's points close to its centre. A cluster is a group of points that a clustering method puts together because they lie near one another. In k-means, it is the set of points filed under the same centre.

The finder ranks by dot product, so its clusters must use the same measure of near. After each move we rescale the centre to length 2,000, the length that [chapter 1](#what-near-means) gave every paper, because otherwise a longer centre would attract papers by its length alone. Spherical k-means is k-means that compares points by direction: each joins the centre with the highest dot product, and each centre is rescaled to a fixed length after it moves. That is the form used here. On the whole collection the loop starts from 316 papers picked at random and runs for 15 rounds. Watch how many papers change list in each. Whether 316 is a good number comes [later](#the-rule-of-thumb).

Example `clusters-by-hand` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""k-means written out one round at a time, on all 100,000 papers and 316 centres, and then the fields of the papers that
each list ends up holding. The point rests on the papers that change list each round, and on the lists' commonest fields."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import ivf, store

LISTS = 316
ROUNDS = 15

papers = store.load_papers()
vectors = store.load_vectors()
rng = np.random.default_rng(0)

# Start: 316 papers picked at random, their vectors rounded to whole numbers, are the first centres.
centres = np.rint(vectors[rng.choice(len(vectors), LISTS, replace=False)]).astype(np.float32)
previous = None
for rnd in range(1, ROUNDS + 1):
    # Assign: every paper goes to the centre with the highest dot product. np.argmax takes the first centre on a tie.
    assigned = (vectors @ centres.T).argmax(1)
    if previous is not None:
        print(f"moved_round_{rnd:02d}:", f"{int(np.count_nonzero(assigned != previous)):,}")
    previous = assigned

    # Update: each centre with papers moves to the mean of them, summed in float64, rescaled to length 2,000 and
    # rounded. A centre with no papers keeps its value.
    sizes = np.bincount(assigned, minlength=LISTS)
    means = np.zeros((LISTS, vectors.shape[1]), dtype=np.float64)
    for c in np.flatnonzero(sizes):
        means[c] = vectors[assigned == c].astype(np.float64).sum(0) / sizes[c]
    full = sizes > 0
    means = means[full] / np.linalg.norm(means[full], axis=1, keepdims=True) * 2000
    centres[full] = np.rint(means)                   # the centres the next round files papers under

# The lists are the papers filed under the final centres.
assigned = (vectors @ centres.T).argmax(1)
sizes = np.bincount(assigned, minlength=LISTS)
print("moved_in_last_round:", f"{int(np.count_nonzero(assigned != previous)):,}")
print("list_smallest:", int(sizes.min()))
print("list_median:", int(np.median(sizes)))
print("list_largest:", int(sizes.max()))

# lib's version updates each centre's sum only for the papers that changed list. Same centres, bit for bit.
assert np.array_equal(ivf.kmeans(vectors, LISTS, rounds=ROUNDS), centres)

# How mixed the lists are: a table of lists by fields, and the share of each list that its commonest field holds.
fields, field_of = np.unique(papers.group.to_numpy(), return_inverse=True)
counts = np.zeros((LISTS, len(fields)), dtype=int)
np.add.at(counts, (assigned, field_of), 1)               # add.at counts every repeat of a pair; counts[...] += 1 would not
share = counts.max(1) / sizes
print("lists_mostly_one_field:", int((share > 0.5).sum()))
print("lists_nine_tenths_one_field:", int((share >= 0.9).sum()))
for label, c in (("most_mixed", share.argmin()), ("largest", sizes.argmax())):
    top = np.argsort(-counts[c], kind="stable")[:3]      # stable: fields with equal counts stay in alphabetical order
    print(f"list_{label}_fields:", ", ".join(f"{fields[f]} {counts[c, f]:,}" for f in top), f"of {sizes[c]:,}")
```

Output:

```text
moved_round_02: 41,842
moved_round_03: 18,368
moved_round_04: 11,353
moved_round_05: 7,968
moved_round_06: 6,230
moved_round_07: 4,904
moved_round_08: 4,085
moved_round_09: 3,492
moved_round_10: 3,076
moved_round_11: 2,773
moved_round_12: 2,430
moved_round_13: 2,213
moved_round_14: 1,979
moved_round_15: 1,751
moved_in_last_round: 1,464
list_smallest: 68
list_median: 308
list_largest: 699
lists_mostly_one_field: 280
lists_nine_tenths_one_field: 142
list_most_mixed_fields: math 83, cond-mat 78, nlin 73 of 308
list_largest_fields: cs 692, q-fin 3, econ 2 of 699
```

Most of the sorting happens early. In round 2, 41,842 papers change list, and by round 15 only 1,751 do, because the centres move less as their papers settle. The loop hasn't finished: 1,464 papers would still move if it ran again. Fifteen rounds is a budget that we set, and a search doesn't need the centres to be final. It needs only that every paper is filed under the centres it will be searched with.

Even a loop that ran until nothing moved would not have found the one right grouping. It stops at a grouping that another round can't change, and a different random start ends in a different one.

The loop never sees a field, yet it mostly recovers them. In 280 of the 316 lists, more than half the papers share a field, and in 142 at least nine in ten do. Don't read a cluster as a topic, though. The three commonest fields in the most mixed list are math 83, cond-mat 78, nlin 73 of 308 papers, and its papers have in common only that this centre scored highest with them.

`ivf.kmeans`, which the rest of the book calls, gives the same centres bit for bit. It is faster because it updates each centre's sum only for the papers that changed list.

## Count one search in the inverted file {#inverted-file}

With the papers filed, the title about modular curves can skip most of them. The structure it searches is an inverted file, which faiss shortens to IVF. An inverted file, in vector search, is a vector index that sorts the vectors into clusters and keeps a list of the vectors in each. A search opens only the few lists whose cluster centres lie nearest the query, and skips the rest. It does that in three steps:

1. Compare the query with all 316 centres.
2. Pick the centres that score highest.
3. Compare the query with every paper on those centres' lists, and return the ten that score best.

Probing is opening one of the clusters of an inverted file during a search, and comparing the query with every vector on its list. The more clusters a search probes, the less it misses and the more it costs. `nprobe` is the number of clusters that a search probes. Here the title goes through the three steps twice, probing one cluster and then 16.

Example `ivf-by-hand` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""One search of the inverted file worked by hand, for a title about modular curves, with one list opened and then 16. The
point rests on its comparisons and on how many of its true ten come back; faiss then repeats the search on every abstract."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store

QUERY = 1437                                         # a math title whose true ten are spread over several lists

papers, vectors, queries = store.load_papers(), store.load_vectors(), store.load_queries()
title, own_row, abstracts = queries["titles"][QUERY], queries["title_rows"][QUERY], queries["abstracts"]
computer_science = papers.group.to_numpy() == "cs"
print("title:", f"[{papers.group.iloc[own_row]}]", papers.title.iloc[own_row])
print("computer_science_papers:", f"{int(computer_science.sum()):,}")

centres = ivf.kmeans(vectors, 316)
assigned = ivf.assign(vectors, centres)
lists = ivf.inverted_lists(assigned, len(centres))   # for each centre, the rows of the papers filed under it

true_ten = exact.exact_top(title[None], vectors)[0][0]          # [None] makes a batch of one; [0][0] is its row numbers
print("lists_holding_its_true_ten:", len(np.unique(assigned[true_ten])))
nearest = np.argsort(-(centres @ title), kind="stable")         # step 1: score every centre; a tie goes to the first
for nprobe in (1, 16):
    opened = np.concatenate([lists[c] for c in nearest[:nprobe]])     # step 2: open the lists of the nearest centres
    scores = vectors[opened] @ title                                  # step 3: score every paper on those lists
    first_ten = opened[np.lexsort((opened, -scores))[:10]]            # best score first; the lower row wins a tie
    print(f"papers_on_lists_nprobe_{nprobe}:", f"{len(opened):,}")
    print(f"work_nprobe_{nprobe}:", f"{len(centres) + len(opened):,}")
    print(f"true_ten_found_nprobe_{nprobe}:", f"{len(np.intersect1d(first_ten, true_ten)):,}")
print("computer_science_compared_nprobe_16:", int(computer_science[opened].sum()))

# The same three steps for every abstract, in lib. Recall is against the tenth score of exact search, column 9.
rows, scores, work = ivf.ivf_search(abstracts, vectors, centres, lists, 16)
tenth = exact.exact_top(abstracts, vectors)[1][:, 9]
print("recall_abstracts:", f"{exact.score_recall(scores, tenth, 10).mean():.3f}")
print("work_abstracts:", f"{round(work.mean()):,}")
print("work_cheapest_abstract:", f"{int(work.min()):,}")
print("work_costliest_abstract:", f"{int(work.max()):,}")

# faiss on the same centres and lists. It puts the larger row first on a tie, so its ten are sorted again by score, then
# by the lower row, before they are compared.
index = ivf.faiss_ivf(vectors, centres, assigned)
index.nprobe = 16
faiss_rows = index.search(abstracts, 10)[1]
order = np.lexsort((faiss_rows, -exact.returned_scores(abstracts, vectors, faiss_rows)), axis=1)
assert np.array_equal(np.take_along_axis(faiss_rows, order, 1), rows)
```

Output:

```text
title: [math] Cuspidal Class Number Formulae for Intermediate Modular Curves of Prime Level
computer_science_papers: 46,011
lists_holding_its_true_ten: 4
papers_on_lists_nprobe_1: 189
work_nprobe_1: 505
true_ten_found_nprobe_1: 5
papers_on_lists_nprobe_16: 5,366
work_nprobe_16: 5,682
true_ten_found_nprobe_16: 10
computer_science_compared_nprobe_16: 112
recall_abstracts: 0.975
work_abstracts: 5,655
work_cheapest_abstract: 3,754
work_costliest_abstract: 7,598
```

One list is cheap and not enough. It holds 189 papers, so with the centres the search makes 505 comparisons, and it returns only 5 of the title's [true ten](#ground-truth). Nothing went wrong in the scoring. The true ten are filed in 4 different lists, and the search opened one of them. A paper's list is fixed when the index is built, so however close a paper is to the query, a search that doesn't open its list can't return it.

Sixteen lists bring back all 10, for 5,682 comparisons. The waste that this chapter opened on is nearly gone: of the 46,011 computer science papers, the search compared the title with 112.

Those totals are what this book calls work. A search's work is how many stored vectors or codes it compares with the query, with an index's own centres counted. Exact search's work is always 100,000. Chapter 1's graph has work too: the 588 papers that it compared with each title are the same count. We count comparisons and not seconds because the count is the same on every machine.

One title proves little, so the example also runs the 2,000 [abstract queries](#two-query-sets) at 16 lists. On average they get 0.975 of their true ten back, for 5,655 comparisons each. faiss's inverted file, given the same centres and lists, returns the same ten papers for every one of them, so the sections that follow use faiss to search.

## Choose how many lists to open {#nprobe-dial}

If you don't set `nprobe`, faiss opens one list: [its header file](https://raw.githubusercontent.com/facebookresearch/faiss/v1.16.1/faiss/IndexIVF.h) gives 1 as the default. On this collection, that default finds 1,090 of the 2,000 titles. Nearly half the people who type a title exactly would be told, in effect, that the paper isn't there.

More lists find more, and cost more. The way to see the exchange is a sweep: run the same queries at 1, 2, 4 and so on up to 64 lists, and record recall, the share of the true ten that come back, and work at each.

Example `probe-sweep` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""How many lists to open: faiss's inverted file on the 316 centres at nprobe 1 to 64. The point rests on the setting
picked on the tuning abstracts, and on what that setting then scores on the judging half of each set."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store
from lib.figures import ACCENT, INK, new_figure, save

TARGET = 0.97                                        # the recall that the pick must reach on the tuning abstracts
NPROBES = (1, 2, 4, 8, 16, 32, 64)

vectors, queries = store.load_vectors(), store.load_queries()
centres = ivf.kmeans(vectors, 316)
assigned = ivf.assign(vectors, centres)
sizes = np.bincount(assigned, minlength=len(centres))
index = ivf.faiss_ivf(vectors, centres, assigned)

recall, work = {}, {}
for name in ("titles", "abstracts"):
    tenth = exact.exact_top(queries[name], vectors)[1][:, 9]       # exact search's tenth score; at or above it is a hit
    for nprobe in NPROBES:
        index.nprobe = nprobe
        rows = index.search(queries[name], 10)[1]
        recall[name, nprobe] = exact.score_recall(exact.returned_scores(queries[name], vectors, rows), tenth, 10)
        work[name, nprobe] = ivf.probe_work(queries[name], centres, sizes, nprobe).mean()   # centres counted too
        print(f"recall_{name}_nprobe_{nprobe}: {recall[name, nprobe].mean():.3f}")
        print(f"work_{name}_nprobe_{nprobe}: {work[name, nprobe]:,.0f}")
        if name == "titles":
            print(f"titles_found_nprobe_{nprobe}:", f"{int(exact.titles_found(rows, queries['title_rows']).sum()):,}")

# The pick reads the tuning half (even positions) of the abstracts and nothing else.
tuning, judging = store.tune_judge(len(queries["abstracts"]))
chosen = min(nprobe for nprobe in NPROBES if recall["abstracts", nprobe][tuning].mean() >= TARGET)
print("chosen_nprobe:", chosen)
for nprobe in (chosen // 2, chosen):                 # the sweep doubles, so half the pick is the setting just below it
    print(f"tuning_recall_abstracts_nprobe_{nprobe}: {recall['abstracts', nprobe][tuning].mean():.3f}")
for name in ("abstracts", "titles"):
    print(f"judged_recall_{name}: {recall[name, chosen][judging].mean():.3f}")

# Work grows by nearly a factor of two at each step, so its axis is logarithmic. Each line is named beside its nprobe 4
# point, on the side away from the other line.
fig, ax = new_figure()
for name, colour, side, offset in (("titles", ACCENT, "left", (8, -10)), ("abstracts", INK, "right", (-8, 4))):
    ax.plot([work[name, n] for n in NPROBES], [recall[name, n].mean() for n in NPROBES], marker="o", color=colour)
    ax.annotate(name, (work[name, 4], recall[name, 4].mean()), xytext=offset, textcoords="offset points", ha=side,
                color=colour)
ax.set(xscale="log", xlabel="work per query, vectors compared (log scale)", ylabel="recall at ten")
save(fig, "probe-sweep")
```

Output:

```text
recall_titles_nprobe_1: 0.462
work_titles_nprobe_1: 657
titles_found_nprobe_1: 1,090
recall_titles_nprobe_2: 0.623
work_titles_nprobe_2: 993
titles_found_nprobe_2: 1,400
recall_titles_nprobe_4: 0.766
work_titles_nprobe_4: 1,667
titles_found_nprobe_4: 1,658
recall_titles_nprobe_8: 0.875
work_titles_nprobe_8: 2,996
titles_found_nprobe_8: 1,799
recall_titles_nprobe_16: 0.942
work_titles_nprobe_16: 5,598
titles_found_nprobe_16: 1,891
recall_titles_nprobe_32: 0.980
work_titles_nprobe_32: 10,708
titles_found_nprobe_32: 1,947
recall_titles_nprobe_64: 0.994
work_titles_nprobe_64: 20,807
titles_found_nprobe_64: 1,969
recall_abstracts_nprobe_1: 0.524
work_abstracts_nprobe_1: 665
recall_abstracts_nprobe_2: 0.698
work_abstracts_nprobe_2: 1,015
recall_abstracts_nprobe_4: 0.840
work_abstracts_nprobe_4: 1,693
recall_abstracts_nprobe_8: 0.931
work_abstracts_nprobe_8: 3,030
recall_abstracts_nprobe_16: 0.975
work_abstracts_nprobe_16: 5,655
recall_abstracts_nprobe_32: 0.993
work_abstracts_nprobe_32: 10,819
recall_abstracts_nprobe_64: 0.999
work_abstracts_nprobe_64: 20,987
chosen_nprobe: 16
tuning_recall_abstracts_nprobe_8: 0.938
tuning_recall_abstracts_nprobe_16: 0.978
judged_recall_abstracts: 0.972
judged_recall_titles: 0.944
figure: figures/probe-sweep.svg
```

*Figure 3.1. Recall at ten against work, from 1 to 64 lists opened.*

![Two lines of recall at ten against work on a log scale, one for titles and one for abstracts. The abstracts line is higher at every setting, and both lines flatten towards the right, where each step nearly doubles the work.](https://rollingedition.ai/books/vector-search/2027.01.4/figures/probe-sweep.svg)

Each step buys less than the one before. In Figure 3.1, both lines climb steeply and then flatten. Going from 8 lists to 16 takes recall on titles from 0.875 to 0.942. Going from 32 to 64 adds far less, from 0.980 to 0.994, and it costs about ten thousand more comparisons a query. The curve has no corner that says "stop here", so someone has to say how much recall is enough.

That is the target: the recall that a setting must reach. This book's target is 0.97 on abstracts. We chose it, and nothing in the data did.

A target brings a trap with it. If you try seven settings and keep one that passes, the queries that you tried them on helped to choose it, and it may have passed partly by luck. So we split each query set in two. The tuning half, the 1,000 queries at even positions, is used to choose a setting. The judging half, the 1,000 at odd positions, is used to report how that setting did.

The pick is `nprobe` 16. On the tuning half of the abstracts, 8 lists reach 0.938, which is short of the target, and 16 reach 0.978. The judging half gives 0.972. That is the figure to report, and it still meets the target.

People who type titles get less. On the judging half of the titles the same setting scores 0.944, below the target, because no title was used in the choice. Over all 2,000 titles it finds 1,891. A setting tuned on one kind of query promises nothing about another. We leave the shortfall standing for now, so that later chapters compare with one fixed setting, and [chapter 10](#tune-then-judge) repairs it by setting the target on both sets.

**Working rule:** Set a target first, then take the smallest `nprobe` on your sweep that reaches it on the tuning half, and report the judging half with the work beside it. Do this for each kind of query that you serve. If the next setting down comes close to the target, try the values in between, because a sweep that doubles can step over a cheaper one.

## How many clusters to build {#the-rule-of-thumb}

`nprobe` can change with every search. The number of clusters can't, because changing it means building the index again. Our 316 is the square root of 100,000, a common first count, and it comes from the simplest version of the cost.

Suppose that all lists are the same length. With N papers in K clusters, each list holds N/K papers, so a search that opens one list makes K + N/K comparisons. Few clusters mean long lists, and many clusters mean many centres to compare. The total is smallest when the two parts are equal, which is when K is the square root of N.

But we don't open one list. A search that opens p lists makes K + pN/K comparisons, and that is smallest when K is the square root of p times N. For the 16 lists that we open, it comes to 1,265 clusters, four times as many. The formula can't settle the matter either, because it holds p still. Shorter lists hold less of the true ten, so with more clusters a search has to open more of them.

Published advice doesn't settle it. faiss's [guidelines for choosing an index](https://github.com/facebookresearch/faiss/wiki/Guidelines-to-choose-an-index), read on Dec 31, 2026, suggest 4 to 16 times the square root for the clustering step of an index under a million vectors, which is 1,265 to 5,060 here. The same page puts the least training data at 30 vectors for each cluster, and that caps this collection at about 3,300. [pgvector's README](https://github.com/pgvector/pgvector/blob/v0.8.7/README.md) suggests a thousandth of the rows up to a million, which is 100. The two start more than ten times apart, so we measure.

We build 158, 316 and 1,265 clusters, and compare them twice: first with 16 lists open in each, then with as many as each needs to reach 0.97 on the tuning half of the abstracts.

Example `how-many-clusters` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""How many lists to build: 158, 316 and 1,265, compared first at one nprobe and then at the recall each has to reach. The
point rests on the work at the smallest nprobe that reaches the target on the tuning abstracts, for each count."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store

TARGET = 0.97                                        # the recall that each count must reach on the tuning abstracts

vectors, queries = store.load_vectors(), store.load_queries()
tuning, judging = store.tune_judge(len(queries["abstracts"]))
# Exact search's tenth score for each query: a returned paper that scores at least this much is a hit.
tenth = {name: exact.exact_top(queries[name], vectors)[1][:, 9] for name in ("titles", "abstracts")}


def search(index, name, nprobe):
    """The rows that faiss returns for one query set at one nprobe, and the recall of each query."""
    index.nprobe = nprobe
    rows = index.search(queries[name], 10)[1]
    return rows, exact.score_recall(exact.returned_scores(queries[name], vectors, rows), tenth[name], 10)


for lists in (158, 316, 1265):                       # half the square root of 100,000, the root itself, and four times it
    centres = ivf.kmeans(vectors, lists)
    assigned = ivf.assign(vectors, centres)
    sizes = np.bincount(assigned, minlength=lists)
    index = ivf.faiss_ivf(vectors, centres, assigned)
    # Open one more list at a time until the tuning half of the abstracts reaches the target.
    needed = next(n for n in range(1, lists + 1) if search(index, "abstracts", n)[1][tuning].mean() >= TARGET)
    rows, titles = search(index, "titles", needed)
    print(f"lists_{lists}_nprobe_16_recall_abstracts: {search(index, 'abstracts', 16)[1].mean():.3f}")
    print(f"lists_{lists}_at_target_nprobe:", needed)
    print(f"lists_{lists}_at_target_judged_recall_abstracts: {search(index, 'abstracts', needed)[1][judging].mean():.3f}")
    print(f"lists_{lists}_at_target_recall_titles: {titles.mean():.3f}")
    print(f"lists_{lists}_at_target_titles_found:", f"{int(exact.titles_found(rows, queries['title_rows']).sum()):,}")
    for label, nprobe in (("nprobe_16", 16), ("at_target", needed)):
        work = ivf.probe_work(queries["abstracts"], centres, sizes, nprobe).mean()     # the centres are counted too
        print(f"lists_{lists}_{label}_work_abstracts: {work:,.0f}")
```

Output:

```text
lists_158_nprobe_16_recall_abstracts: 0.986
lists_158_at_target_nprobe: 10
lists_158_at_target_judged_recall_abstracts: 0.968
lists_158_at_target_recall_titles: 0.935
lists_158_at_target_titles_found: 1,872
lists_158_nprobe_16_work_abstracts: 10,629
lists_158_at_target_work_abstracts: 6,766
lists_316_nprobe_16_recall_abstracts: 0.975
lists_316_at_target_nprobe: 14
lists_316_at_target_judged_recall_abstracts: 0.967
lists_316_at_target_recall_titles: 0.931
lists_316_at_target_titles_found: 1,876
lists_316_nprobe_16_work_abstracts: 5,655
lists_316_at_target_work_abstracts: 5,003
lists_1265_nprobe_16_recall_abstracts: 0.921
lists_1265_at_target_nprobe: 33
lists_1265_at_target_judged_recall_abstracts: 0.965
lists_1265_at_target_recall_titles: 0.932
lists_1265_at_target_titles_found: 1,897
lists_1265_nprobe_16_work_abstracts: 2,657
lists_1265_at_target_work_abstracts: 4,062
```

| Clusters | Recall at `nprobe` 16 | Work at `nprobe` 16 | `nprobe` to reach the target | Work at the target |
| --- | --- | --- | --- | --- |
| 158 | 0.986 | 10,629 | 10 | 6,766 |
| 316 | 0.975 | 5,655 | 14 | 5,003 |
| 1,265 | 0.921 | 2,657 | 33 | 4,062 |

At a fixed `nprobe`, the comparison misleads. The 158 clusters look best, with recall of 0.986 on abstracts, but only because 16 of their long lists hold about a tenth of the collection. Held to the same target, the order turns round. The 1,265 clusters have to open 33 lists where the 316 open 14, and they still do about a fifth less work.

So 316 isn't the cheapest count to search, and we keep it anyway. It takes less time to build, since every round of k-means compares every paper with every centre, and as a fixed reference it lets every later chapter's numbers be compared. If comparisons on unfiltered searches were all that you paid for, you would take the 1,265. Whether more clusters would do better still is a question that this run, with three counts and one random start, can't answer.

**Working rule:** Start at the square root of N and also build four times that many. For each, find the smallest `nprobe` that reaches your target on the tuning half, and keep the count that does less work there. Stay with the smaller count when the saving is slight and you rebuild often, because more centres mean a longer build.

## Queries near a border {#border-queries-miss}

The target allows some misses, and they don't fall evenly. Imagine two centres, and a query that lands almost halfway between them. Its nearest papers lie all around it, some on one side of the border and some on the other, so they are filed in two lists. A search that opens only the nearer list loses every one on the far side, however close it is. A query deep inside a cluster has no such trouble, since its neighbours are filed where it is.

You can tell the two kinds apart before searching. Take the score of the query's best centre minus the score of its second best, and call that the gap. A small gap means that the query is near a border. Sorted by gap, the abstract queries show what a border costs when one list is open, which is where it does the most harm. After them comes one title, searched at our usual 16 lists.

Example `border-queries` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""Which queries lose the most at a border between clusters, and one title whose paper is filed just past the lists that a
search opens. The point rests on recall by gap at nprobe 1, and on how far off the unopened papers are filed."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, ivf, store

papers, vectors, queries = store.load_papers(), store.load_vectors(), store.load_queries()
titles, own_rows, abstracts = queries["titles"], queries["title_rows"], queries["abstracts"]

centres = ivf.kmeans(vectors, 316)
assigned = ivf.assign(vectors, centres)
lists = ivf.inverted_lists(assigned, len(centres))
sizes = np.bincount(assigned, minlength=len(centres))

# The gap: each abstract's best centre score minus its second best. A small gap means the query is near the border.
cs = np.sort(abstracts @ centres.T, axis=1)[:, ::-1]
gap = cs[:, 0] - cs[:, 1]
n = len(abstracts)
by_gap = np.argsort(gap, kind="stable")              # closest to the border first
groups = (("closest_tenth", by_gap[: n // 10]), ("10_to_50", by_gap[n // 10 : n // 2]),
          ("50_to_90", by_gap[n // 2 : 9 * n // 10]), ("furthest_tenth", by_gap[9 * n // 10 :]))

truth_rows, truth_scores = exact.exact_top(abstracts, vectors, k=10)
rows, scores, _ = ivf.ivf_search(abstracts, vectors, centres, lists, 1)      # one list opened per query
recall = exact.score_recall(scores, truth_scores[:, 9], 10)
for label, members in groups:
    print(f"gap_{label}_recall_abstracts:", f"{recall[members].mean():.3f}")

# A title whose own paper exact search ranks first, and whose list is not among the 16 nearest centres. The centres
# are ranked for each title the same way the search ranks them: by score, ties to the first centre.
truth_titles, _ = exact.exact_top(titles, vectors, k=10)
first = truth_titles[:, 0] == own_rows
order = np.argsort(-(titles @ centres.T), axis=1, kind="stable")
rank = np.argmax(order == assigned[own_rows][:, None], axis=1)   # 0 for the nearest centre, 16 for the 17th
unopened = first & (rank >= 16)
print("titles_like_it:", int(unopened.sum()))
places = np.sort(rank[unopened]) + 1                 # from 0-based ranks to places: the 17th nearest list is place 17
print("in_the_17th_list:", int((places == 17).sum()))
print("middle_place:", int(places[len(places) // 2]))
print("furthest_place:", int(places[-1]))

query = min(np.flatnonzero(unopened), key=lambda q: own_rows[q])  # the first such title by its row
paper = own_rows[query]
print("first_unopened:", papers.id.iloc[paper], f"[{papers.group.iloc[paper]}]", papers.title.iloc[paper])
print("list_rank_of_its_paper:", int(rank[query]) + 1)
title = titles[query:query + 1]                      # a slice of one row, because probe_work takes a batch of queries
at_16, at_17 = (int(ivf.probe_work(title, centres, sizes, nprobe)[0]) for nprobe in (16, 17))
print("comparisons_at_nprobe_16:", at_16)
print("comparisons_to_reach_it:", at_17)
print("comparisons_for_one_more_list:", at_17 - at_16)
```

Output:

```text
gap_closest_tenth_recall_abstracts: 0.261
gap_10_to_50_recall_abstracts: 0.403
gap_50_to_90_recall_abstracts: 0.622
gap_furthest_tenth_recall_abstracts: 0.882
titles_like_it: 103
in_the_17th_list: 3
middle_place: 32
furthest_place: 230
first_unopened: 2609.03089 [astro-ph] TDCOSMO XXIX: JWST/NIRSpec IFU Spatially Resolved Kinematics of Three Time-delay Lenses
list_rank_of_its_paper: 17
comparisons_at_nprobe_16: 4339
comparisons_to_reach_it: 4788
comparisons_for_one_more_list: 449
```

The nearer a query is to a border, the more of its true ten the search loses. With one list open, the tenth of the abstracts nearest a border get back 0.261 of theirs. The tenth furthest from one get 0.882, and the groups in between fall in order.

Opening 16 lists makes borders matter less, and doesn't remove them. Someone types the title of 2609.03089 [astro-ph] TDCOSMO XXIX: JWST/NIRSpec IFU Spatially Resolved Kinematics of Three Time-delay Lenses. Exact search puts that paper first. The clusters never compare it, because it is filed in the 17th nearest list and the search stops at 16. One more list would have found it, for 449 more comparisons.

You might conclude that 17 is the better setting. But 103 of the 2,000 titles are lost this way, first in exact search and filed outside the 16 lists, and only 3 of them are in the 17th. Count the lists from the nearest, and half of these papers are in list 32 or further, and one is in list 230. Wherever a search stops, some papers are filed one list past it and others far beyond. [Chapter 4](#neighbour-graph) builds an index that has no lists, and so no borders of this kind.

## What goes wrong with clusters in service {#clusters-in-service}

A cluster index depends on how evenly its lists filled and on a setting that is kept outside it. These figures are for this collection, and the same three things are worth recording for yours.

1. **Some searches cost twice as much as others.** The largest list holds 699 papers and the median one 308, so a query's work depends on where it lands. At 16 lists the cheapest abstract takes 3,754 comparisons and the costliest 7,598. Record the largest list at each build, and the highest work beside the average.
2. **A rebuild drops the setting.** If the code that builds an index again leaves out `nprobe`, the search goes back to one list and raises no error. Work shows it at once: an average of 657 comparisons a title in place of 5,598. Record `nprobe` and the average work with every index.
3. **A setting that barely passes may not pass again.** All three counts in [the comparison of clusters](#the-rule-of-thumb) reached 0.97 on the tuning half, at the smallest `nprobe` that could. On the judging half all three fell a little short, and the 1,265 clusters scored 0.965. The gap is small, about what two sets of 1,000 queries can differ by. Record both halves, say which is which, and pick a setting with some room above the target.

If comparing every paper fits your time budget, exact search is still the better choice, since it has no lists to tune and loses nothing. At 16 lists the clusters do about eighteen times less work than exact search. That factor is what you are buying, and the 103 titles in the section on borders are part of the price.

**The decisions this chapter made:**

- The clusters, from here on, are 316 lists searched at `nprobe` 16.
- Work counts every comparison, the centres included, so that indexes of different kinds can be set side by side.
- A choice is made on the tuning half and reported on the judging half, and each recall is given with the query set it was measured on.
- Titles stay below the target until [chapter 10](#tune-then-judge), because abstracts alone were used to tune the setting.
