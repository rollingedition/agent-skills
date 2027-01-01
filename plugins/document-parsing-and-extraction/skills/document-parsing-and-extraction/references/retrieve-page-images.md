---
title: "Document Parsing and Extraction"
chapter: "Retrieve page images instead of text"
chapter_id: retrieve-page-images
book: document-parsing-and-extraction
edition: 2027.01.2
verified: 2027-01-01
edition_code: KA5Q-3D4V
canonical: https://rollingedition.com/document-parsing-and-extraction/retrieve-page-images
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Retrieve page images instead of text,” chapter 11 of Document Parsing and Extraction, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/retrieve-page-images. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Retrieve page images instead of text

A parser turns a page into text, and whatever the text leaves out is gone before retrieval starts: the axis of a chart, the values in a chart that never became text, the picture that carries a figure's point. This chapter measures what a retriever gains by reading the page image instead, and what that costs. You'll score one model on a page's image and on the Markdown that OCR reads from the same page, measure the gap with an interval over queries, and finish with a rule for when the image earns its place in the index.

The research desk's questions are often answered by a chart or a table in a deck, and parsed text flattens that into words. The pipeline in this book reads PDFs, scans and receipts into fields, and its retrieval index holds the Markdown that parsing wrote for each document. This chapter tests whether the page image can find what that Markdown loses. The sample is the one that [chapter 10](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/10-chunk-parsed-documents.md#units-from-parsing) introduces, from ViDoRe V3 ([Loison et al., arXiv:2601.08620](https://arxiv.org/abs/2601.08620)), and its counts and licences are set out there.

Pages whose redistribution couldn't be cleared were left out; [chapter 10](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/10-chunk-parsed-documents.md#units-from-parsing) gives the counts and says how a reader downloads the full set. The book ships text and vectors for the 244 pages in the sample, and none for the pages left out. It ships 60 page images, 30 from the reports and 30 from the decks, to stay small, and no image for the other 184 pages.

## Late interaction on page images {#late-interaction-on-page-images}

