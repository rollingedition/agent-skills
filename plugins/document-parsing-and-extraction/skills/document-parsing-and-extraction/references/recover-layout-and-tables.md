---
title: "Document Parsing and Extraction"
chapter: "Recover a page's layout and tables"
chapter_id: recover-layout-and-tables
book: document-parsing-and-extraction
edition: 2027.01.3
verified: 2027-01-01
edition_code: 1867-0GH4
canonical: https://rollingedition.com/document-parsing-and-extraction/recover-layout-and-tables
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Recover a page's layout and tables,” chapter 6 of Document Parsing and Extraction, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/recover-layout-and-tables. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Recover a page's layout and tables

A pipeline that recovers a page's elements, their reading order and its tables keeps each one with the page and box it came from. This chapter reads the born-digital invoices, each of which has a text layer, and [chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md) showed how far an extractor gets with that layer. Two things remain open. A text extractor returns words, not blocks, so a heading, a footnote and a list come back as one stream with no sign of which block each word belongs to. A line-item table has the same trouble in another form: its rows can come back as one run of words, or cut across columns, so an item's description and its amount end up in different places.

This chapter uses Docling, a pipeline that finds the blocks on a page, names each one, and reads the cells of a table. It shows what that adds to a text extractor, and where it adds nothing. Docling runs here on the desk's invoices and on one report page, and the counts it prints are the ones the text relies on. Scanned pages, which have no text layer, are the subject of [chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md).

## Docling's standard pipeline {#doclings-standard-pipeline}

