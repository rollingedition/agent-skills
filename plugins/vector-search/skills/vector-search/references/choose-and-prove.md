---
title: "Vector Search"
chapter: "Choose an index, and prove it before you switch"
chapter_id: choose-and-prove
book: vector-search
edition: 2027.01.2
verified: 2027-01-01
edition_code: CDGV-F60S
canonical: https://rollingedition.com/vector-search/choose-and-prove
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Choose an index, and prove it before you switch,” chapter 10 of Vector Search, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/choose-and-prove. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Choose an index, and prove it before you switch

By the end of this chapter you can choose an index by what your server runs out of, and show from evidence whether replacing the one you have would cost people papers that they can find today.

The university still runs the book's graph, at width 64, in a faiss index outside the database, and that graph can't delete. When a paper is withdrawn, faiss has no way to take it out of an HNSW index, so it stays until somebody rebuilds the whole graph. The plan is to move to [clusters](#inverted-file), where a withdrawn paper is taken off its list, and to search them at `nprobe` 24. On a thousand title queries, the average recall of the clusters is even a little higher than the graph's, by +0.0033. The move looks safe.

Then somebody types *Minimax and adaptive inference for branching ratios under long memory*. The graph returns that paper, and the clusters don't. It is the first of 25 titles in that thousand whose own paper would disappear in the move. Another 16 titles would find theirs for the first time. Average recall counts all ten places on a page alike, so it has no line for the 25 people who typed an exact title and lost their paper.

Two other graphs can delete, and each has its price. pgvector's drops a withdrawn paper when VACUUM cleans the index, as [chapter 9](#deletes-and-vacuum) showed, but the vectors have to live in PostgreSQL. usearch's needs no database, and [chapter 8](#deletes) measured what it costs: the removed papers stay in the graph, searches keep walking through them, and with 60% of the papers gone a search needs 1.8 times the work of a fresh build.

Our recommendation is neither design. At 100,000 papers, use [exact search](#ask-in-words): it loses nothing, and it deletes a paper by dropping a row. It stops being the answer when something runs out, and what runs out tells you which design to take. This chapter makes that choice for the university, then builds a gate that judges the next plan by the people it would fail as well as by its average.

## Ask what runs out {#the-exact-baseline}

An approximate index gives up papers to save something. So before you give up any, ask whether you are short of what it saves.

Exact search spends two things. It compares the query with every paper, which is 100,000 comparisons for each question, and it keeps every full vector in memory, which is 153.6 MB. In return there is no setting to tune, and a filter only leaves it fewer papers to compare. On the finder's collection neither cost is a strain. Yours may differ, and comparisons count work, not seconds, so try exact search on your own server with the questions of your busiest hour.

Growth is what changes the answer. Bytes grow in step with the papers, so you can work them out before you build anything.

Example `bytes-at-scale` (Python 3.13.16), passing in Edition 2027.01.2:

```python
"""Memory and disk for each design at one, 10 and 100 million papers, by arithmetic: no index is built here. Each constant
is a value that the decision table measured at 100,000 papers. Memory and disk are printed apart, because a server runs
out of one at a time."""
import math

FULL = 384 * 4                          # one full vector: 384 numbers of 4 bytes
LINKS = 14_433_032 / 100_000            # the graph's links for one paper, from the decision table's index bytes
SQ8, RABITQ = 384, 56                   # one code: a byte a number, or 48 bytes of signs and 8 of stored numbers
ROW = 8                                 # the row number that a cluster's list keeps for each paper

for papers in (10**6, 10**7, 10**8):
    lists = round(math.sqrt(papers))    # chapter 3's starting point: 316 lists at 100,000 papers
    designs = {                         # (bytes in memory, bytes on disk)
        "exact": (papers * FULL, 0),
        "clusters": (papers * (FULL + ROW) + lists * FULL, 0),
        "graph": (papers * (FULL + LINKS), 0),
        "one_byte": (papers * SQ8 + 2 * FULL, papers * FULL),      # the range is a low and a span for each number
        "one_bit": (papers * RABITQ + FULL, papers * FULL),        # the centre is one vector
        "one_byte_in_lists": (papers * (SQ8 + ROW) + (lists + 2) * FULL, papers * FULL),
    }
    for name, (memory, disk) in designs.items():
        print(f"{papers}_papers_{name}_memory_gb: {memory / 1e9:.2f}")
        print(f"{papers}_papers_{name}_disk_gb: {disk / 1e9:.2f}")
```

Output:

```text
1000000_papers_exact_memory_gb: 1.54
1000000_papers_exact_disk_gb: 0.00
1000000_papers_clusters_memory_gb: 1.55
1000000_papers_clusters_disk_gb: 0.00
1000000_papers_graph_memory_gb: 1.68
1000000_papers_graph_disk_gb: 0.00
1000000_papers_one_byte_memory_gb: 0.38
1000000_papers_one_byte_disk_gb: 1.54
1000000_papers_one_bit_memory_gb: 0.06
1000000_papers_one_bit_disk_gb: 1.54
1000000_papers_one_byte_in_lists_memory_gb: 0.39
1000000_papers_one_byte_in_lists_disk_gb: 1.54
10000000_papers_exact_memory_gb: 15.36
10000000_papers_exact_disk_gb: 0.00
10000000_papers_clusters_memory_gb: 15.44
10000000_papers_clusters_disk_gb: 0.00
10000000_papers_graph_memory_gb: 16.80
10000000_papers_graph_disk_gb: 0.00
10000000_papers_one_byte_memory_gb: 3.84
10000000_papers_one_byte_disk_gb: 15.36
10000000_papers_one_bit_memory_gb: 0.56
10000000_papers_one_bit_disk_gb: 15.36
10000000_papers_one_byte_in_lists_memory_gb: 3.92
10000000_papers_one_byte_in_lists_disk_gb: 15.36
100000000_papers_exact_memory_gb: 153.60
100000000_papers_exact_disk_gb: 0.00
100000000_papers_clusters_memory_gb: 154.42
100000000_papers_clusters_disk_gb: 0.00
100000000_papers_graph_memory_gb: 168.03
100000000_papers_graph_disk_gb: 0.00
100000000_papers_one_byte_memory_gb: 38.40
100000000_papers_one_byte_disk_gb: 153.60
100000000_papers_one_bit_memory_gb: 5.60
100000000_papers_one_bit_disk_gb: 153.60
100000000_papers_one_byte_in_lists_memory_gb: 39.22
100000000_papers_one_byte_in_lists_disk_gb: 153.60
```

| Design | Memory at 1 million papers, GB | At 10 million | At 100 million | Full vectors |
| --- | --- | --- | --- | --- |
| Exact search | 1.54 | 15.36 | 153.60 | in memory |
| Clusters | 1.55 | 15.44 | 154.42 | in memory |
| Graph | 1.68 | 16.80 | 168.03 | in memory |
| One-byte codes | 0.38 | 3.84 | 38.40 | on disk |
| One-bit codes | 0.06 | 0.56 | 5.60 | on disk |

Clusters and graphs save comparisons, and they need more memory than exact search does. Codes save memory, and they still compare the query with a code for every paper. So each kind is the remedy for a different shortage.

For codes, the disk must have room for everything in the exact search row, because rescoring reads a few full vectors for each question.

That is as far as arithmetic goes. Recall and settings have to be measured again at each size. In [chapter 6](#a-depth-for-your-size) the depth doubled as the collection grew fourfold, and in [chapter 8](#more-papers) a graph lost recall as papers arrived under fixed settings.

## Tune on one half, judge on the other {#tune-then-judge}

Chapters 3 and 4 tuned the clusters and the graph on abstracts alone, and left titles short. At `nprobe` 16 the clusters reach 0.978 on the abstracts of the tuning half and 0.939 on its titles. Whoever types a title is then served by a setting that was chosen for somebody else. The repair is to ask more of a setting: its recall has to reach 0.97 on both query sets before it can be picked.

The pick is made on the even-numbered queries, [as before](#nprobe-dial), and the odd-numbered ones are kept for the report.

A held-out set is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score is a fair estimate of how the system will do on data it has not seen. The judging half plays that part for every setting here.

Example `tuned-and-held-out` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
"""The clusters and the graph, tuned on the even-numbered queries and read on the odd-numbered. Each takes the smallest
setting whose recall reaches 0.97 on both query sets of the tuning half, and only that setting is read on the judging
half."""
import lib                                            # fixes threads and seeds before any numerical library loads

from lib import exact, gate, store

DESIGNS = ("clusters_316", "clusters_1265", "graph")
vectors = store.load_vectors()
Q = store.load_queries()
sets = {"titles": Q["titles"], "abstracts": Q["abstracts"]}
tune, judge = store.tune_judge(len(Q["titles"]))
truth = {n: gate.truth_scores(q[tune], vectors) for n, q in sets.items()}
judging = {n: q[judge] for n, q in sets.items()}
judging_truth = {n: gate.truth_scores(q, vectors) for n, q in judging.items()}
built = gate.build_designs(vectors, DESIGNS)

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
```

Output:

```text
clusters_316_16_tuning_titles: 0.939
clusters_316_16_tuning_abstracts: 0.978
clusters_316_24_tuning_titles: 0.964
clusters_316_24_tuning_abstracts: 0.989
clusters_316_32_tuning_titles: 0.978
clusters_316_32_tuning_abstracts: 0.994
pick_clusters_316: 32
judging_clusters_316_titles: 0.981
judging_clusters_316_abstracts: 0.992
clusters_1265_36_tuning_titles: 0.937
clusters_1265_36_tuning_abstracts: 0.974
clusters_1265_48_tuning_titles: 0.957
clusters_1265_48_tuning_abstracts: 0.983
clusters_1265_64_tuning_titles: 0.971
clusters_1265_64_tuning_abstracts: 0.989
pick_clusters_1265: 64
judging_clusters_1265_titles: 0.971
judging_clusters_1265_abstracts: 0.988
graph_64_tuning_titles: 0.962
graph_64_tuning_abstracts: 0.986
graph_96_tuning_titles: 0.975
graph_96_tuning_abstracts: 0.994
pick_graph: 96
judging_graph_titles: 0.978
judging_graph_abstracts: 0.992
```

| Design | Setting tuned on abstracts | Tuned on both | Recall on titles, judging half | On abstracts |
| --- | --- | --- | --- | --- |
| Clusters, 316 lists | `nprobe` 16 | 32 | 0.981 | 0.992 |
| Clusters, 1,265 lists | `nprobe` 33 | 64 | 0.971 | 0.988 |
| Graph | width 64 | 96 | 0.978 | 0.992 |

At 100,000 papers every setting had to rise, and titles set how far. The planned `nprobe` of 24 isn't among the picks: it reaches 0.964 on the tuning titles.

Codes need some thought before the same rule is let loose on them. Their setting is the rescoring depth, the number of candidates whose full vectors are read. When the codes hand over ten candidates for a page of ten, rescoring only sorts those ten into exact order. Recall counts which papers are there, not where they stand, so it can't change. So the sweep for codes starts at 20, twice the page.

Example `tuned-codes` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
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
```

Output:

```text
sq8_alone_tuning_titles: 0.988
sq8_alone_tuning_abstracts: 0.985
sq8_20_tuning_titles: 1.000
sq8_20_tuning_abstracts: 1.000
sq8_50_tuning_titles: 1.000
sq8_50_tuning_abstracts: 1.000
pick_sq8: 20
judging_sq8_titles: 1.000
judging_sq8_abstracts: 1.000
rabitq_20_tuning_titles: 0.781
rabitq_20_tuning_abstracts: 0.805
rabitq_50_tuning_titles: 0.930
rabitq_50_tuning_abstracts: 0.948
rabitq_100_tuning_titles: 0.973
rabitq_100_tuning_abstracts: 0.985
rabitq_200_tuning_titles: 0.994
rabitq_200_tuning_abstracts: 0.997
pick_rabitq: 100
judging_rabitq_titles: 0.976
judging_rabitq_abstracts: 0.985
sq8_in_lists_16_tuning_titles: 0.939
sq8_in_lists_16_tuning_abstracts: 0.978
sq8_in_lists_24_tuning_titles: 0.964
sq8_in_lists_24_tuning_abstracts: 0.989
sq8_in_lists_32_tuning_titles: 0.978
sq8_in_lists_32_tuning_abstracts: 0.994
sq8_in_lists_48_tuning_titles: 0.990
sq8_in_lists_48_tuning_abstracts: 0.998
pick_sq8_in_lists: 32
judging_sq8_in_lists_titles: 0.981
judging_sq8_in_lists_abstracts: 0.992
```

Starting lower would have hidden this. The ten best one-byte codes, with no rescoring at all, already reach 0.988 on the tuning titles and 0.985 on the abstracts. A rule that takes the smallest passing setting would have stopped at ten, and read ten vectors from disk for every question without winning back one paper. With ten candidates more, recall on that half is 1.000 on titles and 1.000 on abstracts. One-bit codes blur more, so they need 100 candidates.

No setting was chosen on the judging half, so it is fair to each of them. It is less fair to the choice that comes next, because we compare designs on it, and earlier chapters have reported from it. The winner's score may be a little flattering. So once you have settled on a design and its setting, judge that one design on questions that nobody has used. Titles won't run short, since every paper brings one.

## Choose by what runs out {#choosing-a-design}

| What runs out | What to take | What you give up |
| --- | --- | --- |
| Nothing, as at 100,000 papers | Exact search | A comparison with every paper, for every question |
| Memory | One-byte codes with the full vectors on disk; one-bit codes when those don't fit | A code is still compared for every paper, and every question reads from the disk |
| Comparisons | Clusters; a graph if papers are rarely withdrawn | Some titles, and each filter becomes a setting to tune |
| Both | One-byte codes inside clusters | All that clusters give up, and the reads from disk |

The last row is where a collection of many millions ends up, because memory and comparisons run out together. Each paper is filed in a cluster as in chapter 3, and its list holds its one-byte code in place of its vector. A question opens a few lists, compares codes, and rescores the best from disk. faiss calls it `IndexIVFScalarQuantizer`.

Every design below was measured on the judging half, at the setting that tuning gave it for 100,000 papers. Take the design with you to another size, and leave the setting behind.

Example `the-decision-table` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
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
```

Output:

```text
full_vectors_mb: 153.6
exact_titles_found_of_1000: 999
exact_recall_titles: 1.000
exact_work_titles: 100,000
exact_recall_abstracts: 1.000
exact_work_abstracts: 100,000
exact_index_bytes: 0
exact_index_mb: 0.0
clusters_316_titles_found_of_1000: 977
clusters_316_recall_titles: 0.981
clusters_316_work_titles: 10,673
clusters_316_recall_abstracts: 0.992
clusters_316_work_abstracts: 10,853
clusters_316_index_bytes: 1285376
clusters_316_index_mb: 1.3
clusters_1265_titles_found_of_1000: 971
clusters_1265_recall_titles: 0.971
clusters_1265_work_titles: 6,495
clusters_1265_recall_abstracts: 0.988
clusters_1265_work_abstracts: 6,593
clusters_1265_index_bytes: 2743040
clusters_1265_index_mb: 2.7
graph_titles_found_of_1000: 979
graph_recall_titles: 0.978
graph_work_titles: 1,319
graph_recall_abstracts: 0.992
graph_work_abstracts: 1,299
graph_index_bytes: 14433032
graph_index_mb: 14.4
sq8_titles_found_of_1000: 999
sq8_recall_titles: 1.000
sq8_work_titles: 100,000
sq8_recall_abstracts: 1.000
sq8_work_abstracts: 100,000
sq8_index_bytes: 38403072
sq8_index_mb: 38.4
rabitq_titles_found_of_1000: 999
rabitq_recall_titles: 0.976
rabitq_work_titles: 100,000
rabitq_recall_abstracts: 0.985
rabitq_work_abstracts: 100,000
rabitq_index_bytes: 5601536
rabitq_index_mb: 5.6
sq8_in_lists_titles_found_of_1000: 977
sq8_in_lists_recall_titles: 0.981
sq8_in_lists_work_titles: 10,673
sq8_in_lists_recall_abstracts: 0.992
sq8_in_lists_work_abstracts: 10,853
sq8_in_lists_index_bytes: 39688448
sq8_in_lists_index_mb: 39.7
sq8_vectors_rescored: 20
rabitq_vectors_rescored: 100
clusters_316_largest_list: 699
clusters_316_costliest_abstract: 13,759
graph_digest: 7b9ce5adc9
graph_papers_no_way_in: 19
```

| Design, setting at 100,000 papers | Titles found, of 1,000 | Recall, titles | Recall, abstracts | Compared for each title |
| --- | --- | --- | --- | --- |
| Exact search | 999 | 1.000 | 1.000 | 100,000 vectors |
| Clusters, 316 lists, `nprobe` 32 | 977 | 0.981 | 0.992 | 10,673 vectors |
| Clusters, 1,265 lists, `nprobe` 64 | 971 | 0.971 | 0.988 | 6,495 vectors |
| Graph, width 96 | 979 | 0.978 | 0.992 | 1,319 vectors |
| One-byte codes, depth 20 | 999 | 1.000 | 1.000 | 100,000 codes, 20 vectors |
| One-bit codes, depth 100 | 999 | 0.976 | 0.985 | 100,000 codes, 100 vectors |
| One-byte codes in 316 lists, `nprobe` 32, depth 20 | 977 | 0.981 | 0.992 | 10,673 codes and centres, 20 vectors |

Read the titles found first, because recall hides who is behind a loss. The one-bit codes and the graph have nearly the same recall on titles, and they fail different people. Codes [blur every score and skip nobody](#blurred-not-lost), and a title's own paper leads the rest by enough to survive the blur, so both kinds of code find as many titles as exact search does. Clusters and the graph skip papers. When they skip the one that was asked for, nothing later in the search can bring it back, and that happens to twenty or more of these thousand people.

Skipping buys a great deal, all the same. For each title the graph compares 1,319 vectors, where exact search compares 100,000. If your server can't compare every paper at your busiest hour, those titles are the price of answering at all. Putting codes in the lists doesn't add to it: the last row loses what the clusters lose and no more.

Averages also hide the slowest question. The costliest abstract compares 13,759 vectors in the 316 clusters, where the average abstract compares 10,853. Size the server for the first number.

### What happens when a filter arrives {#a-filter-nobody-tuned}

None of these settings was tuned for a filter. That's how a filter usually arrives: somebody adds a box to the page, and the index behind it stays as it was. The next table shows what each design does on that day, when only math papers may be returned, for titles [from inside math and from outside it](#related-questions). Beside that it sets the other two needs, deleting a paper and living in PostgreSQL.

Example `the-decision-table-filtered` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
"""The same designs under a filter that nobody tuned them for: only math papers may be returned, and each design keeps the
setting it has without a filter. Title queries are split by whether their own paper is in math."""
import lib                                            # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import exact, filters, gate, store

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
titles = Q["titles"][judge]
mask = filters.filter_mask(filters.group_rule("math"))
allowed = np.flatnonzero(mask)
inside = mask[Q["title_rows"][judge]]                 # inside: the title's own paper passes the filter
truth = exact.exact_top(titles, vectors, allowed=allowed)[1]
print(f"papers_that_pass: {len(allowed):,}")
print(f"inside_titles: {inside.sum()}")
print(f"outside_titles: {(~inside).sum()}")
built = gate.build_designs(vectors)
for name in gate.DESIGNS:
    rows = gate.search(name, built[name], titles, vectors, mask=mask)
    recall, short = filters.recall_at_ten(vectors, titles, rows, truth, len(allowed))
    print(f"{name}_recall_inside: {recall[inside].mean():.3f}")
    print(f"{name}_recall_outside: {recall[~inside].mean():.3f}")
    print(f"{name}_short_answers: {short}")
```

Output:

```text
papers_that_pass: 20,757
inside_titles: 203
outside_titles: 797
exact_recall_inside: 1.000
exact_recall_outside: 1.000
exact_short_answers: 0
clusters_316_recall_inside: 0.973
clusters_316_recall_outside: 0.739
clusters_316_short_answers: 0
clusters_1265_recall_inside: 0.953
clusters_1265_recall_outside: 0.607
clusters_1265_short_answers: 75
graph_recall_inside: 0.954
graph_recall_outside: 0.404
graph_short_answers: 353
sq8_recall_inside: 1.000
sq8_recall_outside: 1.000
sq8_short_answers: 0
rabitq_recall_inside: 0.970
rabitq_recall_outside: 0.975
rabitq_short_answers: 0
sq8_in_lists_recall_inside: 0.973
sq8_in_lists_recall_outside: 0.739
sq8_in_lists_short_answers: 0
```

| Design | Recall from inside math, from outside | Short lists, of 1,000 | Can it delete? | In PostgreSQL |
| --- | --- | --- | --- | --- |
| Exact search | 1.000, 1.000 | 0 | Yes: drop the row | [Yes, by a scan](#exact-first) |
| Clusters, 316 lists | 0.973, 0.739 | 0 | [Yes, at no extra work](#deletes) | `ivfflat` |
| Clusters, 1,265 lists | 0.953, 0.607 | 75 | As above | `ivfflat` |
| Graph | 0.954, 0.404 | 353 | Not in faiss; [usearch leaves a mark](#deletes) that costs work | `hnsw`, [cleaned by VACUUM](#deletes-and-vacuum) |
| One-byte codes | 1.000, 1.000 | 0 | Yes, with a number kept for each paper | No |
| One-bit codes | 0.970, 0.975 | 0 | As above | Not these |
| One-byte codes in 316 lists | 0.973, 0.739 | 0 | Yes, off its list | No |

Somebody from outside math who filters for math papers gets 0.404 of the right ones from the graph. The search goes where the question leads, which is away from the papers that pass. In 353 of the thousand searches it returns fewer than ten papers. Plenty pass this filter, 20,757 of them, and the search stopped before it had met ten. Both kinds of code hold for both kinds of question, because every paper that passes has its code scored.

This isn't the last word on clusters or graphs. [Chapter 5](#a-routing-rule) has the repair: tune a width for each filter, or scan the papers that pass, which for math costs one comparison for each and loses nothing. But every filter you offer is then one more setting to find, and to check after each change.

Deleting from codes needs one precaution. Every code is scored in every search, so taking one away breaks no path to another. What can go wrong is the name that a paper answers to.

Example `delete-from-codes` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
"""A tenth of the papers withdrawn from four faiss indexes of codes. Two find a paper by its position, and two keep a
number for each paper. Every code is scored in every search of the first three, so a delete leaves no path to break. What
can go wrong is the number under which a paper answers."""
import lib                                            # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import binary, codes, gate, ivf, store


def one_byte_index():
    """faiss's one-byte codes, with the range of each number learned from every paper."""
    index = faiss.IndexScalarQuantizer(384, faiss.ScalarQuantizer.QT_8bit, faiss.METRIC_INNER_PRODUCT)
    index.train(vectors)
    return index


vectors = store.load_vectors()
Q = store.load_queries()
titles = Q["titles"][store.tune_judge(len(Q["titles"]))[1]]
indexes = {"one_byte": one_byte_index(), "one_byte_numbered": faiss.IndexIDMap2(one_byte_index()),
           "one_bit": binary.faiss_rabitq(vectors), "one_byte_in_lists": gate.codes_in_lists(vectors, ivf.kmeans(vectors, 316))}
indexes["one_byte"].add(vectors)
indexes["one_byte_numbered"].add_with_ids(vectors, np.arange(len(vectors)))
indexes["one_byte_in_lists"].nprobe = 32

last = len(vectors) - 1
withdrawn = np.random.default_rng(0).choice(last, 10_000, replace=False)      # any papers but the last one
print(f"last_paper: {last}")
for name, index in indexes.items():
    index.remove_ids(withdrawn)
    print(f"{name}_papers_left: {index.ntotal:,}")
    print(f"{name}_last_paper_answers_as: {index.search(vectors[last:], 1)[1][0, 0]}")
candidates = indexes["one_byte_numbered"].search(titles, gate.PICKED["sq8_depth"])[1]
rows = codes.rerank(titles, vectors, candidates)[0][:, :10]
truth = gate.truth_scores(titles, vectors, allowed=np.setdiff1d(np.arange(len(vectors)), withdrawn))
print(f"withdrawn_papers_returned: {np.isin(rows, withdrawn).sum()}")
print(f"recall_titles_after: {gate.recall(rows, vectors, titles, truth).mean():.3f}")
```

Output:

```text
last_paper: 99999
one_byte_papers_left: 90,000
one_byte_last_paper_answers_as: 89999
one_byte_numbered_papers_left: 90,000
one_byte_numbered_last_paper_answers_as: 99999
one_bit_papers_left: 90,000
one_bit_last_paper_answers_as: 89999
one_byte_in_lists_papers_left: 90,000
one_byte_in_lists_last_paper_answers_as: 99999
withdrawn_papers_returned: 0
recall_titles_after: 1.000
```

After a tenth of the papers are withdrawn, a plain faiss index of codes closes the gaps and counts again from the start. Paper 99999 then answers as 89999, and the finder would print another paper's title beside its score. Wrap the index in `IndexIDMap2`, which keeps a number for each paper, or put the codes in lists, which keep the numbers already. With its numbers kept, the paper answers as 99999. The recall on titles is still 1.000, and the withdrawn papers that come back number 0.

The last column rules out the codes for a team that keeps its vectors in PostgreSQL. [pgvector](https://github.com/pgvector/pgvector/blob/v0.8.7/README.md) 0.8.7 has no one-byte code. Its nearest relatives are half-precision vectors, at two bytes a number, and plain sign bits, rescored with the vectors in the database. We measured neither, so put them through the [gate](#gate-a-change) below like any other change.

**Working rule:** Stay with exact search until you can name what has run out. If it's memory, take codes. If it's comparisons, take clusters, or a graph when papers are rarely withdrawn. If it's both, put the codes inside the clusters. Tune whatever you take again at the size you have.

## Gate a change before it ships {#gate-a-change}

Go back to the plan that looked safe. To see what its average hid, take five invented titles and a change of index. Write 1 when a title finds its own paper and 0 when it doesn't.

| Title | Old index | New index | Change |
| --- | --- | --- | --- |
| A | 1 | 1 | 0 |
| B | 1 | 0 | −1 |
| C | 0 | 1 | +1 |
| D | 1 | 1 | 0 |
| E | 0 | 0 | 0 |

The old index finds three titles of five, and so does the new one. The average change is zero. Whoever needed B has lost a paper, though, and only the last column says so.

Two very different changes can have that average. In one, nobody's page moves. In the other, people change places. These five stand for everyone who will type a title next month, and next month may bring more people like B than like C. To see how far that could move the average, draw five titles from the table at random, allowing repeats, and average their changes. B, B, A, D and E give −0.4. C, C, A, D and E give +0.4. Draw many times, keep the middle 95% of the averages, and you have a [bootstrap interval](#how-many-queries-are-enough) for the change. Counting all 3,125 ways to draw five titles from five, the narrowest range that holds 95% of the averages runs from −0.6 to +0.6. For a change that moves nobody's page it runs from 0 to 0. The average is the same, and the interval shows that people changed places.

Comparing the two designs title by title is what makes this work, and [*Evaluating LLM Applications*](https://rollingedition.com/evaluating-llm-applications/s/paired-comparisons) sets out the method. A 95% interval comes from a procedure that would catch the true average change about 95 times in 100, if you repeated it with fresh questions each time. Its lower end shows how large a loss your questions can't rule out.

How large a loss would you accept? Somebody has to say, and before the results are in.

A margin, in full a non-inferiority margin, is how much worse a change may make a measure before a team rejects it, fixed before the change is tested. It turns "no worse" into something that a test can check. Ours are 0.005 of recall on titles, 0.005 of recall on abstracts, and 0.01 of titles found, which is ten people in a thousand. They are our judgement. Yours should come from what your readers would put up with.

A gate is an automatic check that stops a change from shipping unless its measurements meet rules fixed in advance. It puts the decision in the rules, before anyone has seen the results. This one has three clauses, one for each margin. A clause passes when the whole interval lies above minus its margin, and the change ships only if all three pass. Statisticians call each clause a non-inferiority test.

Example `upgrade-gate` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
"""Two changes from the graph that the university runs, through a gate of three clauses: clusters at nprobe 24, which was
the plan, and at 32, which tuning chose. Every clause compares the two designs question by question on the judging half,
and the titles that changed hands are counted in both directions."""
import lib                                            # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import figures, gate, store

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
sets = {"titles": Q["titles"][judge], "abstracts": Q["abstracts"][judge]}
own = Q["title_rows"][judge]
truth = {n: gate.truth_scores(q, vectors) for n, q in sets.items()}
built = gate.build_designs(vectors, ("graph", "clusters_316"))


def measure(design, setting):
    """One value for each question and each clause."""
    rows = {n: gate.search(design, built[design], q, vectors, setting=setting) for n, q in sets.items()}
    return gate.clauses(rows, vectors, sets, own, truth)


old, panels = measure("graph", 64), []
print(f"graph_titles_found: {old['titles_found'].sum()}")
for nprobe in (24, 32):
    new = measure("clusters_316", nprobe)
    intervals = {clause: gate.paired_interval(old[clause], new[clause]) for clause in gate.MARGIN}
    lost, gained = gate.found_changes(old["titles_found"], new["titles_found"])
    print(f"nprobe_{nprobe}_titles_found: {new['titles_found'].sum()}")
    print(f"nprobe_{nprobe}_lost: {lost}")
    print(f"nprobe_{nprobe}_gained: {gained}")
    for clause, bounds in intervals.items():
        for part, value in zip(("mean", "low", "high"), bounds):
            print(f"nprobe_{nprobe}_{clause}_{part}: {value:+.4f}")
    print(f"nprobe_{nprobe}_failed_clauses: {', '.join(gate.verdict(intervals)[1]) or 'none'}")
    panels.append((f"graph at width 64 to clusters at nprobe {nprobe}", intervals))
    if nprobe == 24:                                  # the first title by row that only the graph finds
        first = np.flatnonzero(old["titles_found"] & ~new["titles_found"])[0]
        print(f"first_lost_title: {store.load_papers().title[own[first]]}")
figures.save(gate.gate_figure(panels, "the graph at width 64"), "upgrade-gate")
```

Output:

```text
graph_titles_found: 973
nprobe_24_titles_found: 964
nprobe_24_lost: 25
nprobe_24_gained: 16
nprobe_24_recall_titles_mean: +0.0033
nprobe_24_recall_titles_low: -0.0022
nprobe_24_recall_titles_high: +0.0089
nprobe_24_titles_found_mean: -0.0090
nprobe_24_titles_found_low: -0.0220
nprobe_24_titles_found_high: +0.0030
nprobe_24_recall_abstracts_mean: +0.0007
nprobe_24_recall_abstracts_low: -0.0029
nprobe_24_recall_abstracts_high: +0.0044
nprobe_24_failed_clauses: titles_found
first_lost_title: Minimax and adaptive inference for branching ratios under long memory
nprobe_32_titles_found: 977
nprobe_32_lost: 15
nprobe_32_gained: 19
nprobe_32_recall_titles_mean: +0.0160
nprobe_32_recall_titles_low: +0.0108
nprobe_32_recall_titles_high: +0.0213
nprobe_32_titles_found_mean: +0.0040
nprobe_32_titles_found_low: -0.0070
nprobe_32_titles_found_high: +0.0160
nprobe_32_recall_abstracts_mean: +0.0065
nprobe_32_recall_abstracts_low: +0.0033
nprobe_32_recall_abstracts_high: +0.0099
nprobe_32_failed_clauses: none
figure: figures/upgrade-gate.svg
```

Figure 10.1 puts two changes from the university's graph through it: the clusters at `nprobe` 24, which was the plan, and at 32, which passed on the tuning half.

*Figure 10.1. The gate's three intervals for two changes from the graph; a dashed line marks minus each margin.*

![Two changes from the graph at width 64, each with an interval for recall on titles, titles found and recall on abstracts. At nprobe 24 the interval for titles found reaches past its dashed margin. At nprobe 32 all three intervals stay to the right of their margins.](https://rollingedition.ai/books/vector-search/2027.01.2/figures/upgrade-gate.svg)

The plan fails. Its average change in titles found is -0.0090, which is inside the margin, so a gate that read only averages would have let it through. But 25 titles were lost and 16 gained, and with that many changing hands the interval reaches down to -0.0220. A loss of twenty people in a thousand can't be ruled out.

At 32 the clusters pass every clause. The average change in titles found is +0.0040, and the interval goes no lower than -0.0070. The university could ship this change, and gain an index that deletes. We still recommend exact search at this size, for reasons that the gate doesn't test: the clusters find fewer titles than exact search does, they need tuning for every filter, and they save no memory. A pass says that a change is no worse than what you have, within your margins. It can't say that no better change exists.

Nor does a pass mean that nobody loses. At 32 there are still 15 titles that only the graph finds, beside 19 that only the clusters find. Print both counts next to the verdict, so that whoever signs the change sees them.

### When a clause fails {#when-a-clause-fails}

A failed clause means that your questions can't rule out a loss larger than the margin. It doesn't mean that the loss is real. The tempting response is to raise `nprobe` until the gate opens. That uses the judging questions to choose a setting, and then they can no longer judge it.

Ask first whether the gate could have passed at all. Suppose that a change is harmless: as many titles change hands as at `nprobe` 24, which is 41 in a thousand, and in the long run as many are gained as lost. How often would it pass the clause for titles found?

Example `how-many-titles` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.2:

```python
"""How often a harmless change passes the titles clause, by the number of title queries. Harmless means that it loses as
many titles as it gains in the long run, with as many changing hands as the gate counted for the clusters at nprobe 24.
The formula is checked against 20,000 simulated changes."""
import lib                                            # fixes threads and seeds before any numerical library loads

from statistics import NormalDist

import numpy as np

MARGIN = 0.01                           # the gate's margin for titles found
HANDS = (25 + 16) / 1000                # the share of titles lost or gained at nprobe 24
rng = np.random.default_rng(0)


def half_width(titles):
    """Half of a 95% interval on the average change: each title scores -1, 0 or +1, so its variance is HANDS."""
    return 1.96 * (HANDS / titles) ** 0.5


print(f"titles_changing_hands_of_1000: {1000 * HANDS:.0f}")
for titles in (1000, 2000, 3000, 4000, 5000):
    passes = NormalDist().cdf(MARGIN / (HANDS / titles) ** 0.5 - 1.96)
    lost, gained, _ = rng.multinomial(titles, [HANDS / 2, HANDS / 2, 1 - HANDS], size=20_000).T
    simulated = ((gained - lost) / titles - half_width(titles) > -MARGIN).mean()
    assert abs(simulated - passes) < 0.03, (titles, simulated, passes)
    print(f"{titles}_titles_half_width: {half_width(titles):.4f}")
    print(f"{titles}_titles_harmless_passes: {100 * passes:.0f}%")
```

Output:

```text
titles_changing_hands_of_1000: 41
1000_titles_half_width: 0.0126
1000_titles_harmless_passes: 35%
2000_titles_half_width: 0.0089
2000_titles_harmless_passes: 60%
3000_titles_half_width: 0.0072
3000_titles_harmless_passes: 77%
4000_titles_half_width: 0.0063
4000_titles_harmless_passes: 88%
5000_titles_half_width: 0.0056
5000_titles_harmless_passes: 94%
```

| Title queries | Interval, either side of the average | Harmless changes that pass |
| --- | --- | --- |
| 1,000 | 0.0126 | 35% |
| 2,000 | 0.0089 | 60% |
| 3,000 | 0.0072 | 77% |
| 4,000 | 0.0063 | 88% |
| 5,000 | 0.0056 | 94% |

With 1,000 titles the interval reaches further than the margin on either side, so this clause blocks about two harmless changes in three. The cure is more questions. Four times as many titles halve the interval, and then nearly nine harmless changes in ten pass. So if a change matters to you and fails here, collect about 4,000 titles that nobody has used, and run the same setting through the same gate once more.

### What you have now sets the bar {#the-bar-is-what-you-have}

The gate compares a change with the index in service. Put the codes through it from two starting points, and its answer depends on which one is yours.

Example `gate-the-codes` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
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
```

Output:

```text
graph_to_one_byte_20_recall_titles_mean: +0.0346
graph_to_one_byte_20_recall_titles_low: +0.0294
graph_to_one_byte_20_titles_found_mean: +0.0260
graph_to_one_byte_20_titles_found_low: +0.0170
graph_to_one_byte_20_recall_abstracts_mean: +0.0142
graph_to_one_byte_20_recall_abstracts_low: +0.0113
graph_to_one_byte_20_lost: 0
graph_to_one_byte_20_gained: 26
graph_to_one_byte_20_failed_clauses: none
graph_to_one_bit_100_recall_titles_mean: +0.0106
graph_to_one_bit_100_recall_titles_low: +0.0054
graph_to_one_bit_100_titles_found_mean: +0.0260
graph_to_one_bit_100_titles_found_low: +0.0170
graph_to_one_bit_100_recall_abstracts_mean: -0.0010
graph_to_one_bit_100_recall_abstracts_low: -0.0047
graph_to_one_bit_100_lost: 0
graph_to_one_bit_100_gained: 26
graph_to_one_bit_100_failed_clauses: none
graph_to_one_bit_200_recall_titles_mean: +0.0275
graph_to_one_bit_200_recall_titles_low: +0.0225
graph_to_one_bit_200_titles_found_mean: +0.0260
graph_to_one_bit_200_titles_found_low: +0.0170
graph_to_one_bit_200_recall_abstracts_mean: +0.0117
graph_to_one_bit_200_recall_abstracts_low: +0.0087
graph_to_one_bit_200_lost: 0
graph_to_one_bit_200_gained: 26
graph_to_one_bit_200_failed_clauses: none
exact_to_one_byte_20_recall_titles_mean: +0.0000
exact_to_one_byte_20_recall_titles_low: +0.0000
exact_to_one_byte_20_titles_found_mean: +0.0000
exact_to_one_byte_20_titles_found_low: +0.0000
exact_to_one_byte_20_recall_abstracts_mean: +0.0000
exact_to_one_byte_20_recall_abstracts_low: +0.0000
exact_to_one_byte_20_lost: 0
exact_to_one_byte_20_gained: 0
exact_to_one_byte_20_failed_clauses: none
exact_to_one_bit_100_recall_titles_mean: -0.0240
exact_to_one_bit_100_recall_titles_low: -0.0274
exact_to_one_bit_100_titles_found_mean: +0.0000
exact_to_one_bit_100_titles_found_low: +0.0000
exact_to_one_bit_100_recall_abstracts_mean: -0.0152
exact_to_one_bit_100_recall_abstracts_low: -0.0180
exact_to_one_bit_100_lost: 0
exact_to_one_bit_100_gained: 0
exact_to_one_bit_100_failed_clauses: recall_abstracts, recall_titles
exact_to_one_bit_200_recall_titles_mean: -0.0071
exact_to_one_bit_200_recall_titles_low: -0.0090
exact_to_one_bit_200_titles_found_mean: +0.0000
exact_to_one_bit_200_titles_found_low: +0.0000
exact_to_one_bit_200_recall_abstracts_mean: -0.0025
exact_to_one_bit_200_recall_abstracts_low: -0.0035
exact_to_one_bit_200_lost: 0
exact_to_one_bit_200_gained: 0
exact_to_one_bit_200_failed_clauses: recall_titles
questions_changed_exact_to_one_byte_20: 0
```

| Change | Lost, gained | Titles found, lower end | Recall on titles, on abstracts, lower ends | Passes? |
| --- | --- | --- | --- | --- |
| Graph to one-bit codes, depth 100 | 0, 26 | +0.0170 | +0.0054, -0.0047 | Yes, barely |
| Graph to one-byte codes, depth 20 | 0, 26 | +0.0170 | +0.0294, +0.0113 | Yes |
| Exact search to one-bit codes, depth 100 | 0, 0 | +0.0000 | -0.0274, -0.0180 | No |
| Exact search to one-bit codes, depth 200 | 0, 0 | +0.0000 | -0.0090, -0.0035 | No |
| Exact search to one-byte codes, depth 20 | 0, 0 | +0.0000 | +0.0000, +0.0000 | Yes |

One-bit codes are good enough to replace the graph and not good enough to replace exact search, whose readers have more to lose. One-byte codes at depth 20 pass against both. If you take our advice and run exact search until memory runs out, the last row is the change you'll make. At this size it costs nothing that we could measure: no question on the judging half scores differently.

Be careful with an interval from zero to zero. Redrawing a thousand zeros gives only zeros, and that isn't certainty. If 3 people in 1,000 were going to lose a paper, a sample of a thousand would show none about one time in twenty. So a thousand questions without a loss leave room for a few in every thousand. A question can lose at most its whole page, which puts even that inside all three margins, and the clauses hold.

**Working rule:** Write the margins down first, compare question by question with the index in service, and ship when every interval clears its margin. When one doesn't, keep the setting, and bring fresh questions or another design.

## Keep a record, and check it every week {#in-service}

The gate describes one collection on one day. Papers arrive, questions change and libraries are upgraded, and whoever has to notice may not be the person who ran the gate. Leave them a record that a script wrote, so that no number in it is typed.

Example `index-record` (Python 3.13.16 · faiss-cpu 1.16.1 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · onnxruntime 1.32.0 · pandas 3.1.2 · pyarrow 27.0.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The record to keep beside an index, for one-byte codes rescored at 20: what was indexed, with what, at which setting, and
what it scored with and without a filter. Every value is measured in this run, and the digest is compared with that of a
second build."""
import lib                                            # fixes threads and seeds before any numerical library loads

import hashlib

import faiss
import numpy as np

from lib import codes, exact, filters, gate, store
from lib.question import REPO, REVISION

vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
sets = {"titles": Q["titles"][judge], "abstracts": Q["abstracts"][judge]}
own = Q["title_rows"][judge]


def build():
    """One-byte codes: the range of each number, then a code for each paper."""
    lo, span = codes.sq8_range(vectors)
    return lo, span, codes.sq8_encode(vectors, lo, span)


def digest(built):
    """The first 10 hex digits of a SHA-256 over the range and the codes. The same digest means the same index."""
    return hashlib.sha256(b"".join(part.tobytes() for part in built)).hexdigest()[:10]


built = build()
assert digest(built) == digest(build()), "a second build gave other codes"
print(f"papers: {len(vectors):,}")
print(f"embedding_model: {REPO} at revision {REVISION[:7]}")
print(f"libraries: faiss {faiss.__version__}, numpy {np.__version__}")
print(f"design: one-byte codes, {gate.PICKED['sq8_depth']} candidates rescored")
print(f"index_digest: {digest(built)}")
for n, queries in sets.items():
    rows = gate.search("sq8", built, queries, vectors)
    print(f"recall_{n}: {gate.recall(rows, vectors, queries, gate.truth_scores(queries, vectors)).mean():.3f}")
    if n == "titles":
        print(f"titles_found_of_{len(own)}: {exact.titles_found(rows, own).sum()}")
mask = filters.filter_mask(filters.group_rule("math"))
inside, titles = mask[own], sets["titles"]
rows = gate.search("sq8", built, titles, vectors, mask=mask)
under = gate.recall(rows, vectors, titles, gate.truth_scores(titles, vectors, np.flatnonzero(mask)), int(mask.sum()))
print(f"recall_math_filter: inside {under[inside].mean():.3f}, outside {under[~inside].mean():.3f}")
print("weekly_limit: a fall of 0.02 in recall, over a week of 50 live searches a day")
```

Output:

```text
papers: 100,000
embedding_model: BAAI/bge-small-en-v1.5 at revision 5c38ec7
libraries: faiss 1.16.1, numpy 2.6.0
design: one-byte codes, 20 candidates rescored
index_digest: 97c5652e0e
recall_titles: 1.000
titles_found_of_1000: 999
recall_abstracts: 1.000
recall_math_filter: inside 1.000, outside 1.000
weekly_limit: a fall of 0.02 in recall, over a week of 50 live searches a day
```

**The record.** It names the papers, the embedding model, the libraries, the design and its setting, then the scores on both query sets, and under each filter for questions from inside and outside. The digest is a fingerprint of the index. Two builds gave 97c5652e0e both times, so anyone can find out whether the index in service is the one that was measured. When anything in the record changes, build again and put the result through the gate. For a graph, add the [papers with no way in](#papers-with-no-way-in), and find them again whenever you build with other papers: this one has 19.

**The weekly check, with two readings.** Chapter 8 searches [one fixed set of titles](#drift-in-service) each week and sets limits in advance. Because the titles never change, a fall has to come from the papers or from the index. It can't show that your readers have started asking something else. For that, send some live searches through exact search as well, over the same papers and with the same filter, and compare the two pages.

The natural alarm is a day that falls below the record. Work it through for the clusters at `nprobe` 32, which lose about 2 places in 100. Fifty searches a day fill 500 places, and on an average day 9.3 of them go wrong. On eight days in ten the count is anywhere from 4 to 15, with nothing wrong. The record is an average, and an average has days on both sides, so a daily alarm would ring on a large share of ordinary days.

Two changes quieten it: pool the week, and allow a fall that you fixed in advance. A week holds 3,500 places, of which about 65 go wrong. With chapter 8's limit, a fall of 0.02, it rings at 135. Chance alone would have to double the losses for a whole week.

Example `weekly-check` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.2:

```python
"""Ordinary days and weeks for a check on live searches, drawn from the judging half's titles for the clusters at nprobe
32. Nothing is wrong in them. The same clusters at nprobe 16 then stand in for an index that has got worse. Places are
counted in whole numbers, ten for each search."""
import lib                                            # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import gate, store

SEARCHES, DAYS, LIMIT = 50, 7, 0.02     # a day's searches, the days pooled, and the fall in recall that rings
vectors = store.load_vectors()
Q = store.load_queries()
_, judge = store.tune_judge(len(Q["titles"]))
titles = Q["titles"][judge]
truth = gate.truth_scores(titles, vectors)
built = gate.build_designs(vectors, ("clusters_316",))["clusters_316"]
lost = {}                                             # places lost of ten, for each title
for nprobe in (32, 16):
    rows = gate.search("clusters_316", built, titles, vectors, setting=nprobe)
    lost[nprobe] = 10 - np.rint(10 * gate.recall(rows, vectors, titles, truth)).astype(int)
    print(f"recall_at_{nprobe}: {1 - lost[nprobe].mean() / 10:.3f}")
record = lost[32].mean()                              # the value on the day of the build


def draw(places, searches):
    """The places lost in each of 20,000 samples of searches, drawn with replacement."""
    return places[np.random.default_rng(0).integers(0, len(places), size=(20_000, searches))].sum(1)


def rings(places, searches, limit):
    """The share of 20,000 samples whose recall is below the record by more than the limit."""
    return (draw(places, searches) > searches * (record + 10 * limit) + 1e-6).mean()


print(f"places_lost_on_an_average_day: {record * SEARCHES:.1f}")
low, high = np.percentile(draw(lost[32], SEARCHES), [10, 90])
print(f"places_lost_on_eight_days_in_ten: {low:.0f} to {high:.0f}")
print(f"places_lost_in_an_average_week: {record * SEARCHES * DAYS:.0f}")
print(f"places_lost_that_ring_in_a_week: {(record + 10 * LIMIT) * SEARCHES * DAYS:.0f}")
print(f"ordinary_days_below_the_record: {100 * rings(lost[32], SEARCHES, 0):.0f}%")
print(f"ordinary_days_past_the_limit: {100 * rings(lost[32], SEARCHES, LIMIT):.1f}%")
print(f"ordinary_weeks_past_the_limit_of_20000: {20_000 * rings(lost[32], SEARCHES * DAYS, LIMIT):.0f}")
print(f"worse_weeks_past_the_limit: {100 * rings(lost[16], SEARCHES * DAYS, LIMIT):.1f}%")
```

Output:

```text
recall_at_32: 0.981
recall_at_16: 0.944
places_lost_on_an_average_day: 9.3
places_lost_on_eight_days_in_ten: 4 to 15
places_lost_in_an_average_week: 65
places_lost_that_ring_in_a_week: 135
ordinary_days_below_the_record: 44%
ordinary_days_past_the_limit: 1.6%
ordinary_weeks_past_the_limit_of_20000: 0
worse_weeks_past_the_limit: 99.9%
```

Drawn from the judging half's titles with nothing wrong, 44% of days fall below the record, and 0 of 20,000 weeks cross the limit. It still rings when it should. If we put the same clusters at `nprobe` 16 in place of a worn index, recall is 0.944 and 99.9% of weeks cross the limit. These figures come from the titles here, and not from live searches. Live searches mix titles, abstracts and much shorter questions, so take the starting value for this reading from your own first week in service.

The two readings together say what to do:

| Fixed titles | Live searches | What it points to | What to do |
| --- | --- | --- | --- |
| steady | steady | nothing | keep the index |
| fallen | either | the papers or the index | build fresh and compare, as in chapter 8 |
| steady | fallen | the questions, or a filter | tune again on recent questions, then run the gate |

**What a code was cut with.** One-byte codes store each number as its place between the lowest and the highest value seen at the build. A later paper with a number outside that range is stored at its edge. Record the range, and count the arrivals that fall outside. If the count climbs week after week, build again, so that the range is learned from the papers you have.

**Short lists and withdrawn papers.** These need no average, so look at them every day. A withdrawn paper on a page is a fault: take the index out of service. A page with fewer papers than pass its filter means a filter that needs tuning, and a scan of the papers that pass will fill that page meanwhile.

### On Monday, with your own collection {#on-monday}

1. Put exact search in front of your real questions for an hour, and write down its time and its memory. If it keeps up and it fits, use it, and stop here until one of the two changes.
2. If it doesn't, write down which one ran out. Take the design in [that row of the table](#choosing-a-design).
3. Collect two sets of questions, one of them with answers that you can check, such as titles. Split each in half, and add questions from outside each filter that you offer.
4. Tune on one half until every set reaches your target. Start codes at twice the page.
5. Agree the margins with someone who will hear the complaints, and write them down with the date.
6. Run the gate against the index that you have, on the other half. Read the titles lost before you read the averages.
7. If it passes, judge that one design once more on fresh questions. Then save the record, switch, and keep the old index until the first two weekly checks are in.
