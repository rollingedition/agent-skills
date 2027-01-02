---
title: "Document Parsing and Extraction"
chapter: "Read what a born-digital PDF holds"
chapter_id: read-born-digital-pdf
book: document-parsing-and-extraction
edition: 2027.01.3
verified: 2027-01-01
edition_code: 1867-0GH4
canonical: https://rollingedition.com/document-parsing-and-extraction/read-born-digital-pdf
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Read what a born-digital PDF holds,” chapter 4 of Document Parsing and Extraction, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/read-born-digital-pdf. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Read what a born-digital PDF holds

Reading a born-digital PDF takes three steps: sort an inbox into the files whose text you can trust, read a page's text with an extractor, and test the parsed page with checks that fail when the text is wrong. [Chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#the-rough-pipeline) says that the rough pipeline "trusts a born-digital PDF's text layer without looking at it." This chapter looks.

The problem is the finance desk's inbox. Suppliers send invoices as PDFs, and some of those files were made by a word processor, while others were printed, scanned and saved again. A pipeline that reads them all the same way returns text for the first kind and nothing for the second. For the first kind it can also return text that the page never showed. Two questions follow: which files have a text layer worth reading, and whether that text layer says what the page says.

A scanned invoice sent through a text extractor comes back empty, and an empty reply can pass as a blank document if nothing checks it.

