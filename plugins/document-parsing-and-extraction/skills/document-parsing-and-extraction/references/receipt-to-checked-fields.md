---
title: "Document Parsing and Extraction"
chapter: "Turn a receipt into checked fields"
chapter_id: receipt-to-checked-fields
book: document-parsing-and-extraction
edition: 2027.01.2
verified: 2027-01-01
edition_code: KA5Q-3D4V
canonical: https://rollingedition.com/document-parsing-and-extraction/receipt-to-checked-fields
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Turn a receipt into checked fields,” chapter 1 of Document Parsing and Extraction, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/receipt-to-checked-fields. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Turn a receipt into checked fields

By the end of this chapter you can run a rough pipeline that has a model fill in every field in its schema, and counts, field by field, how often five of them are right. We build it rough on purpose. The count is the result: it shows which errors the rest of this book has to explain, and which it has to fix.

The problem comes first. Each field office of a public-health nonprofit sends its receipts and supplier invoices to a finance desk. The desk keys each total, tax and date into the ledger by hand. A misread total books the wrong expense, and the ledger gives no hint that it happened. Guessing the fields and booking them unseen is not enough. The desk needs fields it can check against the document, so that a person looks at what the check flags and does not retype everything.

This book follows one fictional nonprofit throughout: **Lentera Kesehatan Komunitas** ("community health lantern"), a public-health nonprofit with field offices in Indonesia. Its finance desk books the expenses those offices incur, from receipts and supplier invoices, and every booking needs a few fields read off the document and checked. Its research desk writes from public documents. Receipts here are real photographs from CORD v2, a public dataset released under CC BY 4.0, and they stand in for field-office expenses. Invoices are generated, and every name on them is made up.

The five fields are `currency`, `subtotal`, `tax`, `total` and `line_items`. An invoice carries more than these, and chapter 2 scores them all, but chapter 1 scores these five. For each document, the values that a person reads off it are the labeled fields, which we call the truth. Every score in this chapter compares a model's fields with the truth.

