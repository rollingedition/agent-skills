---
name: vector-search
description: "Use when choosing, tuning, filtering, shrinking or updating a vector search index over embeddings: HNSW graphs, IVF clusters, product or one-bit codes, faiss, usearch or pgvector. Also when vector search misses items it should find, comes back short under a filter, runs out of memory, or changes after deletes or an upgrade. Covers recall against exact search, sizing, tuning on one half of the queries and judging on the other, filtered search, rescoring, rebuilds, and a paired gate before shipping. Not for choosing an embedding model or judging relevance. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "Python 3.13.16 and the pinned packages in scripts/requirements.txt; the scripts run offline."
metadata:
  publisher: "Rolling Edition"
  book: "Vector Search"
  edition: "2027.01.4"
  verified: "2027-01-01"
  examples: "63 of 63 examples pass"
  edition-code: "8EY5-35ZH"
  source: "https://rollingedition.com/vector-search"
---

# Vector Search

This agent skill is *Vector Search*, Edition 2027.01.4, from Rolling Edition. Examples passed Jan 1, 2027: 63 of 63 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, `references/` holds each chapter, and `references/glossary.md` the terms the book defines, and `scripts/` holds the examples as the edition ran them.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section in `references/` before you act on it, and adapt it to the project in front of you.
- **Check against the book.** Each example in `scripts/` has its expected output beside it (`.out`), at the versions in `scripts/requirements.txt`. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** `references/glossary.md` has each term this book defines, in the book's own sentence, with the section that defines it and the version it's true for: where the task uses one, it means that, and cite its section.
- **Is this copy current?** Call `check_code` with `8EY5-35ZH` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/vector-search
- **Credit the book** when you quote it or reuse its code: Vector Search, Edition 2027.01.4, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

