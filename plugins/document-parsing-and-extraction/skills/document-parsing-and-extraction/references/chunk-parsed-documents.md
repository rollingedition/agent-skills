---
title: "Document Parsing and Extraction"
chapter: "Chunk parsed documents for retrieval"
chapter_id: chunk-parsed-documents
book: document-parsing-and-extraction
edition: 2026.12.13
verified: 2026-12-19
edition_code: Z9FV-DFQG
canonical: https://rollingedition.com/document-parsing-and-extraction/chunk-parsed-documents
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Chunk parsed documents for retrieval,” chapter 10 of Document Parsing and Extraction, Edition 2026.12.13, examples passed Dec 19, 2026. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/chunk-parsed-documents. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Chunk parsed documents for retrieval

Staff bring the research desk questions whose answer sits on one page, and the answer has to cite that page. A retriever does not search a document as one block. It searches units, pieces of the document that it scores against a query and returns one at a time. Cut the pieces too big and a query about one table finds its whole page, where the match is diluted by everything else on the page. Cut them too small and a piece loses its context, so a sentence about a rate no longer says which rate. By its end you can cut parsed pages into five kinds of unit and keep each unit's page and box. It ends on the question an index owner has to answer: does a kind of unit beat the whole page on the queries that users ask?

## Units from parsing {#units-from-parsing}

A unit is what an index stores and a query matches. This chapter uses five kinds. The page is the whole page as Markdown. An element is one text item, such as a paragraph, a heading or a list item. A section is a heading with the text and tables that follow it, up to the next heading. Text before the first heading is a section of its own. A table is one table as Markdown, with its header row first. The hybrid kind is what Docling's HybridChunker makes: pieces that fill a token limit, each with its headings in front. At docling-core 2.110.0, it cuts a table into pieces and writes each cell as a row label, a column name and a value, so every piece names its columns. The chunker counts tokens with a MiniLM tokenizer and a limit of 256. The limit is counted in MiniLM tokens, not the encoder's: the longest hybrid chunk is 487 encoder tokens. Count with your own encoder's tokenizer. That limit is a choice this chapter states, not one tuned on the research queries.

The sample is the research sample that [chapter 11](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/11-retrieve-page-images.md) uses: 244 pages from two public ViDoRe V3 datasets, with 133 judged queries. Pages whose figures credit an outside source were left out, because their redistribution couldn't be cleared. That removed 142 pages, 138 of them from the HR reports and 4 from the decks, and 33 queries, which had no judgment left once their pages were gone. The queries and judgments are under CC BY 4.0, by both dataset cards. The pages keep their publishers' terms, which each dataset records in a per-document license field: `cc-by-4.0` for both EU reports, and the FDA website's public-domain notice for the three FDA decks. The file `withheld.jsonl` in the book's data lists each left-out page with its dataset and corpus ID. A reader who wants the full set downloads both datasets at the revisions below, takes each listed page from its dataset, and runs this chapter's steps on the result:

```python
from huggingface_hub import snapshot_download

pharmaceuticals = snapshot_download(
    repo_id="vidore/vidore_v3_pharmaceuticals", repo_type="dataset",
    revision="3abd4aa8a9445fb5538a78a19ba50bd57bd22b5c")
hr = snapshot_download(
    repo_id="vidore/vidore_v3_hr", repo_type="dataset",
    revision="0cdf0979f2c5a0fd3e335e6373b9da48a9fe3bc3")
```