We run the rough pipeline on 30 dev documents: 20 receipts and 10 invoices. Dev is the set this book tunes on. The [held-out set](#report-held-out-once) stays unread until the book's one final check.

These are 30 replies from one model, at one quantization, with one free prompt, recorded on one CPU type. The scores describe these 30 documents. They do not describe the pipeline in general, or the model in general.

## The rough pipeline {#the-rough-pipeline}

For each document, the pipeline answers one question: what do its fields hold? It answers in three steps. An extractor or an [OCR](#detect-rotate-recognize) engine turns the document into text. A model turns that text into a reply. A parser checks the reply against the schema and keeps it only if it fits. Then we compare the fields with the truth.

How the text is read depends on the document. A receipt is a photograph, so the pipeline runs an optical character recognition (OCR) engine on the image. Its OCR engine is RapidOCR 3.10.1, under Apache-2.0, which returns text boxes: each one a region it detected, with the text it read in it and a confidence. The pipeline joins the boxes on one row into a line, and the line keeps the lowest confidence of its boxes. The engine runs the PP-OCRv6 small detection and recognition models that ship with the package, so nothing is downloaded.

A [born-digital](#triage-the-inbox) invoice is a PDF with a text layer. A text layer is the text stored in a PDF as characters with positions on the page, and not as part of a picture. A program can read it directly, while a scan without one needs text recognition first. The pipeline reads that text layer with pypdf 7.4.2, under BSD-3-Clause, and no OCR.

In this book, a route is one way to get fields out of a document, made of three choices: how the page is read, which model answers, and which decoding method controls how the model writes its reply. The rough pipeline has one way of reading per class of document, and both routes end in the same model, with the same free prompt for each document type. A scanned invoice has no text layer, so it goes through the OCR engine, as a receipt does.

The rough pipeline takes each document's class as given, and it trusts a born-digital PDF's text layer without looking at it. Both choices are part of the rough design, and both are what later chapters test.

## Read text from each document {#read-text-from-each-document}

Both readers end with plain text; the next step turns it into fields.

### Read a receipt with OCR {#read-a-receipt-with-ocr}

The first dev receipt, `rcp-dev-0000`, shows what the OCR engine hands the model. Run it and you see the receipt as the model gets it: how many lines the pipeline built from RapidOCR's boxes, how confident the engine was, and the line that carries the truth's total.

Example `ocr-one-receipt` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · rapidocr 3.10.1), passing in Edition 2027.01.2:

```python
"""RapidOCR reads one dev receipt: its text boxes, the lines the pipeline joins them into, and the line that carries the
truth's total. The point rests on the total's line: the model reads the joined lines, and a line that is misread is
where a wrong total comes from."""
from lib import ocr, money, cases  # first: the threads and seeds are fixed by lib before RapidOCR loads
import re

CONFIDENCE_CUT = 0.8    # the chapter's illustrative cut-off for a line to be trusted, not a tuned value

doc = cases.load_receipts("dev")[0]                # the first dev receipt in sorted order
boxes = ocr.ocr_boxes(doc["image_path"])           # RapidOCR's text boxes: (text, score, y_top, x_left, height)
lines = ocr.ocr_lines(doc["image_path"])           # the boxes joined into rows: (text, score, y_top, x_left)
scores = [score for _, score, *_ in lines]

print("receipt:", doc["id"])
print("text boxes found:", len(boxes))
print("lines read:", len(lines))
print("mean confidence:", f"{sum(scores) / len(scores):.3f}")
print(f"lines below the cut-off of {CONFIDENCE_CUT}:", sum(s < CONFIDENCE_CUT for s in scores))

# The text the model is given, exactly as the recording computed it: the joined lines, with no confidences
print("model input, one line per row:")
print(ocr.receipt_text(doc["image_path"]))

# The truth's total in rupiah, so a line's amount is compared as a number, never as the printed string
total = money.parse_amount(cases.truth_fields(doc)["total"], "IDR")
# Lines where some printed amount reads as the same number of rupiah as the truth's total
# A printed amount is a run of digits with . or , between them; a line's amounts are the runs that read as rupiah
matches = [i for i, (text, *_) in enumerate(lines)
           if any(money.is_amount(tok, "IDR") and money.parse_amount(tok, "IDR") == total
                  for tok in re.findall(r"\d[\d.,]*", text))]
assert matches, "the truth's total is on no OCR line"  # the prose relies on the total being read at all
where = matches[-1]                                # the lowest such line: the total is printed after the items
print("total's line:", where + 1, "of", len(lines))
print("total's line text:", lines[where][0])
print("total's line confidence:", f"{lines[where][1]:.3f}")
```

Output:

```text
receipt: rcp-dev-0000
text boxes found: 12
lines read: 6
mean confidence: 0.988
lines below the cut-off of 0.8: 0
model input, one line per row:
1 REAL GANACHE 16,500
1 EGG TART 13,000
1 PIZZA TOAST 16,000
TOTAL 45,500
CASH 50,000
CHANGE 4,500
total's line: 4 of 6
total's line text: TOTAL 45,500
total's line confidence: 1.000
```

RapidOCR found 12 text boxes, which the pipeline joined into 6 lines. CORD blurs the store's header and footer to hide personal details, and the engine finds no text there. The model is given these lines, in this order, with no confidences:

```
1 REAL GANACHE 16,500
1 EGG TART 13,000
1 PIZZA TOAST 16,000
TOTAL 45,500
CASH 50,000
CHANGE 4,500
```

RapidOCR read the total exactly as printed, `TOTAL 45,500`, on line 4 of 6 of 6, and gave that line a confidence of 1.000, the top score on the scale.

Lines below a confidence of 0.8 are the ones this chapter counts as doubtful. We chose 0.8 as an illustration. It is not a standard, and nothing in this chapter tunes it. On this receipt, 0 of its 6 lines fell below it.

Only the lines that the engine returns reach the model. A line it misreads is a wrong total the model cannot correct. Chapter 5, `read-scans-with-ocr`, measures OCR errors on their own.

### Read an invoice's text layer {#read-an-invoice-text-layer}

The first born-digital dev invoice, `inv-dev-0003`, has a text layer, so the pipeline reads it without OCR. pypdf reads page 1, and the example looks for the invoice number in what comes back.

Example `text-layer-one-invoice` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pypdf 7.4.2), passing in Edition 2027.01.2:

```python
"""pypdf reads the text layer of one born-digital dev invoice, page 1, with no OCR. The point rests on the invoice
number's line: the text layer carries the invoice's own characters, so the number is found exactly, with no
recognition error to explain."""
from lib import cases, pdfs  # first: the threads and seeds are fixed by lib before any reader loads

# The first born-digital dev invoice in sorted order: it has a text layer, so no render or OCR runs
doc = [d for d in cases.load_invoices("dev") if d["class"] == "born-digital"][0]
page = pdfs.page_text_layer(doc["pdf_path"], 0)    # page 1, as pypdf extracts it, with no OCR
lines = page.split("\n")

print("invoice:", doc["id"])
print("class:", doc["class"])
print("characters on page 1:", len(page))
print("lines on page 1:", len(lines))

number = cases.truth_fields(doc)["invoice_number"]  # the truth's invoice number, as printed
print("invoice number:", number)
found = [i for i, line in enumerate(lines) if number in line]
assert found, "the invoice number is not in the text layer of page 1"  # the prose relies on the number being read
print("invoice number's line:", found[0] + 1, "of", len(lines))
print("invoice number's line text:", lines[found[0]])
```

Output:

```text
invoice: inv-dev-0003
class: born-digital
characters on page 1: 1997
lines on page 1: 53
invoice number: INV-2026-12395-98
invoice number's line: 5 of 53
invoice number's line text: Invoice no. INV-2026-12395-98
```

Page 1 yields 1997 characters across 53 lines. The invoice number, `INV-2026-12395-98`, sits on line 5 of 53, and the text there reads `Invoice no. INV-2026-12395-98`.

This is the kind of result a text layer gives. The characters in the file are the characters on the page, so the number comes back exactly, with no recognition step that could misread a digit. Some PDFs carry a text layer that differs from what the page shows, and chapter 4, `read-born-digital-pdf`, is about telling those apart. The rough pipeline does not tell them apart. It trusts the layer, and that is one of the weaknesses this chapter lists at the end.

## Ask a model for fields {#ask-a-model-for-fields}

The model reads whatever text the reader produced, and both routes end in it. The model is Qwen3-4B-Instruct-2507, which this chapter calls the 4B model. Its model card gives the license as Apache-2.0, and states that the model supports only non-thinking mode and emits no think block. We run it quantized to `Q4_K_M`, from the GGUF file in `unsloth/Qwen3-4B-Instruct-2507-GGUF` at revision `a06e946b` (a conversion by a third party, not Qwen's own release). The runtime is llama-cpp-python under the [MIT license](https://raw.githubusercontent.com/abetlen/llama-cpp-python/v0.3.38/LICENSE.md), the recording's runtime, at temperature 0 and seed 42; the model has no thinking mode.

The prompt is the book's free prompt, one for receipts and one for invoices. It describes the whole schema in words and asks for a JSON reply, and nothing constrains the output. Free decoding, or unconstrained decoding, is generating text from a language model with no limit on which token it may pick next. A prompt can describe a format, such as JSON, but nothing forces the output to follow it.

Constrained decoding is generating text from a language model while blocking every token that would break a required format, such as a JSON schema. A reply that isn't cut off then has the right form, but its values can still be wrong. The rules of the format are written as a [grammar](#constrain-decoding-with-a-grammar). Chapter 3, `force-a-valid-schema`, adds that constraint. This chapter does not have it.

The schema is one Pydantic model per document type, a `Receipt` and an `Invoice`, sharing the amount and currency types. Pydantic is MIT-licensed. Two rules matter here, one for required fields and one for optional ones.

A required field is one that must hold a value for a record to be valid, such as an invoice's total. In JSON Schema, required means less: the field has to be present, and whether it may be null is a separate rule. This book uses the word in the first sense: a required field must hold a value.

An optional field may hold null instead. Null is the marker for a field that holds no value, written `null` in JSON. Zero and an empty string are values, so null isn't the same as either. In this schema, null means one thing only: the value is not on the document.

Amounts are strings. A validator checks that each one has the shape of a printed amount, and a normalizer later turns it into one form: an integer of rupiah for IDR, rounded half up to whole rupiah, or a two-decimal string for USD and EUR. No amount is ever a float.

The reply is parsed into the Pydantic model for its document type. An invalid reply is output from a language model that fails the required format: it can't be parsed, as JSON for example, or it breaks a rule of the schema it had to follow. A valid reply can still hold wrong values. We count an invalid reply as wrong on every field, and that rule matters for the scores below.

Replaying the first receipt's recorded reply shows the parse and the score on a document the model got right.

Example `replay-extraction` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""One recorded reply from the 4B model, replayed against its receipt: the reply is parsed into the Receipt model and
scored on the five chapter 1 fields. The point rests on the validity line: an invalid reply counts as wrong on every
field, so a reply the schema refuses is not a partly right one."""
from lib import cases, metrics, recorded, receipts  # first: the threads and seeds are fixed by lib

doc = cases.load_receipts("dev")[0]                 # the first dev receipt, the same one ocr-one-receipt reads
route = metrics.chapter1_route(doc)                 # RapidOCR for a receipt
text = metrics.chapter1_input(doc)                  # the input the model was given, computed live
row = recorded.lookup(metrics.RECORDING, doc["id"], route, text)   # the recorded reply, input hash checked
assert row is not None, "the recording has no reply for this receipt"

valid, right = metrics.chapter1_score(row["reply"], receipts.Receipt, cases.truth_fields(doc))
print("document:", doc["id"])
print("reply tokens:", row["completion_tokens"])
print("valid:", "yes" if valid else "no")           # the prose quotes this line, so it is printed as yes or no
print("fields right:", sum(right.values()), "of", len(right))
for field, ok in right.items():                     # in chapter 1's order: each field on its own line
    print(f"{field} right:", "yes" if ok else "no")
print("input hash mismatches:", recorded.mismatch_count(metrics.RECORDING))
```

Output:

```text
document: rcp-dev-0000
reply tokens: 182
valid: yes
fields right: 5 of 5
currency right: yes
subtotal right: yes
tax right: yes
total right: yes
line_items right: yes
input hash mismatches: 0
```

It replays the reply instead of asking the model again, so a reader of this book gets the same reply every time, with no model needed. The recording was made on a machine with four vCPUs, an Intel Xeon at 2.10 GHz, four threads and that same runtime.

The model's 182-token reply parses, passes the schema and gets all 5 of 5 scored fields right. The printed mismatch count, 0, says the input the model saw is the same input that the recording holds.

One receipt that comes out right says almost nothing about the rest.

### Replay a reply that fails {#replay-the-cut-off-reply}

The chapter's worked failure is an invoice, and a reader should see one. `inv-dev-0003` is the invoice the text-layer section reads, and its reply is one of the 5 of 10 invoice replies that ran out of tokens. The example replays that reply against its truth.

Example `replay-a-failure` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · pypdf 7.4.2 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""One recorded reply that failed: the invoice inv-dev-0003's reply, replayed against its truth. The reply ran out of
tokens before its JSON closed, so it is invalid and counts wrong on every field. The point rests on the finish reason
and on the open array at the end of the reply: the reply was cut off by the token limit, not by a wrong value."""
from lib import cases, metrics, recorded, receipts  # first: the threads and seeds are fixed by lib before any reader

doc = [d for d in cases.load_invoices("dev") if d["id"] == "inv-dev-0003"][0]  # born-digital, one of the 5 cut off
route = metrics.chapter1_route(doc)                 # pypdf's text layer for a born-digital invoice
text = metrics.chapter1_input(doc)                  # the input the model was given, computed live
row = recorded.lookup(metrics.RECORDING, doc["id"], route, text)   # the recorded reply, input hash checked
assert row is not None, "the recording has no reply for this invoice"

truth = cases.truth_fields(doc)
valid, right = metrics.chapter1_score(row["reply"], receipts.Invoice, truth)
print("document:", doc["id"])
print("truth line items:", len(truth["line_items"]))
print("token limit:", recorded.manifest(metrics.RECORDING)["max_tokens"])
print("finish_reason:", row["finish_reason"])
print("reply tokens:", row["completion_tokens"])
print("reply ends with:", repr(row["reply"][-60:]))     # the last 60 characters: an array still open
print("valid:", "yes" if valid else "no")
print("fields right:", sum(right.values()), "of", len(right))
print("input hash mismatches:", recorded.mismatch_count(metrics.RECORDING))
```

Output:

```text
document: inv-dev-0003
truth line items: 42
token limit: 1024
finish_reason: length
reply tokens: 1024
reply ends with: '"description": "Sticker roll, weatherproof",\n      "quantity'
valid: no
fields right: 0 of 5
input hash mismatches: 0
```

The reply's `finish_reason` is `length`. The model stopped because it reached the limit, not because it finished. The reply is 1024 tokens, the limit of 1024, and the last 60 characters fall inside an item of `line_items`: the item's description is closed, and its quantity has begun. The reply is not valid, so none of the five fields counts as right, and the scorer reports 0 of 5 of the five fields right.

Why did the reply stop there? The invoice has 42 line items, and the model writes each one in full, with its description, quantity and amounts, before the array can close. An invoice that long needs more JSON than the 1024-token limit allows, and the limit is the same for every route this book runs. The reply runs out of room inside the list, so the closing brackets never arrive, and no field can be read from it. The model may have read `currency` and `total` correctly. The scorer cannot tell, because the reply is not JSON. Replaying the recording gives the same result on every run, so a reader can check this paragraph against the output rather than against our word.

This is one concrete cause of the invoice gap, and it is not a wrong answer. A grammar cannot fix it. A grammar only permits tokens that keep a reply valid, and a reply that runs out of tokens stays invalid whatever the grammar says. Chapter 3 keeps the same limit, checks `finish_reason`, and counts the cut-off replies apart from the rest.

## Score the rough set {#score-the-rough-set}

Once the model's replies are in, we score them field by field against the truth. A field is right when its value matches the truth after normalizing both. An amount is compared as a number in the truth's currency, so `Rp 45.500` and `IDR 45,500` agree. If the truth has no value and the reply gives none, the field is right. If the truth has no value and the reply gives one, the field is wrong. An invalid reply is wrong on all five fields. `line_items` counts as right when the number of line items matches, and it says nothing about what the items contain. Chapter 2, `score-extraction-by-field`, scores the items properly.

Scoring all 30 documents counts the right answers on each field.

Example `score-rough-set` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""The rough pipeline's replies for all 30 chapter 1 documents, scored on the five fields, and the invalid replies broken
down by class and by cause. The point rests on the invalid replies: each one counts as wrong on every field, and most
of them broke a rule on a field this chapter does not score. Only document IDs and counts are printed."""
import statistics
from collections import Counter

from lib import metrics, receipts, recorded  # first: the threads and seeds are fixed by lib

SCORED = set(receipts.CHAPTER_1_FIELDS)
results = metrics.chapter1_results()               # (doc, valid, right, row) for each of the 30 documents, in order
n = len(results)

group_of = metrics.group_of

print("documents scored:", n)
print("receipts:", sum(group_of(doc) == "receipts" for doc, *_ in results))
print("invoices:", sum(group_of(doc) == "invoices" for doc, *_ in results))
print("invalid replies:", sum(not valid for _, valid, *_ in results), "of", n)
for field in receipts.CHAPTER_1_FIELDS:             # each field on its own line, with its denominator beside it
    print(f"{field}: {sum(right[field] for _, _, right, _ in results)}/{n}")

invalid = [(doc, row, metrics.schema_errors(doc, row)) for doc, valid, _, row in results if not valid]
groups = ("receipts", "invoices")
for group in groups:
    print(f"invalid {group}: {sum(group_of(d) == group for d, _, _ in invalid)} of "
          f"{sum(group_of(d) == group for d, *_ in results)}")

# Replies cut off at the token limit, and which invoices they were
cut = [doc["id"] for doc, row, _ in invalid if row["finish_reason"] == "length"]
print("replies cut off at the token limit:", len(cut), "of", n)
print("invoice replies cut off at the token limit:", sum(i.startswith("inv-") for i in cut), "of",
      sum(group_of(d) == "invoices" for d, *_ in results))
print("cut off, IDs:", ", ".join(cut))

# Invalid replies that ran to the end but broke no scored field: every schema error is on a field this chapter does not score
complete = [(doc, errs) for doc, row, errs in invalid if row["finish_reason"] != "length"]
unscored = [doc for doc, errs in complete if errs and all(e["loc"] and e["loc"][0] not in SCORED for e in errs)]
print("complete invalid replies:", len(complete), "of", len(invalid))
print("complete invalid replies that broke only an unscored field:", len(unscored), "of", len(complete))

# Causes of the invalid replies, by class: one line per cause and class
causes = Counter((metrics.invalid_cause(row, errs), group_of(doc)) for doc, row, errs in invalid)
for cause in sorted({c for c, _ in causes}):
    for group in groups:
        print(f"{cause}, {group}: {causes.get((cause, group), 0)}")

# Median completion tokens per reply, by class, each with its n
for group in groups:
    toks = [row["completion_tokens"] for doc, _, _, row in results if group_of(doc) == group]
    print(f"median completion tokens, {group}: {statistics.median(toks):g} (n {len(toks)})")

# The invoices in the 30, by class
mix = Counter(doc["class"] for doc, *_ in results if group_of(doc) == "invoices")
for cls in sorted(mix):
    print(f"invoices, {cls}: {mix[cls]}")
print("input hash mismatches:", recorded.mismatch_count(metrics.RECORDING))
```

Output:

```text
documents scored: 30
receipts: 20
invoices: 10
invalid replies: 13 of 30
currency: 14/30
subtotal: 14/30
tax: 16/30
total: 16/30
line_items: 14/30
invalid receipts: 7 of 20
invalid invoices: 6 of 10
replies cut off at the token limit: 5 of 30
invoice replies cut off at the token limit: 5 of 10
cut off, IDs: inv-dev-0003, inv-dev-0010, inv-dev-0012, inv-dev-0005, inv-dev-0007
complete invalid replies: 8 of 13
complete invalid replies that broke only an unscored field: 4 of 8
cut off at the token limit, receipts: 0
cut off at the token limit, invoices: 5
rule broken on cash_paid, receipts: 1
rule broken on cash_paid, invoices: 0
rule broken on discount, receipts: 4
rule broken on discount, invoices: 0
rule broken on line_items, receipts: 0
rule broken on line_items, invoices: 1
rule broken on total, receipts: 2
rule broken on total, invoices: 0
median completion tokens, receipts: 157 (n 20)
median completion tokens, invoices: 782 (n 10)
invoices, born-digital: 5
invoices, scanned: 5
input hash mismatches: 0
```

It finds 13 of 30 invalid replies, nearly half. They fail in two ways. 5 of 30 were cut off at the token limit before the JSON closed, so they are not JSON at all. The other 8 of 13 ran to the end, and 4 of 8 of those broke a rule only on a field this chapter does not score. An invalid reply counts as wrong on every field even then, so the per-field counts below mix two kinds of failure: the model gave a wrong answer, or its reply was not in the shape the schema specifies. Chapter 3 counts those two kinds apart.

The chapter does not take the invalid replies out of the field counts. An invalid reply is still a reply the pipeline produced, and in a finance desk's ledger it would still be a booking. Leaving it in the count shows what the desk would have faced.

Each invalid reply is sorted by its cause: the cut-off at the token limit, or the first rule it broke. The table gives the counts by class.

| Cause | Receipts | Invoices |
| --- | --- | --- |
| Cut off at the token limit | 0 | 5 |
| Rule broken on `discount` | 4 | 0 |
| Rule broken on `cash_paid` | 1 | 0 |
| Rule broken on `total` | 2 | 0 |
| Rule broken on `line_items` | 0 | 1 |

The cut-off is the cause that matters most for invoices. Every one of the 5 of 10 cut-off replies is an invoice. The median reply is 157 (n 20) tokens for a receipt and 782 (n 10) for an invoice, against a limit of 1024. An invoice's reply is long because it lists every [line item](#match-line-items-one-to-one).

Split by class, the counts show where the rough pipeline fails: invoices.

Example `rough-field-accuracy` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Per-field accuracy of the rough pipeline on the 30 chapter 1 documents, receipts against invoices, drawn as a
figure. Each bar is the share of its class that is right on that field, and the bar carries the count, so 4/10 and
13/20 are read as the same kind of number. The point rests on the counts printed here, which the figure repeats."""
from lib import figures, metrics, receipts  # first: the threads and seeds are fixed by lib

results = metrics.chapter1_results()
groups = {"receipts": lambda doc: doc["id"].startswith("rcp-"),   # the two kinds of document, drawn side by side
          "invoices": lambda doc: doc["id"].startswith("inv-")}
fields = receipts.CHAPTER_1_FIELDS

# counts[group][field] = (right, documents) for that group
counts = {}
for group, keep in groups.items():
    rows = [right for doc, _, right, _ in results if keep(doc)]
    counts[group] = {field: (sum(r[field] for r in rows), len(rows)) for field in fields}
    for field in fields:
        right, total = counts[group][field]
        print(f"{field}, {group}: {right}/{total}")

fig, ax = figures.new_figure()
width = 0.38                                        # each group's bar, side by side within a field
for offset, (group, color) in enumerate(zip(groups, figures.SERIES)):
    xs = [i + (offset - 0.5) * width for i in range(len(fields))]
    rates = [counts[group][field][0] / counts[group][field][1] for field in fields]
    bars = ax.bar(xs, rates, width, color=color, label=f"{group} ({counts[group][fields[0]][1]})")
    for bar, field in zip(bars, fields):            # the count on each bar, so no reader needs the colour alone
        right, total = counts[group][field]
        ax.annotate(f"{right}/{total}", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    ha="center", va="bottom", fontsize=8, color=figures.INK)
ax.set_xticks(range(len(fields)), fields)
ax.set_ylim(0, 1.12)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
ax.set_ylabel("documents right")
ax.grid(axis="y", color=figures.RULE)
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper right")
figures.save(fig, "rough-field-accuracy")
```

Output:

```text
currency, receipts: 13/20
subtotal, receipts: 10/20
tax, receipts: 12/20
total, receipts: 12/20
line_items, receipts: 11/20
currency, invoices: 1/10
subtotal, invoices: 4/10
tax, invoices: 4/10
total, invoices: 4/10
line_items, invoices: 3/10
figure: figures/rough-field-accuracy.svg
```

| Field | Receipts | Invoices | All 30 |
| --- | --- | --- | --- |
| `currency` | 13/20 | 1/10 | 14/30 |
| `subtotal` | 10/20 | 4/10 | 14/30 |
| `tax` | 12/20 | 4/10 | 16/30 |
| `total` | 12/20 | 4/10 | 16/30 |
| `line_items` | 11/20 | 3/10 | 14/30 |

A reader who wants to check any claim in this chapter can start from the counts in the tables and work back to the example that prints them.

Read the table as counts, not rates with an [interval](#intervals-over-documents). With 20 receipts, one document moves a rate by 5 points. With 10 invoices, one document moves it by 10. Chapter 2's section [intervals over documents](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#intervals-over-documents) says how wide an interval is on 30 documents, and it is wide.

*Figure 1.1. Right answers per field, receipts and invoices, with each count on its bar.*

![Invoice bars are lower than receipt bars on every field](https://rollingedition.ai/books/document-parsing-and-extraction/2027.01.2/figures/rough-field-accuracy.svg)

Figure 1.1 draws each class's share of right answers as a bar, with its count on the bar, so the two classes compare on one scale. Receipts score 10/20 to 13/20 of 20 on every field, and invoices 1/10 to 4/10 of 10. The widest gap is `currency`.

Cut-off replies are one cause of the invoice gap. 5 of 10 of the 10 invoice replies ran out at the 1024-token limit before their JSON closed, and an invoice with dozens of line items needs more than that. Each one counts as wrong on every field, which accounts for much of the gap. The examples here do not separate the reader, the documents and the layout any further, so we claim no other cause. Later chapters test the readers one at a time.

## What the rough pipeline gets wrong {#what-the-rough-pipeline-gets-wrong}

The rough pipeline has seven weaknesses. Each line gives the evidence this chapter has, or says the point is not measured here, and names the section that addresses it.

- **The intervals are too wide to choose on.** On 30 documents, a difference of one or two documents is noise, so no comparison this small can be trusted. Chapter 2's section [intervals over documents](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#intervals-over-documents) sets out the intervals, and shows which comparisons are paired and so tighter.
- **Some replies are not valid.** 13 of 30 of 30 replies failed the schema. 5 of 10 invoice replies ran out at the 1024-token limit before the JSON closed. The rest broke a field's rule, most often with a percentage in `discount`. Chapter 3, `force-a-valid-schema`, counts those failures by kind, adds a grammar that stops replies that do not parse at decoding and leaves rule breaks to the validators, and shows that a grammar cannot stop the cut-off replies, which need a token budget and a check on `finish_reason`. See [count free output failures](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/03-force-a-valid-schema.md#count-free-output-failures) and [constrain decoding with a grammar](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar).
- **The text layer is trusted unseen.** `inv-dev-0003`'s layer matched its page, but the pipeline never checked. The pipeline reads a born-digital PDF's layer without checking that it matches the page. Chapter 4's section [what a PDF holds](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/04-read-born-digital-pdf.md#what-a-pdf-holds) looks at what a PDF holds, and sorts the inbox into classes before a reader is picked.
- **OCR keeps rows, not columns, so line items can be wrong.** The pipeline joins the engine's boxes into rows by their height on the page and gives the model plain text, so the model has to read a table without its columns. Valid replies for `rcp-dev-0007` and `rcp-dev-0017` list more line items than the receipt has. Chapter 5's section [boxes into lines](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/05-read-scans-with-ocr.md#boxes-into-lines) measures how boxes become lines, and chapter 6's section [where layout helps](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/06-recover-layout-and-tables.md#where-layout-helps) asks where layout helps.
- **Nothing checks that the lines add up.** The rough pipeline never tests whether the items sum to the subtotal, or the subtotal and tax to the total. That is not measured here. Chapter 8's section [check the arithmetic](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#check-the-arithmetic) adds those checks.
- **Only one route was tried.** The rough pipeline runs one reader and one model, and this chapter runs the only route it has. Chapter 9's section [routes side by side](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#routes-side-by-side) sets the routes side by side on dev.
- **The research desk is not served.** Nothing here measures it, because its questions come from public documents, not receipts or invoices. Chapter 10's section [units from parsing](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/10-chunk-parsed-documents.md#units-from-parsing) and chapter 11, `retrieve-page-images`, serve them.

Each line above is a claim that the following chapters test. Chapter 2 starts with the first: the intervals, and what they say about the counts in this chapter.

What you can do now is run the rough pipeline, find the line a total came from, and count the fields against the truth. What you cannot yet do is say which stage lost a value. The table does not say whether the OCR engine, the model or the scorer caused a [wrong field](#a-match-rule-for-each-field), and the rest of the book separates those causes.

## What this chapter decided {#what-this-chapter-decided}

The chapter made a few choices that the rest of the book inherits. They are listed here so that a reader can carry them away.

- An invalid reply counts wrong on every field, so a reply the schema rejects is never half right.
- `line_items` is right on count alone, for now. Chapter 2 scores the items themselves.
- Replies are recorded and replayed, at temperature 0, so a reader gets the same reply without running a model.
- Replies are capped at 1024 tokens, the same for every route, and a reply that hits the cap is invalid.
- Dev is tuned on. The held-out set stays unread until the book's one final check.

Each choice costs something. Counting an invalid reply as wrong on every field makes the rough score harsher than a field-by-field reading would be, and it is meant to be: a reply that broke the schema should not earn credit for the fields it happened to get right. Recording replies makes the book reproducible on any machine, but it fixes the model's behavior at one quantization and one prompt, so the scores say nothing about a different setup.

Most of the invalid replies failed outside the five fields this chapter scores. That is why the count alone cannot say which stage is at fault, and why the next chapters have to take the stages apart one at a time.