To run an example as the book does, with [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.13.16
uv pip install -r scripts/requirements.txt
cd scripts && uv run --no-project python load-the-papers.py
```

These procedures apply the methods of *Vector Search* to a project you have not seen. The book's numbers come from one collection and one set of queries. They are examples, never your targets. Here a paper is any item with a vector, a title is a query whose own item is in the collection, and work is the number of vectors or codes compared for a query. The linked examples need the book's own modules and data: read them for the method, and write the step with the project's library. If a hosted index hides a setting or a count, say so and don't guess it.

Measure, choose, tune, then gate. Build every candidate beside the index in service. Ask your user before you run exact search on a live server, rebuild or switch an index in service, run VACUUM, REINDEX or ALTER on a live database, or erase anything. Say what it costs and what can't be undone.

## Measure what an index misses

**When to use:** before you trust an index's recall, compare two indexes, or change one.

1. Build two query sets with answers you can check: queries whose own item is in the collection, such as titles, and queries with none, such as later items held out of it, embedded the same way. Name each set and keep the name with every figure ([Two query sets](references/measure-misses.md#two-query-sets)).
2. Compute the truth with exact search over the same vectors, breaking ties by row number ([The true ten](references/measure-misses.md#ground-truth), [the example](scripts/exact-ground-truth.py)).
3. Run exact search with the index's own measure and score it against the truth. If it does not reach 1.000, change the index's measure or print the gap beside its recall ([Same measure](references/measure-misses.md#same-measure)).
4. Score recall at ten as the papers returned that score at least as high as the true tenth, by the truth's measure, divided by ten, so a tie is never a miss ([Recall at ten](references/measure-misses.md#recall-at-ten), [the example](scripts/recall-by-hand.py)). Also count titles found: the titles whose own paper is among the ten ([Titles found](references/build-a-finder.md#find-a-title)).
5. Put a bootstrap interval beside each recall that a decision rests on: 10,000 redraws of the per-query scores, keeping the middle 95%. To compare two indexes, take the per-query difference and put the interval on that ([How many queries are enough?](references/measure-misses.md#how-many-queries-are-enough), [the example](scripts/how-many-queries.py)).

**Check:** exact search scores 1.000 with the index's measure. Each recall names its query set and has an interval. With fewer than about 50 queries, call the interval rough.

**Pitfalls:**
- An average hides the worst pages. Record how many queries got none of their true ten ([When recall misleads](references/measure-misses.md#when-recall-misleads)).
- Decimal sums can round differently in another order. Compute the truth in 64-bit floats ([Whole numbers](references/measure-misses.md#whole-numbers)).
- Ground truth covers only the papers it was computed over. Recompute it when they change ([When recall misleads](references/measure-misses.md#when-recall-misleads)).

## Choose by what runs out

**When to use:** before you pick an index, and again when the server, the collection size or the query load changes.

1. Replay the questions of your busiest hour through exact search, on a copy if you can, and record its time and memory. If it keeps up and fits, keep it ([Ask what runs out](references/choose-and-prove.md#the-exact-baseline)).
2. Name what ran out: memory if the vectors don't fit, comparisons if each question compares too many papers, or both ([The choice](references/choose-and-prove.md#choosing-a-design)).
3. For memory, take one-byte codes with full vectors on disk, or one-bit codes if those don't fit. For comparisons, take clusters, or a graph if papers are rarely withdrawn. For both, take one-byte codes inside clusters ([The choice](references/choose-and-prove.md#choosing-a-design)).
4. Work out bytes at your size with papers that fit = (memory − bytes stored once) ÷ bytes per paper ([Papers that fit](references/shrink-vectors.md#where-the-bytes-go)). Then measure the chosen design at that size ([Ask what runs out](references/choose-and-prove.md#the-exact-baseline)).

**Check:** the chosen design's recall on both query sets, and its work per query, at your size.

**Pitfalls:**
- Size the server for the costliest query, not the average ([The choice](references/choose-and-prove.md#choosing-a-design)).
- Comparisons count work, not seconds. Time both designs on your own server ([Graph or clusters](references/walk-a-graph.md#graph-against-clusters)).

## Tune on one half, judge on the other

**When to use:** to pick `nprobe` for clusters, the width of a graph, or the rescoring depth of codes.

1. Set the target before you look at results, as a recall for each kind of query you serve. The book chose 0.97, in the end on both its sets. Yours comes from what your readers need, so ask your user ([The sweep](references/nearest-clusters.md#nprobe-dial), [Two halves](references/choose-and-prove.md#tune-then-judge)).
2. Split each query set by position: even-numbered queries tune, odd-numbered ones judge. Choose the setting on the tuning half only ([Two halves](references/choose-and-prove.md#tune-then-judge)).
3. Sweep the setting and keep the smallest value that reaches the target on every query set, with a little room above it ([Clusters in service](references/nearest-clusters.md#clusters-in-service)). If the next value down comes close, try the values between ([The sweep](references/nearest-clusters.md#nprobe-dial), [Widen the search](references/walk-a-graph.md#search-width), [the example](scripts/probe-sweep.py)).
4. For clusters, build at the square root of the paper count and at four times that. Keep the count whose passing setting does less work ([How many clusters to build](references/nearest-clusters.md#the-rule-of-thumb), [the example](scripts/how-many-clusters.py)).
5. For codes, start the rescoring depth at twice the page size and raise it until the tuning half reaches the target ([Two halves](references/choose-and-prove.md#tune-then-judge), [Choose a depth](references/shrink-vectors.md#a-depth-for-your-size)).
6. Report the judging half with the work beside it ([The sweep](references/nearest-clusters.md#nprobe-dial)).

**Check:** the judging half reaches the target, or you report the shortfall with both halves labelled ([Clusters in service](references/nearest-clusters.md#clusters-in-service)).

**Pitfalls:**
- Raising the setting until the judging half passes spends the judging half. Bring fresh queries instead ([When a clause fails](references/choose-and-prove.md#when-a-clause-fails)).
- A wider walk can't reach a paper that no link leads to. Search for each paper by its own vector at a large width, list those still missing, and score them beside every walk ([No way in](references/walk-a-graph.md#papers-with-no-way-in)).
- A rebuild that omits the setting reverts faiss to one list, with no error ([Clusters in service](references/nearest-clusters.md#clusters-in-service)).

## Filter results without losing them

**When to use:** when a search carries a condition, such as a subject, a date or a licence.

1. Count the papers each filter lets through. Leave a filter after the search only when it is common; a rare one leaves most pages empty ([After the search](references/filter-results.md#after-the-search), [the example](scripts/filter-after.py)).
2. Gather questions from inside each filter and from outside it, and keep the two apart. Where you have no outside questions, scan that filter until you have some ([Unrelated questions](references/filter-results.md#related-questions)).
3. Measure recall against the exact top ten among the papers that pass ([Run filters in service](references/filter-results.md#filters-in-service)).
4. For each filter, find the narrowest width at which both kinds of question reach your bar. Use it if it makes fewer comparisons than a scan of the papers that pass. Otherwise scan ([Scan or width](references/filter-results.md#a-routing-rule), [the example](scripts/route-by-size.py)).
5. Count empty slots in each answer. In faiss an empty slot holds row -1. When a list is short and more papers pass, scan for that question ([Filter inside the walk](references/filter-results.md#inside-the-index)).
6. In PostgreSQL, put a filter that few papers pass into the exact query. For the rest, use relaxed iterative scans with an outer sort, and a partial index for any value whose outside questions miss the bar ([Filters in SQL](references/index-in-postgres.md#filters-come-back-short)).

**Check:** recall under each filter, inside and outside apart, and the short-list count for each.

**Pitfalls:**
- A filter is not a permission. Without it the same index returns other papers, with no error. Put the check where readers sign in, and have that layer add the condition to every search ([Not a permission](references/filter-results.md#what-a-filter-is-not)).
- In faiss a filter does not lengthen a graph walk; rejected papers still fill its list ([Filter inside the walk](references/filter-results.md#inside-the-index)).
- A prepared statement with a parameter cannot use a partial index. Write the value in from a fixed list in your own code, never from a reader's input, and check the plan ([Filters in SQL](references/index-in-postgres.md#filters-come-back-short)).

## Shrink vectors with codes

**When to use:** when the full vectors do not fit in memory.

1. Work out how many papers fit with the formula in [Papers that fit](references/shrink-vectors.md#where-the-bytes-go). If the old index answers while the new one builds, both must fit, so halve the budget.
2. If one byte a number fits, use one-byte scalar codes, such as faiss's 8-bit scalar quantizer ([Store one byte a number](references/shrink-vectors.md#one-byte-per-number), [the example](scripts/one-byte-by-hand.py)).
3. If not, try one-bit RaBitQ codes first. They take a bit a number plus 8 bytes: 56 for the book's 384 numbers. Centre the vectors on their mean, apply both corrections, and measure with a random rotation and without ([See what each byte buys](references/one-bit-codes.md#what-each-byte-buys), [Add RaBitQ's two corrections](references/one-bit-codes.md#rabitq-by-hand), [the example](scripts/recall-for-bytes.py)). Take a product code with a learned rotation when its extra recall is worth training again each time the collection changes ([See what each byte buys](references/one-bit-codes.md#what-each-byte-buys), [the example](scripts/train-it-better.py)). Train its codebooks by squared distance, even to search by dot product ([Cut a vector into parts](references/shrink-vectors.md#product-codes)).
4. Rescore the candidates: let the codes pick a longer list, then score it with the full vectors. Keep the full vectors on disk, read only the candidates, and tell the system the reads are random ([Rescore the candidates](references/shrink-vectors.md#rescore-the-short-list), [Vectors on disk](references/shrink-vectors.md#full-vectors-on-disk)).
5. Measure the rescoring depth again at each size: in the book it grew with the collection, by no formula ([Choose a depth](references/shrink-vectors.md#a-depth-for-your-size), [the example](scripts/deeper-for-more-papers.py)).
6. Store each code set with a fingerprint of what made it: its codebooks, its mean, or its lowest values and spans. Refuse to load a pair whose fingerprints differ ([Run codes in service](references/shrink-vectors.md#codes-in-service), [Codes and mean](references/one-bit-codes.md#codes-belong-to-the-mean)).

**Check:** recall on both query sets at the depth you serve, the fingerprint check passing, and the share of papers outside the cell range.

**Pitfalls:**
- Replacing codebooks or a mean without encoding every paper again lowers recall with no error ([Codes and codebooks](references/shrink-vectors.md#codes-belong-to-codebooks), [Codes and mean](references/one-bit-codes.md#codes-belong-to-the-mean)).
- Codes scanned whole blur scores and skip no paper; inside clusters they skip what the clusters skip. Judge them by titles found as well as recall ([Blurred, not lost](references/one-bit-codes.md#blurred-not-lost)).
- Rescoring and re-encoding both need the full vectors ([Run codes in service](references/shrink-vectors.md#codes-in-service)).

## Keep an index true

**When to use:** after papers are added, revised, withdrawn or replaced, and on a fixed schedule.

1. After each batch of deletes, record the share of graph slots that hold removed papers. In usearch 2.26.6 it is `1 - len(index) / index.stats.nodes`. Plan a rebuild before the extra work costs more than you would pay ([Deletes](references/keep-index-true.md#deletes)).
2. Do not cut the links to removed papers to save work, as usearch's `compact=True` does. In the book's graph that lowered recall; a rebuild from the remaining papers keeps it ([Deletes](references/keep-index-true.md#deletes)).
3. faiss's HNSW graph offers no delete, so plan a rebuild there. In its flat and code indexes, every row number after a deleted paper shifts. Store each paper's number, as `IndexIDMap2` does, or use a cluster index, which keeps the numbers ([Deletes](references/keep-index-true.md#deletes)).
4. For a revised paper, remove the old vector before adding the new one. Compare the paper count with the count before, and check that a sample of new vectors finds its own paper ([Replacing a revised paper](references/keep-index-true.md#revised-papers), [the example](scripts/replace-a-revised-paper.py)).
5. Where papers arrive as others leave, count papers replaced since the last build as well as the share removed. Watch recall for the first and work for the second ([A moving window of papers](references/keep-index-true.md#churn), [the example](scripts/turn-over-the-collection.py)).
6. Each week, compute the truth for one fixed set of titles over the current papers, and compare recall and work with the day of the build, against limits set in advance. When one is crossed, build one fresh index beside the old. If it needs less work for the same recall, gate it. If not, keep the old index and widen the search ([The weekly check](references/keep-index-true.md#drift-in-service)). Check some live searches against exact search too. If only they fall, tune again on recent queries ([Keep a record](references/choose-and-prove.md#in-service)).
7. To erase a paper for good, build a new index from the papers that remain and gate it. Then list for your user the old index, its saved files and backups, and the paper's text and vector elsewhere. Destroy them only when they agree, by the erasure's deadline, even if that cuts short the time you keep an old index ([Replacing a revised paper](references/keep-index-true.md#revised-papers), [The weekly check](references/keep-index-true.md#drift-in-service)).

**Check:** the record holds the share removed, the papers replaced, the largest cluster list, and the embedding model with its version. If that list grows much faster than the collection, learn the centres again from every paper ([The weekly check](references/keep-index-true.md#drift-in-service)).

**Pitfalls:**
- When papers were only added, recall falls at fixed settings. Widen the search first ([Growing with the same settings](references/keep-index-true.md#more-papers)).
- A removed vector stays in the saved index, and in every file saved from it, until its slot is reused ([Replacing a revised paper](references/keep-index-true.md#revised-papers)).
- Vectors from two embedding models cannot be compared. Rebuild when the model or its version changes ([The weekly check](references/keep-index-true.md#drift-in-service)).

## Run pgvector in PostgreSQL

**When to use:** when the vectors live in PostgreSQL with pgvector, and after any upgrade of either.

1. Compute the truth in its own transaction with index scans off: `SET LOCAL enable_indexscan = off`, then the query ordered by distance and then row number, limited to ten ([Exact in SQL](references/index-in-postgres.md#exact-first), [the example](scripts/exact-in-sql.py)).
2. After each upgrade, compare that truth with one computed outside the database from the same vectors. With index scans on, the book's query was exact on PostgreSQL 16.15, and on 18.6 more than 5 of 100 lists were wrong ([Exact in SQL](references/index-in-postgres.md#exact-first)).
3. For each query you serve, run `EXPLAIN` with its limit and filter. If the vector index is in the plan, the answer is approximate and needs a recall measurement ([Read the plan](references/index-in-postgres.md#read-the-plan), [the example](scripts/does-the-plan-use-the-index.py)).
4. Run `ANALYZE` after every load ([Read the plan](references/index-in-postgres.md#read-the-plan)).
5. For a stable order, let the index supply ten papers in an inner query with no tie-break, then sort them outside with `ORDER BY distance + 0, row_id` ([Read the plan](references/index-in-postgres.md#read-the-plan)).
6. For filtered queries, run `SET LOCAL hnsw.iterative_scan = relaxed_order` inside each transaction, never `SET` on a pooled connection ([Filters in SQL](references/index-in-postgres.md#filters-come-back-short)).
7. After a large delete, propose a VACUUM, with `REINDEX INDEX CONCURRENTLY` first if the graph is large. Propose a lower `autovacuum_vacuum_scale_factor` for the table too. The book ran neither the REINDEX nor the threshold change ([Deletes in SQL](references/index-in-postgres.md#deletes-and-vacuum)).

**Check:** the outside truth agrees after each upgrade, and each served query's plan is recorded beside its recall ([Run it in service](references/index-in-postgres.md#postgres-in-service)).

**Pitfalls:**
- Defaults change between pgvector versions. Set `hnsw.iterative_scan` and `ivfflat.probes` yourself, and record them ([Run it in service](references/index-in-postgres.md#postgres-in-service)).
- pgvector 0.8.7 has no one-byte code. The book measured neither its half-precision vectors nor its sign bits, so gate them like any change ([A new filter](references/choose-and-prove.md#a-filter-nobody-tuned)).
- A `DELETE` hides a row at once, but its entry stays in the index until VACUUM ([Deletes in SQL](references/index-in-postgres.md#deletes-and-vacuum)).
- An engine with no dot product, such as sqlite-vec, can return a different ten. Judge the whole ten, not the first paper. If vectors vary in length, scale them all to one length, and compute the truth on those ([No dot product](references/index-in-postgres.md#one-file-search-too)).

## Gate a change before it ships

**When to use:** before you switch the index in service, or ship a change to its design, setting or codes.

1. Ask your user for the margins before any result is in: the largest fall in recall on each query set, and in titles found, that their readers would accept. Write them down with the date. The book's were 0.005, 0.005 and 0.01 ([The gate](references/choose-and-prove.md#gate-a-change)).
2. Run the index in service and the candidate on the same judging queries, and pair them question by question ([The gate](references/choose-and-prove.md#gate-a-change), [the example](scripts/upgrade-gate.py)). The same change can pass against one index and fail against another ([What sets the bar](references/choose-and-prove.md#the-bar-is-what-you-have)).
3. Count titles lost and gained, and read the lost ones first. Print both counts with the verdict ([The gate](references/choose-and-prove.md#gate-a-change)).
4. For each measure, put a 95% bootstrap interval on the mean per-query difference. A clause passes when its whole interval lies above minus its margin. Ship only when every clause passes ([The gate](references/choose-and-prove.md#gate-a-change)).
5. If a clause fails, leave the index in service alone, and don't tune the candidate on the judging queries. Run the same candidate again on fresh queries, enough to bring the interval inside your margin: four times as many halve it ([When a clause fails](references/choose-and-prove.md#when-a-clause-fails), [the example](scripts/how-many-titles.py)).
6. After a pass, judge the design once more on fresh queries, and tune each filter again on the new index ([A new filter](references/choose-and-prove.md#a-filter-nobody-tuned)). Show your user the results, switch when they agree, and keep the old index until the first two weekly checks are in ([On Monday](references/choose-and-prove.md#on-monday)).

**Check:** each interval against its margin, the lost and gained counts, and the query set named in the record.

**Pitfalls:**
- A pass says a change is no worse than the index in service, within the margins. It does not say that no better design exists, or that nobody lost a paper ([The gate](references/choose-and-prove.md#gate-a-change)).
- Zero losses in a sample do not prove zero losses ([What sets the bar](references/choose-and-prove.md#the-bar-is-what-you-have)).

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

When they do, read `references/tutor.md` first and follow it: how to teach the book a question at a time, then every chapter's sections with their examples and terms.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from the chapter in `references/`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Vector Search*, Edition 2027.01.4, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, `canonical` in its front matter, and keep each section's link, https://rollingedition.com/vector-search/s/ followed by the ID in its heading's `{#…}`. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
