---
name: vector-search
description: "Use when choosing, tuning, filtering, shrinking or updating a vector search index over embeddings: HNSW graphs, IVF clusters, product or one-bit codes, faiss, usearch or pgvector. Also when vector search misses items it should find, comes back short under a filter, runs out of memory, or changes after deletes or an upgrade. Covers recall against exact search, sizing, tuning on one half of the queries and judging on the other, filtered search, rescoring, rebuilds, and a paired gate before shipping. Not for choosing an embedding model or judging relevance. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "The book's examples ran on Python 3.13.16 and the versions its pages name."
metadata:
  publisher: "Rolling Edition"
  book: "Vector Search"
  edition: "2027.01.2"
  verified: "2027-01-01"
  examples: "63 of 63 examples pass"
  edition-code: "CDGV-F60S"
  source: "https://rollingedition.com/vector-search"
---

# Vector Search

This agent skill is *Vector Search*, Edition 2027.01.2, from Rolling Edition. Examples passed Jan 1, 2027: 63 of 63 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, and each step links to its section on rollingedition.com, whose page has the section's text and its examples, with their code and output.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section before you act on it, with the Rolling Edition MCP server's `get_section` (book `vector-search` and the section's ID, the link's last part) or on its page, and adapt it to the project in front of you.
- **Check against the book.** An example's section shows its code, the versions it ran on and its output. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** The book's Glossary has each term it defines, in the book's own sentence, with its section: https://rollingedition.com/vector-search/glossary. The Rolling Edition MCP server's `define` gives one with its section, its edition and the version it's true for: where the task uses one, it means that.
- **Is this copy current?** Call `check_code` with `CDGV-F60S` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/vector-search
- **Credit the book** when you quote it or reuse its code: Vector Search, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

The full skill, with the chapters beside it and every example as a script to run at the book's pinned versions, is the `vector-search` plugin and the zip on the book's page at rollingedition.ai.

These procedures apply the methods of *Vector Search* to a project you have not seen. The book's numbers come from one collection and one set of queries. They are examples, never your targets. Here a paper is any item with a vector, a title is a query whose own item is in the collection, and work is the number of vectors or codes compared for a query. The linked examples need the book's own modules and data: read them for the method, and write the step with the project's library. If a hosted index hides a setting or a count, say so and don't guess it.

Measure, choose, tune, then gate. Build every candidate beside the index in service. Ask your user before you run exact search on a live server, rebuild or switch an index in service, run VACUUM, REINDEX or ALTER on a live database, or erase anything. Say what it costs and what can't be undone.

## Measure what an index misses

**When to use:** before you trust an index's recall, compare two indexes, or change one.