Docling reads a page in stages, and each stage hands its result to the next. The first stage finds the layout. A layout model is a trained model that finds the blocks on a page, such as headings, paragraphs, tables and footnotes, and gives each one a box and a label. It says what each part of the page is, not what its text says. Here the labels include section header, text, list item, table and footnote. A table-structure model then reads the cells inside each table box. The stages write their result into one object, the [DoclingDocument](#the-docling-document), which the next section describes. This book uses Docling 2.159.2.

Each stage adds a kind of information the stage before it lacked. The text layer gives the words and their positions. The layout model gives the blocks and their labels. The table model gives the cells that the words fall into, and it reads inside the boxes the layout model draws, so the layout step sets which regions get a table reading. The labels matter to the desk as well: a footnote is not a line item, and a section header marks where a part of a document begins.

Docling is an MIT-licensed package for PDF conversion. Its technical report names two models at its core: a layout model trained on DocLayNet, and [TableFormer](#table-structure) for table structure ([Docling technical report](https://arxiv.org/abs/2408.09869)). DocLayNet is a set of 80,863 manually annotated pages. Its paper argues that the layout datasets before it were drawn from scientific articles, which lack the variety of layouts found in other documents, so detectors trained on them degrade on other layouts ([DocLayNet paper](https://arxiv.org/abs/2206.01062)).

The layout model in this book is `docling-project/docling-layout-heron`. Its card gives one license, apache-2.0, at the revision we pin. The table model has its own section below, because its license is less simple.

We name each model so that you can check its license against the card that states it. This chapter makes no claim about either model's accuracy on other documents. Its only scores are the ones the examples print, and each one comes with the sample it was measured on.

Docling can also run OCR on a page with no text layer. Our runs turn OCR off, so a page with no text layer comes back as boxes and labels, with no words. [Chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md) covers OCR itself.

**Working rule:** Before you pin a model, read the license on its card at the revision you pin, and record the license beside the pin. A repository's main branch can list a different license from the revision you pin, as the table section shows.

## The DoclingDocument {#the-docling-document}

A DoclingDocument is the structured form that the open-source library Docling gives a parsed file. It is a tree of elements in reading order, such as headings, paragraphs, tables and pictures, and it records each one's position on the page where that is known. Each element has a label, such as `section_header` or `footnote`, and a place on the page: a page number and a box.

Provenance is the record of where a piece of data or an answer came from and how it was produced: its source, the steps that made it and when. It lets someone check the result or trace a mistake back. In a DoclingDocument it is narrower: an element's page number and box are its provenance. Anything a program takes from an element can point back to the place on the page it came from, which is the property a checked field needs.

Example `convert-one-report-page` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · pydantic 2.14.4 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.3:

```python
"""Docling's standard pipeline turns one shipped report page into labelled elements, each with the page and the box it
came from. The page is an image with no text layer, so the output holds labels and boxes and no words."""
from lib import cases, layout  # first: lib fixes the threads and seeds before Docling loads
import os

PAGE = "annual_report_on_intra-eu_labour_mobility-KE0125029ENN-p022"  # a shipped ViDoRe page, CC-BY-4.0
path = os.path.join(cases.DATA, "research", "images", PAGE + ".jpg")
doc = layout.convert(path, max_pages=1)  # an image is one page; the limit refuses a longer input

items = [item for item, _ in doc.iterate_items()]  # every element, empty clusters included
print("page:", PAGE)
print("pages converted:", len(doc.pages))
print("elements:", len(items))
print("elements with a page and a box:", sum(1 for i in items if i.prov and i.prov[0].page_no == 1), "of", len(items))
for label, count in layout.label_counts(doc):
    print(f"label {label}: {count}")
```

Output:

```text
page: annual_report_on_intra-eu_labour_mobility-KE0125029ENN-p022
pages converted: 1
elements: 14
elements with a page and a box: 14 of 14
label footnote: 2
label list_item: 6
label section_header: 5
label text: 1
```

This example converts one page of an annual report from ViDoRe, a set of document pages used for retrieval. The page is an image with no text layer, so the example reads only the labels and boxes. We chose an image page on purpose: with no words on it, nothing the run prints can be mistaken for text the converter read. The example prints the page, the element count, how many elements carry a page and a box, and how many elements each label has. Each printed line answers one question, and the prose uses each for a different claim.

One converted page is all this run takes. The converter takes a page limit, and a file over that limit is refused with a conversion error, so a longer input is never read in part by accident. A page range converts part of a long file instead. A reader who converts a whole document should set its page limit and its file size limit first.

The converter keeps empty clusters for a page image, so an element with no text still appears with its label and its box. That matters on this page, which has no words to read. The code reads each element's first provenance entry for its page and box. The layout model's boxes are in the page's own units, with the origin at the bottom left, so a program that draws or crops with these boxes flips each one to the top left and scales it by the image's pixels per unit.

Keep the example's output in view while you read this: every element the layout model found has a label, a page and a box, even on a page with no text to read. The model found 14 elements on the page, and 14 of 14 carry a page and a box. By label, there are 2 footnotes, 6 list items, 5 section headers and 1 text block.

A Docling JSON export carries the source file's name and a binary hash. The library's `export_clean` removes both, so the export holds only the elements. A reader who keeps an export should use the same helper before storing it in a shared place.

**Working rule:** Keep each element's page and box with the text you take from it. A value without them can't be traced to a place on the page, and [chapter 10](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/10-chunk-parsed-documents.md#keep-provenance-to-the-page) uses the page number to cite each chunk.

## Where layout helps {#where-layout-helps}

Layout earns its place only when it changes a check the desk runs. Labels and boxes let a later step narrow its work to parts of the page, such as the blocks that are headings, and keep each block's page with it. Whether that changes the answer on the desk's invoices is an empirical question. The second example runs the four unit tests from [chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#unit-tests-for-parsed-pages) on Docling's Markdown and on pypdf's text. It draws a sample of the born-digital dev invoices with seed 0 and stops at a page budget of 11 pages, so the table section reads the same eight invoices.

Example `layout-unit-tests` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.3:

```python
"""Chapter 4's four unit tests, run on Docling's Markdown and on pypdf's text for a seeded sample of born-digital dev
invoices. The point rests on the paired lines and the marker lines: the two extractors pass the same three document
tests on the same documents, and the absence test is read one planted marker kind at a time."""
from lib import SEED, cases, layout, pdfs  # first: lib fixes the threads and seeds before Docling loads

PAGE_BUDGET = 11  # about 6.5 s a page at 2 threads, quiet: 11 pages fit the 90 s aim with margin
sample, pages, total = layout.sample(PAGE_BUDGET)

results = {"docling": [], "pypdf": []}
kept = {name: [0] * len(layout.MARKERS) for name in results}  # documents where each marker kind survives
for d in sample:
    truth = cases.truth_fields(d)
    texts = {"docling": layout.recorded(d["id"]).export_to_markdown(),  # the recorded conversion, not a live one
             "pypdf": "\n".join(pdfs.extract_page("pypdf", d["pdf_path"], i) for i in range(d["pages"]))}
    for name, text in texts.items():
        results[name].append(layout.unit_tests(text, truth))
        for k, marker in enumerate(layout.MARKERS):
            kept[name][k] += marker in text

print("sample seed:", SEED)
print("page budget:", PAGE_BUDGET)
print("documents in the sample:", len(sample), "of", total)
print("pages in the sample:", pages)
print("sampled documents:", " ".join(d["id"] for d in sample))
print("documents holding a marker, pypdf text:", sum(not r["absence"] for r in results["pypdf"]), "of", len(sample))
for name, res in results.items():
    for kind in ("presence", "reading order", "absence"):
        print(f"{name} {kind}: {sum(r[kind] for r in res)} of {len(res)} documents")
    print(f"{name} table rows: {sum(r['rows'] for r in res)} of {sum(r['items'] for r in res)} line items")
    for k in range(len(layout.MARKERS)):
        print(f"{name} keeps marker kind {k + 1}: {kept[name][k]} of {len(res)} documents")
pairs = list(zip(results["docling"], results["pypdf"]))
for kind in ("presence", "reading order", "absence"):
    only_docling = sum(a[kind] and not b[kind] for a, b in pairs)
    only_pypdf = sum(b[kind] and not a[kind] for a, b in pairs)
    print(f"{kind}, paired: right only in Docling {only_docling}, right only in pypdf {only_pypdf}")
```

Output:

```text
sample seed: 0
page budget: 11
documents in the sample: 8 of 20
pages in the sample: 11
sampled documents: inv-dev-0010 inv-dev-0012 inv-dev-0013 inv-dev-0015 inv-dev-0035 inv-dev-0040 inv-dev-0051 inv-dev-0059
documents holding a marker, pypdf text: 5 of 8
docling presence: 8 of 8 documents
docling reading order: 8 of 8 documents
docling absence: 3 of 8 documents
docling table rows: 163 of 163 line items
docling keeps marker kind 1: 5 of 8 documents
docling keeps marker kind 2: 5 of 8 documents
docling keeps marker kind 3: 0 of 8 documents
docling keeps marker kind 4: 5 of 8 documents
pypdf presence: 8 of 8 documents
pypdf reading order: 8 of 8 documents
pypdf absence: 3 of 8 documents
pypdf table rows: 163 of 163 line items
pypdf keeps marker kind 1: 5 of 8 documents
pypdf keeps marker kind 2: 5 of 8 documents
pypdf keeps marker kind 3: 5 of 8 documents
pypdf keeps marker kind 4: 5 of 8 documents
presence, paired: right only in Docling 0, right only in pypdf 0
reading order, paired: right only in Docling 0, right only in pypdf 0
absence, paired: right only in Docling 0, right only in pypdf 0
```

Docling's conversions for these tests come from a recording made at the book's pins, because the layout and table models' output differs between CPUs at the same pins: the release's AMD machine found 7 elements on a page where this book's machine found 9, as [chapter 12](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/12-keep-the-pipeline-right.md#diff-a-parsers-versions) explains. To convert live, run `python recordings/group_a_docling_current.py` first; it writes the recording the example reads. The four tests are presence, reading order, absence and table rows, as chapter 4 defines them. The new part is the sample's size and the marker lines: each planted marker kind is counted on its own. Reading order here checks that each line item's description follows the one before it. It doesn't check totals, so a total printed before its items passes this test. Reading order is a separate problem from recognition, as [chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md#character-error-rate) shows.

The sample holds 8 of 20 documents and 11 pages. Docling's Markdown and pypdf's text pass the same tests on every document. Presence passes on 8 of 8 documents with Docling and on 8 of 8 documents with pypdf. Reading order passes on 8 of 8 documents with Docling and on 8 of 8 documents with pypdf. Table rows pass on 163 of 163 line items with Docling and on 163 of 163 line items with pypdf.

The paired lines count the documents that one extractor passes and the other fails. For presence, right only in Docling 0, right only in pypdf 0; for reading order, right only in Docling 0, right only in pypdf 0; for absence, right only in Docling 0, right only in pypdf 0. The two extractors agree on every document, so layout changes none of the three document tests on this sample.

The absence test is where both extractors fail on the same documents, and the marker counts show which kinds each one keeps. It passes on 3 of 8 documents with Docling and on 3 of 8 documents with pypdf, and pypdf's text holds a planted marker in 5 of 8. One absence test fails on any marker, so it can't say which kind of hidden text a parser drops. The run therefore counts each kind on its own. Docling keeps marker kind 1 in 5 of 8 documents, kind 2 in 5 of 8 documents, kind 3 in 0 of 8 documents and kind 4 in 5 of 8 documents. Pypdf keeps kind 3 in 5 of 8 documents, as it keeps the others. Kind 3 is the marker that sits off the page: Docling's Markdown drops that text, as [chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md) found for docling-parse, and keeps the other three kinds. Layout doesn't remove hidden text either: a box says where text sits on the page, not whether a reader can see it. [Chapter 4's hidden text section](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#hidden-text) lists the planted cases.

The zeros are a result for this sample ([intervals over documents](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents) says how far one goes). The four tests check named strings and their order, so a pass says that a value is in the text, not where it sits. The sampled document IDs are printed, so you can find each one in the dev set and open it.

So where does layout help on the desk's invoices? Not on these four tests. Its gain is the structure that the table section needs, because a row of line items is a table, and a table is more than its words. The four tests also leave out whether the layout model drew a box where the table is, or whether the table's cells are right. The next section measures the cells directly.

**Working rule:** Run the same unit tests on any parser before you choose it, and read the absence test one marker kind at a time. A parser that passes the other three can still keep the planted text, and a parser that drops one kind can pass the test on a sample that holds no marker of that kind.

## Table structure {#table-structure}

A line item is a row of the desk's table, and its description, quantity, unit price and amount belong together. The desk needs each amount on the row of its description, so that a check can compare the two. A table model reads the cells of that table, so that a row can come back whole even when no lines are drawn between its columns. A text strategy infers columns from how words line up, so its column boundaries can fall inside a word.

TableFormer is a model that recovers the structure of a table from its picture: where the rows, columns, headers and merged cells are. The open-source parser Docling uses it to read the tables in PDFs. We use TableFormer's accurate variant, which predicts each table's cells from the table's image. Docling then fills those cells with the words of the text layer that fall in them. Docling runs TableFormer on each table box the layout model found. The TableFormer paper describes the problem as identifying a table's structure from its image, including headers, multiline rows and missing entries ([TableFormer paper](https://arxiv.org/abs/2203.01017)).

TableFormer's weights are in `docling-project/docling-models`, at revision `fc0f2d45e2218ea24bce5045f58a389aed16dc23`. That revision's card gives one license, cdla-permissive-2.0, which is the Community Data License Agreement – Permissive, Version 2.0 (CDLA-Permissive-2.0). The card's main branch also lists apache-2.0 beside it. We pin the older revision, so we state CDLA-Permissive-2.0 alone. We don't restate the agreement's terms.

The table example scores cells, not rows. The field's standard structure metric is TEDS, which scores the positions of cells and is the one the TableFormer card reports. This example doesn't compute it. Its measure is a bag of cell texts. Each output cell's text and each truth value's text are reduced to lower case with case, spaces and punctuation removed, so `2.704.000` and `2704000` are the same cell. Cells that match are then counted one-to-one, whatever row or column they sit in. Precision is the matched share of the output's cells, recall is the matched share of the truth's cells, and cell F1 is their harmonic mean. Output that matches nothing counts against precision, so Docling's header cells count against it. Because the measure is a bag of cell texts, it can't say whether a value sits in the right row. The row claim rests on the table-rows test in the previous section, where both extractors pass.

Each invoice's truth holds four values per line item: the description, the quantity, the unit price and the amount. A cell counts as matched when it matches one of those values by the rules above. Chapter 4 showed the text strategy cutting descriptions across cells. Each cut adds an output cell that matches nothing, which the precision term counts, and a cut description stops matching its truth cell, which the recall term counts.

Example `table-structure-invoices` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · pydantic 2.14.4 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.3:

```python
"""Cell F1 on the line-item tables of a seeded sample of born-digital dev invoices: Docling's TableFormer (accurate)
against pdfplumber's text strategy, chapter 4's table method. Docling reads the recording docling-current, since its
layout model's output differs between CPUs at the same pins. The figure draws inv-dev-0059, where Docling's layout model
found no table, as paths only."""
from lib import SEED, cases, layout, metrics, stats  # first: lib fixes the threads and seeds before Docling loads
from lib.figures import save
from collections import Counter

PAGE_BUDGET = 11  # TableFormer at 2 threads, quiet: about 6.5 s a page, so 11 pages fit 120 s with margin
sample, pages, total = layout.sample(PAGE_BUDGET)

# The recorded conversions: the same scores on every CPU, since the recording is the one the layout model wrote.
tally, diffs, tables, no_table, higher, converted = layout.score_tables_recorded(sample)

sums = {k: [sum(x[i] for x in v) for i in range(3)] for k, v in tally.items() if k != "truth"}
print("sample seed:", SEED)
print("page budget:", PAGE_BUDGET)
print("pages in the sample:", pages)
print("documents in the sample:", len(sample), "of", total)
print("sampled documents:", " ".join(d["id"] for d in sample))
print("tables found by Docling:", tables)
print("invoices where Docling found no table:", no_table, "of", len(sample))
print("invoices where Docling's cell F1 is higher:", higher, "of", len(sample))
print("cells in the truth:", sum(tally["truth"]))
for name, label in (("docling", "Docling TableFormer"), ("plumber", "pdfplumber text strategy")):
    m, out, _ = sums[name]
    print(f"{label}, cells output: {out}")
    print(f"{label}, cells matched: {m}")
    print(f"{label}, cell F1: {metrics.cell_f1(*sums[name]):.3f}")
mean, low, high = stats.bootstrap_interval(diffs)
print(f"paired difference in document cell F1, Docling minus pdfplumber: {mean:.3f}")
print(f"95% interval low: {low:.3f}")
print(f"95% interval high: {high:.3f}")
print("established difference:", "yes" if low > 0 or high < 0 else "no")

fd = next(d for d in sample if d["id"] == "inv-dev-0059")  # one page, where Docling's layout model found no table
fig, hits, boxes = layout.missed_table_figure(fd, converted)
print("figure invoice:", fd["id"])
print("figure truth words in the region:", hits)
print("figure tables found by Docling:", len(converted[fd["id"]].tables))
print("figure boxes drawn:", len(boxes))
for label, count in sorted(Counter(i.label.value for i in boxes).items()):
    print(f"figure label {label}:", count)
save(fig, "invoice-page-tables")
```

Output:

```text
sample seed: 0
page budget: 11
pages in the sample: 11
documents in the sample: 8 of 20
sampled documents: inv-dev-0010 inv-dev-0012 inv-dev-0013 inv-dev-0015 inv-dev-0035 inv-dev-0040 inv-dev-0051 inv-dev-0059
tables found by Docling: 8
invoices where Docling found no table: 2 of 8
invoices where Docling's cell F1 is higher: 6 of 8
cells in the truth: 652
Docling TableFormer, cells output: 492
Docling TableFormer, cells matched: 460
Docling TableFormer, cell F1: 0.804
pdfplumber text strategy, cells output: 1453
pdfplumber text strategy, cells matched: 352
pdfplumber text strategy, cell F1: 0.334
paired difference in document cell F1, Docling minus pdfplumber: 0.428
95% interval low: 0.092
95% interval high: 0.677
established difference: yes
figure invoice: inv-dev-0059
figure truth words in the region: 24
figure tables found by Docling: 0
figure boxes drawn: 6
figure label section_header: 3
figure label text: 3
figure: figures/invoice-page-tables.svg
```

Like the unit tests, this example reads the recorded conversions, for the same reason, and `python recordings/group_a_docling_current.py` converts them live. The sample is the same eight invoices as the unit tests, fixed by seed 0 under a page budget of 11 pages, so no invoice is picked for its result. The run scores each invoice's line-item cells twice: once with TableFormer's cells, and once with pdfplumber's text strategy, the method [chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#tables-from-positioned-words) measured. The sample holds 8 of 20 documents and 11 pages. Docling found 8 tables in them, and the truth holds 652 cells.

The table result has two parts, and the first is where the losses come from. Docling's layout model drew no table box on 2 of 8 invoices, so TableFormer never ran on them, and both get a cell F1 of zero. Where it found a table, TableFormer matched every truth cell, and its extra output cells are the header cells of each table. The losses are table detection, not cell reading. The figure shows one of the two invoices. On inv-dev-0059 the line items sit inside `text` boxes with no `table` box, so the dotted region over them has no table box to match. The dotted region is drawn from the words of the truth table, found on the page. Figure 6.1 draws that page with paths only, and no page image.

*Figure 6.1. The missed table on one invoice page.*

![Outline drawing of one invoice page: solid boxes for section headers and dashed boxes for text, with a dotted region over the line items where no table box is drawn](https://rollingedition.ai/books/document-parsing-and-extraction/2027.01.3/figures/invoice-page-tables.svg)

The figure's counts are printed by the example: the page has 6 boxes, 3 section headers and 3 text blocks, none of them a table, and 24 words of the truth table fall in the dotted region.

TableFormer's cell F1 is 0.804, from 492 output cells, of which 460 match the truth. The text strategy's F1 is 0.334. The two counts show why a method with more output cells can still score lower. The text strategy emits 1453 cells for a truth of 652, and matches only 352 of them. Its precision is low, and its recall is low too, because cut descriptions stop matching their truth cells. Both costs show in the F1. The pages and the scoring are the same under both methods, so the difference comes from the table method.

The comparison that matters for the desk is against chapter 4's recommendation. [Chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#tables-from-positioned-words) set the text strategy aside and recommends pypdf's text lines for these invoices. Those lines keep 163 of 163 line items of the line items, with each description and amount on one row, and Docling's Markdown keeps the same, including the invoices where its layout model found no table. TableFormer's gain over the text strategy is therefore a gain over a method the desk had already dropped.

We compare the two methods invoice by invoice, because a comparison of two averages can hide how far the methods differ on some invoices. Each invoice's difference between the two methods is taken first and then averaged. The mean difference, Docling minus pdfplumber, is 0.428. The bootstrap interval is 95% and comes from 2,000 resamples of the eight paired differences, with seed 0. It runs from 0.092 to 0.677, so it excludes zero, and the example's check for an established difference reads yes. The printed F1s pool cells across the sample, so their difference doesn't equal the mean of the paired differences. [Chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents) explains why an interval this wide is what eight documents give, and [chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar) explains the paired comparison.

How far a sample this size goes is set out in [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents).

**Working rule:** Score each table method on the same documents, and report the paired difference with its interval, not each method's score alone. On born-digital invoices like these, keep chapter 4's pypdf lines for line items. Reach for Docling with TableFormer when you need each cell with its page and box, or when items span lines or columns, which we did not measure here, so that case is our judgement. Count per document whether Docling found a table, and fall back to text lines on any document where it didn't.

## Pin and run offline {#pin-and-run-offline}

Each run in this chapter that converts live runs Docling offline, from pinned revisions, with remote services off. We pin three things: the Docling version, 2.159.2; the TableFormer revision; and the Heron layout model's revision. The models file holds each model file's hash. The runtime build fetches the files once and checks each one against its hash, from `models.toml`. The examples then read the files offline, and a run makes no call to the Hub. The library's artifacts folder holds a link to each model repository under the name Docling loads from, and each link points at its pinned snapshot.

The library repoints a link when a pin moves, and rebuilds it when a cache eviction has left it dangling, so a run never loads a stale snapshot silently. Check that each link points at the pinned snapshot before you trust a run. The library builds the converter once and reuses it, so a run loads the models once, however many documents it converts. Each example is also held to a time limit, which is why the examples take page budgets rather than every page of the sample.

The converter is also set so that remote services and external plugins are disabled, so a conversion doesn't reach a service or load a plugin from outside the library. [Chapter 12](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/12-keep-the-pipeline-right.md) sets the limits that protect a pipeline from an [untrusted file](#limit-untrusted-files), and covers the file size, page count and time limits that Docling's own options provide.

A reader who reruns the examples with the same pins gets the same printed lines. A rerun that changes any printed line, such as a count or a cell total, means the pin or the machine has changed, and the reader checks the change against the pin before trusting the new value.

The later chapters use the same DoclingDocument and the same pins. [Chapter 10](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/10-chunk-parsed-documents.md#keep-provenance-to-the-page) reads the provenance from each element to cite a chunk's page, and [chapter 12](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/12-keep-the-pipeline-right.md#diff-a-parsers-versions) reruns checks like these when a library or a model changes.

**Working rule:** Before the first run, pin the library version and each model revision, turn remote services off, and check each model file against its hash. A change to any of them is a change to the output, so we rerun the examples when a pin moves.
