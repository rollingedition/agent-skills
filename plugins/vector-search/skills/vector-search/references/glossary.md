---
title: "Glossary"
book: "Vector Search"
edition: "2027.01.4"
canonical: "https://rollingedition.com/vector-search/glossary"
---

# Glossary of *Vector Search*

The 41 terms this book defines, as Edition 2027.01.4 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/vector-search/glossary

## binary quantization

Binary quantization is a way to shorten a vector to one bit for each number, set when the number is above a reference value, usually zero. The result is called a sign code, or a binary code.

- Also: sign code, binary code
- A kind of: Quantization
- Defined in: [Keep only the sign](one-bit-codes.md#keep-the-sign)
- Address: https://rollingedition.com/concepts/search-and-recommendation/binary-quantization

## bootstrap interval

A bootstrap interval is a range for a figure measured on a sample, found by redrawing the sample many times, with repeats, working out the figure again each time and keeping the middle of those results, usually 95 per cent. It estimates how far another sample could have moved the figure.

- Also: bootstrap confidence interval
- Close to: https://rollingedition.com/concepts/prompt-engineering/bootstrap-interval
- Defined in: [How many queries are enough?](measure-misses.md#how-many-queries-are-enough)
- Address: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval

## centring

Centring a set of vectors means subtracting the set's average from each one. Each number then says how far its vector lies above or below the average, so a code that keeps only the sign can tell apart vectors that all lean one way.

- Also: centering
- Defined in: [Centre the vectors first](one-bit-codes.md#centring-the-vectors)
- Address: https://rollingedition.com/concepts/search-and-recommendation/centring

## churn

Churn is the steady replacement of a collection's items, some arriving as others leave.

- Defined in: [A moving window of papers](keep-index-true.md#churn)
- Address: https://rollingedition.com/concepts/search-and-recommendation/churn

## cluster

A cluster is a group of points that a clustering method puts together because they lie near one another.

- Defined in: [Where clusters come from](nearest-clusters.md#k-means-by-hand)
- Address: https://rollingedition.com/concepts/search-and-recommendation/cluster

## codebook

A codebook is a numbered list of typical vectors, learned from data. Storing the number of the nearest entry in place of a vector saves space and loses the difference between the two.

- Part of: product quantization
- Defined in: [Cut a vector into parts](shrink-vectors.md#product-codes)
- Address: https://rollingedition.com/concepts/search-and-recommendation/codebook

## compaction

Compaction is rewriting stored data without the parts that are deleted or out of date, so that reads stop paying for them.

- Close to: https://rollingedition.com/concepts/data-engineering/compaction
- Defined in: [What a delete leaves in the graph](keep-index-true.md#deletes)
- Address: https://rollingedition.com/concepts/search-and-recommendation/compaction

## Cosine similarity

Cosine similarity is the cosine of the angle between two vectors: 1 when they point the same way, -1 when they point in opposite directions. It is their dot product divided by the product of their lengths, so it compares directions and ignores length.

- Also: cosine
- Computed from: dot product
- The same as: https://rollingedition.com/concepts/artificial-intelligence/cosine-similarity
- Defined in: [Near means a dot product](build-a-finder.md#what-near-means)
- Address: https://rollingedition.com/concepts/search-and-recommendation/cosine-similarity

## dot product

The dot product of two vectors is the number you get by multiplying them position by position and adding up the results. Among vectors of the same magnitude, or length, it is larger the more nearly they point the same way.

- Also: inner product
- Defined in: [Near means a dot product](build-a-finder.md#what-near-means)
- Address: https://rollingedition.com/concepts/search-and-recommendation/dot-product

## embedding

An embedding is a list of numbers, a vector, that a neural network computes for an item such as a piece of text. Items close in meaning tend to get vectors that point in nearly the same direction, so a program can compare them by arithmetic.

- Also: vector embedding
- Close to: https://rollingedition.com/concepts/natural-language-processing/embedding
- Defined in: [Load 100,000 papers and their vectors](build-a-finder.md#the-collection)
- Address: https://rollingedition.com/concepts/semantic-search/embedding

## exact search

Exact search compares a query with every vector in a collection and returns the ones that score highest, so it never misses a nearest neighbour.

- Also: exact scan, brute-force search
- Defined in: [A question typed in words](build-a-finder.md#ask-in-words)
- Address: https://rollingedition.com/concepts/search-and-recommendation/exact-search

## filter

A filter is a condition that an item must meet to appear in search results, such as a date range or a licence.

- Defined in: [A filter after the search empties lists](build-a-finder.md#the-filter-comes-last)
- Address: https://rollingedition.com/concepts/vector-databases/filter

## gate

A gate is an automatic check that stops a change from shipping unless its measurements meet rules fixed in advance.

- Close to: https://rollingedition.com/concepts/llm-evaluation/gate
- Close to: https://rollingedition.com/concepts/prompt-engineering/gate
- Close to: https://rollingedition.com/concepts/data-governance/gate
- Close to: https://rollingedition.com/concepts/document-parsing/gate
- Defined in: [Gate a change before it ships](choose-and-prove.md#gate-a-change)
- Address: https://rollingedition.com/concepts/mlops/gate

## graph index

A graph index is a vector index that links each vector to others near it. A search starts at one vector and follows the links towards the query, so it compares the query with only a small part of the collection.

- A kind of: vector index
- Implemented by: usearch 2.26.6
- Defined in: [Walk to a neighbour, one step at a time](walk-a-graph.md#neighbour-graph)
- Address: https://rollingedition.com/concepts/search-and-recommendation/graph-index

## greedy walk

A greedy walk is a search of a graph index that always moves to the linked vector nearest the query, and stops when none is nearer. It makes few comparisons, and it can stop at a dead end short of the best answer.

- Also: greedy search, greedy routing
- Defined in: [Walk to a neighbour, one step at a time](walk-a-graph.md#neighbour-graph)
- Address: https://rollingedition.com/concepts/search-and-recommendation/greedy-walk

## ground truth

Ground truth is the set of right answers that a system's output is scored against.

- Computed from: exact search
- Comes before: Recall at k
- Defined in: [The true ten, and the rule for ties](measure-misses.md#ground-truth)
- Address: https://rollingedition.com/concepts/search-and-recommendation/ground-truth

## Hamming distance

Hamming distance is the number of positions at which two sequences of equal length, such as two strings of bits, differ.

- Defined in: [Keep only the sign](one-bit-codes.md#keep-the-sign)
- Address: https://rollingedition.com/concepts/search-and-recommendation/hamming-distance

## held-out set

A held-out set is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score is a fair estimate of how the system will do on data it has not seen.

- Also: held-out
- Close to: https://rollingedition.com/concepts/llm-evaluation/held-out
- Close to: https://rollingedition.com/concepts/prompt-engineering/held-out
- Close to: https://rollingedition.com/concepts/document-parsing/held-out-set
- Defined in: [Tune on one half, judge on the other](choose-and-prove.md#tune-then-judge)
- Address: https://rollingedition.com/concepts/model-evaluation/held-out-set

## HNSW

HNSW, short for hierarchical navigable small world, is a graph index built in layers. A search starts on a sparse top layer to get near the query quickly, and does its full walk on the bottom layer, which holds every vector.

- Also: hierarchical navigable small world
- A kind of: graph index
- Implemented by: faiss-cpu 1.16.1
- Defined in: [Walk a graph to the nearest papers](walk-a-graph.md)
- Address: https://rollingedition.com/concepts/search-and-recommendation/hnsw

## in-search filtering

In-search filtering is checking a condition while an index is being searched, so that only items that meet it can enter the results, though the search may pass through others on its way.

- Also: in-search filter
- Defined in: [Filter inside the walk](filter-results.md#inside-the-index)
- Address: https://rollingedition.com/concepts/vector-databases/in-search-filtering

## inverted file

An inverted file, in vector search, is a vector index that sorts the vectors into clusters and keeps a list of the vectors in each. A search opens only the few lists whose cluster centres lie nearest the query, and skips the rest.

- Also: IVF
- A kind of: vector index
- Comes before: probing
- Implemented by: faiss-cpu 1.16.1
- Defined in: [Count one search in the inverted file](nearest-clusters.md#inverted-file)
- Address: https://rollingedition.com/concepts/search-and-recommendation/inverted-file

## iterative scan

An iterative scan is a way to search a vector index that goes back for more candidates when a filter or deleted rows leave too few results.

- Also: iterative index scan
- True for: pixeltable-pgserver 0.7.2
- Defined in: [Fill the page that a filter empties](index-in-postgres.md#filters-come-back-short)
- Address: https://rollingedition.com/concepts/vector-databases/iterative-scan

## k-means

K-means is an algorithm that sorts points into a chosen number of groups. It files each point under its nearest centre, moves each centre to the mean of its points, and repeats until little changes, which keeps each group's points close to its centre.

- Defined in: [Where clusters come from](nearest-clusters.md#k-means-by-hand)
- Address: https://rollingedition.com/concepts/search-and-recommendation/k-means

## margin

A margin, in full a non-inferiority margin, is how much worse a change may make a measure before a team rejects it, fixed before the change is tested.

- Also: non-inferiority margin
- Defined in: [Gate a change before it ships](choose-and-prove.md#gate-a-change)
- Address: https://rollingedition.com/concepts/experimentation/margin

## partial index

A partial index is a database index that covers only the rows of a table that meet a fixed condition. It is smaller than a full index, and a search through it meets no row that fails the condition.

- Defined in: [Fill the page that a filter empties](index-in-postgres.md#filters-come-back-short)
- Address: https://rollingedition.com/concepts/data-engineering/partial-index

## post-filtering

Post-filtering is running a search first and then removing the results that fail a condition. It works with any index, but a strict condition can leave few results or none.

- Also: post-filter
- Contrasts with: pre-filtering
- Contrasts with: in-search filtering
- Defined in: [Cut the ten, and count what is left](filter-results.md#after-the-search)
- Address: https://rollingedition.com/concepts/vector-databases/post-filtering

## pre-filtering

Pre-filtering is applying a condition before a search ranks anything, so that only the items that meet it can take a place in the results.

- Also: pre-filter
- Defined in: [Scan the papers that pass](filter-results.md#scan-the-survivors)
- Address: https://rollingedition.com/concepts/vector-databases/pre-filtering

## probing

Probing is opening one of the clusters of an inverted file during a search, and comparing the query with every vector on its list. The more clusters a search probes, the less it misses and the more it costs.

- Also: probe
- Defined in: [Count one search in the inverted file](nearest-clusters.md#inverted-file)
- Address: https://rollingedition.com/concepts/search-and-recommendation/probing

## product quantization

Product quantization is a way to shorten a vector: it is cut into parts, and each part is stored as the number of the nearest entry in that part's own list of typical values. The result is a product code.

- Also: product code, PQ
- A kind of: Quantization
- Defined in: [Cut a vector into parts](shrink-vectors.md#product-codes)
- Address: https://rollingedition.com/concepts/search-and-recommendation/product-quantization

## Quantization

Quantization is the replacement of a vector's numbers, one at a time or in groups, by short codes that stand for approximate values. It saves memory, and scores computed from the codes are estimates.

- Also: vector quantization
- Close to: https://rollingedition.com/concepts/fine-tuning/quantization
- Defined in: [Shrink vectors with scalar and product codes](shrink-vectors.md)
- Address: https://rollingedition.com/concepts/search-and-recommendation/quantization

## query plan

A query plan is the list of steps that a database follows to run a query, such as reading an index or sorting a whole table. Two plans can return the same rows at very different costs.

- Close to: https://rollingedition.com/concepts/data-warehousing/explain
- Defined in: [Read the plan to see which answer you got](index-in-postgres.md#read-the-plan)
- Address: https://rollingedition.com/concepts/data-engineering/query-plan

## RaBitQ

RaBitQ is a method that shortens vectors to one or a few bits for each number, after subtracting a centre, such as their mean, and rotating all in the same random way. Stored corrections let it estimate distances and dot products with an error bound that holds with high probability.

- A kind of: Quantization
- Implemented by: faiss-cpu 1.16.1
- Defined in: [Add RaBitQ's two corrections](one-bit-codes.md#rabitq-by-hand)
- Address: https://rollingedition.com/concepts/search-and-recommendation/rabitq

## Recall at k

Recall at k, for a vector index, is the share of a query's k true nearest neighbours that a search returned among its first k results.

- Also: recall@k
- Measured from: ground truth
- Defined in: [Recall at ten: how much of the list came back](measure-misses.md#recall-at-ten)
- Address: https://rollingedition.com/concepts/search-and-recommendation/recall-at-k-against-exact-search

## recall under a filter

Recall under a filter is the share of a query's k nearest items, chosen only from those that pass the filter, that a search returned among its first k results. When fewer than k items pass, it is the share of all that pass.

- Also: filtered recall
- Measured from: ground truth
- Defined in: [Scan the papers that pass](filter-results.md#scan-the-survivors)
- Address: https://rollingedition.com/concepts/vector-databases/recall-under-a-filter

## rescoring

Rescoring is a second pass that takes the candidates a search ranked first with shortened vectors and scores them again with the full ones. It repairs their order, but can't bring back an item that wasn't among them.

- Defined in: [Rescore the candidates](shrink-vectors.md#rescore-the-short-list)
- Address: https://rollingedition.com/concepts/search-and-recommendation/rescoring

## scalar quantization

Scalar quantization is a way to shorten a vector: each number is stored on its own in fewer bits, often one byte in place of four. The result is a scalar code.

- Also: scalar code
- A kind of: Quantization
- Defined in: [Store one byte a number](shrink-vectors.md#one-byte-per-number)
- Address: https://rollingedition.com/concepts/search-and-recommendation/scalar-quantization

## search width

Search width is how many of the best vectors found so far a graph search keeps while it walks. A wider search opens more links, so it misses less and costs more.

- Also: efSearch, beam width
- Defined in: [Walk to a neighbour, one step at a time](walk-a-graph.md#neighbour-graph)
- Address: https://rollingedition.com/concepts/search-and-recommendation/search-width

## selectivity

Selectivity is the share of a collection that a filter passes, so a low selectivity means a filter that few items pass.

- Defined in: [Unrelated questions walk away from the papers that pass](filter-results.md#related-questions)
- Address: https://rollingedition.com/concepts/vector-databases/selectivity

## spherical k-means

Spherical k-means is k-means that compares points by direction: each joins the centre with the highest dot product, and each centre is rescaled to a fixed length after it moves.

- A kind of: k-means
- Defined in: [Where clusters come from](nearest-clusters.md#k-means-by-hand)
- Address: https://rollingedition.com/concepts/search-and-recommendation/spherical-k-means

## tombstone

A tombstone is a mark that says an item has been deleted while its record stays in place. It suits records that are costly, or unsafe, to remove at once.

- Close to: https://rollingedition.com/concepts/data-engineering/tombstone
- Defined in: [What a delete leaves in the graph](keep-index-true.md#deletes)
- Address: https://rollingedition.com/concepts/search-and-recommendation/tombstone

## vector index

A vector index is a structure that finds stored vectors near a query with less work than comparing the query with every one in full. Most kinds may miss some of the nearest in return.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/approximate-nearest-neighbour-index
- Defined in: [Build a paper finder that misses nothing](build-a-finder.md)
- Address: https://rollingedition.com/concepts/vector-databases/vector-index