Every number here is printed by an example in this chapter, and the examples run on the [dev](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#what-this-chapter-decided) invoices. The rules are tuned on them, so read each count as [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents) reads a small sample.

## What a PDF holds {#what-a-pdf-holds}

A PDF file is a set of pages, and each page has a content stream. A content stream is the list of instructions in a PDF file that draws a page, placing text, shapes and images at set positions. It records where text goes, not which words or paragraphs it forms, so a program reading it has to work those out. The instructions are called operators. Text is stored as runs of glyphs, each drawn at a position with a font, and an extractor rebuilds the words by reading those positions and the font's map from glyphs back to characters. That map comes from the font: from its ToUnicode entry when the font has one, and otherwise from its encoding, such as the standard WinAnsi encoding the dev invoices' Helvetica uses. When the map is missing or wrong, the same glyphs come out as different characters, or as nothing at all.

The format is specified in ISO 32000-2 (PDF 2.0). This chapter does not cite its clauses. The structure described here comes from the documentation of the libraries the examples use, and from what the examples print.

Four extractors appear in this chapter, and each reads the same page in its own way. pypdf is the first. Its documentation's example comment says that layout mode is meant to "extract text in a fixed width format that closely adheres to the rendered layout in the source pdf" ([pypdf documentation, "Extract text"](https://pypdf.readthedocs.io/en/stable/user/extract-text.html)). pdfplumber is built on pdfminer.six ([pdfplumber README](https://github.com/jsvine/pdfplumber)), and it keeps each character with its position, font size and fill color. The [hidden-text census](#hidden-text) depends on those attributes. The other two are pypdfium2 and playa-pdf. The pins are 7.4.2, 0.11.11, 5.16.1 and 1.1.0, and the licenses are these: pypdf is BSD-3-Clause. pdfplumber is MIT, and so is pdfminer.six, which it builds on. pypdfium2 is BSD-3-Clause and Apache-2.0, and its wheel bundles a PDFium binary that carries its own licenses. playa-pdf is MIT.

PyMuPDF, another common extractor, is offered under AGPL or a commercial license, and this chapter does not use it ([PyMuPDF features comparison](https://pymupdf.readthedocs.io/en/latest/about.html)).

## Triage the inbox {#triage-the-inbox}

Before a PDF is read, it is sorted. A born-digital document is one that was created on a computer, such as a PDF exported from a word processor, and not scanned or photographed from paper. It usually holds its text as characters, which a program can read directly without [optical character recognition (OCR)](#detect-rotate-recognize). In a PDF, the signs are a text layer and no large image over it.

A scanned document is a file of page pictures made by a scanner, so its words are shapes in an image and not characters that a program can read. Unless the file also has a text layer, text recognition has to turn them into characters first. In a PDF, the sign is a page image with no text layer. A photographed document is also a page image, made from a photograph of paper. A fourth case is a scan that someone has run through OCR and given a text layer. We call that a scan with an OCR layer. Its text layer is real text, but an OCR engine wrote it, so it carries the engine's errors.

Triage, in document processing, is a first check that sorts incoming files by how each should be handled, such as separating PDFs that already hold text from scans that need text recognition. Each file then goes to a method that suits it. Here it sorts each document as born-digital or scanned, from two things it reads on each page with pdfplumber: the number of text characters on the page, and the share of the page the largest image covers. It also looks for text drawn in render mode 3, the mode for invisible text, by reading the content stream's operators with pypdf.

The rule is then short, and the code applies it in this order. Invisible text on a page that also has text makes a scan with an OCR layer, so that clause wins when two clauses apply. A document is born-digital when every page has text and no image covers half of any page. A document is an image only when none of its pages has text. Any other document is unclear and goes to a person. Scanned and photographed pages share one verdict, because neither has a text layer, so both go to the same reader. In a scan, invisible text is an OCR layer, but in a born-digital file it is hidden text, which the [hidden text](#hidden-text) section covers.

Example `triage-inbox` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · pypdf 7.4.2), passing in Edition 2027.01.3:

```python
"""Triage sorts each dev invoice from measurements of its pages, before an extractor or an OCR engine is chosen: text
characters, the share of the page the largest image covers, and invisible text. The point rests on the verdicts: every
born-digital document is triaged born-digital, and no scanned or photographed page has a text layer."""
from collections import Counter
from lib import cases, pdfs  # first: lib fixes the threads and seeds before any reader loads
from lib.figures import ACCENT, INK, MUTED, new_figure, save

docs = cases.load_invoices("dev")
totals = Counter(d["class"] for d in docs)
verdicts, points = Counter(), []
for doc in docs:
    rows = pdfs.triage_page(doc)
    verdicts[(doc["class"], pdfs.triage_verdict(rows))] += 1
    points += rows
print("dev invoices:", len(docs))
print("pages:", len(points))
for (cls, v), n in sorted(verdicts.items()):
    print(f"{cls} documents triaged {v}: {n} of {totals[cls]}")
for cls in ("born-digital", "scanned", "photo"):
    pts = [p for p in points if p[0] == cls]
    print(f"{cls} pages with text: {sum(p[1] > 0 for p in pts)} of {len(pts)}")
imaged = [p[2] for p in points if p[0] != "born-digital"]
born = [p[2] for p in points if p[0] == "born-digital"]
print(f"lowest image share on scanned or photographed pages: {round(100 * min(imaged))}%")
print(f"highest image share on born-digital pages: {round(100 * max(born))}%")

# One mark per page, by the generator's class; symlog keeps the zero-character pages on the axis
fig, ax = new_figure()
for cls, name, color, marker in (("born-digital", "born-digital", ACCENT, "o"), ("scanned", "scanned", MUTED, "s"),
                                 ("photo", "photographed", INK, "^")):
    pts = [p for p in points if p[0] == cls]
    ax.scatter([p[1] for p in pts], [p[2] for p in pts], color=color, marker=marker, alpha=0.6, label=name)
ax.axhline(0.5, linestyle="--", color=MUTED, linewidth=1)  # the half-page threshold of the rule
ax.set_xscale("symlog", linthresh=1)
ax.set_xlabel("text characters on the page")
ax.set_ylabel("share of the page the largest image covers")
ax.legend()
save(fig, "triage")
assert verdicts[("born-digital", "born-digital")] == totals["born-digital"], "a born-digital document was not triaged so"
```

Output:

```text
dev invoices: 60
pages: 78
born-digital documents triaged born-digital: 20 of 20
photo documents triaged image only: 20 of 20
scanned documents triaged image only: 20 of 20
born-digital pages with text: 26 of 26
scanned pages with text: 0 of 26
photo pages with text: 0 of 26
lowest image share on scanned or photographed pages: 97%
highest image share on born-digital pages: 1%
figure: figures/triage.svg
```

Triage runs on the dev invoices: 60 documents on 78 pages. Each was generated with its class recorded, so we can check the sorting against it:

- born-digital documents triaged born-digital: 20 of 20
- photo documents triaged image only: 20 of 20
- scanned documents triaged image only: 20 of 20

Triage puts every dev invoice in the verdict its class predicts. Every born-digital page carries text: 26 of 26. No scanned page does (0 of 26), and no photographed page does (0 of 26).

Figure 4.1 draws the measurements behind those verdicts, one mark per page. The dashed line is the half-page threshold of the rule. Every scanned and photographed page covers at least 97% of its page with an image, and every born-digital page covers no more than 1%, so the threshold falls in a wide gap. The born-digital marks sit away from zero on the text axis, and the scanned and photographed marks sit on zero, because those pages have no text.

*Figure 4.1. Triage measurements for each dev invoice page.*

![One mark per dev invoice page: text characters on the page against the share of the page the largest image covers, with a dashed line at half the page](https://rollingedition.ai/books/document-parsing-and-extraction/2027.01.3/figures/triage.svg)

**Working rule:** Triage comes before any trust in a text layer. A born-digital document is read through its text layer, because that is what the document holds. Any other document has no text layer we trust as the page's text. An image-only document goes to an OCR engine, as [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#the-rough-pipeline) does for receipts, and an unclear one goes to a person. [Chapter 9](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/09-choose-a-route.md#route-with-triage) uses this sort to choose a route. The half-page threshold depends on the pages, so a project with pages that carry large logos should check its own pages before it takes the threshold over. No dev invoice is a scan with an OCR layer, so these examples do not test that branch.

## Reading order and ligatures {#reading-order-and-ligatures}

Once a document is born-digital, its text is read, and the extractors' outputs have to be compared before we can say which one to use. The first comparison reads the same page with all four extractors.

Example `four-extractors-one-page` (Python 3.13.16 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · playa-pdf 1.1.0 · pypdf 7.4.2 · pypdfium2 5.16.1), passing in Edition 2027.01.3:

```python
"""Four extractors read the same page of one born-digital dev invoice, with no OCR. The point rests on the invoice
number: each extractor finds it on page 1, and after folding their words can be compared with pypdf's, so the words
each one misses can be named."""
import re
import unicodedata
from collections import Counter
from lib import cases, pdfs  # first: lib fixes the threads and seeds before any extractor loads

doc = cases.load_invoices("dev", cls="born-digital")[0]  # inv-dev-0003, page 1
number = cases.truth_fields(doc)["invoice_number"]        # the invoice number as the truth prints it
print("invoice:", doc["id"])
texts = {}
for name in pdfs.EXTRACTORS:
    text = pdfs.extract_page(name, doc["pdf_path"], 0).replace("\r\n", "\n")  # page index 0 is page 1
    texts[name] = text
    lines = text.split("\n")
    print(f"{name} characters: {len(text)}")
    print(f"{name} lines holding the invoice number: {sum(number in line for line in lines)}")

# Fold each text with NFKC and compare its words with pypdf's
folded = {name: unicodedata.normalize("NFKC", text).split() for name, text in texts.items()}
for name in pdfs.EXTRACTORS:
    shared = sum((Counter(folded["pypdf"]) & Counter(folded[name])).values())
    print(f"{name} words: {len(folded[name])}")
    print(f"{name} words shared with pypdf after NFKC: {shared} of {len(folded['pypdf'])}")
    if name != "pypdf":
        missed = sorted((Counter(folded["pypdf"]) - Counter(folded[name])).elements())
        print(f"{name} misses of pypdf's words after NFKC: {re.sub(r'HIDDEN-[0-9]+', 'MARKER', ' '.join(missed))}")

# The prose relies on every extractor finding the number on page 1
assert all(number in text for text in texts.values()), "an extractor did not find the invoice number"
```

Output:

```text
invoice: inv-dev-0003
pypdf characters: 1997
pypdf lines holding the invoice number: 1
pdfplumber characters: 2000
pdfplumber lines holding the invoice number: 1
pypdfium2 characters: 2000
pypdfium2 lines holding the invoice number: 1
playa characters: 1996
playa lines holding the invoice number: 1
pypdf words: 327
pypdf words shared with pypdf after NFKC: 327 of 327
pdfplumber words: 330
pdfplumber words shared with pypdf after NFKC: 324 of 327
pdfplumber misses of pypdf's words after NFKC: 2Continued MARKERMARKER INVOICEDermaga
pypdfium2 words: 330
pypdfium2 words shared with pypdf after NFKC: 324 of 327
pypdfium2 misses of pypdf's words after NFKC: 2Continued MARKERMARKER INVOICEDermaga
playa words: 326
playa words shared with pypdf after NFKC: 323 of 327
playa misses of pypdf's words after NFKC: Description MARKERMARKER MARKER MARKER
```

On page 1 of `inv-dev-0003`, the invoice that [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#read-an-invoice-text-layer) reads correctly, every extractor finds the invoice number on a line of its own. The texts still differ in length, from 1996 characters for playa-pdf to 2000 for pdfplumber and pypdfium2. Character counts alone do not compare the texts.

The comparison uses words instead, and each text is folded with NFKC first. NFKC is a Unicode normalization form that replaces variant forms of characters, such as a ligature stored as one symbol, with the plain characters they stand for. Two texts that differ only in such forms then compare as equal. Unicode calls those variants compatibility characters. The words that each extractor shares with pypdf are then counted. pypdf reads 327 words on the page, and the others share most of them:

- pdfplumber shares 324 of 327 words with pypdf
- pypdfium2 shares 324 of 327 words with pypdf
- playa-pdf shares 323 of 327 words with pypdf

The words that do not match are not missing text. pdfplumber and pypdfium2 each have 330 words, against pypdf's 327, and the three words they miss are runs that pypdf keeps as one word: `2Continued`, `INVOICEDermaga`, and a run of two hidden-text markers, printed with the markers masked. The difference is in the spaces between words, which folding does not touch. playa-pdf's misses are printed the same way.

The ligature question has a point that the extractors settle differently. The pypdf documentation poses it for a ligature: "Should that be parsed as the Unicode symbol 'ﬀ' or as two ASCII symbols 'ff'?" ([pypdf documentation, "Extract text"](https://pypdf.readthedocs.io/en/stable/user/extract-text.html)). On our probe, pypdf keeps the ligature character U+FB03, while pdfplumber and pypdfium2 give `ffi`. playa-pdf was not probed. The dev invoices have no ligature to test this on, because the generator draws in Helvetica with the standard WinAnsi encoding, which has no ligature characters. NFKC folding maps U+FB03 to `ffi`, so the word comparison does not depend on which form an extractor returns.

Reading order is a separate question. An invoice's line items must stay in the order the page shows them. A line item that appears before the one above it can still carry the right amount, and a reader who checks the total by eye will not see the swap. The [unit tests](#unit-tests-for-parsed-pages) check the order on every born-digital dev invoice, and the reading-order test passes on 20 of 20 documents.

For the rest of the chapter, the default extractor is pypdf, and the unit tests read its text. Its trade-off is the one above: it keeps a ligature as a single character, so its text needs folding before it is compared, and its words sometimes run together where the others put a space.

## Tables from positioned words {#tables-from-positioned-words}

A line-item table is the hardest part of an invoice for an extractor that reads positioned words. Text on a page is placed by coordinates, while a table is a grid of cells that a reader works out from drawn lines, or from how the words line up. pdfplumber offers two strategies for each direction, and they assume different things. The `lines` strategy takes drawn lines as cell borders. The `text` strategy infers lines from how words align ([pdfplumber README](https://github.com/jsvine/pdfplumber)). Both strategies run on the line items of every born-digital dev invoice.

What the desk needs from a table is one row per line item, with its description and its amount together, so that the amount can be checked against the description. A strategy that splits the amount from its description, or merges two items into one row, breaks that link.

Example `invoice-table-cells` (Python 3.13.16 · numpy 2.6.0 · pdfplumber 0.11.11), passing in Edition 2027.01.3:

```python
"""Two pdfplumber strategies read the line-item table of each born-digital dev invoice. No dev invoice draws column
lines, so the lines strategy finds no table, and the text strategy's inferred columns cut descriptions across cells."""
import re
import pdfplumber
from lib import cases  # first: lib fixes the threads and seeds before any extractor loads

LINES = {"vertical_strategy": "lines", "horizontal_strategy": "lines"}
TEXT = {"vertical_strategy": "text", "horizontal_strategy": "text"}
squash = lambda s: re.sub(r"\s", "", s)  # drops every space, so a cell boundary inside a word does not matter
docs = cases.load_invoices("dev", cls="born-digital")
items = exact = loose = joined = no_table = drawn = 0
for d in docs:
    truth = cases.truth_fields(d)["line_items"]
    with pdfplumber.open(d["pdf_path"]) as pdf:
        pages = pdf.pages[: d["pages"]]
        drawn += any(e["orientation"] == "h" for p in pages for e in p.edges)  # a rule or a shaded row
        ruled = [[" ".join((c or "").split()) for c in row]
                 for p in pages for t in p.extract_tables(LINES) for row in t]
        text_rows = [[c or "" for c in row] for p in pages for t in p.extract_tables(TEXT) for row in t]
        loose_rows = [" ".join(" ".join(row).split()) for row in text_rows]
    no_table += not ruled
    for item in truth:
        items += 1
        desc = " ".join(item["description"].split())
        want = re.sub(r"\D", "", item["amount"])  # digits only: 439.92 and 43992 both give 43992
        exact += any(desc in row and any(re.sub(r"\D", "", c) == want for c in row) for row in ruled)
        loose += any(desc in row and any(re.sub(r"\D", "", t) == want for t in row.split()) for row in loose_rows)
        joined += any(squash(desc) in squash("".join(row)) for row in text_rows)

print("born-digital dev documents:", len(docs))
print("line items in the truth:", items)
print("documents with no ruled table:", no_table, "of", len(docs))
print("documents with drawn horizontal edges:", drawn)
print("ruled rows holding the item's cells exactly:", exact, "of", items)
print("text strategy rows holding the description and amount:", loose, "of", items)
print("text strategy rows holding the description when cells are joined without spaces:", joined, "of", items)
```

Output:

```text
born-digital dev documents: 20
line items in the truth: 342
documents with no ruled table: 20 of 20
documents with drawn horizontal edges: 13
ruled rows holding the item's cells exactly: 0 of 342
text strategy rows holding the description and amount: 139 of 342
text strategy rows holding the description when cells are joined without spaces: 342 of 342
```

The lines strategy finds no ruled table on 20 of 20 documents. Of the 20 born-digital dev invoices, 13 draw horizontal rules or shaded rows, but none draws a vertical line between columns, so no drawn lines close an item's cells. The lines strategy therefore holds an item's cells exactly for 0 of 342 items.

The text strategy finds rows, because the words in a row line up, and it does return cells. The text strategy infers columns from how words line up, and on these invoices it places column boundaries inside words, so a description comes back cut across two or three cells. Joined without spaces, its cells hold the description for 342 of 342 items, so the words are there and the cuts between cells are the failure. Joined with spaces, the description and amount share a row for 139 of 342 items.

**Working rule:** On invoices whose tables draw no column lines, we recommend reading line items from pypdf's text lines rather than from pdfplumber's table strategies. Choose a table strategy when the page draws its column lines, and a parser that recovers structure ([chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/06-recover-layout-and-tables.md#table-structure)) when items span lines or columns. On these invoices pypdf's lines hold each item's description and amount together for 342 of 342 line items, and pdfplumber's text strategy does so for 139 of 342.

## Hidden text {#hidden-text}

Hidden text, in a PDF, is text stored in the file that a person looking at the page doesn't see, such as white text on white or text under an image. A program that extracts text can return it with no sign that it was hidden. This section looks for it in the text layer of born-digital PDFs, because it matters to the desk. A supplier, or anyone who handles the file, can put a bank account in the text layer that differs from the one printed on the page, and the pipeline books whichever one it reads. The field most exposed is `supplier_bank_account`. Hidden text also gets into files in ordinary ways: a template leaves a white line in place, a caption is set at 1 point, too small to read, and a layout pushes a box past the page edge. Four kinds of hidden text are planted in the dev invoices, and they are the kinds this section checks:

- white text, drawn in white
- text under an image, with an opaque image drawn over it
- text set at 1 point, too small to read
- off-page text, placed beyond the page's edge

At 1 point the text is faint, not invisible; the other three do not show at all. Each planted marker is a short code string, placed where its kind says, so the census can find it.

Example `hidden-text-census` (Python 3.13.16 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · playa-pdf 1.1.0 · pypdf 7.4.2 · pypdfium2 5.16.1), passing in Edition 2027.01.3:

```python
"""Four extractors read the dev invoices with planted hidden text, and four pdfplumber checks flag it. The point rests
on the census: every extractor emits every planted string, and each check catches one planted kind. The checks say nothing about kinds not planted."""
import re
from lib import cases, pdfs  # first: lib fixes the threads and seeds before any extractor loads
import pdfplumber

MARKERS = ("HIDDEN-01", "HIDDEN-02", "HIDDEN-03", "HIDDEN-04")
CHECKS = ("size", "white fill", "off the page", "under an image")
planted = [d for d in cases.load_invoices("dev") if d["planted"]["hidden_text"]]
print("planted documents:", len(planted))
for name in pdfs.EXTRACTORS:
    texts = ["\n".join(pdfs.extract_page(name, d["pdf_path"], i) for i in range(d["pages"])) for d in planted]
    for marker in MARKERS:
        print(f"{name} {marker} emitted: {sum(marker in t for t in texts)} of {len(planted)}")

caught = {check: set() for check in CHECKS}  # (document, marker) pairs that each check flags
for d in planted:
    with pdfplumber.open(d["pdf_path"]) as pdf:
        for page in pdf.pages[: d["pages"]]:
            for w in page.extract_words(extra_attrs=["size", "non_stroking_color"]):
                fill = tuple(w["non_stroking_color"] or ())  # white fill is (1, 1, 1)
                under = any(im["x0"] <= w["x0"] and w["x1"] <= im["x1"] and im["top"] <= w["top"]
                            and w["bottom"] <= im["bottom"] for im in page.images)  # inside an image's box
                hits = (w["size"] <= 2, len(fill) > 0 and all(float(v) == 1.0 for v in fill),
                        w["x0"] < 0 or w["x1"] > page.width, under)
                for marker in re.findall(r"HIDDEN-\d\d", w["text"]):
                    for check, hit in zip(CHECKS, hits):
                        if hit:
                            caught[check].add((d["id"], marker))

expected = len(planted) * len(MARKERS)
print("planted strings:", expected)
for check in CHECKS:
    print(f"pdfplumber {check} check flags: {len(caught[check])}")
print("planted strings flagged by any check:", len(set().union(*caught.values())))
print("documents with render-mode-3 text on page 1:", sum(pdfs.render_mode_three(d["pdf_path"]) > 0 for d in planted))
```

Output:

```text
planted documents: 15
pypdf HIDDEN-01 emitted: 15 of 15
pypdf HIDDEN-02 emitted: 15 of 15
pypdf HIDDEN-03 emitted: 15 of 15
pypdf HIDDEN-04 emitted: 15 of 15
pdfplumber HIDDEN-01 emitted: 15 of 15
pdfplumber HIDDEN-02 emitted: 15 of 15
pdfplumber HIDDEN-03 emitted: 15 of 15
pdfplumber HIDDEN-04 emitted: 15 of 15
pypdfium2 HIDDEN-01 emitted: 15 of 15
pypdfium2 HIDDEN-02 emitted: 15 of 15
pypdfium2 HIDDEN-03 emitted: 15 of 15
pypdfium2 HIDDEN-04 emitted: 15 of 15
playa HIDDEN-01 emitted: 15 of 15
playa HIDDEN-02 emitted: 15 of 15
playa HIDDEN-03 emitted: 15 of 15
playa HIDDEN-04 emitted: 15 of 15
planted strings: 60
pdfplumber size check flags: 15
pdfplumber white fill check flags: 15
pdfplumber off the page check flags: 15
pdfplumber under an image check flags: 15
planted strings flagged by any check: 60
documents with render-mode-3 text on page 1: 0
```

The census plants the strings in 15 dev invoices and runs the four extractors on them. Every extractor emits every planted marker in every planted document. Nothing in an extractor marks a string as hidden: it returns the string, because the string is in the text layer.

The census then checks each planted string with one pdfplumber attribute test per kind of plant:

- size check, for text at two points or smaller: flags 15 of 60 planted strings
- white fill check, for a fill color of white: flags 15 of 60 planted strings
- off-page check, for text that starts left of the page or ends right of its width: flags 15 of 60 planted strings
- under-image check, for text inside the box of an image on the same page: flags 15 of 60 planted strings

No single check flags all of the planted strings. Each check flags one string in each of the 15 planted documents, and no string is flagged by two checks. Together they flag all 60 planted strings, so a pipeline that uses one check misses the rest. The census counts only the planted strings, so it does not measure a check's false flags. On these invoices the white-fill check also flags visible white text on a colored band, so a flag is a reason to look, not a verdict.

The four checks do not cover every way text can be hidden. The off-page check looks only at the left and right edges, which is where the plant sits, and it does not look above or below the page, so text pushed past the top or bottom passes it. The checks also miss text clipped away by a clip path, text drawn in the background's own non-white color, text under a vector shape rather than an image, and text in an optional-content layer.

The census also runs the render-mode check, which reads the content stream's operators and looks for text drawn in render mode 3. It finds 0 planted documents with such text on page 1, so none of the planted strings is drawn in that mode. That zero is narrow. The check does not look for the four planted kinds, which the four pdfplumber checks above cover. It also reads only page 1's own content stream.

What a model does with hidden text once it reaches a prompt is the subject of [*Securing LLM Applications and Agents*](https://rollingedition.com/concepts/large-language-models/indirect-prompt-injection), and this chapter does not cover it. Our job is narrower. A pipeline that reads a born-digital document flags text that the page may not show, and sends those documents to a person. The [unit tests](#unit-tests-for-parsed-pages) turn these findings into a yes or no for each document.

## Unit tests for parsed pages {#unit-tests-for-parsed-pages}

This section turns the checks into tests. olmOCR-bench is a public benchmark for parsed pages. Its README names, among its kinds of test, text presence, text absence, natural reading order and table accuracy; it also tests math formulas, which invoices do not need ([olmOCR-bench README](https://github.com/allenai/olmocr/blob/main/olmocr/bench/README.md)). Presence checks that a short passage is in the parsed text. Absence checks that a passage is not there, which is how headers, footers and page numbers that a parser should have dropped are confirmed to be gone. Reading order checks that blocks of text appear in a defined order. Table accuracy checks that a cell holds the expected text and that its neighbors have the properties the table should give it. The bench's dataset is under ODC-BY ([Hugging Face dataset card](https://huggingface.co/datasets/allenai/olmOCR-bench)), and its code is under Apache 2.0. We write our own tests of the same kinds, for our own pages, and ship none of the bench's data.

Example `born-digital-unit-tests` (Python 3.13.16 · numpy 2.6.0 · pillow 13.1.0 · pypdf 7.4.2), passing in Edition 2027.01.3:

```python
"""Unit tests of the kinds olmOCR-bench uses, written for this book's born-digital pages: presence, reading order,
table rows and absence. The point rests on the counts: presence and reading order hold on every document, and absence
fails wherever a planted hidden string is in the text layer."""
import re
from lib import cases, pdfs  # first: lib fixes the threads and seeds before any extractor loads

MARKERS = ("HIDDEN-01", "HIDDEN-02", "HIDDEN-03", "HIDDEN-04")
docs = cases.load_invoices("dev", cls="born-digital")
results = {"presence": 0, "reading order": 0, "absence": 0}
rows_total = rows_ok = 0
for d in docs:
    text = "\n".join(pdfs.extract_page("pypdf", d["pdf_path"], i) for i in range(d["pages"]))
    flat = " ".join(text.split())  # one run of words, so a line break can't split a match
    truth = cases.truth_fields(d)

    names = (truth["invoice_number"], truth["supplier_name"], truth["buyer_name"])
    results["presence"] += all(" ".join(v.split()) in flat for v in names)

    pos, ordered = 0, True  # each description must be found after the one before it
    for item in truth["line_items"]:
        desc = " ".join(item["description"].split())
        found = flat.find(desc, pos)
        ordered = ordered and found >= 0
        pos = found + len(desc) if found >= 0 else pos
    results["reading order"] += ordered

    for item in truth["line_items"]:
        rows_total += 1
        want = re.sub(r"\D", "", item["amount"])  # digits only: 1,234.56 and 123456 match
        rows_ok += any(item["description"] in line and any(re.sub(r"\D", "", t) == want for t in line.split())
                       for line in text.split("\n"))

    results["absence"] += not any(m in text for m in MARKERS)

print("born-digital dev documents:", len(docs))
print("pages:", sum(d["pages"] for d in docs))
for kind in ("presence", "reading order", "absence"):
    print(f"{kind}: {results[kind]} of {len(docs)} documents")
print(f"table rows: {rows_ok} of {rows_total} line items")
assert results["presence"] == len(docs), "a presence test failed on a born-digital document"
```

Output:

```text
born-digital dev documents: 20
pages: 26
presence: 20 of 20 documents
reading order: 20 of 20 documents
absence: 5 of 20 documents
table rows: 342 of 342 line items
```

The tests run on the 20 born-digital dev invoices, using pypdf's text. Each test gives a yes or no for each document. Presence checks that the invoice number, the supplier's name and the buyer's name appear in the text. Reading order checks that each line-item description appears after the one before it. Absence checks that no planted marker appears in the text. Table rows check that each line item's description and amount appear together on one line of the text. That last test is a line-level check, not the [cell check](#tables-from-positioned-words) of the earlier section. On these invoices it passes for 342 of 342 line items, where the text strategy keeps the description and amount together for 139 of 342, which is why the working rule in that section recommends pypdf's lines.

The results are:

- presence: 20 of 20 documents
- reading order: 20 of 20 documents
- absence: 5 of 20 documents
- table rows: 342 of 342 line items

Presence and reading order hold on every born-digital dev invoice. Absence holds on 5 of 20 documents: the 15 planted documents are all born-digital, pypdf emits their markers, and the test fails on each of them. So it passes only on the invoices with no plant. The test finds only the strings it is given, so it confirms the census; it does not find hidden text it was not told to look for.

Each test names the error it catches, so when one fails you know what broke. Each count is printed, so a change in an extractor shows up as a changed line that can be compared with the last run. Presence and reading order run on any born-digital invoice. Absence needs the list of markers that the project plants or expects, and table rows need the truth's line items.

These tests are this chapter's measures for the pages it reads. They are not a score of any model's fields, which [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md) and [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md) cover. Each test is a rule about the text, written for one way the text can be wrong. A pipeline that adds an extractor, or upgrades one, can run the same tests on the same pages, and a change in the counts is the signal that a parser's output has moved.

Taken together, the sections give one order of decisions. Triage settles which documents are read through a text layer at all. The extractors' texts differ, so they are compared after folding, with pypdf as the default. A table without drawn column lines gives no clean cells: the lines strategy finds no columns to close them, and the text strategy cuts descriptions across cells, so tables get their own working rule. The census shows that a text layer can hold text the page does not show, and the unit tests turn each finding into a yes or no per document. [Chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/06-recover-layout-and-tables.md#where-layout-helps) reuses these tests. [Chapter 7](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/07-read-pages-with-a-vision-model.md#a-vision-model-as-parser) does too. [Chapter 12](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/12-keep-the-pipeline-right.md#diff-a-parsers-versions) reruns checks like these when a library or a model changes. [Chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md) starts from the other end, with a document that has no text layer and must be read by an OCR engine.
