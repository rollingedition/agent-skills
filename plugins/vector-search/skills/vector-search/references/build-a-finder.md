---
title: "Vector Search"
chapter: "Build a paper finder that misses nothing"
chapter_id: build-a-finder
book: vector-search
edition: 2027.01.3
verified: 2027-01-01
edition_code: Z7TE-BMW3
canonical: https://rollingedition.com/vector-search/build-a-finder
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Build a paper finder that misses nothing,” chapter 1 of Vector Search, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/build-a-finder. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Build a paper finder that misses nothing

By the end of this chapter you can search 100,000 papers by meaning without skipping one, put an approximate index beside that search, and count the papers that the index loses.

A university runs a paper finder over 100,000 papers from arXiv, and this is one of them: `2609.01662 [cs] Not All Agreement Counts as Corroboration: Provenance-Conserving Multi-View Fusion for Typed Action Admission in Human-Robot Collaboration`. A researcher types that title into the finder, word for word, and gets ten papers back. The one that they asked for isn't among them. The ten look reasonable and the page shows no error, so the researcher concludes that the university doesn't have the paper, and stops looking.

You can't catch this by reading the results, because a list with the right paper missing is still a list of ten papers. You need a second list to hold beside it, from a search that skips no paper. So this chapter builds that search first. Then it adds what the finder runs in its place, a vector index, and sends the same 2,000 titles through both. A vector index is a structure that finds stored vectors near a query with less work than comparing the query with every one in full. Most kinds may miss some of the nearest in return. That is wider than the [approximate nearest-neighbour index](https://rollingedition.com/primer-on-search-relevance/s/hnsw-recall-for-speed) of *A Primer on Search Relevance*, because some of this book's indexes look at every vector, in a shortened form.

The university and its finder are invented. The papers are real, and so is every miss.

## Load 100,000 papers and their vectors {#the-collection}

Everything that the finder can return is in one table and one set of vectors. The table, `papers.parquet`, has a row for each paper in the order they were submitted, from Aug 28 to Nov 13, 2026, with its arXiv identifier, title, field, licence and a flag for withdrawal. The vectors come in five files of 20,000, `vectors-1.npz` to `vectors-5.npz`, which the loader joins in the same order. That order is all that connects the two. A search compares vectors and returns row numbers, and row 0 of the vectors belongs to row 0 of the table. Sort one side without the other, and every result names the wrong paper without raising an error.