A single-vector retriever squeezes a page into one vector and compares it with one vector for the query. Late interaction is a retrieval method that stores one vector per token of a document, instead of one for the whole document, and compares them with the query's token vectors at search time. It keeps more detail but needs a larger index. It is late because the comparison waits until a query arrives ([the Primer's late interaction](https://rollingedition.com/concepts/search-and-recommendation/late-interaction)).

MaxSim is the score used in late-interaction search, where queries and documents keep one vector per token. For each query vector it takes the highest similarity to any document vector, then adds up those maxima. Here each document is a page, so the score compares the query's vectors with the page's ([the Primer's MaxSim](https://rollingedition.com/concepts/search-and-recommendation/maxsim)). ColBERT introduced the pattern for passages of text ([Khattab and Zaharia, 2020](https://arxiv.org/abs/2004.12832)).

ColPali applies the same matching to page images. Its authors train a vision-language model to produce multi-vector embeddings from images of document pages, and they pair those embeddings with a late interaction mechanism ([Faysse et al., arXiv:2407.01449](https://arxiv.org/abs/2407.01449), revised in 2025 and listed as ICLR 2025). The model this chapter uses is [pplx-embed-v2-late-0.6b](https://huggingface.co/perplexity-ai/pplx-embed-v2-late-0.6b), at revision `7bba8e7cf2075dec747fa8557f41eb90e70361ed`, under the MIT license, built on Qwen3.5 by its card. We call it pplx here. Its card reports nDCG@10 on the public ViDoRe V3 benchmarks, vendor numbers on a benchmark that this book doesn't run. The ViDoRe V3 paper reports that visual retrievers outperform textual ones in its evaluation of RAG pipelines. That paper is a single preprint, and its abstract gives no scores.

The recording encoded the pages and the queries with sentence-transformers 6.3.0 and its multi-vector encoder, and stored the vectors as float16. The same weights encoded both the page images and the Markdown. The examples read the recorded vectors. pplx is not in the book's offline model list, so the examples read recorded query vectors. To encode your own, load pplx at the pinned revision with sentence-transformers and call `encode_query`, which adds the model's prompt `[Q] `; pages go through `encode_document`, with `[D] `.

Example `page-vectors` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.2:

```python
"""What one page's vectors are: the page-image vectors of pplx-embed-v2-late-0.6b at pool factor 1, as recorded.
Each page is a stack of 128-number vectors, one per part of the page the model reads, stored as float16, and each
vector has a length of one."""
import lib  # first: lib fixes the threads and seeds before numpy loads
from lib import pages, retrieval
import numpy

images = pages.vectors("pplx-pages", "images")
queries = pages.vectors("pplx-text", "queries")
print("pages with image vectors:", len(images))
assert set(images) == set(pages.pages())  # every page in the sample has its vectors

widths = sorted({array.shape[1] for array in images.values()})
assert widths == [128]                    # one width for every page, so MaxSim's dot products line up
print("dimension:", widths[0])
print("stored as:", next(iter(images.values())).dtype)

counts = numpy.array([array.shape[0] for array in images.values()])
print("vectors per page, fewest:", counts.min())
print("vectors per page, median:", int(numpy.median(counts)))
print("vectors per page, most:", counts.max())
print("vectors in all pages:", counts.sum())
print("bytes in all pages at pool factor 1:", pages.storage_bytes(images))

# one page the prose follows: its vector count and its bytes
example = "CDER_New_Drugs_Program_2019_Update-p000"
print("example page:", example)
print("example page vectors:", images[example].shape[0])
print("bytes per vector:", images[example][0].nbytes)  # 128 float16 numbers, two bytes each
print("example page bytes:", images[example].nbytes)

# every vector has length 1, so a dot product between two vectors is their cosine
norms = retrieval.lengths(images)
assert numpy.abs(norms - 1).max() < 0.002         # float16 rounding keeps each norm within 0.002 of 1
print("vector length, least:", round(float(norms.min()), 4))
print("vector length, most:", round(float(norms.max()), 4))

query_counts = [array.shape[0] for array in queries.values()]
print("queries:", len(queries))
print("query vectors, fewest:", min(query_counts))
print("query vectors, most:", max(query_counts))

# the sample's pages and queries by set and by generator, the pages left out of the sample, and the page images shipped
for label, count in retrieval.sample_tallies():
    print(label, count)

# the query vectors: the same width, and each of length 1 within float16 rounding
query_norms = retrieval.lengths(queries)
assert numpy.abs(query_norms - 1).max() < 0.002
print("query vector length, least:", round(float(query_norms.min()), 4))
print("query vector length, most:", round(float(query_norms.max()), 4))
```

Output:

```text
pages with image vectors: 244
dimension: 128
stored as: float16
vectors per page, fewest: 561
vectors per page, median: 685
vectors per page, most: 716
vectors in all pages: 166954
bytes in all pages at pool factor 1: 42740224
example page: CDER_New_Drugs_Program_2019_Update-p000
example page vectors: 716
bytes per vector: 256
example page bytes: 183296
vector length, least: 0.9999
vector length, most: 1.0001
queries: 133
query vectors, fewest: 7
query vectors, most: 48
pages in sample: 244
pages in set report: 115
pages in set deck: 129
queries in sample: 133
queries from people: 61
queries from generated: 72
pages left out: 142
pages left out, set report: 138
pages left out, set deck: 4
page images shipped: 60
page images shipped, report: 30
page images shipped, deck: 30
page images not shipped: 184
query vector length, least: 0.9999
query vector length, most: 1.0001
```

A page is not one vector. It is a block of several hundred, and the block is what the index stores. The median page has 685 vectors, with the fewest at 561 and the most at 716. Each vector takes 256 bytes, so the image vectors of all 244 pages take 42740224 bytes. The queries are shorter, between 7 and 48 vectors each. Every vector is also checked to have a length of one, within float16 rounding. With unit vectors, each dot product in MaxSim is a cosine, and MaxSim is a sum of cosines.

## One model, two inputs {#one-model-two-inputs}

The same model reads each page twice: as its image, and as the Markdown that the Docling conversion wrote out for it. Both inputs start from one reduced page, at most 1,000 pixels on its long side, JPEG quality 85. The Markdown is Docling's OCR of that image, not the PDF's text layer. [Chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/06-recover-layout-and-tables.md#the-docling-document) covers the document that conversion builds. The query vectors are the same on both sides, so any difference in the scores comes from the page side. [Chapter 10](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/10-chunk-parsed-documents.md#what-text-loses) covers what the text side loses, and this section measures how much of that loss shows up in retrieval.

Example `image-against-text` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.2:

```python
"""The same model, pplx-embed-v2-late-0.6b, scores each query against the page images and against the pages' Markdown,
with the same query vectors. The point rests on the paired difference per query, with its 95% percentile bootstrap
interval over queries: the nDCG at ten interval excludes zero, and the recall at five interval includes it."""
from lib import SEED, imagesearch, pages, stats  # first: lib fixes the threads and seeds before numpy loads
import numpy

images, queries, judged = imagesearch.load_image_inputs()
markdown = pages.vectors("pplx-text", "markdown")
print("queries judged:", len(judged))

image_scores = pages.evaluate(queries, images)      # {query ID: (recall at 5, nDCG at 10)} over page images
text_scores = pages.evaluate(queries, markdown)     # the same queries over the same pages' Markdown
print("storage, page images, MB:", round(pages.storage_bytes(images) / 1e6, 1))  # pool factor 1, float16
print("storage, Markdown, MB:", round(pages.storage_bytes(markdown) / 1e6, 1))
print("recall@5, images, mean:", round(numpy.mean([image_scores[q][0] for q in judged]), 3))
print("recall@5, Markdown, mean:", round(numpy.mean([text_scores[q][0] for q in judged]), 3))
print("nDCG@10, images, mean:", round(numpy.mean([image_scores[q][1] for q in judged]), 3))
print("nDCG@10, Markdown, mean:", round(numpy.mean([text_scores[q][1] for q in judged]), 3))

# one difference per query, images minus Markdown: the paired comparison the intervals are taken over
recall_gap, ndcg_gap = imagesearch.per_query_gaps(image_scores, text_scores, judged)
mean, low, high = stats.bootstrap_interval(recall_gap)  # 95% percentile interval, 2,000 resamples, lib.SEED
print(f"bootstrap seed: {SEED}")
print("recall@5 gap, images minus Markdown:", round(mean, 3))
print("recall@5 gap, 95% interval low:", round(low, 3))
print("recall@5 gap, 95% interval high:", round(high, 3))
print("recall@5 gap, interval excludes zero:", low > 0)  # printed, not asserted: a verdict on the sample

mean, low, high = stats.bootstrap_interval(ndcg_gap)
print("nDCG@10 gap, images minus Markdown:", round(mean, 3))
print("nDCG@10 gap, 95% interval low:", round(low, 3))
print("nDCG@10 gap, 95% interval high:", round(high, 3))
print("nDCG@10 gap, interval includes zero:", low < 0 < high)  # printed, not asserted: a verdict on the sample

# how many queries each side wins on nDCG at ten, with the ties counted apart
print("queries where images score higher, nDCG@10:", sum(g > 0 for g in ndcg_gap))
print("queries where Markdown scores higher, nDCG@10:", sum(g < 0 for g in ndcg_gap))
print("queries tied on nDCG@10:", sum(g == 0 for g in ndcg_gap))

# the nDCG@10 difference again, for each group of queries, with its own interval over that group's queries
for label, gaps in imagesearch.query_groups(judged, ndcg_gap).items():
    mean, low, high = stats.bootstrap_interval(gaps)
    print(f"queries, {label}:", len(gaps))
    print(f"nDCG@10 gap, {label}, images minus Markdown:", round(mean, 3))
    print(f"nDCG@10 gap, {label}, 95% interval low:", round(low, 3))
    print(f"nDCG@10 gap, {label}, 95% interval high:", round(high, 3))

# queries with more than five relevant pages cannot reach a recall at five of one
many, ceiling = imagesearch.recall_ceiling(judged)
print("queries with more than five relevant pages:", many)
print("recall@5 ceiling, those queries, mean:", round(ceiling, 3))
```

Output:

```text
queries judged: 133
storage, page images, MB: 42.7
storage, Markdown, MB: 24.1
recall@5, images, mean: 0.671
recall@5, Markdown, mean: 0.642
nDCG@10, images, mean: 0.683
nDCG@10, Markdown, mean: 0.643
bootstrap seed: 0
recall@5 gap, images minus Markdown: 0.029
recall@5 gap, 95% interval low: -0.001
recall@5 gap, 95% interval high: 0.062
recall@5 gap, interval excludes zero: False
nDCG@10 gap, images minus Markdown: 0.041
nDCG@10 gap, 95% interval low: 0.009
nDCG@10 gap, 95% interval high: 0.074
nDCG@10 gap, interval includes zero: False
queries where images score higher, nDCG@10: 44
queries where Markdown scores higher, nDCG@10: 30
queries tied on nDCG@10: 59
queries, generated queries: 72
nDCG@10 gap, generated queries, images minus Markdown: 0.07
nDCG@10 gap, generated queries, 95% interval low: 0.02
nDCG@10 gap, generated queries, 95% interval high: 0.123
queries, people-written queries: 61
nDCG@10 gap, people-written queries, images minus Markdown: 0.005
nDCG@10 gap, people-written queries, 95% interval low: -0.029
nDCG@10 gap, people-written queries, 95% interval high: 0.036
queries, report pages: 82
nDCG@10 gap, report pages, images minus Markdown: 0.016
nDCG@10 gap, report pages, 95% interval low: -0.02
nDCG@10 gap, report pages, 95% interval high: 0.048
queries, deck pages: 51
nDCG@10 gap, deck pages, images minus Markdown: 0.081
nDCG@10 gap, deck pages, 95% interval low: 0.025
nDCG@10 gap, deck pages, 95% interval high: 0.142
queries with more than five relevant pages: 14
recall@5 ceiling, those queries, mean: 0.67
```

Each of the 133 queries is scored against all 244 pages, once per input, and each query keeps one difference. The comparison reports two measures. Recall at five (recall@5) is the share of all the documents relevant to a query that appear in its first five results, usually averaged over queries. It measures how much was found, not how well those five are ordered. Here the documents are pages ([the Primer's recall at k](https://rollingedition.com/concepts/search-and-recommendation/recall-at-k)). nDCG at ten rewards relevant pages near the top and gives a grade-two page twice the gain of a grade-one page ([the Primer's nDCG](https://rollingedition.com/concepts/search-and-recommendation/ndcg)).

Recall at five averages 0.671 for the images and 0.642 for the OCR'd Markdown. The paired difference is 0.029, with a 95% interval from -0.001 to 0.062. That interval includes zero, so this sample doesn't establish that page images find more of the relevant pages in the top five. 14 queries have more than five relevant pages, so their recall at five averages at most 0.67.

On nDCG at ten the sample does show a gap. The images average 0.683 and the Markdown 0.643, and the paired difference is 0.041. Its interval runs from 0.009 to 0.074, which excludes zero, so this sample establishes that the images rank relevant pages higher near the top. The gap is small, and its lower end lies close to zero.

Per query, the images score higher on 44 queries, the Markdown on 30, and 59 tie. The intervals are 95% percentile bootstraps over queries, with 2,000 resamples seeded at 0, the method [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#intervals-over-documents) uses for its scores.

A sample of 133 queries is small, and the two measures disagree about how far it reaches. The sentence-transformers documentation says "NanoViDoRe is a small benchmark which shouldn't replace evaluation on your own data" ([Sentence Transformers](https://www.sbert.net/docs/multi_vector_encoder/pretrained_models.html)). This sample is small in the same way.

The nDCG@10 gap shows in generated queries, 0.07, with an interval from 0.02 to 0.123, and in the FDA decks, 0.081, with an interval from 0.025 to 0.142. People-written queries show no detectable difference, 0.005, with an interval from -0.029 to 0.036, and the report pages show none either, 0.016, with an interval from -0.02 to 0.048. The groups overlap, and this sample doesn't test whether they differ from each other, so it can't say whether the generated queries or the decks account for the gap. The content types split the queries another way.

Example `by-content-type` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pillow 13.0.0), passing in Edition 2027.01.2:

```python
"""Scores by content type: each query carries the content types its answer shows, and counts in every type it carries.
The point is descriptive: each type's paired difference has its own interval over its queries, and the count beside each
rate shows how many queries sit under it. The figure draws the same nDCG@10 rates, with each type's count on its label."""
import lib  # first: lib fixes the threads and seeds before numpy loads
from lib import pages, retrieval

queries = pages.vectors("pplx-text", "queries")
image_scores = pages.evaluate(queries, pages.vectors("pplx-pages", "images"))  # {query ID: (recall at 5, nDCG at 10)}
text_scores = pages.evaluate(queries, pages.vectors("pplx-text", "markdown"))
tags = pages.queries()
judged = sorted(image_scores)

print("all queries:", len(judged))
print("all queries, nDCG@10 images:", round(retrieval.mean_ndcg(judged, image_scores), 3))
print("all queries, nDCG@10 Markdown:", round(retrieval.mean_ndcg(judged, text_scores), 3))

# a query can carry several types, so the groups overlap: each query counts once in every type it carries
rows = retrieval.type_rows(judged, tags, image_scores, text_scores)
for kind, n, image, text, (mean, low, high) in rows:
    print(f"{kind} queries:", n)
    print(f"{kind} nDCG@10 images:", round(image, 3))
    print(f"{kind} nDCG@10 Markdown:", round(text, 3))
    print(f"{kind} nDCG@10 gap, images minus Markdown:", round(mean, 3))
    print(f"{kind} nDCG@10 gap, 95% interval low:", round(low, 3))
    print(f"{kind} nDCG@10 gap, 95% interval high:", round(high, 3))
retrieval.draw_type_figure(rows)
```

Output:

```text
all queries: 133
all queries, nDCG@10 images: 0.683
all queries, nDCG@10 Markdown: 0.643
Chart queries: 44
Chart nDCG@10 images: 0.671
Chart nDCG@10 Markdown: 0.645
Chart nDCG@10 gap, images minus Markdown: 0.025
Chart nDCG@10 gap, 95% interval low: -0.03
Chart nDCG@10 gap, 95% interval high: 0.084
Image queries: 7
Image nDCG@10 images: 0.773
Image nDCG@10 Markdown: 0.665
Image nDCG@10 gap, images minus Markdown: 0.108
Image nDCG@10 gap, 95% interval low: 0.013
Image nDCG@10 gap, 95% interval high: 0.224
Infographic queries: 24
Infographic nDCG@10 images: 0.678
Infographic nDCG@10 Markdown: 0.56
Infographic nDCG@10 gap, images minus Markdown: 0.118
Infographic nDCG@10 gap, 95% interval low: 0.034
Infographic nDCG@10 gap, 95% interval high: 0.219
Table queries: 54
Table nDCG@10 images: 0.57
Table nDCG@10 Markdown: 0.571
Table nDCG@10 gap, images minus Markdown: -0.001
Table nDCG@10 gap, 95% interval low: -0.048
Table nDCG@10 gap, 95% interval high: 0.042
Text queries: 125
Text nDCG@10 images: 0.707
Text nDCG@10 Markdown: 0.664
Text nDCG@10 gap, images minus Markdown: 0.043
Text nDCG@10 gap, 95% interval low: 0.01
Text nDCG@10 gap, 95% interval high: 0.078
figure: figures/ndcg-by-content-type.svg
```

Each query carries the content types that its relevant pages show, as the benchmark's card defines them. A query carries every type it touches, so the groups overlap, and the count of queries sits beside each rate. The table gives the rates for each type, and Figure 11.1 draws the same rates.

| Content type | Queries | nDCG@10, page images | nDCG@10, Markdown |
| --- | --- | --- | --- |
| Text | 125 | 0.707 | 0.664 |
| Table | 54 | 0.57 | 0.571 |
| Chart | 44 | 0.671 | 0.645 |
| Infographic | 24 | 0.678 | 0.56 |
| Image | 7 | 0.773 | 0.665 |

The infographic gap lies above zero: 0.118 nDCG@10, with an interval from 0.034 to 0.219, which excludes zero. Text queries also show a gap that excludes zero, 0.043, with an interval from 0.01 to 0.078. Chart queries have a smaller point estimate, 0.025, with an interval from -0.03 to 0.084 that includes zero. On table queries the two are level, -0.001 with an interval from -0.048 to 0.042, and the two bars for tables in the figure are the same length. The image group has only 7 queries, too few to read a rate from, so its row is there for completeness.

*Figure 11.1. nDCG@10 by content type, page images against Markdown, with the number of queries in each type.*

![Page images have a higher mean nDCG@10 than OCR'd Markdown on infographic queries, a smaller lead on text and chart queries, and the same on table queries](https://rollingedition.ai/books/document-parsing-and-extraction/2027.01.2/figures/ndcg-by-content-type.svg)

## Image, text and fused {#image-text-and-fused}

Each input won queries that the other lost ([One model, two inputs](#one-model-two-inputs)), so the next step merges the two rankings.

Fusion takes two rankings and merges them without reading their scores. Reciprocal rank fusion gives each page 1 / (k + its rank) in each ranking, and sums the two ([the Primer's reciprocal rank fusion](https://rollingedition.com/concepts/search-and-recommendation/reciprocal-rank-fusion)). Ranks share one scale, so the fusion needs no normalization of the scores. The constant k is 60, the value the Primer takes from Cormack and colleagues' 2009 paper, whose authors found in a pilot study that the exact choice mattered little. It is fixed before any query is scored, and the book never tunes it.

Example `fuse-image-and-text` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.2:

```python
"""Reciprocal rank fusion of the two rankings from one model: its page-image ranking and its Markdown ranking, each
over every page in the sample. The constant k is 60, the Primer's value, and is not tuned here. The point rests on the paired
differences over queries: fusion beats the Markdown ranking, and its interval with the image ranking includes zero."""
import lib  # first: lib fixes the threads and seeds before numpy loads
from lib import SEED, pages, stats
import numpy

K = 60  # the constant in 1 / (K + rank), from Cormack et al. (2009); fixed before any query is scored

images = pages.vectors("pplx-pages", "images")
markdown = pages.vectors("pplx-text", "markdown")
queries = pages.vectors("pplx-text", "queries")
judged = pages.judgments()
page_ids = list(images)
assert list(images) == list(markdown)  # both inputs rank the same pages in the same order
print("pages ranked:", len(page_ids))
print("reciprocal rank fusion constant:", K)
print(f"bootstrap seed: {SEED}")

image_scores = pages.scores(queries, images)       # MaxSim of each query against each page image
text_scores = pages.scores(queries, markdown)      # the same queries against the Markdown pages

fused_scores = {q: pages.fuse([image_scores[q], text_scores[q]], K) for q in judged}  # 1 / (K + rank) per ranking
fused_eval = {q: pages.ranking_metrics(fused_scores[q], page_ids, judged[q]) for q in judged}
image_eval = pages.evaluate(queries, images)
text_eval = pages.evaluate(queries, markdown)
print("recall@5, fused, mean:", round(numpy.mean([fused_eval[q][0] for q in judged]), 3))
print("nDCG@10, fused, mean:", round(numpy.mean([fused_eval[q][1] for q in judged]), 3))

for name, base in (("images", image_eval), ("Markdown", text_eval)):
    recall_gap = [fused_eval[q][0] - base[q][0] for q in judged]
    ndcg_gap = [fused_eval[q][1] - base[q][1] for q in judged]
    mean, low, high = stats.bootstrap_interval(ndcg_gap)  # 95% percentile interval, 2,000 resamples over queries
    print(f"nDCG@10 gap, fused minus {name}:", round(mean, 3))
    print(f"nDCG@10 gap, fused minus {name}, 95% interval low:", round(low, 3))
    print(f"nDCG@10 gap, fused minus {name}, 95% interval high:", round(high, 3))
    print(f"nDCG@10 gap, fused minus {name}, interval excludes zero:", low > 0 or high < 0)  # verdict on this interval
    mean, low, high = stats.bootstrap_interval(recall_gap)
    print(f"recall@5 gap, fused minus {name}:", round(mean, 3) + 0.0)  # + 0.0 prints a rounded -0.0 as 0.0
    print(f"recall@5 gap, fused minus {name}, 95% interval low:", round(low, 3))
    print(f"recall@5 gap, fused minus {name}, 95% interval high:", round(high, 3))
    print(f"recall@5 gap, fused minus {name}, interval excludes zero:", low > 0 or high < 0)  # verdict on this interval
```

Output:

```text
pages ranked: 244
reciprocal rank fusion constant: 60
bootstrap seed: 0
recall@5, fused, mean: 0.652
nDCG@10, fused, mean: 0.676
nDCG@10 gap, fused minus images: -0.008
nDCG@10 gap, fused minus images, 95% interval low: -0.031
nDCG@10 gap, fused minus images, 95% interval high: 0.013
nDCG@10 gap, fused minus images, interval excludes zero: False
recall@5 gap, fused minus images: -0.02
recall@5 gap, fused minus images, 95% interval low: -0.049
recall@5 gap, fused minus images, 95% interval high: 0.005
recall@5 gap, fused minus images, interval excludes zero: False
nDCG@10 gap, fused minus Markdown: 0.033
nDCG@10 gap, fused minus Markdown, 95% interval low: 0.013
nDCG@10 gap, fused minus Markdown, 95% interval high: 0.054
nDCG@10 gap, fused minus Markdown, interval excludes zero: True
recall@5 gap, fused minus Markdown: 0.009
recall@5 gap, fused minus Markdown, 95% interval low: -0.002
recall@5 gap, fused minus Markdown, 95% interval high: 0.022
recall@5 gap, fused minus Markdown, interval excludes zero: False
```

The fused ranking reaches a recall at five of 0.652 and an nDCG at ten of 0.676. Against the page images alone, the nDCG gap is -0.008, and its interval runs from -0.031 to 0.013, which includes zero. Fusion matches the images on this sample. Ties go to page-ID order.

Against the Markdown alone, the nDCG gap is 0.033, with an interval from 0.013 to 0.054, which excludes zero. The recall gap over the Markdown, 0.009, has an interval from -0.002 to 0.022, which includes zero, so the sample doesn't establish a recall gain there. The price is two indexes, one of 42.7 MB (1 MB is 1,000,000 bytes) and one of 24.1 MB, and a search reads both.

## The index size {#the-index-size}

The page images take 42.7 MB against 24.1 MB for the Markdown, and pooling shrinks them.

Pooling trades vectors for storage. The pool factor, in search that stores many vectors for each document, says roughly how many of them are merged into each stored vector. A factor of 2 keeps about half the vectors, and 4 about a quarter, which shrinks the index. Here each document is a page. The recording stored pool factor 1 only, so the factor 2 and factor 4 vectors come from the book's own pooling of the pool-1 vectors. `pages.pool` calls the `HierarchicalTokenPooling` module of sentence-transformers 6.3.0: Ward-linkage clusters on cosine distance, first vector kept apart, each cluster averaged and normalized. pplx ships no pooler. The pooled vectors are computed when the examples run, and the book doesn't ship them. Pooling also shrinks the matrix that MaxSim multiplies, since each query is compared with fewer vectors per page. This chapter doesn't time that work.

Example `token-pooling` (Python 3.13.16 · huggingface-hub 2.8.0 · numpy 2.6.0 · pillow 13.0.0 · scipy 1.18.1 · sentence-transformers 6.3.0 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""Pool factors 1, 2 and 4 for the page-image vectors of pplx-embed-v2-late-0.6b, each computed from the recorded pool-1
vectors by pages.pool, which calls sentence-transformers' HierarchicalTokenPooling. The point rests on the storage each
factor takes against the paired change in recall at five and nDCG at ten, with a 95% percentile bootstrap interval over
queries. The recommended factor is the largest one whose recall and nDCG intervals both span zero."""
from lib import SEED, imagesearch, pages, stats  # first: lib fixes the threads and seeds before numpy loads
import numpy

images, queries, judged = imagesearch.load_image_inputs()   # pool factor 1, as recorded
print("pages:", len(images))
print("bytes per vector:", images["CDER_New_Drugs_Program_2019_Update-p000"][0].nbytes)  # float16, 128 numbers

base = pages.evaluate(queries, images)
print(f"bootstrap seed: {SEED}")
storage = {}
recommended = 1
for factor in (1, 2, 4):
    pooled = images if factor == 1 else pages.pool_all(images, factor)
    counts = [array.shape[0] for array in pooled.values()]
    size = pages.storage_bytes(pooled)
    storage[factor] = size
    scores = base if factor == 1 else pages.evaluate(queries, pooled)
    print(f"pool factor {factor}, vectors per page, mean:", round(float(numpy.mean(counts)), 1))
    print(f"pool factor {factor}, storage, MB:", round(size / 1e6, 1))
    print(f"pool factor {factor}, storage, bytes:", size)
    print(f"pool factor {factor}, recall@5, mean:", round(numpy.mean([scores[q][0] for q in judged]), 3))
    print(f"pool factor {factor}, nDCG@10, mean:", round(numpy.mean([scores[q][1] for q in judged]), 3))
    if factor == 1:
        continue
    # one difference per query, pooled minus pool 1, with its 95% percentile interval over queries
    recall_gap, ndcg_gap = imagesearch.per_query_gaps(scores, base, judged)
    for name, gap in (("recall@5", recall_gap), ("nDCG@10", ndcg_gap)):
        mean, low, high = stats.bootstrap_interval(gap)
        print(f"pool factor {factor}, {name} change from pool 1:", imagesearch.rounded(mean))
        print(f"pool factor {factor}, {name} change, 95% interval low:", imagesearch.rounded(low))
        print(f"pool factor {factor}, {name} change, 95% interval high:", imagesearch.rounded(high))
    spans_zero = imagesearch.both_span_zero((recall_gap, ndcg_gap))  # an end at zero counts
    if spans_zero:
        recommended = factor
    if factor == 2:  # both intervals of pool 2 include zero
        print("pool factor 2, both intervals include zero:", spans_zero)  # a verdict, printed not asserted
print("recommended pool factor:", recommended)
print("recommended pool factor, storage, MB:", round(storage[recommended] / 1e6, 1))
```

Output:

```text
pages: 244
bytes per vector: 256
bootstrap seed: 0
pool factor 1, vectors per page, mean: 684.2
pool factor 1, storage, MB: 42.7
pool factor 1, storage, bytes: 42740224
pool factor 1, recall@5, mean: 0.671
pool factor 1, nDCG@10, mean: 0.683
pool factor 2, vectors per page, mean: 342.4
pool factor 2, storage, MB: 21.4
pool factor 2, storage, bytes: 21388288
pool factor 2, recall@5, mean: 0.67
pool factor 2, nDCG@10, mean: 0.683
pool factor 2, recall@5 change from pool 1: -0.001
pool factor 2, recall@5 change, 95% interval low: -0.003
pool factor 2, recall@5 change, 95% interval high: 0.0
pool factor 2, nDCG@10 change from pool 1: -0.001
pool factor 2, nDCG@10 change, 95% interval low: -0.012
pool factor 2, nDCG@10 change, 95% interval high: 0.01
pool factor 2, both intervals include zero: True
pool factor 4, vectors per page, mean: 171.5
pool factor 4, storage, MB: 10.7
pool factor 4, storage, bytes: 10712320
pool factor 4, recall@5, mean: 0.667
pool factor 4, nDCG@10, mean: 0.687
pool factor 4, recall@5 change from pool 1: -0.005
pool factor 4, recall@5 change, 95% interval low: -0.013
pool factor 4, recall@5 change, 95% interval high: 0.001
pool factor 4, nDCG@10 change from pool 1: 0.004
pool factor 4, nDCG@10 change, 95% interval low: -0.011
pool factor 4, nDCG@10 change, 95% interval high: 0.019
recommended pool factor: 4
recommended pool factor, storage, MB: 10.7
```

Factor 2 halves the storage with no change the sample can detect, and factor 4 quarters it with no established loss either. The table gives each factor's vectors and storage, and each paired change from pool 1 with its interval.

| Pool factor | Vectors per page | Storage, MB | Change in recall@5 (95% interval) | Change in nDCG@10 (95% interval) |
| --- | --- | --- | --- | --- |
| 1 | 684.2 | 42.7 | none | none |
| 2 | 342.4 | 21.4 | -0.001 (-0.003 to 0.0) | -0.001 (-0.012 to 0.01) |
| 4 | 171.5 | 10.7 | -0.005 (-0.013 to 0.001) | 0.004 (-0.011 to 0.019) |

Every interval in the table includes zero, so this sample detects no loss at either factor. The factor 2 recall interval ends at 0.0, so it touches zero without crossing it. Factor 4 is the largest factor with both intervals including zero, so the chapter recommends it, and it stores 10.7 MB against 42.7 MB at pool 1.

## Answer from the page {#answer-from-the-page}

Retrieval is only the first step. Once a page is retrieved, a model has to read it and answer, and the page image may give the reader something the Markdown lost. This section puts one question to two routes: the vision model reads the retrieved page image, and the 4B model reads that page's Markdown. Both routes read the same page and get the same question.

Example `answer-from-page` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.2:

```python
"""Chapter 11's answers from the page: the vision model on the retrieved page image against the 4B model on that page's
Markdown, on the 20 value-bearing queries (the first 20 by query ID whose reference answer has a digit).

Match rule: an answer matches when every number in the query's reference answer appears in the answer. A number is a
run of digits with an optional decimal part; grouping commas are dropped, so 1,200 and 1200 are the same number.
Percent signs, units and words are ignored. Chapter 2's money normaliser reads currency amounts, and none of these 20
references holds one, so this example reads plain numbers. The rule was written before the replies were scored and is
not tuned on them.
"""
from lib import imagesearch, stats  # first: lib fixes the threads and seeds before numpy loads

ROUTES = imagesearch.ROUTES
queries, judged, by_key, chosen = imagesearch.answer_rows()
print("value-bearing queries:", len(chosen))
print(f"retrieved pages judged relevant (of {len(chosen)}): {imagesearch.relevant_pages(judged, by_key, chosen)}")


def matches(reply, reference):
    """True when every number in the reference appears in the reply."""
    return imagesearch.numbers(reference) <= imagesearch.numbers(reply)


# Score every answer against its query's reference answer.
hits = {route: {qid: matches(by_key[(qid, route)]["reply"], queries[qid]["answer"]) for qid in chosen} for route in ROUTES}
for route in ROUTES:
    print(f"{route}, answers whose value matches (of {len(hits[route])}): {sum(hits[route].values())}")

# Diagnostics only: these counts show why so few answers match. They don't change the match rule above.
for route in ROUTES:
    with_number, says_absent, matched, matched_relevant = imagesearch.diagnostics(
        by_key, judged, chosen, route, hits[route])
    print(f"{route}, answers containing any number (of {len(chosen)}): {with_number}")
    print(f"{route}, answers saying the page does not hold the answer (of {len(chosen)}): {says_absent}")
    print(f"{route}, matches on pages judged relevant (of {matched}): {matched_relevant}")

# Paired difference per query, page image minus Markdown, with a 95 percent bootstrap interval over queries.
diffs = [float(hits[ROUTES[0]][qid]) - float(hits[ROUTES[1]][qid]) for qid in chosen]
mean, low, high = stats.bootstrap_interval(diffs)
print(f"paired difference, page image minus Markdown: {mean:+.3f}")
print(f"paired difference, 95% interval low: {low:+.3f}")
print(f"paired difference, 95% interval high: {high:+.3f}")
print("difference established:", "yes" if low > 0 or high < 0 else "no, the interval includes zero")

# One query where the two routes differ: the first by query ID whose match flags differ.
differ = [qid for qid in chosen if hits[ROUTES[0]][qid] != hits[ROUTES[1]][qid]]
if differ:
    qid = differ[0]
    print(f"query where the routes differ: {qid}")
    print("question:", queries[qid]["text"][:120])
    print("reference:", queries[qid]["answer"][:120])
    for route in ROUTES:
        print(f"{route}, matches={hits[route][qid]}: {by_key[(qid, route)]['reply'][:120]}")
else:
    print("no query where the two routes' match flags differ")
```

Output:

```text
value-bearing queries: 20
retrieved pages judged relevant (of 20): 10
vlm-page-image, answers whose value matches (of 20): 1
4b-page-markdown, answers whose value matches (of 20): 0
vlm-page-image, answers containing any number (of 20): 10
vlm-page-image, answers saying the page does not hold the answer (of 20): 9
vlm-page-image, matches on pages judged relevant (of 1): 1
4b-page-markdown, answers containing any number (of 20): 12
4b-page-markdown, answers saying the page does not hold the answer (of 20): 6
4b-page-markdown, matches on pages judged relevant (of 0): 0
paired difference, page image minus Markdown: +0.050
paired difference, 95% interval low: +0.000
paired difference, 95% interval high: +0.150
difference established: no, the interval includes zero
query where the routes differ: hr-q00063
question: What drove the rise in immigration from non-EU nationals to the European Union during the period from 2021 to 2022?
reference: The rise in immigration from non-EU nationals to the European Union during the period from 2021 to 2022 was primarily dr
vlm-page-image, matches=True: The inflow of third-country nationals from non-EU countries significantly increased, doubling between 2021 and 2022 to r
4b-page-markdown, matches=False: the Russian aggression against Ukraine
```

The example takes the 20 queries whose reference answers carry a number. An answer matches when every number in its reference appears in the answer, with grouping commas dropped and words and units ignored. The rule was set before any reply was scored, and this section keeps it. The [money normalizer in chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md) doesn't apply, because none of these references holds a currency amount, so the example reads the numbers itself.

Retrieval came first, and it was the weak step. Only 10 of the 20 retrieved pages were judged relevant to their query. Half of the pages the answer models were given didn't hold the answer, so a reader could only guess, or report that the page had nothing.

Both routes matched rarely, and the page-image lead is not established. The table gives each route's counts, which the example prints beside its matches. The "does not hold" column comes from a phrase test for "not on the page" and its close variants, and a single answer can give a figure and also disclaim the rest, so the columns don't add up.

| Route | Answers matching the reference | Answers with any number | Answers saying the page does not hold the answer |
| --- | --- | --- | --- |
| Page image, vision model | 1 | 10 | 9 |
| Markdown, 4B model | 0 | 12 | 6 |

Both routes committed to figures, so silence doesn't explain the misses. The one page-image match fell on a page judged relevant, and the Markdown route had no match to check. The paired difference, page image minus Markdown, is +0.050, with a 95% interval from +0.000 to +0.150. The interval includes zero, so this sample doesn't establish that the page image answers better.

The result is an honest null on answering. Neither route answers well on this sample, and retrieval is the bottleneck: a reader can't recover a value from a page it never received. In the one query where the routes differ, the page-image answer matched and the Markdown answer did not, which is the kind of single case the interval is there to discount.

A better reader wouldn't fix this. Before you compare the answer models, measure retrieval on your own queries, and check that the page judged relevant is the one the reader sees.

## When to skip extraction {#when-to-skip-extraction}

In this book, skipping extraction means indexing a picture of each page for search instead of the text that parsing writes out. Charts and layout that the text would lose then stay in what is searched. The measurements in this chapter cover retrieval only. They don't show whether an answer built from the page is right, and they don't show what each route costs to run. [Chapter 9](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#cost-per-page) measures cost per page for the routes that extract fields, and [its winners by field and class](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#winners-by-field-and-class) say which route read each field best. The rule below covers retrieval; weighing it against what extraction costs waits for those sections.

Three things go wrong in production, and the numbers above show the first two. The index grows: the page images cost 42.7 MB for 244 pages, and a fused search keeps the Markdown index as well. The license of each page sets what you may index: this book left out 142 pages because their figures credit outside sources, and your corpus needs the same check on each page before its images ship. And keep the page image attached to each result, so that a reader can check an answer against the page.

Measure any rule like this on your own queries before you adopt it. [One model, two inputs](#one-model-two-inputs) says why this sample can't settle it.

**Working rule:** When your pages reach the index as images or scans, index the page images rather than OCR'd Markdown, since this sample establishes a higher nDCG@10 for them but not a higher recall@5. Store them at pool factor 4. Expect the largest point estimate on infographic pages, where the gap is established. Don't add a fused index on top, because here fusion matched the images alone and cost both indexes. If your queries are written by people, this sample shows no detectable difference, so measure on your own queries first. Indexing images also doesn't make answers right: on the sample in [Answer from the page](#answer-from-the-page), neither route answered well, because half the retrieved pages were wrong.

## What the page-image route decided {#what-page-images-decided}

- Compare the two inputs per query with a paired interval over queries, not by their averages alone.
- Page images ranked relevant pages higher than OCR'd Markdown on nDCG@10, by 0.041 (interval 0.009 to 0.074). Their recall at five was higher by 0.029, with an interval from -0.001 to 0.062 that includes zero, so the sample doesn't establish that gain.
- Fusion added nothing over the page images (-0.008 nDCG@10, with an interval that includes zero).
- The recommended factor, 4, cut the index to 10.7 MB against 42.7 MB, and pool 1 ships so every factor can be derived.

The page image ranks relevant pages higher than parsed text on nDCG@10, and the sample doesn't yet show the same on recall at five. The index is sized by its vectors per page, which pooling can cut.