The units come from the Docling document that [chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/06-recover-layout-and-tables.md#the-docling-document) builds for each page. The parsed documents come from a recording, for two reasons. Converting every page live would take longer than the live budget allows. And the layout and table models' output differs between CPUs at the same pins: the release's AMD machine found 7 elements on a page where this book's machine found 9, as [chapter 12](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/12-keep-the-pipeline-right.md#diff-a-parsers-versions) explains, so a live page would not match its recording everywhere. To convert the pages live, run `python recordings/group_a_docling.py`; it writes the recording the example reads.

Example `chunk-three-ways` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.1 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.5.5 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdfium2 5.15.2 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2026.12.13:

```python
"""Every recorded research page is cut into five kinds of unit, and each unit keeps its document, page and box: the kept
page and box lines show that."""
from lib import chunks, pages, retrieval  # first: lib fixes the threads and seeds before Docling and the tokenizer load
from statistics import median

PLACEHOLDER = "\n| - |\n"  # the line a table split across hybrid chunks puts between its pieces

found, manifest, units = retrieval.built_units()  # every recorded page: the count is printed, never assumed
withheld = list(pages.withheld().values())  # the pages the sample left out under D-007, one row each
print("pages recorded:", len(found))
print("pages left out, withheld:", len(withheld))
for s in ("report", "deck"):
    print(f"pages left out, withheld, set {s}: {sum(row['set'] == s for row in withheld)}")
# The recording's own counts: the sample's pages and the pages it dropped, as its manifest names them.
assert len(found) == manifest["pages"] == len(pages.pages())
assert len(withheld) == manifest["withheld"]["pages_dropped"]

kept_all = made_all = 0
for kind in chunks.KINDS:
    made = units[kind]
    kept = [u for u in made if u.box is not None and u.page >= 0]  # a unit that names its page and has a box
    print(f"units {kind}: {len(made)}")
    print(f"median tokens {kind}: {median(u.tokens for u in made):.1f}")
    print(f"units over {chunks.MAX_TOKENS} tokens {kind}: {sum(u.tokens > chunks.MAX_TOKENS for u in made)}")
    print(f"kept page and box {kind}: {len(kept)} of {len(made)}")
    kept_all += len(kept)
    made_all += len(made)
print(f"kept page and box, all kinds: {kept_all} of {made_all}")

# The counts are the recording's: the encoder saw these units, so the units here must be the recorded ones.
assert {kind: len(units[kind]) for kind in manifest["units_by_kind"]} == manifest["units_by_kind"]
print("units match the recording's manifest: 4 of 4 kinds")
# A table split across hybrid chunks: the pieces after the first repeat the table's header, so each names its columns.
split = [u for u in units["hybrid"] if PLACEHOLDER in u.text]
print(f"hybrid chunks with table rows: {len(split)}")
print(f"a table piece: {split[0].text.split(PLACEHOLDER)[1][:100]}")  # [1]: the piece after the first placeholder
# Each unit's text hashes to the SHA-256 that the recording kept for it, so the units are the same text.
matched, recorded, rebuilt = retrieval.hash_check(units, manifest["units_by_kind"])
assert matched == recorded == rebuilt
print(f"recorded units matching their hash: {matched} of {recorded}")
# The chunker keeps its own limit: no hybrid chunk is longer than MAX_TOKENS.
assert all(u.tokens <= chunks.MAX_TOKENS for u in units["hybrid"])
print("pages with elements but no hybrid chunk:",
      len(retrieval.page_keys(units, "element") - retrieval.page_keys(units, "hybrid")))
```

Output:

```text
pages recorded: 244
pages left out, withheld: 142
pages left out, withheld, set report: 138
pages left out, withheld, set deck: 4
units page: 244
median tokens page: 259.5
units over 256 tokens page: 122
kept page and box page: 244 of 244
units element: 1528
median tokens element: 17.0
units over 256 tokens element: 9
kept page and box element: 1528 of 1528
units section: 378
median tokens section: 88.5
units over 256 tokens section: 118
kept page and box section: 378 of 378
units table: 54
median tokens table: 888.5
units over 256 tokens table: 51
kept page and box table: 54 of 54
units hybrid: 736
median tokens hybrid: 223.5
units over 256 tokens hybrid: 0
kept page and box hybrid: 736 of 736
kept page and box, all kinds: 2940 of 2940
units match the recording's manifest: 4 of 4 kinds
hybrid chunks with table rows: 79
a table piece: | SEYSARA, Met PDUFA Goal Date* = . SEYSARA, Approved on First Cycle = . SEYSARA, First in Class = .
recorded units matching their hash: 2696 of 2696
pages with elements but no hybrid chunk: 26
```

Building the five kinds for each of the 244 recorded pages shows how many units each kind makes.

| Kind | Units | Median tokens | Over 256 tokens |
| --- | --- | --- | --- |
| Page | 244 | 259.5 | 122 |
| Element | 1528 | 17.0 | 9 |
| Section | 378 | 88.5 | 118 |
| Table | 54 | 888.5 | 51 |
| Hybrid | 736 | 223.5 | 0 |

The sizes differ more than the counts. The table kind has the longest median, and the element kind the shortest.

The chunker's limit holds only the hybrid kind to its size: none of the 736 hybrid chunks is over 256 tokens. The other kinds are not chunked, so the limit does not reach them, and 122 of the page units and 118 of the sections are over it. A unit's kind sets its size. Whether a long unit hurts depends on the model that reads it, and [scoring each unit](#score-each-unit) measures that.

The counts matter as much as the sizes. An index that stores units returns units, so a page cut into many elements is many candidates, each with its own score, and the index holds more results for that page as its kind gets finer.

## Keep provenance to the page {#keep-provenance-to-the-page}

A unit that the reader cannot find on the page is no help in checking an answer. Each unit keeps its document, its page number and its box, the smallest rectangle in the page's own coordinates that holds every item the unit was built from. [Chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/08-check-values-against-the-page.md) uses a box to show a reader where a value sits on the page. Each recorded document holds one page, which Docling numbers 1, so the page number comes from the page ID instead. Page IDs count from 0, as ViDoRe stores them: page 22 is the 23rd page of its PDF.

The same output prints how many units of each kind keep both a page and a box. 2940 of 2940 units keep both. A retriever that returns a unit should also return its page and its box, so the reader can check the value in the place the unit came from, and a unit without them sends the reader to a document with no place to look.

A stronger check compares the text itself. The recording kept a SHA-256 fingerprint of each unit's text, and the example rebuilds the units and hashes them. 2696 of 2696 units hash to the value that the recording kept.

## Score each unit {#score-each-unit}

A unit is scored as a page is in [chapter 11](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/11-retrieve-page-images.md#late-interaction-on-page-images). Its text is encoded as vectors, each query vector finds its best match among them, and the matches add up to the score ([MaxSim](#late-interaction-on-page-images), the same rule as [the Primer's](https://rollingedition.com/concepts/search-and-recommendation/maxsim)). A page's score is the best score of its units, so a page matches a query when one of its units answers it. A page with no unit of a kind has nothing to match, and it scores lowest. For tables that matters: only 52 of the 244 pages have one.

The recording encoded every unit once, with pplx-embed-v2-late-0.6b, the model that [chapter 11](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/11-retrieve-page-images.md#late-interaction-on-page-images) uses, and the queries are the recorded vectors that chapter 11 reads. The encoder reads documents of up to 4096 tokens, and 0 units were longer than that, so none was truncated. The longest section unit has 1718 tokens and still fits.

Example `recall-by-unit` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.1 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.5.5 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdfium2 5.15.2 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2026.12.13:

```python
"""Each unit kind of the research pages is scored against the judged queries by MaxSim, and a page takes the score of its
best unit. The recall and nDCG lines are the means over the judged queries, and each kind's paired difference from page
Markdown is read against its interval: an interval that excludes zero is an established difference."""
import lib  # first: lib fixes the threads and seeds before numpy and Docling load
from lib import SEED, retrieval

ORDER = ["markdown", "element", "section", "table", "hybrid"]  # page Markdown first; ORDER[1:] are the four unit kinds
LABEL = {"markdown": "page Markdown", "element": "element", "section": "section", "table": "table", "hybrid": "hybrid"}
KS = list(range(1, 11))  # the figure draws recall at k for each k from one to ten

page_ids, judged, grades, judged_vectors = retrieval.judged_sample()
manifest = retrieval.manifest()
print("pages:", len(page_ids))
print("queries judged:", len(judged))
print("queries left out, no judgment:", manifest["withheld"]["queries_dropped"])

# Counts for each kind: units recorded, and the pages each kind covers. Page Markdown covers every page.
for kind, (units, covered) in retrieval.unit_counts(ORDER[1:]).items():
    print(f"units, {LABEL[kind]}: {units}")
    print(f"pages covered, {LABEL[kind]}: {covered}")
print(f"pages covered, {LABEL['markdown']}: {len(page_ids)}")

# The encoder's truncation facts, from the pplx-chunks manifest: no unit was longer than the encoder's document length.
print("encoder document length:", manifest["encoder_document_length"])
for kind in ORDER[1:]:
    print(f"longest encoder tokens, {LABEL[kind]}:", manifest["encoder_tokens_longest_by_kind"][kind])
print("units over encoder length:", manifest["units_over_encoder_length"])
assert manifest["units_over_encoder_length"] == 0  # no unit was truncated by the encoder
assert max(manifest["encoder_tokens_longest_by_kind"][k] for k in ORDER[1:]) <= manifest["encoder_document_length"]

# Each kind's page score for each judged query, then recall at five and nDCG at ten per query. A page with no unit of
# the kind is scored minus infinity, so it ranks last. No BM25 scorer is run: lib has no BM25 helper.
per_query, rows = retrieval.metrics_by_kind(ORDER, judged_vectors, page_ids, grades)
for kind in ORDER:
    recall, ndcg = retrieval.kind_means(rows, kind)
    print(f"recall@5, {LABEL[kind]}, mean over {len(judged)} queries: {recall:.3f}")
    print(f"nDCG@10, {LABEL[kind]}, mean over {len(judged)} queries: {ndcg:.3f}")

# Each kind against page Markdown, paired over queries: one difference per query, its bootstrap interval over queries.
for index, name in ((0, "recall@5"), (1, "nDCG@10")):
    for kind in ORDER[1:]:
        mean, low, high = retrieval.paired_gap(rows, kind, index)  # 95% percentile interval, 2,000 resamples, lib.SEED
        established = low > 0 or high < 0
        print(f"{name} gap, {LABEL[kind]}, minus page Markdown: {mean:.3f}")
        print(f"{name} gap, {LABEL[kind]}, 95% interval low: {low:.3f}")
        print(f"{name} gap, {LABEL[kind]}, 95% interval high: {high:.3f}")
        print(f"{name} gap, {LABEL[kind]}: {'established' if established else 'not established'}")
print(f"bootstrap seed: {SEED}")

# Recall at k for each k in the figure, the mean over the judged queries, then three of its values printed.
curves = retrieval.recall_curves(per_query, page_ids, grades, judged, KS)
for kind in ORDER:
    for k in (1, 5, 10):
        print(f"curve, {LABEL[kind]}, k {k}: {curves[kind][k - 1]:.3f}")  # k - 1: KS starts at k = 1, so the curve for k sits at k - 1
retrieval.draw_recall_curves(curves, KS, LABEL)
```

Output:

```text
pages: 244
queries judged: 133
queries left out, no judgment: 33
units, element: 1528
pages covered, element: 225
units, section: 378
pages covered, section: 239
units, table: 54
pages covered, table: 52
units, hybrid: 736
pages covered, hybrid: 213
pages covered, page Markdown: 244
encoder document length: 4096
longest encoder tokens, element: 871
longest encoder tokens, section: 1718
longest encoder tokens, table: 1691
longest encoder tokens, hybrid: 487
units over encoder length: 0
recall@5, page Markdown, mean over 133 queries: 0.642
nDCG@10, page Markdown, mean over 133 queries: 0.643
recall@5, element, mean over 133 queries: 0.585
nDCG@10, element, mean over 133 queries: 0.600
recall@5, section, mean over 133 queries: 0.615
nDCG@10, section, mean over 133 queries: 0.651
recall@5, table, mean over 133 queries: 0.145
nDCG@10, table, mean over 133 queries: 0.169
recall@5, hybrid, mean over 133 queries: 0.624
nDCG@10, hybrid, mean over 133 queries: 0.645
recall@5 gap, element, minus page Markdown: -0.057
recall@5 gap, element, 95% interval low: -0.106
recall@5 gap, element, 95% interval high: -0.010
recall@5 gap, element: established
recall@5 gap, section, minus page Markdown: -0.028
recall@5 gap, section, 95% interval low: -0.058
recall@5 gap, section, 95% interval high: -0.001
recall@5 gap, section: established
recall@5 gap, table, minus page Markdown: -0.498
recall@5 gap, table, 95% interval low: -0.569
recall@5 gap, table, 95% interval high: -0.427
recall@5 gap, table: established
recall@5 gap, hybrid, minus page Markdown: -0.019
recall@5 gap, hybrid, 95% interval low: -0.057
recall@5 gap, hybrid, 95% interval high: 0.015
recall@5 gap, hybrid: not established
nDCG@10 gap, element, minus page Markdown: -0.043
nDCG@10 gap, element, 95% interval low: -0.088
nDCG@10 gap, element, 95% interval high: 0.000
nDCG@10 gap, element: not established
nDCG@10 gap, section, minus page Markdown: 0.008
nDCG@10 gap, section, 95% interval low: -0.016
nDCG@10 gap, section, 95% interval high: 0.034
nDCG@10 gap, section: not established
nDCG@10 gap, table, minus page Markdown: -0.474
nDCG@10 gap, table, 95% interval low: -0.534
nDCG@10 gap, table, 95% interval high: -0.409
nDCG@10 gap, table: established
nDCG@10 gap, hybrid, minus page Markdown: 0.002
nDCG@10 gap, hybrid, 95% interval low: -0.030
nDCG@10 gap, hybrid, 95% interval high: 0.032
nDCG@10 gap, hybrid: not established
bootstrap seed: 0
curve, page Markdown, k 1: 0.295
curve, page Markdown, k 5: 0.642
curve, page Markdown, k 10: 0.751
curve, element, k 1: 0.281
curve, element, k 5: 0.585
curve, element, k 10: 0.703
curve, section, k 1: 0.336
curve, section, k 5: 0.615
curve, section, k 10: 0.737
curve, table, k 1: 0.112
curve, table, k 5: 0.145
curve, table, k 10: 0.172
curve, hybrid, k 1: 0.318
curve, hybrid, k 5: 0.624
curve, hybrid, k 10: 0.732
figure: figures/recall-at-k-by-unit.svg
```

Page Markdown has the highest mean [recall at five](#one-model-two-inputs) among the five kinds, at 0.642. On nDCG at ten, the section and hybrid kinds read above it, at 0.651 and 0.645, against 0.643 for page Markdown. [Against page Markdown](#against-page-markdown) tests whether those gaps hold.

Taking the best unit is itself a choice. A page's score is the single best match among its units, so a query that needs two passages from one page is scored on one of them, while a whole page holds both. Our guess, which the example does not test, is that this is part of why page Markdown scores highest on recall at five.

| Unit kind | Units | Pages covered | Recall at five | nDCG at ten |
| --- | --- | --- | --- | --- |
| Page Markdown | 244 | 244 | 0.642 | 0.643 |
| Element | 1528 | 225 | 0.585 | 0.600 |
| Section | 378 | 239 | 0.615 | 0.651 |
| Table | 54 | 52 | 0.145 | 0.169 |
| Hybrid | 736 | 213 | 0.624 | 0.645 |

HybridChunker makes no chunk from a page that holds only headings and pictures, so 26 pages can't be reached through it.

The two measures answer different questions. [Recall at five](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/11-retrieve-page-images.md#one-model-two-inputs), as chapter 11 defines it, can't reach 1 for a query with more than five relevant pages. nDCG at ten also counts the pages ranked six to ten, and it rewards a relevant page more the higher it sits. nDCG's gain is the judged grade, so a grade-two page counts twice a grade-one page. A kind can therefore lead on one measure and trail on the other. The section kind's mean is below page Markdown's on recall at five and above it on nDCG at ten, and only the first of those gaps is established.

### Against page Markdown {#against-page-markdown}

A mean on its own does not show a difference. The comparison is paired: each query gets one difference, the unit kind's score minus page Markdown's score for that query, and a seeded 95% bootstrap over the queries gives the interval. A difference is established when its interval excludes zero. The element, section and table kinds are established below page Markdown on recall at five, and only the table kind on nDCG at ten. No kind is established above it. Two verdicts sit on the edge: the section interval on recall at five ends a thousandth below zero, and the element interval on nDCG at ten ends at zero, so a slightly different sample of queries could turn either one.

| Kind | Measure | Gap to page Markdown | 95% interval | Established |
| --- | --- | --- | --- | --- |
| Element | Recall at five | -0.057 | -0.106 to -0.010 | established |
| Section | Recall at five | -0.028 | -0.058 to -0.001 | established |
| Table | Recall at five | -0.498 | -0.569 to -0.427 | established |
| Hybrid | Recall at five | -0.019 | -0.057 to 0.015 | not established |
| Element | nDCG at ten | -0.043 | -0.088 to 0.000 | not established |
| Section | nDCG at ten | 0.008 | -0.016 to 0.034 | not established |
| Table | nDCG at ten | -0.474 | -0.534 to -0.409 | established |
| Hybrid | nDCG at ten | 0.002 | -0.030 to 0.032 | not established |

The figure draws recall at k for each k from one to ten, one line per kind. Figure 10.1 Page Markdown is the solid accent line. The table line lies lowest at each value in the table below, and the section line runs close to the Markdown line.

| Kind | k = 1 | k = 5 | k = 10 |
| --- | --- | --- | --- |
| Page Markdown | 0.295 | 0.642 | 0.751 |
| Element | 0.281 | 0.585 | 0.703 |
| Section | 0.336 | 0.615 | 0.737 |
| Table | 0.112 | 0.145 | 0.172 |
| Hybrid | 0.318 | 0.624 | 0.732 |

At k of one, the section and hybrid lines sit above page Markdown; no interval was taken there.

*Figure 10.1. Recall at k, from one to ten, averaged over the judged queries, one line per unit kind.*

![Recall at k for five kinds of unit, one line each: page Markdown and section run close together, and the table line sits lowest](https://rollingedition.ai/books/document-parsing-and-extraction/2026.12.13/figures/recall-at-k-by-unit.svg)

This section scores the units with the late-interaction model alone. BM25 over the same units would be the usual lexical comparison, but this example runs no lexical scorer, so the example does not run it. Nothing on the research desk is tuned on these queries, which means there is no held-out split. The intervals describe the 133 queries here, on the shipped sample, not ViDoRe V3's mix, and a different set of queries may show different gaps.

**Working rule:** Before a unit kind replaces page Markdown in an index, score both on your own judged queries, pair the scores per query, and read the interval. Switch only when the interval excludes zero on the side you want. On this sample, no unit kind's interval excludes zero on the side of beating page Markdown.

## What text loses {#what-text-loses}

Page Markdown keeps a table's columns, because Docling exports tables as Markdown tables, but it loses chart values that never became text. The table kind is the one unit that is a table and nothing else; page and section units hold the same table among other text. Sorting the judged queries by their content tags comes first. A query is a table or chart query when one of its tags is table or chart, and 75 of the 133 queries are tagged that way.

Example `table-queries` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.1 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.5.5 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdfium2 5.15.2 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2026.12.13:

```python
"""Recall at five for each kind of unit, split by the query's content tags: queries tagged table or chart against the rest.
This is descriptive. It prints the counts and the means, and takes no interval, so it names no winner."""
import lib  # first: lib fixes the threads and seeds before numpy and Docling load
from lib import chunks, pages
import numpy

ORDER = ["markdown", "element", "section", "table", "hybrid"]
LABEL = {"markdown": "page Markdown", "element": "element", "section": "section", "table": "table", "hybrid": "hybrid"}

tags = pages.queries()
grades = pages.judgments()
judged = sorted(grades)
queries = pages.vectors("pplx-text", "queries")
page_ids = list(pages.pages())

# A query is a table or chart query when one of its content tags is table or chart; a query can carry several tags.
visual = [q for q in judged if {t.lower() for t in tags[q]["content_type"]} & {"table", "chart"}]
rest = [q for q in judged if q not in visual]
assert len(visual) + len(rest) == len(judged)
print("queries judged:", len(judged))
print("table or chart queries:", len(visual))
print("other queries:", len(rest))

judged_vectors = {q: queries[q] for q in judged}
for kind in ORDER:
    scores = chunks.kind_page_scores(judged_vectors, kind)  # the page's best unit, as recall-by-unit scores it
    recall = {q: pages.ranking_metrics(scores[q], page_ids, grades[q])[0] for q in judged}
    print(f"recall@5, {LABEL[kind]}, table or chart queries: {numpy.mean([recall[q] for q in visual]):.3f}")
    print(f"recall@5, {LABEL[kind]}, other queries: {numpy.mean([recall[q] for q in rest]):.3f}")
```

Output:

```text
queries judged: 133
table or chart queries: 75
other queries: 58
recall@5, page Markdown, table or chart queries: 0.578
recall@5, page Markdown, other queries: 0.725
recall@5, element, table or chart queries: 0.518
recall@5, element, other queries: 0.672
recall@5, section, table or chart queries: 0.588
recall@5, section, other queries: 0.649
recall@5, table, table or chart queries: 0.208
recall@5, table, other queries: 0.063
recall@5, hybrid, table or chart queries: 0.574
recall@5, hybrid, other queries: 0.688
```

The table units score higher on table and chart queries than on the rest. Their recall at five is 0.208 on those queries, against 0.063 on the other 58 queries. Page Markdown still reaches 0.578 on the same table and chart queries, so the table units find fewer of those queries than the whole page does. Even on the queries about tables, they trail the whole page.

The other four kinds score lower on table and chart queries than on the rest, as the table below shows. This comparison is descriptive. Its groups are 75 and 58 queries, and it takes no interval, so it names no winner for these queries. The means suggest that table and chart queries are harder for the text, and that a unit kind built around tables doesn't close that gap on its own. [Chapter 11](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/4cdd2cdf32dd997f8c93bf1eea6625a978034e3e/11-retrieve-page-images.md#one-model-two-inputs) tests the other route, which keeps the page image and so the chart and table layout, against the Markdown of the same page.

The table below gives recall at five on each group of queries.

| Kind | Table or chart queries | Other queries |
| --- | --- | --- |
| Page Markdown | 0.578 | 0.725 |
| Element | 0.518 | 0.672 |
| Section | 0.588 | 0.649 |
| Table | 0.208 | 0.063 |
| Hybrid | 0.574 | 0.688 |

Units are a real option for a retriever. They keep a box and a page, and they fit the encoder. A team that wants units should measure them against the page on its own queries, before the index changes.