Each vector is an embedding. An embedding is a list of numbers, a vector, that a neural network computes for an item such as a piece of text. Items close in meaning tend to get vectors that point in nearly the same direction, so a program can compare them by arithmetic. The Primer shows [how a model is trained to make one](https://rollingedition.com/primer-on-search-relevance/s/turn-text-into-embeddings). Here the model is `bge-small-en-v1.5`, pinned to one revision, and the list is 384 numbers long. The model read each paper's title and abstract up to 256 tokens, so the end of a long abstract isn't in its vector. We then scaled every vector to length 2,000 and rounded its numbers to whole ones, which makes the scores exact: a 32-bit float holds every whole number up to about 16.7 million, and no [dot product](#what-near-means) here goes much above 4 million. When two searches in this chapter disagree about a paper, rounding in the scores is never the reason.

Before you choose how to search a collection, find out what it takes to hold it in memory:

Example `load-the-papers` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Load the table of papers and their vectors, and size them up. The prose's point rests on the last two lines: what one
vector takes in memory, and what all of them take."""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import store

CC_BY = "http://creativecommons.org/licenses/by/4.0/"            # arXiv stores each licence as a URL
CC0 = "http://creativecommons.org/publicdomain/zero/1.0/"

papers = store.load_papers()
vectors = store.load_vectors()

first = papers.iloc[0]
print("row 0:", first.id, f"[{first.group}]", first.title)
print("papers:", f"{len(papers):,}")
print("groups:", papers.group.nunique())
print("withdrawn:", int(papers.withdrawn.sum()))
print("cc_by_4_0:", f"{int((papers.license == CC_BY).sum()):,}")
print("cc0:", int((papers.license == CC0).sum()))
print("bytes_per_vector:", f"{vectors.itemsize * vectors.shape[1]:,}")          # 4 bytes a number, 384 numbers a vector
print("megabytes_in_all:", f"{vectors.nbytes / 1e6:.1f}")          # a megabyte here is 10^6 bytes
```

Output:

```text
row 0: 2609.25041 [math] A square-root law for equitable coloring
papers: 100,000
groups: 20
withdrawn: 94
cc_by_4_0: 42,058
cc0: 1118
bytes_per_vector: 1,536
megabytes_in_all: 153.6
```

At 1,536 bytes a vector, all 100,000 take 153.6 MB. They fit in one process, so this chapter can afford to compare a question with every one of them. [Chapter 6](#shrink-vectors) takes up a collection that doesn't fit.

The table flags 94 papers as withdrawn. This chapter's finder never reads that flag, so it can still show one. [Chapter 9](#index-in-postgres) starts from a withdrawn paper that is still shown, because the database and a separate index disagree about it.

The licence column matters sooner: 42,058 papers are under CC BY 4.0, and [a later section](#the-filter-comes-last) filters for them. That licence covers the paper itself, which isn't in the collection. The titles and other metadata that are here come under CC0 1.0, by arXiv's [terms of use](https://info.arxiv.org/help/api/tou.html), and the table has no column for authors. We thank arXiv for use of its open access interoperability. arXiv hasn't reviewed or endorsed this book.

## Near means a dot product {#what-near-means}

To rank the papers, the finder needs one number for each that says how near it is to the query, and it uses the dot product. The dot product of two vectors is the number you get by multiplying them position by position and adding up the results. Among vectors of the same magnitude, or length, it is larger the more nearly they point the same way. Take `a`, which is 3, 0, 4, and `b`, which is 1, 2, 2. Their products are 3, 0 and 8, which add up to 11. Against `c`, which is -4, 1, 3, the products are -12, 0 and 12, which cancel to 0. Numbers that agree in sign push the sum up, and numbers that disagree pull it down.

Length pushes it up too. Double every number in `b` and its score against `a` doubles, though it points the same way as before. So a dot product measures nearness only among vectors of the same length, which is why every vector in the collection has length 2,000, to within rounding. **Cosine similarity** is [the cosine of the angle](https://rollingedition.com/primer-on-search-relevance/s/compare-with-cosine-similarity) between two vectors: 1 when they point the same way, -1 when they point in opposite directions. It is their dot product divided by the product of their lengths, so it compares directions and ignores length. The finder ranks by the dot product and prints the cosine, which you can read without knowing the scale.

How high does a pair of unrelated papers score? The code checks the sums above, then takes the first two mathematics papers in the collection: one is about colouring graphs, and the other about finite elements, a way to solve equations numerically.

Example `near-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Nearness as a dot product, worked by hand: three short vectors, then two real papers in the same field. The
prose's point rests on the last two lines: the two papers' cosine, and the middle cosine of one of them with every other
paper."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store


def dot(u, v):
    """The dot product by hand: multiply matching numbers, then add the products up."""
    return sum(x * y for x, y in zip(u, v))


a, b, c = [3, 0, 4], [1, 2, 2], [-4, 1, 3]           # short whole-number vectors, small enough to check on paper
print("a with b:", dot(a, b))                        # 3*1 + 0*2 + 4*2
print("a with c:", dot(a, c))                        # 3*-4 + 0*1 + 4*3: the two products cancel
print("b with c:", dot(b, c))
assert dot(a, b) == np.dot(a, b)                     # NumPy computes the same sum

papers = store.load_papers()
vectors = store.load_vectors()
first = 0
# The next paper in row 0's field: the first match is row 0 itself, so the second is taken.
second = int(np.flatnonzero(papers.group.to_numpy() == papers.group.iloc[first])[1])
for row in (first, second):
    paper = papers.iloc[row]
    print(f"row {row}:", paper.id, f"[{paper.group}]", paper.title)
# Every shipped vector has length 2,000, to within rounding.
print("length of each vector:", int(np.rint(np.linalg.norm(vectors[first]))))
pair = int(vectors[first] @ vectors[second])         # a whole number: the shipped vectors hold whole numbers
print("score of the pair:", pair)
# Dividing by both lengths, 2,000 each, takes the lengths out: what is left is the cosine of the angle between them.
print("cosine of the pair:", f"{pair / (np.linalg.norm(vectors[first]) * np.linalg.norm(vectors[second])):.2f}")
# Row 0 against every other paper: half of the collection scores above the median.
others = np.delete(vectors @ vectors[first], first) / 2000 ** 2
print("median cosine of row 0 with the rest:", f"{np.median(others):.2f}")
```

Output:

```text
a with b: 11
a with c: 0
b with c: 4
row 0: 2609.25041 [math] A square-root law for equitable coloring
row 10: 2609.29608 [math] Uniform Stability of Scott-Vogelius Elements on Three-Dimensional Freudenthal Meshes in Degrees Four and Five: Resolving the Farrell-Mitchell-Scott Conjecture
length of each vector: 2000
score of the pair: 2763617
cosine of the pair: 0.69
median cosine of row 0 with the rest: 0.58
```

The two papers share a field and little else, and their cosine is 0.69. That would be a strong match on a scale that used its whole range, but this model's scores sit high: half of the collection scores above 0.58 against the first of the two. A cut-off of 0.5, which sounds strict, would let more than half of them through. What carries meaning is the order, which paper scores higher than which for the same query, so the finder returns a ranked list and not a verdict on each paper.

## A question typed in words {#ask-in-words}

A question has to become a vector before the finder can score papers against it. The finder puts the model's query prefix, a fixed instruction, in front of the question, embeds the two together with the same model, and then takes the dot product with every paper. The papers carry no prefix. A title typed as a query does.

What remains is to sort the scores and keep ten. This is exact search. Exact search compares a query with every vector in a collection and returns the ones that score highest, so it never misses a nearest neighbour. Its cost grows in step with the collection. Exact search has [nothing to build and nothing to tune](https://rollingedition.com/primer-on-search-relevance/s/exact-nearest-neighbours-numpy), and you can check that it's complete by reading two lines of the code: `vectors @ question_vector` scores every paper, and the sort sees every score. If a paper isn't among the ten, ten others scored at least as high.

Here is a question that a researcher might ask: "What methods can detect fraud in financial transactions?"

Example `ask-a-question` (Python 3.13.16 · huggingface-hub 2.8.0 · numpy 2.6.0 · onnxruntime 1.32.0 · pandas 3.1.2 · pyarrow 27.0.0 · tokenizers 0.23.3), passing in Edition 2027.01.3:

```python
"""A typed question, embedded live with the pinned model, then its ten nearest papers by exact search. The live vector is
checked against the shipped vectors for 20 titles: a title is embedded with the model's query prefix, as the book's title
queries were."""
import json
from pathlib import Path

import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.question import SCALE, embed_question

QUESTIONS = json.loads((Path(__file__).resolve().parent / "data" / "questions.json").read_text())
text = next(q["text"] for q in QUESTIONS if q["id"] == "q5")       # the question the chapter uses

papers = store.load_papers()
vectors = store.load_vectors()
query_sets = store.load_queries()

question_vector = embed_question(text)               # live, on this machine, with the pinned model
scores = vectors @ question_vector                   # the dot product with every paper: exact in float32
top = np.lexsort((np.arange(len(vectors)), -scores))[:10]   # best first; a tie goes to the lower row
assert not papers.withdrawn.to_numpy()[top].any()    # none of the ten is withdrawn
print("question:", text)
for rank, row in enumerate(top, 1):
    paper = papers.iloc[row]
    # Dividing by SCALE squared gives the cosine, the dot product of the two vectors with their lengths taken out.
    print(rank, paper.id, f"[{paper.group}]", paper.title, f"{scores[row] / SCALE ** 2:.2f}")

# The first 20 title queries, embedded again from their titles, against the shipped copies: the largest gap in any number.
title_texts = papers.title.to_numpy()[query_sets["title_rows"][:20]]
live = np.array([embed_question(t) for t in title_texts])
print("live_vs_shipped_max_difference:", int(np.abs(live - query_sets["titles"][:20]).max()))
```

Output:

```text
question: What methods can detect fraud in financial transactions?
1 2611.02312 [cs] Improving Financial Cybersecurity Through Fraud Transaction Detection with Deep Learning 0.79
2 2609.18228 [cs] Anomaly Detection in General Ledger Data: Results from a Hybrid Approach 0.79
3 2610.39556 [cs] Explainable and Adaptive Machine Learning for Fraud Risk Detection in Bangladesh's Digital Banking Ecosystem 0.77
4 2609.07100 [cs] Temporal Heterogeneous Graph Transformer for Credit Card Fraud Detection 0.76
5 2610.27107 [cs] RGH-GNN : Risk-Gated Heterogeneous Graph Neural Network for Financial Fraud Detection 0.75
6 2610.17523 [cs] Enhanced Detective: A Dual-Stage Proactive Defense Against Internal Poisoning Attacks in Financial Fraud Detection Using Federated Learning 0.75
7 2609.37155 [cs] Explainable and Trustworthy AI for Anti-Money Laundering: A Graph-based Hybrid Framework for Real-World Financial Crime Detection 0.75
8 2609.14234 [cs] Graph-Transformer Fraud Detection with Self-Supervised Pretraining and Conformal Risk Control 0.75
9 2611.06035 [cs] TRACK: Multiple Instance Learning for Anti-Money Laundering in Transaction Networks 0.75
10 2609.18748 [cs] TeleAntiFraud 2.0: A Refreshable, Profile-Grounded, and Audio-Based Benchmark for Telecom Fraud Detection 0.75
live_vs_shipped_max_difference: 1
```

The answers fit. All ten are computer-science papers. Nine are about fraud or money laundering, and the one at rank 2 is about finding anomalies in accounting ledgers, a neighbouring subject whose title never uses the word "fraud".

They are also the ten highest scores in the collection, and you know that from how they were found, not from how they look. A search that skipped most of the papers would have returned a page much like this one. The [next section](#find-a-title) runs such a search and counts the difference.

The last printed line is a check on that count. The book embeds its 2,000 title queries once and stores them, so a stored query has to behave like one typed live. The example embeds the first 20 again, and no number in any of them moves by more than 1, in vectors of length 2,000. A difference that small can swap two papers with nearly equal scores.

## Count the titles a graph index misses {#find-a-title}

[Exact search](#ask-in-words) finds the right ten by comparing each question with all 100,000 papers, and that work grows with the collection. A [graph index](#neighbour-graph) avoids most of it. When the index is built, each paper is linked to papers near it. A search starts at one paper, scores the papers that it links to, moves to those nearer the query and scores their links in turn, and all the while keeps the best few that it has met. It stops when no link leads to anything nearer. The Primer describes [this kind of graph](https://rollingedition.com/primer-on-search-relevance/s/hnsw-recall-for-speed), and [chapter 4](#walk-a-graph) builds one.

What the walk skips is every paper that no step led to. Those papers are never compared with the query, so one of them can be the best answer in the collection and leave no trace in the results.

To count how often that happens, ask for papers whose right answer is known. A title query is a paper's own title, asked as a question, and it has found its paper when that paper is among the ten returned. The book has 2,000 of them, all for papers in the collection, and exact search should find nearly every one. The graph is faiss's `IndexHNSWFlat`, at faiss's defaults except one: the metric. Its constructor measures squared distance unless told otherwise, so the example names the inner product, which is another name for the dot product.

Make a guess before you read on. How many of the 2,000 titles will the graph lose?

Example `find-by-title` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Exact search and faiss's graph at its defaults, over the same 100,000 papers, each asked for the ten best papers of the
2,000 title queries. A title query has found its paper when that paper is among the ten; the lost papers are the ones
exact search found and the graph didn't. The prose's point rests on titles_lost and lost_ranked_first_by_exact."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import store
from lib.exact import exact_top, titles_found
from lib.figures import ACCENT, INK, MUTED, new_figure, save

papers = store.load_papers()
vectors = store.load_vectors()
query_sets = store.load_queries()
# 2,000 title queries, and the row of each one's own paper.
titles, own_rows = query_sets["titles"], query_sets["title_rows"]

exact, _ = exact_top(titles, vectors, k=10)          # scores every paper for each title, as ask-a-question does for one

# faiss's graph at its defaults, every setting written out. The metric is named: a graph given none measures squared
# distance and ranks the papers differently. Chapter 4 opens M, efConstruction and efSearch.
index = faiss.IndexHNSWFlat(vectors.shape[1], 32, faiss.METRIC_INNER_PRODUCT)   # M: links kept per paper
index.hnsw.efConstruction = 40                       # candidates considered while each paper is added
index.hnsw.efSearch = 16                             # candidates kept while a search walks the graph
index.add(vectors)
faiss.cvar.hnsw_stats.reset()                        # faiss counts every query-to-paper comparison a graph search makes
_, found_rows = index.search(titles, 10)
found_exact, found_index = titles_found(exact, own_rows), titles_found(found_rows, own_rows)
assert not (found_index & ~found_exact).any()        # the graph finds no title that exact search misses

lost = found_exact & ~found_index                    # found by exact search and not by the graph
exact_count, index_count = int(found_exact.sum()), int(found_index.sum())
print("titles_found_exact:", f"{exact_count:,}")
print("titles_found_index:", f"{index_count:,}")
print("titles_lost:", int(lost.sum()))
print("lost_ranked_first_by_exact:", int((exact[lost, 0] == own_rows[lost]).sum()))
print("compared_per_title:", round(faiss.cvar.hnsw_stats.ndis / len(titles)))

# The first lost title by row, and the paper that the graph returned first in its place.
query = min(np.flatnonzero(lost), key=lambda q: own_rows[q])
# Exact search's first paper is missing from the graph's results, and its second leads them.
assert exact[query, 0] == own_rows[query] and found_rows[query, 0] == exact[query, 1]
for label, row in (("first_lost", own_rows[query]), ("graph_first_instead", found_rows[query, 0])):
    print(f"{label}:", papers.id.iloc[row], f"[{papers.group.iloc[row]}]", papers.title.iloc[row])

# Two dots on an axis that starts at 1,800, not zero, so the distance between them is the gap.
fig, ax = new_figure(height=1.7)
ax.plot([index_count, exact_count], [0, 0], color=MUTED, linewidth=1.4, zorder=2)
ax.scatter([index_count, exact_count], [0, 0], color=[ACCENT, INK], s=40, zorder=3)
for count, name in ((index_count, "default graph"), (exact_count, "exact search")):
    ax.annotate(f"{name}\n{count:,}", (count, 0), xytext=(0, -9), textcoords="offset points", ha="center", va="top")
ax.annotate(f"{exact_count - index_count} titles lost", ((index_count + exact_count) / 2, 0), xytext=(0, 8),
            textcoords="offset points", ha="center", va="bottom", color=MUTED)
ax.set(yticks=[], xlim=(1800, 2040), ylim=(-0.7, 0.4), xticks=[1800, 1850, 1900, 1950, 2000],
       xlabel="titles found, of 2,000 (the axis starts at 1,800)")
save(fig, "titles-found-by-default-graph")
```

Output:

```text
titles_found_exact: 1,997
titles_found_index: 1,882
titles_lost: 115
lost_ranked_first_by_exact: 113
compared_per_title: 588
first_lost: 2609.01662 [cs] Not All Agreement Counts as Corroboration: Provenance-Conserving Multi-View Fusion for Typed Action Admission in Human-Robot Collaboration
graph_first_instead: 2611.12295 [cs] Be My Eye: Learning to See Beyond a Robot's Own Perspective
figure: figures/titles-found-by-default-graph.svg
```

It loses 115 titles that exact search finds, more than one in twenty. **Titles found** is how many of the 2,000 title queries get their own paper back in the first ten: exact search finds 1,997, and the graph 1,882. Figure 1.1 puts the two on one line, whose axis starts at 1,800, so the gap looks larger than it is as a share of 2,000.

*Figure 1.1. Titles found, of 2,000, by exact search and by the default graph.*

![Two dots on a line from 1,800 to 2,040 titles found: the default graph at 1,882 and exact search at 1,997, with 115 titles lost between them.](https://rollingedition.ai/books/vector-search/2027.01.3/figures/titles-found-by-default-graph.svg)

The first of the lost is the title that opened this chapter, and what the graph returned for it shows how a loss happens. Its top result is `2611.12295 [cs] Be My Eye: Learning to See Beyond a Robot's Own Perspective`, which exact search ranks second. So the walk reached the right neighbourhood and stopped one paper short. It never compared the title with the paper that it names, because that paper's score, the highest in the collection, would have put it first. Most of the losses are like this one: for 113 of the 115, exact search ranks the paper first and the graph never met it. The walk compares each title with about 588 papers out of 100,000, and any one of the papers it skips can be the best of all.

Exact search misses a few titles too, for another reason. It did compare the title with the paper, and at least ten other papers scored higher. No index can repair that, because the fault is in the vectors and not in the search.

No one chose to lose these papers. The graph runs at settings that came with the library, and they decide how many links each paper gets and how widely a search looks before it stops. [Chapter 4](#search-width) widens the search and measures what each title won back costs.

**Working rule:** Use exact search until it's too slow or too large for you. At 100,000 papers we judge that it's neither. When you do need an index, keep exact search beside it, and before you ship the defaults, count what they lose on queries whose answers you know.

## A filter after the search empties lists {#the-filter-comes-last}

An index isn't the only way to lose a paper. A filter can do it after [a search that skipped nothing](#ask-in-words). A filter is a condition that an item must meet to appear in search results, such as a date range or a licence. It limits what may be returned, and says nothing about how well an item matches the query. Here a researcher wants only papers under CC BY 4.0. The quickest version to write searches first and filters second: it takes the ten nearest papers, then removes those under any other licence.

The trouble is in that order. A score measures how near a paper's subject is and takes no account of its licence, so the search fills its ten places as if there were no filter, and every place that the filter clears stays empty. About four papers in ten are under CC BY 4.0. Expect about four results where the researcher asked for ten, and for some questions none.

This time exact search answers the 2,000 title queries, so whatever goes missing is the filter's doing:

Example `filter-afterwards` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.3:

```python
"""Search first, then filter: the ten best papers over all 100,000, and only then the ones under CC BY 4.0. The prose's
point rests on the count of queries that keep none, and on how far below the ten their first CC BY 4.0 paper sits."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.exact import exact_top

CC_BY = "http://creativecommons.org/licenses/by/4.0/"

papers = store.load_papers()
vectors = store.load_vectors()
titles = store.load_queries()["titles"]
allowed = (papers.license == CC_BY).to_numpy()       # True for the papers a CC BY 4.0 filter lets through

# 50 deep, to see where the first allowed paper sits; the page shows ten.
rows, _ = exact_top(titles, vectors, k=50)
left = allowed[rows[:, :10]].sum(1)                  # the filter comes last: how many of those ten survive it
print("cc_by_left_of_ten_mean:", f"{left.mean():.2f}")
print("cc_by_queries_with_none:", int((left == 0).sum()))

below = allowed[rows[left == 0]]                     # the empty pages' 50 best: which of them the filter lets through
assert below.any(1).all()                            # each empty page had an allowed paper within the first 50
first = below.argmax(1) + 1                          # the rank of the first one; argmax finds the first True
print("first_cc_by_rank_nearest:", first.min())
print("first_cc_by_rank_deepest:", first.max())
```

Output:

```text
cc_by_left_of_ten_mean: 4.29
cc_by_queries_with_none: 24
first_cc_by_rank_nearest: 11
first_cc_by_rank_deepest: 21
```

The average page keeps 4.29 of its ten papers, and for 24 of the 2,000 titles it's empty. An empty page looks like an answer: the university has nothing on this under that licence. It's misleading every time. For each of those titles, the nearest paper under CC BY 4.0 sat between rank 11 and rank 21, below the ten that the search handed over.

Asking the search for more than ten would fill these pages, but no one length suits every filter. [Chapter 5](#filter-results) takes that up.

## What this finder leaves out {#what-is-rough}

The finder answers questions, and it fails in three ways that raise no error. Each leaves something that you can record:

- **Lost papers.** Send a fixed set of titles through the index and through exact search each time you build the index, and record how many titles were lost.
- **Settings by default.** Write the metric and the settings beside that count. Without them, you can't tell whether a change came from the papers or from the index.
- **Emptied pages.** Record each query that has fewer than ten papers left after its filter.

The rest of the book closes the gaps that this version leaves, in this order:

1. A count of lost titles says nothing about the other nine places on the page, or about a researcher who pastes an abstract. We need [a measure of all ten](#recall-at-ten), on [two sets of queries](#two-query-sets).
2. Someone has to choose an index's settings: [how many clusters to search](#nprobe-dial), and [how widely to walk a graph](#search-width).
3. A filter shouldn't empty a page that the collection could fill, which takes [a rule for choosing how to search](#a-routing-rule).
4. 1,536 bytes a paper is a lot for a small server. We measure [what each byte buys](#what-each-byte-buys), and win back what short codes lose by [rescoring the first candidates](#rescore-the-short-list).
5. The collection doesn't stop on Nov 13. Papers are [deleted](#deletes) and [revised](#revised-papers). Others [arrive while older ones leave](#churn).
6. A paper withdrawn in the university's database should leave the index too. That is simplest when both are in [one database](#exact-first).
7. Once it runs, you have to know [when exact search is enough](#the-exact-baseline) and [when a change is safe to ship](#gate-a-change).
