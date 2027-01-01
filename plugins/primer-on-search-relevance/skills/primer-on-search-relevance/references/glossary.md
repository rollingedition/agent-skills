---
title: "Glossary"
book: "A Primer on Search Relevance"
edition: "2027.01.3"
canonical: "https://rollingedition.com/primer-on-search-relevance/glossary"
---

# Glossary of *A Primer on Search Relevance*

The 184 terms this book defines, as Edition 2027.01.3 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/primer-on-search-relevance/glossary

## A/A test

An A/A test is an experiment in which both groups get the same version, so any difference it finds comes from chance or from a fault in the setup. Repeated, it shows how often the setup reports a winner when there is none.

- Also: A/A tests
- Defined in: [Run an A/B test](testing-changes.md#run-an-ab-test)
- Address: https://rollingedition.com/concepts/search-and-recommendation/aa-test

## A/B test

An A/B test, or controlled experiment, compares two versions of something, such as a web page, by giving each to a random share of the users and measuring the same thing for both. Because the shares are random, a difference larger than chance would explain can be put down to the change.

- Also: A/B tests, controlled experiment
- Comes before: sample ratio mismatch
- Comes before: peeking
- Defined in: [Run an A/B test](testing-changes.md#run-an-ab-test)
- Address: https://rollingedition.com/concepts/search-and-recommendation/ab-test

## agent

An agent is a program in which a language model chooses its own next step: it calls tools, reads the results and decides when to stop. A fixed pipeline, by contrast, follows steps written in advance.

- Also: agents
- A kind of: large language model
- Close to: https://rollingedition.com/concepts/ai-agents/agent
- Contrasts with: Retrieval-augmented generation
- Defined in: [Retrieval for LLM applications](retrieval-for-llm-applications.md)
- Address: https://rollingedition.com/concepts/search-and-recommendation/agent

## agent loop

An agent loop is the cycle that runs an AI agent: the language model asks for a tool, the program runs it and sends back the result, and the model decides what to do next, until it gives its final answer.

- Part of: agent
- Defined in: [Read an agent's searches from its trace](retrieval-for-llm-applications.md#read-agent-searches)
- Address: https://rollingedition.com/concepts/search-and-recommendation/agent-loop

## approximate nearest-neighbour index

An approximate nearest-neighbour (ANN) index is a data structure for finding the vectors closest to a given one while comparing it with only some of those in the collection. That saves work in a large collection, but it may miss some of the true closest vectors.

- Also: ANN, ANN index
- A kind of: nearest-neighbour search
- Contrasts with: exact search
- Defined in: [Trade recall for speed with HNSW](semantic-retrieval.md#hnsw-recall-for-speed)
- Address: https://rollingedition.com/concepts/search-and-recommendation/approximate-nearest-neighbour-index

## attribute

An attribute is a named fact about a product or other item, such as color: blue or material: glass, stored apart from its free text. Search can then filter, group or rank on it exactly.

- Part of: field
- Defined in: [Index product attributes as a field](lexical-retrieval.md#index-attributes-as-a-field)
- Address: https://rollingedition.com/concepts/search-and-recommendation/attribute

## attribution

Attribution, in an answer written by a language model, is whether each statement is supported by the source cited for it. A citation can point to a real source and still fail, because the source doesn't say what the answer claims.

- Close to: https://rollingedition.com/concepts/retrieval-augmented-generation/citation-accuracy
- Measured from: citation
- Defined in: [Check every citation against the context](retrieval-for-llm-applications.md#check-citations-against-context)
- Address: https://rollingedition.com/concepts/search-and-recommendation/attribution

## baseline

A baseline is a simple method, or the system already in use, scored on the same data with the same measure as anything new. The comparison shows whether the new one is worth its cost.

- Contrasts with: candidate ranker
- Close to: https://rollingedition.com/concepts/artificial-intelligence/baseline
- Defined in: [Diff two runs query by query](testing-changes.md#diff-runs-per-query)
- Address: https://rollingedition.com/concepts/search-and-recommendation/baseline

## bi-encoder

A bi-encoder is a model that turns queries and documents into vectors separately, so document vectors can be computed ahead of time and compared quickly with each new query. A cross-encoder reads the two together, which is slower but usually more accurate.

- Contrasts with: cross-encoder
- Defined in: [Turn text into embeddings](semantic-retrieval.md#turn-text-into-embeddings)
- Address: https://rollingedition.com/concepts/search-and-recommendation/bi-encoder

## binary label

A binary label is a judgment with only two values, such as relevant or not relevant for a search result. Unlike a graded label, it doesn't say how relevant the result is.

- Contrasts with: graded label
- A kind of: judgment
- Defined in: [Grade relevance instead of yes or no](what-relevance-means.md#graded-relevance)
- Address: https://rollingedition.com/concepts/search-and-recommendation/binary-label

## blend

In this book, a blend is a way to merge two rankings for a query, one from keyword search and one from search by meaning, by adding up their scores or their ranks, with a weight that sets how much each counts.

- Kinds: convex combination
- Kinds: weighted RRF
- Defined in: [Hybrid retrieval](hybrid-retrieval.md)
- Address: https://rollingedition.com/concepts/search-and-recommendation/blend

## BM25

BM25 is a scoring function for keyword search. It ranks documents by the query words they contain, giving rarer words more weight, counting each repeat of a word for less, and marking down long documents.

- Computed from: term frequency
- Computed from: inverse document frequency
- Implemented by: bm25s 0.3.18
- The same as: https://rollingedition.com/concepts/retrieval-augmented-generation/bm25
- Part of: Lexical retrieval
- Defined in: [Rank products with BM25](search-end-to-end.md#rank-with-bm25)
- Address: https://rollingedition.com/concepts/search-and-recommendation/bm25

## BM25F

BM25F is a version of the BM25 keyword-ranking formula for documents with several fields, such as title and body. It weights and adds a word's counts across the fields first, then limits how much repeating the word can raise the score.

- Computed from: term frequency
- Defined in: [Weight the product name above the description](lexical-retrieval.md#weight-the-product-name)
- Address: https://rollingedition.com/concepts/search-and-recommendation/bm25f

## Bonferroni correction

The Bonferroni correction is an adjustment for running several significance tests at once: divide the significance threshold by the number of tests, or multiply each p-value by it. It keeps the chance of any false positive across all the tests within the chosen level.

- Also: Bonferroni
- The same as: https://rollingedition.com/concepts/artificial-intelligence/bonferroni-correction
- Defined in: [Decide in advance what counts as established](measuring-search.md#when-a-difference-is-established)
- Address: https://rollingedition.com/concepts/search-and-recommendation/bonferroni-correction

## boost

A boost is an amount added to, or multiplied into, the search scores of documents that meet a condition, such as being in stock or matching in the title. They move up the ranking, and unlike a filter, a boost removes nothing.

- Contrasts with: filter
- Defined in: [Boost the predicted class instead of filtering](understanding-queries.md#boost-predicted-class)
- Address: https://rollingedition.com/concepts/search-and-recommendation/boost

## bootstrap

The bootstrap is a way to measure the uncertainty of an estimate: draw many samples of the same size from the data, with replacement, and recompute the estimate each time. The spread of the results gives a confidence interval.

- Comes before: percentile interval
- Implemented by: scipy 1.18.1
- Defined in: [Report how big the gap is](measuring-search.md#report-the-size-of-a-gap)
- Address: https://rollingedition.com/concepts/search-and-recommendation/bootstrap

## candidate

In a search system, a candidate is an item that a fast first stage has retrieved and passed on to be ranked. A slower ranker, usually more accurate, scores only the candidates, not the whole collection.

- Also: candidates
- Defined in: [Describe each candidate with features](ranking.md#ranking-features)
- Address: https://rollingedition.com/concepts/search-and-recommendation/ranking-candidate

## candidate ranker

A candidate ranker is a new or changed ranking system being tested against the one now in use. It takes over only if it passes the test.

- Defined in: [Diff two runs query by query](testing-changes.md#diff-runs-per-query)
- Address: https://rollingedition.com/concepts/search-and-recommendation/candidate-ranker

## candidate set

A candidate set is the short list of documents that fast first-stage retrieval picks for a query, often by merging several methods' top results. Only these go on to the final ranking, so a document missed here can't be recovered.

- Comes before: convex combination
- Computed from: BM25
- Computed from: semantic retrieval
- Defined in: [Normalize scores before you add them](hybrid-retrieval.md#normalize-scores-before-adding)
- Address: https://rollingedition.com/concepts/search-and-recommendation/candidate-set

## cascade model

The cascade model is a model of how people click search results: they read from the top, click the first result that seems worthwhile and leave, so they never see what is below it. A result's clicks then depend on the results above it.

- A kind of: click model
- Defined in: [Treat clicks as biased evidence](what-relevance-means.md#clicks-are-not-judgments)
- Address: https://rollingedition.com/concepts/search-and-recommendation/cascade-model

## chunking

Chunking is cutting documents into smaller pieces, called chunks, before indexing them for search, by a fixed number of tokens, by sentence or paragraph, or where the subject changes. A chunk takes up less of a model's prompt than the whole document, but one that is too small can lose what it is about.

- Defined in: [Choose the retrievable unit](retrieval-for-llm-applications.md#choose-the-retrievable-unit)
- Address: https://rollingedition.com/concepts/search-and-recommendation/chunking

## citation

A citation, in an answer written by a language model, is a reference, attached to a statement, that names the source passage or record said to support it. It lets a reader, or a program, check the statement against its source.

- Also: citations
- Close to: https://rollingedition.com/concepts/retrieval-augmented-generation/citation
- Defined in: [Score each answer by the products it cites](retrieval-for-llm-applications.md#retrieval-bounds-the-answer)
- Address: https://rollingedition.com/concepts/search-and-recommendation/citation

## click model

A click model is a statistical model of how people scan and click a list of search results: it gives the probability of a click on each one, from such things as its position and its relevance. It's used to estimate relevance from clicks, to simulate users and to build search metrics.

- Also: click models
- Defined in: [Rehearse interleaving with simulated shoppers](testing-changes.md#simulate-interleaving-with-clicks)
- Address: https://rollingedition.com/concepts/search-and-recommendation/click-model

## Cohen's kappa

Cohen's kappa is a measure of how far two raters agree beyond chance: 1 is full agreement and 0 is what chance would give. Chance is worked out from how often each rater uses each label.

- Also: kappa
- Formula: `kappa = (observed - expected) / (1 - expected)`
- Computed from: observed agreement
- Implemented by: scikit-learn 1.10.0
- The same as: https://rollingedition.com/concepts/llm-evaluation/cohens-kappa
- Close to: https://rollingedition.com/concepts/artificial-intelligence/kappa
- Defined in: [Measure agreement beyond chance with kappa](judgments-from-people-and-llms.md#agreement-beyond-chance)
- Address: https://rollingedition.com/concepts/search-and-recommendation/cohens-kappa

## ColBERT

ColBERT is the retrieval model that introduced late interaction. It encodes the query and the document separately, one vector for every token, and scores the pair by matching each query token with its closest document token.

- Contrasts with: cross-encoder
- Defined in: [Match token by token with ColBERT](hybrid-retrieval.md#late-interaction-colbert)
- Address: https://rollingedition.com/concepts/search-and-recommendation/colbert

## concordant pair

A concordant pair is two items that two rankings put in the same order, such as A above B in both. The more of them there are, the better the rankings agree.

- Also: concordant
- Contrasts with: discordant pair
- Defined in: [Check whether LLM grades order the rankers the same way](judgments-from-people-and-llms.md#system-order-human-versus-llm)
- Address: https://rollingedition.com/concepts/search-and-recommendation/concordant-pair

## condensed list

A condensed list is a search ranking with every result that nobody has judged for relevance removed before scoring, so the judged ones move up. It avoids counting an unjudged result as irrelevant when the judgments are incomplete.

- Also: condensed
- Computed from: ranking
- Defined in: [Count unjudged products before you compare scores](what-relevance-means.md#unjudged-results)
- Address: https://rollingedition.com/concepts/search-and-recommendation/condensed-list

## confidence interval

A confidence interval is a range of plausible values for a quantity estimated from a sample, such as an average. A 95% interval comes from a method whose ranges are meant to contain the true value in 95% of repeated samples.

- Close to: https://rollingedition.com/concepts/artificial-intelligence/interval
- Computed from: per-query differences
- Defined in: [Report how big the gap is](measuring-search.md#report-the-size-of-a-gap)
- Address: https://rollingedition.com/concepts/search-and-recommendation/confidence-interval

## confusion matrix

A confusion matrix is a table of counts that compares two sets of labels for the same items, usually the true class against the predicted one. The diagonal counts agreements, and every other cell counts one kind of disagreement.

- Contrasts with: Cohen's kappa
- Computed from: grade
- Defined in: [Read the direction of the LLM's errors](judgments-from-people-and-llms.md#read-llm-error-direction)
- Address: https://rollingedition.com/concepts/search-and-recommendation/confusion-matrix

## context

Context, in retrieval-augmented generation, is the retrieved text placed in the prompt beside the question, so that the model can answer from it instead of from memory alone.

- Part of: prompt
- Comes before: Grounding
- Defined in: [Put retrieved products in the prompt](retrieval-for-llm-applications.md#put-retrieved-products-in-the-prompt)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/context

## context precision

Context precision is a score for the passages retrieved to answer a question, used by the Ragas library. At each relevant passage, take the share of results so far that are relevant, then average those shares. It's higher when relevant passages come first.

- Also: context precision@k
- Formula: `context precision@k = mean of precision@i over the positions i ≤ k that hold an exact product`
- Computed from: Precision at k
- Contrasts with: context recall
- Measured from: context
- Close to: https://rollingedition.com/concepts/model-evaluation/average-precision
- Defined in: [Measure the context, then the answer](retrieval-for-llm-applications.md#measure-the-context)
- Address: https://rollingedition.com/concepts/search-and-recommendation/context-precision

## context recall

Context recall, in retrieval-augmented generation, is a score for the text retrieved to answer a question: the share of a correct reference answer's claims that the text supports. A low score means that the search missed something the answer needs.

- Measured from: context
- Defined in: [Measure the context, then the answer](retrieval-for-llm-applications.md#measure-the-context)
- Address: https://rollingedition.com/concepts/search-and-recommendation/context-recall

## context window

A context window is the most text that a language model can work with at once, counted in tokens, the words and pieces of words it reads, with the prompt and the answer together. Anything that doesn't fit has to be shortened or left out.

- Measured from: token
- Defined in: [Put retrieved products in the prompt](retrieval-for-llm-applications.md#put-retrieved-products-in-the-prompt)
- Address: https://rollingedition.com/concepts/search-and-recommendation/context-window

## control

The control is the group in an experiment that keeps the current version, while the treatment group gets the change. Comparing the two gives an estimate of what the change did.

- Part of: A/B test
- Contrasts with: treatment
- Defined in: [Run an A/B test](testing-changes.md#run-an-ab-test)
- Address: https://rollingedition.com/concepts/search-and-recommendation/control

## conversational query rewriting

Conversational query rewriting is turning a message that depends on earlier ones in a conversation into a query that means the same by itself. Search needs it because a search engine sees only the query it's given, not the conversation.

- A kind of: query rewriting
- Defined in: [Turn a follow-up into a standalone query](understanding-queries.md#standalone-follow-ups)
- Address: https://rollingedition.com/concepts/search-and-recommendation/conversational-query-rewriting

## convex combination

A convex combination is a weighted sum whose weights are zero or more and add up to 1, such as 0.75 times one score plus 0.25 times another. The result always lies between the smallest and the largest of the values it combines.

- Also: weighted sum, CC
- Contrasts with: reciprocal rank fusion
- Defined in: [Normalize scores before you add them](hybrid-retrieval.md#normalize-scores-before-adding)
- Address: https://rollingedition.com/concepts/search-and-recommendation/convex-combination

## Cosine similarity

Cosine similarity measures how alike two vectors are by the cosine of the angle between them: 1 when they point the same way, 0 at right angles and −1 when they point in opposite directions. It's often used to compare texts that have been turned into vectors.

- Also: cosine
- Formula: `cosine(q, d) = dot(q, d) / (length(q) × length(d))`
- Computed from: dot product
- Implemented by: scikit-learn 1.10.0
- The same as: https://rollingedition.com/concepts/artificial-intelligence/cosine-similarity
- Defined in: [Compare embeddings with cosine similarity](semantic-retrieval.md#compare-with-cosine-similarity)
- Address: https://rollingedition.com/concepts/search-and-recommendation/cosine-similarity

## cross-encoder

A cross-encoder is a model that reads a query and a document together, as one input, and outputs one relevance score for the pair. It has to run on every pair at search time, which is too slow for a large collection, so it's used to rerank a short list of results.

- A kind of: reranking
- Contrasts with: large language model
- Defined in: [Rerank the top 50 with a cross-encoder](search-end-to-end.md#rerank-with-cross-encoder)
- Address: https://rollingedition.com/concepts/search-and-recommendation/cross-encoder

## cross-validation

Cross-validation is a way to estimate how well a model will do on new data. It splits the data into parts, trains on all but one, scores the part left out, repeats for each part and averages the scores.

- Defined in: [Train LambdaMART with LightGBM](ranking.md#train-lambdamart)
- Address: https://rollingedition.com/concepts/search-and-recommendation/cross-validation

## dimension

The dimension of an embedding is how many numbers its vector holds, such as 384 or 1,024. The model fixes it, so every text gets the same count of numbers, however short or long the text is.

- Part of: embedding
- Comes before: Matryoshka training
- Defined in: [Turn text into embeddings](semantic-retrieval.md#turn-text-into-embeddings)
- Address: https://rollingedition.com/concepts/search-and-recommendation/dimension

## discordant pair

A discordant pair is two items that two rankings put in opposite orders, such as A above B in one and B above A in the other. Each one is a disagreement between the rankings.

- Also: discordant
- Defined in: [Check whether LLM grades order the rankers the same way](judgments-from-people-and-llms.md#system-order-human-versus-llm)
- Address: https://rollingedition.com/concepts/search-and-recommendation/discordant-pair

## Discounted cumulative gain

Discounted cumulative gain (DCG) is a score for a search ranking: the sum of its results' gains, numbers for how relevant each one is, with each gain divided by a discount that grows with its position. A result therefore counts for less the lower it sits.

- Also: DCG, DCG@k
- Formula: `DCG@k = sum over positions i from 1 to k of grade(i) / log2(i + 1)`
- Computed from: gain
- Defined in: [Build nDCG from discounted gains](measuring-search.md#build-ndcg-from-dcg)
- Address: https://rollingedition.com/concepts/search-and-recommendation/dcg

## distillation

Distillation is a way of training a small model, the student, on the outputs of a larger one, the teacher. The small model learns to answer much as the large one does, and costs less to run.

- The same as: https://rollingedition.com/concepts/fine-tuning/distillation
- Defined in: [Distill the cross-encoder into a small ranker](ranking.md#distill-the-cross-encoder)
- Address: https://rollingedition.com/concepts/search-and-recommendation/distillation

## distractor

A distractor, in retrieval-augmented generation, is a retrieved item that looks relevant but isn't, such as a passage on the question's subject that doesn't hold the answer. Distractors in the prompt can make the model's answer worse.

- Also: distractors
- Part of: context
- Defined in: [Score each answer by the products it cites](retrieval-for-llm-applications.md#retrieval-bounds-the-answer)
- Address: https://rollingedition.com/concepts/search-and-recommendation/distractor

## document frequency

Document frequency is the number of documents in a collection that contain a given term. Search ranking uses it to give rare terms more weight than common ones, since a rare term says more about what a document covers.

- Computed from: postings
- Defined in: [Build an inverted index](lexical-retrieval.md#build-an-inverted-index)
- Address: https://rollingedition.com/concepts/search-and-recommendation/document-frequency

## dot product

The dot product of two vectors is the number you get by multiplying them number by number and adding up the results. It depends on the vectors' lengths as well as their directions: it equals the cosine of the angle between them times both lengths.

- Formula: `dot(q, d) = q1 × d1 + q2 × d2 + ... + qn × dn`
- Defined in: [Compare embeddings with cosine similarity](semantic-retrieval.md#compare-with-cosine-similarity)
- Address: https://rollingedition.com/concepts/search-and-recommendation/dot-product

## early stopping

Early stopping is a way to limit overfitting in a model trained in rounds: after each round, score it on data kept out of training, stop once the score no longer improves, and keep the model from the best round.

- Close to: https://rollingedition.com/concepts/deep-learning/early-stopping
- Defined in: [Train LambdaMART with LightGBM](ranking.md#train-lambdamart)
- Address: https://rollingedition.com/concepts/search-and-recommendation/early-stopping

## edit distance

Edit distance is the smallest number of single-character insertions, deletions and replacements that turn one string into another, so tye and tie are one apart. Spelling correctors use it to find real words close to a typed one.

- Comes before: noisy channel model
- Defined in: [Correct spelling against the catalog's words](understanding-queries.md#correct-spelling-from-catalog)
- Address: https://rollingedition.com/concepts/search-and-recommendation/edit-distance

## effect size

An effect size is a number for how large a difference is, not for how strong the evidence of it is. One kind, for two systems scored on the same items, is the mean difference divided by the standard deviation of the differences.

- Computed from: per-query differences
- Contrasts with: p-value
- Defined in: [Report how big the gap is](measuring-search.md#report-the-size-of-a-gap)
- Address: https://rollingedition.com/concepts/search-and-recommendation/effect-size

## embedding

An embedding is a list of numbers, a vector, that a trained model computes for a text or another item, such as an image, so that items with similar meanings get nearby vectors. It lets software compare meanings by measuring how close two vectors are.

- Comes before: semantic retrieval
- A kind of: https://rollingedition.com/concepts/artificial-intelligence/vector
- Defined in: [Search by meaning with embeddings](search-end-to-end.md#search-by-meaning)
- Address: https://rollingedition.com/concepts/semantic-search/embedding

## encoder

An encoder, in semantic search, is a model that turns a text into an embedding, a vector of numbers that stands for its meaning. It's trained so that texts with similar meanings get vectors that point in similar directions, whether or not they share words.

- Comes before: bi-encoder
- Comes before: embedding
- Defined in: [Turn text into embeddings](semantic-retrieval.md#turn-text-into-embeddings)
- Address: https://rollingedition.com/concepts/search-and-recommendation/encoder

## evaluation harness

An evaluation harness is the code that runs each version of a system on the same test items and scores it with the same metrics. Because everything else is held fixed, a change in score comes from the change in the system.

- Defined in: [Compare runs in an evaluation harness](measuring-search.md#compare-runs-in-a-harness)
- Address: https://rollingedition.com/concepts/search-and-recommendation/evaluation-harness

## exact search

Exact search is vector search that compares the query with every stored item and keeps the closest. It never misses a true neighbour, but its cost grows with the collection, which is why large ones often use approximate search.

- A kind of: nearest-neighbour search
- Implemented by: numpy 2.6.0
- Implemented by: faiss-cpu 1.16.1
- Defined in: [Find the exact nearest neighbours with NumPy](semantic-retrieval.md#exact-nearest-neighbours-numpy)
- Address: https://rollingedition.com/concepts/search-and-recommendation/exact-search

## expansion terms

Expansion terms, in learned sparse retrieval, are words that a model such as SPLADE gives weight to in a text although the text doesn't contain them. They let a document match a query that uses different words for the same thing.

- Part of: SPLADE
- Defined in: [Learn sparse term weights with SPLADE](hybrid-retrieval.md#learned-sparse-splade)
- Address: https://rollingedition.com/concepts/search-and-recommendation/expansion-terms

## Faithfulness

Faithfulness is whether the claims in a generated answer are supported by the context the model was given. It's often scored as the share of claims supported, and it says nothing about whether that context was itself right.

- Also: faithful
- The same as: https://rollingedition.com/concepts/retrieval-augmented-generation/faithfulness
- Measured from: context
- Defined in: [Check what the cited product supports](retrieval-for-llm-applications.md#check-citation-support)
- Address: https://rollingedition.com/concepts/search-and-recommendation/faithfulness

## feature

A feature is an input value a model reads to make a prediction, such as a customer's age, the hour of the day or a product's price. In a table, each feature is usually one column.

- Also: features, ranking feature
- Comes before: learning to rank
- Close to: https://rollingedition.com/concepts/feature-engineering/feature
- Defined in: [Describe each candidate with features](ranking.md#ranking-features)
- Address: https://rollingedition.com/concepts/search-and-recommendation/feature

## feature importance

Feature importance is a score for how much a model relied on each input column. In tree models, gain importance adds up how much each split on the column improved the fit. It describes the model, not cause and effect.

- Also: gain importance
- True for: lightgbm 4.7.0
- Implemented by: lightgbm 4.7.0
- Computed from: gradient-boosted trees
- Defined in: [Report LambdaMART on the test queries](ranking.md#lambdamart-on-test-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/feature-importance

## field

A field is a named part of a document in a search system, such as its title, description or brand. Keeping fields apart lets a search weigh a match in the title above one in the description.

- Comes before: BM25F
- Defined in: [Weight the product name above the description](lexical-retrieval.md#weight-the-product-name)
- Address: https://rollingedition.com/concepts/search-and-recommendation/field

## filter

A filter, in search, is a condition that removes every result that fails it, such as a category or a price limit, however relevant the result is.

- Defined in: [Boost the predicted class instead of filtering](understanding-queries.md#boost-predicted-class)
- Address: https://rollingedition.com/concepts/search-and-recommendation/filter

## fusion

Fusion is combining the ranked results of several searches, such as keyword search and vector search, into one list. An item ranked well by more than one search rises, so the merged list can be better than any single search's.

- Defined in: [Find the queries each retriever wins](hybrid-retrieval.md#queries-each-retriever-wins)
- Address: https://rollingedition.com/concepts/search-and-recommendation/fusion

## gain

In discounted cumulative gain (DCG), a measure of ranking quality, a gain is the value a result contributes for how relevant it is, before being reduced for its position. A more relevant result usually has a higher gain.

- Also: gains
- Part of: Discounted cumulative gain
- Computed from: grade
- Defined in: [Grade relevance instead of yes or no](what-relevance-means.md#graded-relevance)
- Address: https://rollingedition.com/concepts/search-evaluation/gain

## grade

A grade, in search evaluation, is the number that stands for how well a result was judged to match a query, for example 2 for an exact match, 1 for a partial one and 0 for an irrelevant one. Measures of ranking quality are computed from these numbers.

- Comes before: Judging guidelines
- Defined in: [Load the store's data](search-end-to-end.md#store-data)
- Address: https://rollingedition.com/concepts/search-and-recommendation/grade

## graded label

A graded label is a judgment, on a scale, of how relevant a result is to a query, such as exact, partial or irrelevant, rather than a plain yes or no. It lets a ranking measure reward the best results more than passable ones.

- Also: graded judgments
- A kind of: judgment
- Defined in: [Grade relevance instead of yes or no](what-relevance-means.md#graded-relevance)
- Address: https://rollingedition.com/concepts/search-and-recommendation/graded-label

## gradient-boosted trees

Gradient-boosted trees are a model made of many small decision trees, added one at a time, each trained to reduce the error that the trees before it leave. The model's prediction is the sum of what its trees give.

- Comes before: LambdaMART
- Comes before: early stopping
- Computed from: https://rollingedition.com/concepts/supervised-learning/decision-tree
- Defined in: [Learn a ranking from pairs of products](ranking.md#learn-from-pairs)
- Address: https://rollingedition.com/concepts/search-and-recommendation/gradient-boosted-trees

## Grounding

Grounding means basing a model's answer on source text it's given, such as retrieved documents, instead of on what it remembers from training. A grounded answer can be checked against those sources.

- Also: grounded
- Close to: https://rollingedition.com/concepts/retrieval-augmented-generation/grounded
- Measured from: citation
- Defined in: [Check every citation against the context](retrieval-for-llm-applications.md#check-citations-against-context)
- Address: https://rollingedition.com/concepts/search-and-recommendation/grounding

## HNSW

HNSW (hierarchical navigable small world) is an approximate index for finding nearby vectors quickly. It links each vector to close neighbours in a graph with several layers, and a search moves from coarse layers to fine ones, checking only a small part of the data.

- Also: hierarchical navigable small world
- A kind of: approximate nearest-neighbour index
- Implemented by: faiss-cpu 1.16.1
- Defined in: [Trade recall for speed with HNSW](semantic-retrieval.md#hnsw-recall-for-speed)
- Address: https://rollingedition.com/concepts/search-and-recommendation/hnsw

## hybrid retrieval

Hybrid retrieval is search that combines keyword matching with matching by meaning, usually by running both for a query and merging their rankings into one. It can find documents that either one alone would miss.

- A kind of: fusion
- Defined in: [Find the queries each retriever wins](hybrid-retrieval.md#queries-each-retriever-wins)
- Address: https://rollingedition.com/concepts/search-and-recommendation/hybrid-retrieval

## HyDE

HyDE, short for hypothetical document embeddings, is a search technique in which a language model first writes an imagined answer to the query, and the search looks for real documents similar to it. The idea is that an imagined answer reads more like the right document than the query does.

- Also: hypothetical document embeddings
- Formula: `hyde(query) = (embedding(hypothetical product) + embedding(query)) / 2, then scaled to length 1`
- Contrasts with: query rewriting
- Computed from: hypothetical document
- Computed from: embedding
- Defined in: [Search with a hypothetical product (HyDE)](understanding-queries.md#hyde-hypothetical-products)
- Address: https://rollingedition.com/concepts/search-and-recommendation/hyde

## hypothetical document

A hypothetical document is a made-up answer to a search query, written by a language model and used to find real documents with similar meaning, in place of the query or together with it. Its details may be wrong, because it's used only to search and never shown as an answer.

- Defined in: [Search with a hypothetical product (HyDE)](understanding-queries.md#hyde-hypothetical-products)
- Address: https://rollingedition.com/concepts/search-and-recommendation/hypothetical-document

## information need

An information need is what a person wants to find, as opposed to the words they type into a search box. Results are judged against the need, because the words may state it badly.

- Comes before: judgment
- Defined in: [Judge relevance against the shopper's need](what-relevance-means.md#relevance-is-a-judgment)
- Address: https://rollingedition.com/concepts/search-and-recommendation/information-need

## intent

Intent is what a person is trying to do with a search query, as opposed to the words they typed. The same words can hide different intents: someone searching for a brand may be looking to buy, compare or get support.

- Comes before: judgment
- Defined in: [Read intent as a product and its modifiers](what-relevance-means.md#intent-in-product-search)
- Address: https://rollingedition.com/concepts/search-and-recommendation/intent

## Interleaving

Interleaving is a way to compare two search rankings with real users: each person sees one list that mixes results from both, and the ranking whose results get more clicks wins. It usually needs far less traffic than an A/B test.

- Contrasts with: A/B test
- Defined in: [Interleave two rankings with team draft](testing-changes.md#team-draft-interleaving)
- Address: https://rollingedition.com/concepts/search-and-recommendation/interleaving

## inverse document frequency

Inverse document frequency (IDF) is a weight for a search term: in its basic form, the logarithm of the number of documents divided by the number that contain the term. It's high for rare terms and low for common ones, which say little about relevance.

- Also: IDF
- Formula: `idf(t) = ln(N / df(t))`
- Computed from: document frequency
- Defined in: [Weight terms with TF-IDF](lexical-retrieval.md#weight-terms-with-tf-idf)
- Address: https://rollingedition.com/concepts/search-and-recommendation/inverse-document-frequency

## inverted index

An inverted index is a data structure for searching text: for each term, it keeps the list of documents that contain it. A search looks up the query's terms and reads their lists, instead of scanning every document.

- Part of: Lexical retrieval
- Comes before: learned sparse retrieval
- Defined in: [Build an inverted index](lexical-retrieval.md#build-an-inverted-index)
- Address: https://rollingedition.com/concepts/search-and-recommendation/inverted-index

## judge

A judge, in search evaluation, is a person or language model that grades how relevant a result is to a query, following written guidelines. Search systems are then scored and compared on those grades.

- Close to: https://rollingedition.com/concepts/llm-evaluation/judge
- Defined in: [Write judging guidelines](judgments-from-people-and-llms.md#write-judging-guidelines)
- Address: https://rollingedition.com/concepts/search-and-recommendation/judge

## Judged@k

Judged@k is the share of a search's top k results that have already been rated for relevance. When it's low, measures such as nDCG@k are hard to trust, because unrated results are usually counted as irrelevant.

- Also: judged@10
- Formula: `judged@k = (number of the top k products that have a judgment for the query) / k`
- Measured from: judgment
- Defined in: [Count unjudged products before you compare scores](what-relevance-means.md#unjudged-results)
- Address: https://rollingedition.com/concepts/search-and-recommendation/judged-at-k

## Judging guidelines

Judging guidelines are the written instructions that tell a person or a language model how to grade search results: what each grade means, how to choose between grades, and what to do with the cases that fall between them.

- Close to: https://rollingedition.com/concepts/llm-evaluation/rubric
- Defined in: [Write judging guidelines](judgments-from-people-and-llms.md#write-judging-guidelines)
- Address: https://rollingedition.com/concepts/search-and-recommendation/judging-guidelines

## judgment

A judgment is a rating, by a person or a language model, of how relevant one result is to one query. A collection of them lets you score a search system, and compare changes to it, without showing either to users.

- Comes before: grade
- Comes before: unjudged
- Comes before: judge
- Part of: regression set
- Defined in: [Load the store's data](search-end-to-end.md#store-data)
- Address: https://rollingedition.com/concepts/search-and-recommendation/judgment

## Kendall's tau

Kendall's tau measures how well two rankings of the same items agree. It's the number of pairs that both put in the same order, minus the number they put in opposite orders, divided by the number of pairs: 1 means the same order and −1 the reverse.

- Also: tau
- Computed from: concordant pair
- Computed from: discordant pair
- Implemented by: scipy 1.18.1
- Contrasts with: Cohen's kappa
- Defined in: [Check whether LLM grades order the rankers the same way](judgments-from-people-and-llms.md#system-order-human-versus-llm)
- Address: https://rollingedition.com/concepts/search-and-recommendation/kendalls-tau

## LambdaMART

LambdaMART is a method for training a model to rank search results. It builds decision trees one after another, each correcting the last, and gives a pair of results more weight the more the ranking measure would change if they swapped places.

- A kind of: learning to rank
- Contrasts with: pointwise model
- Implemented by: lightgbm 4.7.0
- Defined in: [Learn a ranking from pairs of products](ranking.md#learn-from-pairs)
- Address: https://rollingedition.com/concepts/search-and-recommendation/lambdamart

## large language model

An LLM is a model trained on large amounts of text to generate text in response to a prompt.

- Also: LLM
- A kind of: https://rollingedition.com/concepts/natural-language-processing/language-model
- Comes before: hypothetical document
- Part of: Retrieval-augmented generation
- Defined in: [Rerank the top 50 with a cross-encoder](search-end-to-end.md#rerank-with-cross-encoder)
- Address: https://rollingedition.com/concepts/search-and-recommendation/large-language-model

## late interaction

Late interaction is a retrieval method that stores one vector per token of a document, instead of one for the whole document, and compares them with the query's token vectors at search time. It keeps more detail but needs a larger index.

- Also: multi-vector retrieval
- Kinds: ColBERT
- Defined in: [Match token by token with ColBERT](hybrid-retrieval.md#late-interaction-colbert)
- Address: https://rollingedition.com/concepts/search-and-recommendation/late-interaction

## learned sparse retrieval

Learned sparse retrieval is a search method that keeps the inverted index of keyword search, but has a neural model choose each document's terms and their weights. It can add related words that the document never uses.

- Kinds: SPLADE
- Defined in: [Learn sparse term weights with SPLADE](hybrid-retrieval.md#learned-sparse-splade)
- Address: https://rollingedition.com/concepts/search-and-recommendation/learned-sparse-retrieval

## learning to rank

Learning to rank is training a model to order search results, using queries whose results' relevance is known, from people's judgments or from clicks. The model learns to combine signals about a result, such as how well its text matches the query and how popular it is.

- Computed from: feature
- Computed from: judgment
- Defined in: [Learn a ranking from pairs of products](ranking.md#learn-from-pairs)
- Address: https://rollingedition.com/concepts/search-and-recommendation/learning-to-rank

## length normalization

Length normalization, in keyword search, is counting each occurrence of a word for less in a long document than in a short one. Without it, long documents would have an advantage, because they have more chances to contain any word.

- Part of: BM25
- Defined in: [Rebuild BM25 by hand to match bm25s](lexical-retrieval.md#bm25-from-scratch)
- Address: https://rollingedition.com/concepts/search-and-recommendation/length-normalization

## Lexical retrieval

Lexical retrieval is search that finds and ranks documents by the words they share with the query, as BM25 does. It can match an exact name or code, but misses a document that says the same thing in other words.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/lexical-retrieval
- Comes before: hybrid retrieval
- Defined in: [Lexical retrieval](lexical-retrieval.md)
- Address: https://rollingedition.com/concepts/search-and-recommendation/lexical-retrieval

## lexicon

A lexicon is a list of words that a program treats as known. In spelling correction, a word in the lexicon is left alone, and a word outside it may be changed to the closest one inside.

- Part of: noisy channel model
- Defined in: [Correct spelling against the catalog's words](understanding-queries.md#correct-spelling-from-catalog)
- Address: https://rollingedition.com/concepts/search-and-recommendation/lexicon

## linear weights

Linear weights are a way to score disagreement between two raters in which the penalty grows in step with the distance between their grades: two grades apart counts twice as much as one. They're used in weighted kappa, a measure of agreement.

- Part of: Weighted kappa
- Defined in: [Give near misses partial credit with weighted kappa](judgments-from-people-and-llms.md#weighted-kappa-for-grades)
- Address: https://rollingedition.com/concepts/search-and-recommendation/linear-weights

## listwise LLM reranking

Listwise LLM reranking is a way to order search results by showing a language model a list of them in one prompt and asking for the whole order at once. It needs few calls, but the answer can change with the order in which the results are shown.

- A kind of: reranking
- Comes before: positional bias
- Defined in: [Score each product with an LLM](ranking.md#llm-pointwise-reranking)
- Address: https://rollingedition.com/concepts/search-and-recommendation/listwise-llm-reranking

## listwise model

A listwise model is a ranking model trained on whole lists: it learns from how good the full ranking of a query's results is, instead of from one result or one pair of results at a time.

- A kind of: learning to rank
- Defined in: [Learn a ranking from pairs of products](ranking.md#learn-from-pairs)
- Address: https://rollingedition.com/concepts/search-and-recommendation/listwise-model

## Matryoshka training

Matryoshka training is a way of training an embedding model so that the first numbers of each vector carry the most useful information. A vector can then be cut short to save space, and its start still works as an embedding, usually a slightly less accurate one.

- Also: Matryoshka
- Defined in: [Truncate dimensions, then test the loss](semantic-retrieval.md#truncate-dimensions-test-loss)
- Address: https://rollingedition.com/concepts/search-and-recommendation/matryoshka-training

## MaxSim

MaxSim is the score used in late-interaction search, where queries and documents keep one vector per token. For each query vector it takes the highest similarity to any document vector, then adds up those maxima.

- Formula: `score(query, product) = sum over query tokens q of max over product tokens d of cosine(q, d)`
- Part of: ColBERT
- Defined in: [Match token by token with ColBERT](hybrid-retrieval.md#late-interaction-colbert)
- Address: https://rollingedition.com/concepts/search-and-recommendation/maxsim

## Mean reciprocal rank

Mean reciprocal rank (MRR) is a search quality score: for each query, take 1 divided by the position of the first relevant result, or 0 if there is none, then average over the queries. It suits searches where one good answer is enough.

- Also: MRR
- Computed from: Reciprocal rank
- Defined in: [Score the first relevant result with reciprocal rank](measuring-search.md#score-the-first-relevant-result)
- Address: https://rollingedition.com/concepts/search-and-recommendation/mean-reciprocal-rank

## modifier

A modifier is a word or phrase in a search query that narrows the main thing being searched for, such as red and running in red running shoes. A result can match the main thing and still miss a modifier.

- Also: modifiers
- Part of: intent
- Defined in: [Read intent as a product and its modifiers](what-relevance-means.md#intent-in-product-search)
- Address: https://rollingedition.com/concepts/search-and-recommendation/modifier

## naive Bayes

Naive Bayes is a simple classifier that combines how common each class is with how often each word or other feature appears in it. It's called naive because it treats the features as independent of each other within a class.

- Formula: `predicted class = argmax over classes c of log P(c) + sum over the query's words w of log P(w | c)`
- Implemented by: scikit-learn 1.10.0
- Defined in: [Train a query classifier on product text](understanding-queries.md#classify-queries-from-products)
- Address: https://rollingedition.com/concepts/search-and-recommendation/naive-bayes

## nearest-neighbour search

Nearest-neighbour search is the task of finding the items in a collection whose vectors are closest to a given one. It's how search by embeddings works: the query becomes a vector, and the documents with the closest vectors are returned.

- Defined in: [Find the exact nearest neighbours with NumPy](semantic-retrieval.md#exact-nearest-neighbours-numpy)
- Address: https://rollingedition.com/concepts/search-and-recommendation/nearest-neighbour-search

## noisy channel model

The noisy channel model is a way to correct spelling that weighs two probabilities for each possible correction: how common the word is, and how likely someone who meant it is to type what was typed. It picks the word with the highest product of the two.

- Also: noisy channel
- Formula: `correction(t) = argmax over candidates c of P(c) × P(t | c)`
- Part of: query understanding
- Defined in: [Correct spelling against the catalog's words](understanding-queries.md#correct-spelling-from-catalog)
- Address: https://rollingedition.com/concepts/search-and-recommendation/noisy-channel-model

## normalization

Normalization, in search, is turning the different ways of writing one thing into a single form, such as 5 ft, 5 feet and 60 inches. It's applied to documents and queries alike, so that they match.

- Also: unit normalization
- Part of: query understanding
- Defined in: [Normalize units the way the catalog writes them](understanding-queries.md#normalize-units)
- Address: https://rollingedition.com/concepts/search-and-recommendation/text-normalization

## Normalized DCG

Normalized DCG (nDCG) is a score from 0 to 1 for how well a search ranking puts the most relevant results first. It adds up the results' relevance, counting lower positions less, and divides by the total for the best possible ranking.

- Also: nDCG, nDCG@k, nDCG@10
- Formula: `nDCG@k = DCG@k / DCG@k of the ideal ranking`
- Computed from: Discounted cumulative gain
- Implemented by: scikit-learn 1.10.0
- Contrasts with: Precision at k
- Contrasts with: Reciprocal rank
- Defined in: [Build nDCG from discounted gains](measuring-search.md#build-ndcg-from-dcg)
- Address: https://rollingedition.com/concepts/search-and-recommendation/ndcg

## normalizing

Normalizing a vector is scaling it to length 1 without changing its direction, by dividing each of its numbers by the vector's length. For two normalized vectors, the dot product and the cosine similarity are the same number.

- Computed from: embedding
- Computed from: https://rollingedition.com/concepts/artificial-intelligence/vector-length
- Defined in: [Compare embeddings with cosine similarity](semantic-retrieval.md#compare-with-cosine-similarity)
- Address: https://rollingedition.com/concepts/search-and-recommendation/normalizing

## null hypothesis

The null hypothesis is a statistical test's starting assumption, usually that there is no real effect or difference, such as between two versions of a page. The test measures how surprising the data would be if that were true.

- Comes before: significance test
- Comes before: p-value
- Comes before: A/A test
- Defined in: [Test a gap with a permutation test](measuring-search.md#permutation-test-on-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/null-hypothesis

## observed agreement

Observed agreement is the share of items on which two judges give the same label, such as relevant or not relevant. It includes matches that would happen by chance, which measures such as Cohen's kappa correct for.

- The same as: https://rollingedition.com/concepts/llm-evaluation/agreement
- Computed from: grade
- Defined in: [Measure agreement beyond chance with kappa](judgments-from-people-and-llms.md#agreement-beyond-chance)
- Address: https://rollingedition.com/concepts/search-and-recommendation/observed-agreement

## p-value

A p-value is the probability, if there were no real difference and the test's assumptions held, of measuring a difference at least as large as the one seen. A small one means that chance alone would rarely produce such a result.

- Part of: significance test
- Defined in: [Test a gap with a permutation test](measuring-search.md#permutation-test-on-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/p-value

## paired test

A paired test is a significance test on two systems measured on the same items. It works on the difference for each item, so items that are hard for both cancel out and smaller real differences can be detected.

- Also: paired
- A kind of: significance test
- Computed from: per-query differences
- Close to: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Part of: evaluation harness
- Defined in: [Test a gap with a permutation test](measuring-search.md#permutation-test-on-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/paired-test

## pairwise LLM reranking

Pairwise LLM reranking is a way to order search results by showing them to a language model two at a time, asking which fits the query better, and combining the answers into a ranking. It usually needs many more calls than judging each result once.

- A kind of: reranking
- Defined in: [Score each product with an LLM](ranking.md#llm-pointwise-reranking)
- Address: https://rollingedition.com/concepts/search-and-recommendation/pairwise-llm-reranking

## pairwise model

A pairwise model is a ranking model trained on pairs: given two results for the same query, it learns which should rank higher. It needs only relative judgments, not a relevance score for each result.

- A kind of: learning to rank
- Defined in: [Learn a ranking from pairs of products](ranking.md#learn-from-pairs)
- Address: https://rollingedition.com/concepts/search-and-recommendation/pairwise-model

## peeking

Peeking is checking an experiment's results while it is still running and stopping as soon as they look significant, with a test planned for a single look. Each extra look is another chance to be fooled by noise, so false positives become more common.

- Close to: https://rollingedition.com/concepts/experimentation/peeking
- Defined in: [Run an A/B test](testing-changes.md#run-an-ab-test)
- Address: https://rollingedition.com/concepts/search-and-recommendation/peeking

## per-query differences

Per-query differences compare two search systems one query at a time: for each query, the new system's score minus the old one's. They show which queries got better and which got worse, which a comparison of the two averages hides.

- Close to: https://rollingedition.com/concepts/llm-evaluation/paired-difference
- Computed from: run
- Defined in: [Read per-query differences, not only the mean](measuring-search.md#read-per-query-differences)
- Address: https://rollingedition.com/concepts/search-and-recommendation/per-query-differences

## per-query min-max scaling

Per-query min-max scaling is a way to put search scores on a common scale: for each query, the lowest score among the results becomes 0, the highest becomes 1, and the rest fall between. It lets scores from different search methods be added.

- Also: min-max, per-query min-max
- Formula: `min-max(s) = (s − lowest score among the query's candidates) / (highest − lowest)`
- Contrasts with: theoretical min-max
- Defined in: [Normalize scores before you add them](hybrid-retrieval.md#normalize-scores-before-adding)
- Address: https://rollingedition.com/concepts/search-and-recommendation/min-max-scaling

## percentile interval

The percentile interval, or percentile bootstrap, is a confidence interval found by resampling: draw many samples from the data with replacement, compute the statistic on each, and take the middle 95% of the results, or another share for another confidence level.

- A kind of: confidence interval
- The same as: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Defined in: [Report how big the gap is](measuring-search.md#report-the-size-of-a-gap)
- Address: https://rollingedition.com/concepts/search-and-recommendation/percentile-interval

## permutation test

A permutation test is a significance test that shuffles which group each result belongs to, many times, and recomputes the difference each time. The p-value is the share of shuffles whose difference is at least as large as the one observed.

- A kind of: paired test
- Implemented by: scipy 1.18.1
- Defined in: [Test a gap with a permutation test](measuring-search.md#permutation-test-on-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/permutation-test

## phrase match

A phrase match, in search, is one in which a document contains the query's words next to each other and in the same order. As a phrase, barn door matches sliding barn door but not door for a barn.

- Contrasts with: BM25
- Defined in: [Match phrases with term positions](lexical-retrieval.md#match-phrases-with-positions)
- Address: https://rollingedition.com/concepts/search-and-recommendation/phrase-match

## pointwise LLM reranking

Pointwise LLM reranking is reordering search results by asking a language model to judge each one alone against the query and return a label or a score. The calls can run in parallel, but the model never compares two results directly.

- A kind of: reranking
- Defined in: [Score each product with an LLM](ranking.md#llm-pointwise-reranking)
- Address: https://rollingedition.com/concepts/search-and-recommendation/pointwise-llm-reranking

## pointwise model

A pointwise model is a ranking model that predicts how relevant each result is on its own, as a number or a class, and then sorts by the prediction. Pairwise and listwise models learn from results compared with each other.

- A kind of: learning to rank
- Defined in: [Learn a ranking from pairs of products](ranking.md#learn-from-pairs)
- Address: https://rollingedition.com/concepts/search-and-recommendation/pointwise-model

## pool

In search evaluation, a pool is the set of documents chosen to be judged for a query, usually the top results of several systems put together. Judging only the pool is affordable, but a relevant document outside it stays unjudged.

- Comes before: unjudged
- Defined in: [Know where the judgments came from](what-relevance-means.md#pooled-judgments)
- Address: https://rollingedition.com/concepts/search-and-recommendation/pool

## position bias

Position bias is people's tendency to click higher-ranked search results more, whatever their relevance, partly because they look at those first and partly because they trust the ranking. A result can therefore get more clicks than a better one below it.

- Defined in: [Treat clicks as biased evidence](what-relevance-means.md#clicks-are-not-judgments)
- Address: https://rollingedition.com/concepts/search-and-recommendation/position-bias

## positional bias

Positional bias, in a language model, is its tendency to let an item's place in the prompt, such as first or last, affect how it ranks or judges that item. Showing the same items in another order and comparing the answers reveals it.

- Contrasts with: position bias
- Measured from: Kendall's tau
- Defined in: [Reverse the input to measure positional bias](ranking.md#llm-position-bias)
- Address: https://rollingedition.com/concepts/search-and-recommendation/positional-bias

## positional index

A positional index is a search index that records where in each document a term occurs, not only that it does. It makes phrase searches possible, such as finding running directly followed by shoes, by comparing positions.

- Comes before: phrase match
- Contrasts with: inverted index
- Defined in: [Match phrases with term positions](lexical-retrieval.md#match-phrases-with-positions)
- Address: https://rollingedition.com/concepts/search-and-recommendation/positional-index

## postings

Postings are the list of documents that contain a given term, kept in a search index. Each entry often records how many times the term occurs in the document, and where.

- Part of: inverted index
- Defined in: [Build an inverted index](lexical-retrieval.md#build-an-inverted-index)
- Address: https://rollingedition.com/concepts/search-and-recommendation/postings

## power

Power, in statistics, is the chance that a test detects a real effect of a given size. It grows with the number of independent observations, and a test with low power will often miss an effect that is there.

- Also: statistical power
- Defined in: [Size the test with power](testing-changes.md#size-tests-with-power)
- Address: https://rollingedition.com/concepts/search-and-recommendation/power

## Precision at k

Precision at k, written precision@k, is the number of relevant results among a search's top k, divided by k. A precision@10 of 0.6 means that six of the top ten results are relevant, whatever their order.

- Also: precision@k, precision@10
- Measured from: judgment
- Contrasts with: Recall at k
- Defined in: [Count the relevant products in the top k](measuring-search.md#count-relevant-in-top-k)
- Address: https://rollingedition.com/concepts/search-and-recommendation/precision-at-k

## Prediction-powered inference

Prediction-powered inference is a statistical method that estimates a quantity, such as an average, from many model predictions and a small random sample labelled by people. The sample measures the model's error and corrects for it, which keeps the confidence interval valid.

- Formula: `corrected = mean over all queries of the LLM score + mean over the human sample of (human score − LLM score)`
- Defined in: [Correct LLM scores with a human sample](judgments-from-people-and-llms.md#calibrate-on-a-human-sample)
- Address: https://rollingedition.com/concepts/search-and-recommendation/prediction-powered-inference

## presentation bias

Presentation bias is the effect that a search result's appearance, apart from its position, has on how often people click it, whatever its relevance. An attractive title, for example, can bring a result more clicks than its relevance alone would.

- Contrasts with: position bias
- Defined in: [Treat clicks as biased evidence](what-relevance-means.md#clicks-are-not-judgments)
- Address: https://rollingedition.com/concepts/search-and-recommendation/presentation-bias

## probe query

In this book, a probe query is a query written to test one behaviour of a search engine, such as how it handles a misspelling, rather than taken from real users. It shows whether the behaviour works, not how often it matters.

- Contrasts with: judgment
- Defined in: [Split product text into terms](lexical-retrieval.md#split-text-into-terms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/probe-query

## prompt

A prompt is the input given to a language model: its instructions, the question and any material to work from, such as retrieved documents. The model writes its reply from what the prompt holds and what it learned in training.

- Part of: Retrieval-augmented generation
- Close to: https://rollingedition.com/concepts/prompt-engineering/context
- Defined in: [Put retrieved products in the prompt](retrieval-for-llm-applications.md#put-retrieved-products-in-the-prompt)
- Address: https://rollingedition.com/concepts/search-and-recommendation/prompt

## pseudo-relevance feedback

Pseudo-relevance feedback is a way to expand a search query automatically: run it, assume that the top results are relevant, add words from them to the query and search again. If those results are off topic, the added words pull the search further from what was meant.

- A kind of: query expansion
- Defined in: [Expand queries with a synonym list](understanding-queries.md#expand-with-synonyms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/pseudo-relevance-feedback

## query classification

Query classification is assigning a search query to one of a fixed set of categories, such as a department or a type of request. Search can then use the category to filter or boost the results.

- Comes before: filter
- Comes before: boost
- Defined in: [Train a query classifier on product text](understanding-queries.md#classify-queries-from-products)
- Address: https://rollingedition.com/concepts/search-and-recommendation/query-classification

## query drift

Query drift is when words added to a search query, such as automatic synonyms, move it away from what the user meant. The results then match the added words instead of the original need.

- Defined in: [Expand queries with a synonym list](understanding-queries.md#expand-with-synonyms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/query-drift

## query expansion

Query expansion is adding terms to a search query, such as synonyms, so that it can match documents that use other words for the same thing.

- Contrasts with: Stemming
- Contrasts with: learned sparse retrieval
- Comes before: query drift
- Defined in: [Expand queries with a synonym list](understanding-queries.md#expand-with-synonyms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/query-expansion

## query rewriting

Query rewriting is replacing a search query with another wording that is meant to retrieve better results, such as a fuller or more standard way of saying the same thing. The new wording can also lose or change something the person asked for.

- Defined in: [Rewrite queries with an LLM](understanding-queries.md#rewrite-queries-with-llm)
- Address: https://rollingedition.com/concepts/search-and-recommendation/query-rewriting

## query understanding

Query understanding is the work a search system does on a query before it looks for results, such as correcting spelling, adding synonyms or predicting a category, so that the search matches what the person meant, not only what they typed.

- Kinds: query expansion
- Kinds: query classification
- Kinds: query rewriting
- Defined in: [Understanding queries](understanding-queries.md)
- Address: https://rollingedition.com/concepts/search-and-recommendation/query-understanding

## query-dependent feature

A query-dependent feature, in a model that ranks search results, is an input computed from the query and a document together, such as how well their words match.

- A kind of: feature
- Defined in: [Describe each candidate with features](ranking.md#ranking-features)
- Address: https://rollingedition.com/concepts/search-and-recommendation/query-dependent-feature

## query-independent feature

A query-independent feature is a ranking signal that depends only on the document, not on what was searched for, such as its popularity, age or rating. It can be computed before any query arrives.

- A kind of: feature
- Contrasts with: query-dependent feature
- Defined in: [Describe each candidate with features](ranking.md#ranking-features)
- Address: https://rollingedition.com/concepts/search-and-recommendation/query-independent-feature

## ranking

Ranking is the step in a search system that puts the retrieved results in order, the most relevant first. The ordered list it produces is called a ranking too.

- Contrasts with: retrieval
- Part of: run
- Defined in: [Rank products with BM25](search-end-to-end.md#rank-with-bm25)
- Address: https://rollingedition.com/concepts/search-and-recommendation/ranking

## real-word error

A real-word error is a typing or spelling mistake that produces another correct word, such as form for from. A spelling checker that compares each word with a list misses it, because the word is on the list.

- Defined in: [Correct spelling against the catalog's words](understanding-queries.md#correct-spelling-from-catalog)
- Address: https://rollingedition.com/concepts/search-and-recommendation/real-word-error

## Recall at k

Recall at k is the share of all the documents relevant to a query that appear in its first k results, usually averaged over queries. It measures how much was found, while precision at k measures how much of what came back is relevant.

- Also: recall@k, recall@10
- Measured from: judgment
- Defined in: [Count the relevant products in the top k](measuring-search.md#count-relevant-in-top-k)
- Address: https://rollingedition.com/concepts/search-and-recommendation/recall-at-k

## recall@k against exact search

Recall@k against exact search is the share of a query's k closest vectors, as found by comparing it with every vector, that an approximate search also returns. A value of 1 means that the approximate search missed none of them.

- Also: recall against exact search
- Measured from: exact search
- Contrasts with: Recall at k
- Defined in: [Trade recall for speed with HNSW](semantic-retrieval.md#hnsw-recall-for-speed)
- Address: https://rollingedition.com/concepts/search-and-recommendation/recall-at-k-against-exact-search

## Reciprocal rank

Reciprocal rank (RR) is a score for the results of one query: 1 divided by the position of the first relevant result, or 0 if there is none. It is 1 when the top result is relevant, and 0.5 when the first relevant result comes second.

- Also: RR
- Measured from: judgment
- Defined in: [Score the first relevant result with reciprocal rank](measuring-search.md#score-the-first-relevant-result)
- Address: https://rollingedition.com/concepts/search-and-recommendation/reciprocal-rank

## reciprocal rank fusion

Reciprocal rank fusion (RRF) is a way to merge several rankings into one using positions alone. Each item scores the sum, over the rankings that contain it, of 1 / (k + its rank), where k is a constant, often 60.

- Also: RRF
- A kind of: fusion
- Defined in: [Test reciprocal rank fusion's settings on train queries](hybrid-retrieval.md#rrf-settings-on-train)
- Address: https://rollingedition.com/concepts/search-and-recommendation/reciprocal-rank-fusion

## regression set

A regression set is a fixed set of test cases that every change to a system is run on before it ships, to catch anything that got worse. For a search system, the cases are queries whose results have been judged for relevance.

- Defined in: [Diff two runs query by query](testing-changes.md#diff-runs-per-query)
- Address: https://rollingedition.com/concepts/search-and-recommendation/regression-set

## relevance feedback

Relevance feedback is a way to improve a search from judgments of its top results: someone marks which ones are relevant, the query is changed to be more like those, and the search runs again.

- Computed from: judgment
- Defined in: [Search with a hypothetical product (HyDE)](understanding-queries.md#hyde-hypothetical-products)
- Address: https://rollingedition.com/concepts/search-and-recommendation/relevance-feedback

## relevant

Relevant describes a search result that meets the need behind the query. When judgments have several grades, such as exact, partial and irrelevant, a rule has to say which grades count as relevant.

- Measured from: judgment
- Comes before: Precision at k
- Comes before: Recall at k
- Comes before: Reciprocal rank
- Defined in: [Load the store's data](search-end-to-end.md#store-data)
- Address: https://rollingedition.com/concepts/search-and-recommendation/relevant

## rerank depth

The rerank depth is how many of the first search results a reranker, a slower model that is usually more accurate, reorders for each query. A greater depth can rescue good results from further down, but it adds time and cost.

- Part of: reranking
- Defined in: [Set the rerank depth from a budget](ranking.md#rerank-depth-from-budget)
- Address: https://rollingedition.com/concepts/search-and-recommendation/rerank-depth

## reranking

Reranking, in search, is reordering the short list of results that a fast first stage has retrieved, with a slower model that looks more closely at each one. That model would be too slow or costly to run on the whole collection.

- Defined in: [Rerank the top 50 with a cross-encoder](search-end-to-end.md#rerank-with-cross-encoder)
- Address: https://rollingedition.com/concepts/search-and-recommendation/reranking

## retrievable unit

A retrievable unit is the piece of text that a search system indexes, scores and returns as one result, such as a whole document, a passage or a sentence. Its size sets how much surrounding text comes back with each match.

- Also: retrieval unit
- Part of: context
- Defined in: [Choose the retrievable unit](retrieval-for-llm-applications.md#choose-the-retrievable-unit)
- Address: https://rollingedition.com/concepts/search-and-recommendation/retrievable-unit

## retrieval

Retrieval is the first stage of search: quickly finding, out of a whole collection, the items that might match a query. It aims not to miss anything relevant, and can leave careful ordering to a later ranking stage.

- Comes before: ranking
- Comes before: reranking
- Comes before: candidate
- Part of: Retrieval-augmented generation
- Defined in: [Rank products with BM25](search-end-to-end.md#rank-with-bm25)
- Address: https://rollingedition.com/concepts/search-and-recommendation/retrieval

## Retrieval-augmented generation

Retrieval-augmented generation (RAG) is a design in which a system first searches a collection for passages relevant to a question, then gives them to a language model to answer from. It lets the model use current or private information and cite its sources.

- Also: RAG
- Defined in: [Put retrieved products in the prompt](retrieval-for-llm-applications.md#put-retrieved-products-in-the-prompt)
- Address: https://rollingedition.com/concepts/search-and-recommendation/retrieval-augmented-generation

## risk-sensitive evaluation

Risk-sensitive evaluation is a way to compare a new search system with the current one, counting a query made worse more heavily than a query made better. It favours changes that improve results without badly hurting any query.

- Defined in: [Weigh losses more than wins with URisk](testing-changes.md#weigh-losses-with-urisk)
- Address: https://rollingedition.com/concepts/search-and-recommendation/risk-sensitive-evaluation

## run

In search evaluation, a run is the full set of rankings one system returns for a fixed set of queries. It's scored against relevance judgments and compared with another system's run.

- Comes before: evaluation harness
- Defined in: [Score every test query](search-end-to-end.md#score-every-test-query)
- Address: https://rollingedition.com/concepts/search-and-recommendation/run

## sample ratio mismatch

A sample ratio mismatch (SRM) is when an experiment's group sizes differ from the planned split by more than chance explains, such as 52/48 instead of 50/50 over many users. It signals a fault, so the results shouldn't be trusted until the cause is known.

- Also: SRM
- Defined in: [Run an A/B test](testing-changes.md#run-an-ab-test)
- Address: https://rollingedition.com/concepts/search-and-recommendation/sample-ratio-mismatch

## saturation

Saturation, in keyword search, means that each repeat of a query word in a document adds less to its score than the one before, up to a fixed maximum. It limits how much a document can gain by repeating a word.

- Part of: BM25
- Defined in: [Rebuild BM25 by hand to match bm25s](lexical-retrieval.md#bm25-from-scratch)
- Address: https://rollingedition.com/concepts/search-and-recommendation/saturation

## score normalization

Score normalization, in search, is rescaling the scores that different search methods give, so that they share a common scale, such as 0 to 1, before they're combined. Without it, a method whose scores spread widely can outweigh the rest in the combined ranking.

- Kinds: per-query min-max scaling
- Kinds: theoretical min-max
- Kinds: z-score
- Comes before: convex combination
- Defined in: [Normalize scores before you add them](hybrid-retrieval.md#normalize-scores-before-adding)
- Address: https://rollingedition.com/concepts/search-and-recommendation/score-normalization

## semantic retrieval

Semantic retrieval is search that finds documents by meaning instead of shared words, usually by comparing vectors that a model computes for the query and each document. A search for sofa can then find a page that only says couch.

- A kind of: retrieval
- A kind of: nearest-neighbour search
- Contrasts with: Lexical retrieval
- Comes before: hybrid retrieval
- Computed from: Cosine similarity
- Defined in: [Search by meaning with embeddings](search-end-to-end.md#search-by-meaning)
- Address: https://rollingedition.com/concepts/search-and-recommendation/semantic-retrieval

## sensitivity check

A sensitivity check is a repeat of an analysis under different assumptions, to see whether the conclusion changes. If the result holds in every case tried, it can be trusted more; if it flips, it rests on the assumption.

- Computed from: unjudged
- Computed from: run
- Defined in: [Judge the products a new ranker surfaces](testing-changes.md#judge-new-results)
- Address: https://rollingedition.com/concepts/search-and-recommendation/sensitivity-check

## significance test

A significance test is a calculation of how surprising an observed difference would be if there were no real difference, an assumption called the null hypothesis. A highly surprising result, with a small p-value, is taken as evidence of a real difference.

- Comes before: Bonferroni correction
- Comes before: power
- Comes before: peeking
- Defined in: [Test a gap with a permutation test](measuring-search.md#permutation-test-on-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/significance-test

## sliding window

A sliding window, in reranking with a language model, is a way to sort a list too long for one prompt. The model orders one part of the list at a time, moving up from the bottom in overlapping steps, so good results rise.

- Part of: listwise LLM reranking
- Defined in: [Order the 20 products with one LLM prompt](ranking.md#llm-listwise-reranking)
- Address: https://rollingedition.com/concepts/search-and-recommendation/sliding-window

## Spearman's rank correlation

Spearman's rank correlation shows how closely two sets of scores for the same items agree on their order, by comparing ranks rather than values. It is 1 for the same order, −1 for the reverse and near 0 when the orders are unrelated.

- Also: Spearman
- Implemented by: scipy 1.18.1
- Defined in: [Measure the context, then the answer](retrieval-for-llm-applications.md#measure-the-context)
- Address: https://rollingedition.com/concepts/search-and-recommendation/spearmans-rank-correlation

## SPLADE

SPLADE is a learned sparse retrieval model that turns a text into a weight for each entry in a vocabulary, nearly all of them zero. An ordinary keyword index can search the result, which still matches different wordings because related words get weight too.

- Formula: `weight of term j = sum over the text's tokens i of log(1 + ReLU(w_ij))`
- Defined in: [Learn sparse term weights with SPLADE](hybrid-retrieval.md#learned-sparse-splade)
- Address: https://rollingedition.com/concepts/search-and-recommendation/splade

## standalone query

A standalone query is a search query rewritten from a conversation so that it makes sense without the earlier messages. After a question about running shoes, for example, "any in red" becomes "red running shoes".

- Defined in: [Turn a follow-up into a standalone query](understanding-queries.md#standalone-follow-ups)
- Address: https://rollingedition.com/concepts/search-and-recommendation/standalone-query

## standard error

A standard error is the standard deviation of an estimate across repeated samples: how far one estimate typically lands from the average of them all. For a mean of independent values, it's the standard deviation of the values divided by the square root of their number.

- Computed from: per-query differences
- Close to: https://rollingedition.com/concepts/llm-evaluation/standard-error-of-the-proportion
- Comes before: t distribution
- Defined in: [Get the p-value from a paired t-test](measuring-search.md#paired-t-test-on-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/standard-error

## stem

A stem is the shortened form that search software uses in place of several forms of a word, so that run, runs and running match each other. It needn't be a real word.

- A kind of: term
- Defined in: [Stem terms so word forms match](lexical-retrieval.md#stem-word-forms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/stem

## Stemming

Stemming is cutting common endings off words, so that forms such as floats and floating become one search term, float, and match each other. It can also merge words with different meanings, such as molding and mold.

- Comes before: stem
- Implemented by: pystemmer 3.2.1
- Defined in: [Stem terms so word forms match](lexical-retrieval.md#stem-word-forms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/stemming

## stop word

A stop word is a word, such as the or with, so common that it usually says little about what a text covers. Many search systems ignore stop words or give them little weight, because so many documents contain them.

- A kind of: token
- Defined in: [Split product text into terms](lexical-retrieval.md#split-text-into-terms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/stop-word

## student

A student is a small model trained, by distillation, to imitate the outputs of a larger one, the teacher. The aim is a model that keeps much of the teacher's quality on a task but is cheaper and faster to run.

- Part of: distillation
- Computed from: teacher
- Defined in: [Distill the cross-encoder into a small ranker](ranking.md#distill-the-cross-encoder)
- Address: https://rollingedition.com/concepts/search-and-recommendation/student-model

## t distribution

The t distribution is a bell-shaped probability curve with heavier tails than the normal. It is used to assess an average whose spread is estimated from a small sample, and gets closer to the normal as the sample grows.

- Defined in: [Get the p-value from a paired t-test](measuring-search.md#paired-t-test-on-queries)
- Address: https://rollingedition.com/concepts/search-and-recommendation/t-distribution

## target entity

A target entity is the kind of thing a search is for, such as shoes in the query red running shoes, as opposed to the words that narrow it, such as red.

- Contrasts with: modifier
- Part of: intent
- Defined in: [Read intent as a product and its modifiers](what-relevance-means.md#intent-in-product-search)
- Address: https://rollingedition.com/concepts/search-and-recommendation/target-entity

## teacher

A teacher, in distillation, is a large model whose outputs a smaller one, the student, is trained to imitate. It can label data that no person has judged.

- Part of: distillation
- Defined in: [Distill the cross-encoder into a small ranker](ranking.md#distill-the-cross-encoder)
- Address: https://rollingedition.com/concepts/search-and-recommendation/teacher-model

## Team draft

Team draft is a way to interleave two search rankings, showing users one list mixed from both to see whose results they click more. The rankings take turns adding their best result not yet in the list, like captains picking teams, and each click counts for the ranking that added the result.

- Also: team-draft interleaving
- A kind of: Interleaving
- Defined in: [Interleave two rankings with team draft](testing-changes.md#team-draft-interleaving)
- Address: https://rollingedition.com/concepts/search-and-recommendation/team-draft

## term

A term is a unit of text that a search engine stores in its index and matches on, usually a word after steps such as lowercasing and trimming endings. A document can match a query only on the terms they share.

- Part of: vocabulary
- Comes before: inverted index
- Defined in: [Split product text into terms](lexical-retrieval.md#split-text-into-terms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/term

## term frequency

Term frequency (tf) is the number of times a term occurs in one document. Search scoring uses it as a sign that the document is about that term, often with each further occurrence counting for less.

- Also: tf
- Part of: postings
- Defined in: [Build an inverted index](lexical-retrieval.md#build-an-inverted-index)
- Address: https://rollingedition.com/concepts/search-and-recommendation/term-frequency

## TF-IDF

TF-IDF is a weight for how much a term says about a document: how often the term occurs in it (term frequency), multiplied by a factor that's higher for rarer terms (inverse document frequency). Adding up the weights of a query's terms gives the document's score for that query.

- Formula: `tf-idf(q, d) = sum over query terms t of tf(t, d) × idf(t)`
- Computed from: term frequency
- Computed from: inverse document frequency
- Contrasts with: BM25
- Part of: Lexical retrieval
- Defined in: [Weight terms with TF-IDF](lexical-retrieval.md#weight-terms-with-tf-idf)
- Address: https://rollingedition.com/concepts/search-and-recommendation/tf-idf

## theoretical min-max

Theoretical min-max is a way to put scores from different search methods on one 0-to-1 scale before combining them. The highest score seen becomes 1, but 0 stands for the lowest score the method can give, not the lowest one seen, so scores that lie close together aren't stretched apart.

- Defined in: [Normalize scores before you add them](hybrid-retrieval.md#normalize-scores-before-adding)
- Address: https://rollingedition.com/concepts/search-and-recommendation/theoretical-min-max

## token

A token, in text search, is one piece of a document or query, usually a word, produced by splitting the text. After further steps, such as removing very common words, the tokens left become the terms that search matches on.

- Comes before: term
- Defined in: [Split product text into terms](lexical-retrieval.md#split-text-into-terms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/token

## token

A token, for a language model, is the unit of text that it reads: a word, part of a word or a punctuation mark, taken from the model's fixed vocabulary. A rare or long word is usually split into several.

- Contrasts with: term
- The same as: https://rollingedition.com/concepts/natural-language-processing/token
- The same as: https://rollingedition.com/concepts/large-language-models/token
- Comes before: late interaction
- Defined in: [Turn text into embeddings](semantic-retrieval.md#turn-text-into-embeddings)
- Address: https://rollingedition.com/concepts/semantic-search/token

## tool

A tool, for a language model, is a function that a program lets the model ask for, described by its name, what it does and the arguments it takes. The model writes the request, and the program decides whether to run it.

- Also: tools
- Comes before: tool call
- The same as: https://rollingedition.com/concepts/ai-agents/tool
- Defined in: [Read an agent's searches from its trace](retrieval-for-llm-applications.md#read-agent-searches)
- Address: https://rollingedition.com/concepts/search-and-recommendation/tool

## tool call

A tool call is a language model's request to run a named tool, such as a search or a database query, with arguments it has filled in. The program around the model decides whether to allow it, runs the tool and sends back the result.

- Also: tool calls
- Part of: agent loop
- Part of: trace
- The same as: https://rollingedition.com/concepts/ai-agents/tool-call
- Defined in: [Read an agent's searches from its trace](retrieval-for-llm-applications.md#read-agent-searches)
- Address: https://rollingedition.com/concepts/search-and-recommendation/tool-call

## trace

A trace is the ordered record of everything one run or request did: for an AI agent, each model reply, tool call and tool result. It lets you see afterwards how the answer was reached and where it went wrong.

- Also: traces
- The same as: https://rollingedition.com/concepts/ai-agents/trace
- Defined in: [Read an agent's searches from its trace](retrieval-for-llm-applications.md#read-agent-searches)
- Address: https://rollingedition.com/concepts/search-and-recommendation/trace

## treatment

The treatment, in an experiment, is the change being tested, such as a new ranking or price, and also the group that gets it. Its results are compared with those of the control, the group that keeps the current version.

- Part of: A/B test
- Defined in: [Run an A/B test](testing-changes.md#run-an-ab-test)
- Address: https://rollingedition.com/concepts/search-and-recommendation/treatment

## unjudged

An unjudged result is one that nobody has rated for relevance to a given query. It isn't the same as irrelevant, though many search measures count it that way, which can punish a system for finding new results.

- Comes before: condensed list
- Defined in: [Know where the judgments came from](what-relevance-means.md#pooled-judgments)
- Address: https://rollingedition.com/concepts/search-and-recommendation/unjudged

## URisk

URisk is a score that compares a new search system with a baseline: the average of the per-query differences, after every drop is multiplied by a penalty. A system that hurts some queries badly can score low even when its plain average has gone up.

- Formula: `URisk = (1 / N) × [ sum of Δ(q) over improved queries − (α + 1) × sum of |Δ(q)| over hurt queries ]`
- A kind of: risk-sensitive evaluation
- Computed from: baseline
- Computed from: candidate ranker
- Computed from: per-query differences
- Defined in: [Weigh losses more than wins with URisk](testing-changes.md#weigh-losses-with-urisk)
- Address: https://rollingedition.com/concepts/search-and-recommendation/urisk

## vocabulary

A vocabulary, in search, is the set of distinct terms that appear in a collection of documents. The index has one entry for each of them, so a query word outside the vocabulary matches nothing.

- Defined in: [Split product text into terms](lexical-retrieval.md#split-text-into-terms)
- Address: https://rollingedition.com/concepts/search-and-recommendation/vocabulary

## Weighted kappa

Weighted kappa measures how well two raters agree on an ordered scale, beyond what chance would give. Larger disagreements count more than small ones: 1 means full agreement and 0 no better than chance.

- Formula: `weighted kappa = 1 - (sum of weight × observed count) / (sum of weight × count expected by chance)`
- Contrasts with: Cohen's kappa
- Implemented by: scikit-learn 1.10.0
- Defined in: [Give near misses partial credit with weighted kappa](judgments-from-people-and-llms.md#weighted-kappa-for-grades)
- Address: https://rollingedition.com/concepts/search-and-recommendation/weighted-kappa

## weighted RRF

Weighted RRF (reciprocal rank fusion) is a way to merge rankings that multiplies each ranking's contribution, 1 / (k + rank) with k a constant, by a weight before adding them up. It lets one retriever, such as semantic search, count more than another.

- Also: weighted reciprocal rank fusion
- A kind of: reciprocal rank fusion
- Defined in: [Tune the blend's weight on train queries](hybrid-retrieval.md#tune-blend-on-train)
- Address: https://rollingedition.com/concepts/search-and-recommendation/weighted-rrf

## z-score

A z-score says how many standard deviations a value lies above or below its group's mean: subtract the mean, then divide by the standard deviation. It puts values from different scales, such as two search systems' scores, on a common one.

- Defined in: [Normalize scores before you add them](hybrid-retrieval.md#normalize-scores-before-adding)
- Address: https://rollingedition.com/concepts/search-and-recommendation/z-score