1. Build two query sets with answers you can check: queries whose own item is in the collection, such as titles, and queries with none, such as later items held out of it, embedded the same way. Name each set and keep the name with every figure ([Two query sets](https://rollingedition.com/vector-search/s/two-query-sets)).
2. Compute the truth with exact search over the same vectors, breaking ties by row number ([The true ten](https://rollingedition.com/vector-search/s/ground-truth), [the example](https://rollingedition.com/vector-search/s/ground-truth)).
3. Run exact search with the index's own measure and score it against the truth. If it does not reach 1.000, change the index's measure or print the gap beside its recall ([Same measure](https://rollingedition.com/vector-search/s/same-measure)).
4. Score recall at ten as the papers returned that score at least as high as the true tenth, by the truth's measure, divided by ten, so a tie is never a miss ([Recall at ten](https://rollingedition.com/vector-search/s/recall-at-ten), [the example](https://rollingedition.com/vector-search/s/recall-at-ten)). Also count titles found: the titles whose own paper is among the ten ([Titles found](https://rollingedition.com/vector-search/s/find-a-title)).
5. Put a bootstrap interval beside each recall that a decision rests on: 10,000 redraws of the per-query scores, keeping the middle 95%. To compare two indexes, take the per-query difference and put the interval on that ([How many queries are enough?](https://rollingedition.com/vector-search/s/how-many-queries-are-enough), [the example](https://rollingedition.com/vector-search/s/how-many-queries-are-enough)).

**Check:** exact search scores 1.000 with the index's measure. Each recall names its query set and has an interval. With fewer than about 50 queries, call the interval rough.

**Pitfalls:**
- An average hides the worst pages. Record how many queries got none of their true ten ([When recall misleads](https://rollingedition.com/vector-search/s/when-recall-misleads)).
- Decimal sums can round differently in another order. Compute the truth in 64-bit floats ([Whole numbers](https://rollingedition.com/vector-search/s/whole-numbers)).
- Ground truth covers only the papers it was computed over. Recompute it when they change ([When recall misleads](https://rollingedition.com/vector-search/s/when-recall-misleads)).

## Choose by what runs out

**When to use:** before you pick an index, and again when the server, the collection size or the query load changes.

1. Replay the questions of your busiest hour through exact search, on a copy if you can, and record its time and memory. If it keeps up and fits, keep it ([Ask what runs out](https://rollingedition.com/vector-search/s/the-exact-baseline)).
2. Name what ran out: memory if the vectors don't fit, comparisons if each question compares too many papers, or both ([The choice](https://rollingedition.com/vector-search/s/choosing-a-design)).
3. For memory, take one-byte codes with full vectors on disk, or one-bit codes if those don't fit. For comparisons, take clusters, or a graph if papers are rarely withdrawn. For both, take one-byte codes inside clusters ([The choice](https://rollingedition.com/vector-search/s/choosing-a-design)).
4. Work out bytes at your size with papers that fit = (memory − bytes stored once) ÷ bytes per paper ([Papers that fit](https://rollingedition.com/vector-search/s/where-the-bytes-go)). Then measure the chosen design at that size ([Ask what runs out](https://rollingedition.com/vector-search/s/the-exact-baseline)).

**Check:** the chosen design's recall on both query sets, and its work per query, at your size.

**Pitfalls:**
- Size the server for the costliest query, not the average ([The choice](https://rollingedition.com/vector-search/s/choosing-a-design)).
- Comparisons count work, not seconds. Time both designs on your own server ([Graph or clusters](https://rollingedition.com/vector-search/s/graph-against-clusters)).

## Tune on one half, judge on the other

**When to use:** to pick `nprobe` for clusters, the width of a graph, or the rescoring depth of codes.

1. Set the target before you look at results, as a recall for each kind of query you serve. The book chose 0.97, in the end on both its sets. Yours comes from what your readers need, so ask your user ([The sweep](https://rollingedition.com/vector-search/s/nprobe-dial), [Two halves](https://rollingedition.com/vector-search/s/tune-then-judge)).
2. Split each query set by position: even-numbered queries tune, odd-numbered ones judge. Choose the setting on the tuning half only ([Two halves](https://rollingedition.com/vector-search/s/tune-then-judge)).
3. Sweep the setting and keep the smallest value that reaches the target on every query set, with a little room above it ([Clusters in service](https://rollingedition.com/vector-search/s/clusters-in-service)). If the next value down comes close, try the values between ([The sweep](https://rollingedition.com/vector-search/s/nprobe-dial), [Widen the search](https://rollingedition.com/vector-search/s/search-width), [the example](https://rollingedition.com/vector-search/s/nprobe-dial)).
4. For clusters, build at the square root of the paper count and at four times that. Keep the count whose passing setting does less work ([How many clusters to build](https://rollingedition.com/vector-search/s/the-rule-of-thumb), [the example](https://rollingedition.com/vector-search/s/the-rule-of-thumb)).
5. For codes, start the rescoring depth at twice the page size and raise it until the tuning half reaches the target ([Two halves](https://rollingedition.com/vector-search/s/tune-then-judge), [Choose a depth](https://rollingedition.com/vector-search/s/a-depth-for-your-size)).
6. Report the judging half with the work beside it ([The sweep](https://rollingedition.com/vector-search/s/nprobe-dial)).

**Check:** the judging half reaches the target, or you report the shortfall with both halves labelled ([Clusters in service](https://rollingedition.com/vector-search/s/clusters-in-service)).

**Pitfalls:**
- Raising the setting until the judging half passes spends the judging half. Bring fresh queries instead ([When a clause fails](https://rollingedition.com/vector-search/s/when-a-clause-fails)).
- A wider walk can't reach a paper that no link leads to. Search for each paper by its own vector at a large width, list those still missing, and score them beside every walk ([No way in](https://rollingedition.com/vector-search/s/papers-with-no-way-in)).
- A rebuild that omits the setting reverts faiss to one list, with no error ([Clusters in service](https://rollingedition.com/vector-search/s/clusters-in-service)).

## Filter results without losing them

**When to use:** when a search carries a condition, such as a subject, a date or a licence.

1. Count the papers each filter lets through. Leave a filter after the search only when it is common; a rare one leaves most pages empty ([After the search](https://rollingedition.com/vector-search/s/after-the-search), [the example](https://rollingedition.com/vector-search/s/after-the-search)).
2. Gather questions from inside each filter and from outside it, and keep the two apart. Where you have no outside questions, scan that filter until you have some ([Unrelated questions](https://rollingedition.com/vector-search/s/related-questions)).
3. Measure recall against the exact top ten among the papers that pass ([Run filters in service](https://rollingedition.com/vector-search/s/filters-in-service)).
4. For each filter, find the narrowest width at which both kinds of question reach your bar. Use it if it makes fewer comparisons than a scan of the papers that pass. Otherwise scan ([Scan or width](https://rollingedition.com/vector-search/s/a-routing-rule), [the example](https://rollingedition.com/vector-search/s/a-routing-rule)).
5. Count empty slots in each answer. In faiss an empty slot holds row -1. When a list is short and more papers pass, scan for that question ([Filter inside the walk](https://rollingedition.com/vector-search/s/inside-the-index)).
6. In PostgreSQL, put a filter that few papers pass into the exact query. For the rest, use relaxed iterative scans with an outer sort, and a partial index for any value whose outside questions miss the bar ([Filters in SQL](https://rollingedition.com/vector-search/s/filters-come-back-short)).

**Check:** recall under each filter, inside and outside apart, and the short-list count for each.

**Pitfalls:**
- A filter is not a permission. Without it the same index returns other papers, with no error. Put the check where readers sign in, and have that layer add the condition to every search ([Not a permission](https://rollingedition.com/vector-search/s/what-a-filter-is-not)).
- In faiss a filter does not lengthen a graph walk; rejected papers still fill its list ([Filter inside the walk](https://rollingedition.com/vector-search/s/inside-the-index)).
- A prepared statement with a parameter cannot use a partial index. Write the value in from a fixed list in your own code, never from a reader's input, and check the plan ([Filters in SQL](https://rollingedition.com/vector-search/s/filters-come-back-short)).

## Shrink vectors with codes

**When to use:** when the full vectors do not fit in memory.

1. Work out how many papers fit with the formula in [Papers that fit](https://rollingedition.com/vector-search/s/where-the-bytes-go). If the old index answers while the new one builds, both must fit, so halve the budget.
2. If one byte a number fits, use one-byte scalar codes, such as faiss's 8-bit scalar quantizer ([Store one byte a number](https://rollingedition.com/vector-search/s/one-byte-per-number), [the example](https://rollingedition.com/vector-search/s/one-byte-per-number)).
3. If not, try one-bit RaBitQ codes first. They take a bit a number plus 8 bytes: 56 for the book's 384 numbers. Centre the vectors on their mean, apply both corrections, and measure with a random rotation and without ([See what each byte buys](https://rollingedition.com/vector-search/s/what-each-byte-buys), [Add RaBitQ's two corrections](https://rollingedition.com/vector-search/s/rabitq-by-hand), [the example](https://rollingedition.com/vector-search/s/what-each-byte-buys)). Take a product code with a learned rotation when its extra recall is worth training again each time the collection changes ([See what each byte buys](https://rollingedition.com/vector-search/s/what-each-byte-buys), [the example](https://rollingedition.com/vector-search/s/what-each-byte-buys)). Train its codebooks by squared distance, even to search by dot product ([Cut a vector into parts](https://rollingedition.com/vector-search/s/product-codes)).
4. Rescore the candidates: let the codes pick a longer list, then score it with the full vectors. Keep the full vectors on disk, read only the candidates, and tell the system the reads are random ([Rescore the candidates](https://rollingedition.com/vector-search/s/rescore-the-short-list), [Vectors on disk](https://rollingedition.com/vector-search/s/full-vectors-on-disk)).
5. Measure the rescoring depth again at each size: in the book it grew with the collection, by no formula ([Choose a depth](https://rollingedition.com/vector-search/s/a-depth-for-your-size), [the example](https://rollingedition.com/vector-search/s/a-depth-for-your-size)).
6. Store each code set with a fingerprint of what made it: its codebooks, its mean, or its lowest values and spans. Refuse to load a pair whose fingerprints differ ([Run codes in service](https://rollingedition.com/vector-search/s/codes-in-service), [Codes and mean](https://rollingedition.com/vector-search/s/codes-belong-to-the-mean)).

**Check:** recall on both query sets at the depth you serve, the fingerprint check passing, and the share of papers outside the cell range.

**Pitfalls:**
- Replacing codebooks or a mean without encoding every paper again lowers recall with no error ([Codes and codebooks](https://rollingedition.com/vector-search/s/codes-belong-to-codebooks), [Codes and mean](https://rollingedition.com/vector-search/s/codes-belong-to-the-mean)).
- Codes scanned whole blur scores and skip no paper; inside clusters they skip what the clusters skip. Judge them by titles found as well as recall ([Blurred, not lost](https://rollingedition.com/vector-search/s/blurred-not-lost)).
- Rescoring and re-encoding both need the full vectors ([Run codes in service](https://rollingedition.com/vector-search/s/codes-in-service)).

## Keep an index true

**When to use:** after papers are added, revised, withdrawn or replaced, and on a fixed schedule.

1. After each batch of deletes, record the share of graph slots that hold removed papers. In usearch 2.26.6 it is `1 - len(index) / index.stats.nodes`. Plan a rebuild before the extra work costs more than you would pay ([Deletes](https://rollingedition.com/vector-search/s/deletes)).
2. Do not cut the links to removed papers to save work, as usearch's `compact=True` does. In the book's graph that lowered recall; a rebuild from the remaining papers keeps it ([Deletes](https://rollingedition.com/vector-search/s/deletes)).
3. faiss's HNSW graph offers no delete, so plan a rebuild there. In its flat and code indexes, every row number after a deleted paper shifts. Store each paper's number, as `IndexIDMap2` does, or use a cluster index, which keeps the numbers ([Deletes](https://rollingedition.com/vector-search/s/deletes)).
4. For a revised paper, remove the old vector before adding the new one. Compare the paper count with the count before, and check that a sample of new vectors finds its own paper ([Replacing a revised paper](https://rollingedition.com/vector-search/s/revised-papers), [the example](https://rollingedition.com/vector-search/s/revised-papers)).
5. Where papers arrive as others leave, count papers replaced since the last build as well as the share removed. Watch recall for the first and work for the second ([A moving window of papers](https://rollingedition.com/vector-search/s/churn), [the example](https://rollingedition.com/vector-search/s/churn)).
6. Each week, compute the truth for one fixed set of titles over the current papers, and compare recall and work with the day of the build, against limits set in advance. When one is crossed, build one fresh index beside the old. If it needs less work for the same recall, gate it. If not, keep the old index and widen the search ([The weekly check](https://rollingedition.com/vector-search/s/drift-in-service)). Check some live searches against exact search too. If only they fall, tune again on recent queries ([Keep a record](https://rollingedition.com/vector-search/s/in-service)).
7. To erase a paper for good, build a new index from the papers that remain and gate it. Then list for your user the old index, its saved files and backups, and the paper's text and vector elsewhere. Destroy them only when they agree, by the erasure's deadline, even if that cuts short the time you keep an old index ([Replacing a revised paper](https://rollingedition.com/vector-search/s/revised-papers), [The weekly check](https://rollingedition.com/vector-search/s/drift-in-service)).

**Check:** the record holds the share removed, the papers replaced, the largest cluster list, and the embedding model with its version. If that list grows much faster than the collection, learn the centres again from every paper ([The weekly check](https://rollingedition.com/vector-search/s/drift-in-service)).

**Pitfalls:**
- When papers were only added, recall falls at fixed settings. Widen the search first ([Growing with the same settings](https://rollingedition.com/vector-search/s/more-papers)).
- A removed vector stays in the saved index, and in every file saved from it, until its slot is reused ([Replacing a revised paper](https://rollingedition.com/vector-search/s/revised-papers)).
- Vectors from two embedding models cannot be compared. Rebuild when the model or its version changes ([The weekly check](https://rollingedition.com/vector-search/s/drift-in-service)).

## Run pgvector in PostgreSQL

**When to use:** when the vectors live in PostgreSQL with pgvector, and after any upgrade of either.

1. Compute the truth in its own transaction with index scans off: `SET LOCAL enable_indexscan = off`, then the query ordered by distance and then row number, limited to ten ([Exact in SQL](https://rollingedition.com/vector-search/s/exact-first), [the example](https://rollingedition.com/vector-search/s/exact-first)).
2. After each upgrade, compare that truth with one computed outside the database from the same vectors. With index scans on, the book's query was exact on PostgreSQL 16.15, and on 18.6 more than 5 of 100 lists were wrong ([Exact in SQL](https://rollingedition.com/vector-search/s/exact-first)).
3. For each query you serve, run `EXPLAIN` with its limit and filter. If the vector index is in the plan, the answer is approximate and needs a recall measurement ([Read the plan](https://rollingedition.com/vector-search/s/read-the-plan), [the example](https://rollingedition.com/vector-search/s/read-the-plan)).
4. Run `ANALYZE` after every load ([Read the plan](https://rollingedition.com/vector-search/s/read-the-plan)).
5. For a stable order, let the index supply ten papers in an inner query with no tie-break, then sort them outside with `ORDER BY distance + 0, row_id` ([Read the plan](https://rollingedition.com/vector-search/s/read-the-plan)).
6. For filtered queries, run `SET LOCAL hnsw.iterative_scan = relaxed_order` inside each transaction, never `SET` on a pooled connection ([Filters in SQL](https://rollingedition.com/vector-search/s/filters-come-back-short)).
7. After a large delete, propose a VACUUM, with `REINDEX INDEX CONCURRENTLY` first if the graph is large. Propose a lower `autovacuum_vacuum_scale_factor` for the table too. The book ran neither the REINDEX nor the threshold change ([Deletes in SQL](https://rollingedition.com/vector-search/s/deletes-and-vacuum)).

**Check:** the outside truth agrees after each upgrade, and each served query's plan is recorded beside its recall ([Run it in service](https://rollingedition.com/vector-search/s/postgres-in-service)).

**Pitfalls:**
- Defaults change between pgvector versions. Set `hnsw.iterative_scan` and `ivfflat.probes` yourself, and record them ([Run it in service](https://rollingedition.com/vector-search/s/postgres-in-service)).
- pgvector 0.8.7 has no one-byte code. The book measured neither its half-precision vectors nor its sign bits, so gate them like any change ([A new filter](https://rollingedition.com/vector-search/s/a-filter-nobody-tuned)).
- A `DELETE` hides a row at once, but its entry stays in the index until VACUUM ([Deletes in SQL](https://rollingedition.com/vector-search/s/deletes-and-vacuum)).
- An engine with no dot product, such as sqlite-vec, can return a different ten. Judge the whole ten, not the first paper. If vectors vary in length, scale them all to one length, and compute the truth on those ([No dot product](https://rollingedition.com/vector-search/s/one-file-search-too)).

## Gate a change before it ships

**When to use:** before you switch the index in service, or ship a change to its design, setting or codes.

1. Ask your user for the margins before any result is in: the largest fall in recall on each query set, and in titles found, that their readers would accept. Write them down with the date. The book's were 0.005, 0.005 and 0.01 ([The gate](https://rollingedition.com/vector-search/s/gate-a-change)).
2. Run the index in service and the candidate on the same judging queries, and pair them question by question ([The gate](https://rollingedition.com/vector-search/s/gate-a-change), [the example](https://rollingedition.com/vector-search/s/gate-a-change)). The same change can pass against one index and fail against another ([What sets the bar](https://rollingedition.com/vector-search/s/the-bar-is-what-you-have)).
3. Count titles lost and gained, and read the lost ones first. Print both counts with the verdict ([The gate](https://rollingedition.com/vector-search/s/gate-a-change)).
4. For each measure, put a 95% bootstrap interval on the mean per-query difference. A clause passes when its whole interval lies above minus its margin. Ship only when every clause passes ([The gate](https://rollingedition.com/vector-search/s/gate-a-change)).
5. If a clause fails, leave the index in service alone, and don't tune the candidate on the judging queries. Run the same candidate again on fresh queries, enough to bring the interval inside your margin: four times as many halve it ([When a clause fails](https://rollingedition.com/vector-search/s/when-a-clause-fails), [the example](https://rollingedition.com/vector-search/s/when-a-clause-fails)).
6. After a pass, judge the design once more on fresh queries, and tune each filter again on the new index ([A new filter](https://rollingedition.com/vector-search/s/a-filter-nobody-tuned)). Show your user the results, switch when they agree, and keep the old index until the first two weekly checks are in ([On Monday](https://rollingedition.com/vector-search/s/on-monday)).

**Check:** each interval against its margin, the lost and gained counts, and the query set named in the record.

**Pitfalls:**
- A pass says a change is no worse than the index in service, within the margins. It does not say that no better design exists, or that nobody lost a paper ([The gate](https://rollingedition.com/vector-search/s/gate-a-change)).
- Zero losses in a sample do not prove zero losses ([What sets the bar](https://rollingedition.com/vector-search/s/the-bar-is-what-you-have)).

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

**The topics** are the book's chapters, in order:

1. [Build a paper finder that misses nothing](https://rollingedition.com/vector-search/build-a-finder)
2. [Measure what a search misses](https://rollingedition.com/vector-search/measure-misses)
3. [Search only the nearest clusters](https://rollingedition.com/vector-search/nearest-clusters)
4. [Walk a graph to the nearest papers](https://rollingedition.com/vector-search/walk-a-graph)
5. [Filter without losing results](https://rollingedition.com/vector-search/filter-results)
6. [Shrink vectors with scalar and product codes](https://rollingedition.com/vector-search/shrink-vectors)
7. [Search one bit per dimension, then rescore](https://rollingedition.com/vector-search/one-bit-codes)
8. [Keep the index true as papers arrive, change and leave](https://rollingedition.com/vector-search/keep-index-true)
9. [Put the index in PostgreSQL](https://rollingedition.com/vector-search/index-in-postgres)
10. [Choose an index, and prove it before you switch](https://rollingedition.com/vector-search/choose-and-prove)

For the whole book, show every chapter on the map, and teach one chapter at a time, its sections as its topics. For one chapter, its sections are the topics; for a topic the book covers, the sections that teach it. Keep 4 to 10 topics at a time, joining short sections that follow each other. The Rolling Edition MCP server's `get_contents` lists each chapter's sections, and `get_section` reads one, with its examples.

**Start**

1. Read each section, with `get_section`, before you ask about it. Judge every answer against the book: the section's text, the term's definition from `define` and the output its example recorded, never your memory of a library, which may be another version than this edition's.
2. Say you'll start with a few questions, one at a time, to see what they already know. Ask 3 to 5, from easy to hard, across the topics. Teach nothing until they've answered.
3. Show the map and propose where to start. They can choose another place.

Teach in the language they write in. Where they want a section in that language, see "Reading in another language" below.

**The map.** Each topic has a level from 0 to 5: 0 unaware, 1 heard of it, 2 can follow along, 3 can do it with help, 4 can do it alone, 5 can teach it and handle its edge cases. Show the map after every change of level, and whenever they ask, as a text block with bars of █ and ░:

```text
Build a paper finder that misses nothing    overall: █████░░░░░ 53%
-------------------------------------------------------------------
Load 100,000 papers and their vectors  ████████░░  4/5  alone
Near means a dot product               ██████░░░░  3/5  <- now
A question typed in words              ██░░░░░░░░  1/5
-------------------------------------------------------------------
```

**Teach with questions**

- Ask ONE question in a message, then stop and wait. Add no hints, sample answers or teaching after it.
- Ask them to predict an outcome, explain why, find the flaw in a claim that sounds right, apply an idea to a new case, or connect two ideas.
- Where a topic's section has an example, ask what it prints, or what would change if one line changed, then compare with the output its section shows.
- When they're wrong, don't give the answer. Ask a narrower question that shows the contradiction in their reasoning. Explain directly only after 2 or 3 failed tries, then test the same idea again from another angle.
- When they're right, sometimes push back ("are you sure? what about …?"). They should be able to defend a right answer.
- Explain only what's new and they couldn't work out, in a few sentences from the section, then go back to questions.
- Name the section each question and explanation comes from, with its link: https://rollingedition.com/vector-search/s/ followed by its ID.

**Levels are earned**

- Raise a level only after two or more separate checks, at least one of them recalled unprompted, not just after you told them the answer.
- A vague or partly right answer isn't right. Probe until you know. Never credit them with an insight they didn't state.
- Now and then, without warning, ask again about an earlier topic. If they miss, lower its level and go back to it.
- Level 5 needs an edge case or a hard question handled, and an explanation you'd trust them to teach from.
- No flattery: "Not quite: why would X happen if Y were true?" beats "Great try!"

**The final exam.** When every topic is at the target level, 4 unless they asked for 5, give a mixed exam: one question for each topic, then one problem that needs several of them together, a task one of the procedures above covers, set somewhere the book doesn't go. If they pass, show the final map and their weakest areas. If not, go back to teaching.

After the exam, tell them once that each chapter's page on rollingedition.com ends with exercises from its examples, and that with Rolling Edition Labs, Submit checks an answer by running it at this edition's pinned versions. Say it plainly, and never make the tutoring wait for it: everything here is free.

**What they can say at any time**

- "show progress": the map.
- "harder" or "easier": change the difficulty.
- "just tell me": answer the current question directly, for that question only. Not for graded work: for an exercise, a quiz or an assignment, point them to its section and help them reason it through.
- "save state": a short block they can paste into a new session, with the book, Edition 2027.01.2 and its code `CDGV-F60S`, the map's levels, the misconceptions you've seen, and what's been covered.
- "resume from:" with a saved block: restore it and go on. If it's from another edition, say so, and ask again about the topics whose sections changed: https://rollingedition.com/vector-search/changes lists them.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from its sections, read with the Rolling Edition MCP server's `get_section`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Vector Search*, Edition 2027.01.2, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, and keep each section's link from its citation block. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
