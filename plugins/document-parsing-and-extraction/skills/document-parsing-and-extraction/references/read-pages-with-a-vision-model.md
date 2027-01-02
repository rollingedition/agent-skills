---
title: "Document Parsing and Extraction"
chapter: "Read pages with a small vision-language model"
chapter_id: read-pages-with-a-vision-model
book: document-parsing-and-extraction
edition: 2027.01.3
verified: 2027-01-01
edition_code: 1867-0GH4
canonical: https://rollingedition.com/document-parsing-and-extraction/read-pages-with-a-vision-model
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Read pages with a small vision-language model,” chapter 7 of Document Parsing and Extraction, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/read-pages-with-a-vision-model. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Read pages with a small vision-language model

A photo of a receipt can go straight to a model that looks at the picture and writes the fields, with no text layer and no OCR step between them. The finance desk's other road is the OCR route that [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#read-a-receipt-with-ocr) built: OCR reads the printed words, and a text model fills the fields from them, and [chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md) shows how right that text is. The desk is weighing the picture route against it, asking whether the picture route is more right and at what cost a page. This chapter tries the picture route on the same receipts. The chapter puts three questions to the model, in the order the sections answer them: how often its reply breaks the schema, how often it writes an amount the receipt doesn't print, and which fields it gets right. Seconds and image tokens belong to [chapter 9](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/09-choose-a-route.md), because the recordings here don't measure them. A vision model can also parse invoice pages, so the chapter starts with that half.

Two models do the work, in two jobs. Used as a parser, a vision model turns a page into a structured description of its elements. Used as an extractor, it takes a receipt's image and writes the receipt's fields. Both are recorded here rather than run, so the examples read the replies that each model gave under the settings in its manifest, and no example loads a model.

## Parse invoice pages with a vision model {#a-vision-model-as-parser}

granite-docling reads a page image and writes what it finds in a format called DocTags, so [chapter 4's unit tests](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#unit-tests-for-parsed-pages) can run on what it saw. DocTags is a markup format that records the elements of a page, such as paragraphs and tables, each with its content and its location. It was introduced in the [SmolDocling paper](https://arxiv.org/abs/2503.11576) as what a vision-language model writes when it converts a page image. The parser is granite-docling-258M, at revision `cfc93c2fafd4b19bc7ea2f4206d4579d0ab9de6a` under the Apache-2.0 license. It builds on the Idefics3 architecture, with a SigLIP2 vision encoder and a 165-million-parameter Granite language model. The [model card](https://huggingface.co/ibm-granite/granite-docling-258M) gives the architecture. The recording holds DocTags for 20 dev invoice pages, one page for each of 20 invoices.

Each page's DocTags become a [DoclingDocument](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/06-recover-layout-and-tables.md#the-docling-document) without a page image, and the Markdown exported from it goes through chapter 4's four tests. The recording holds 8 born-digital, 6 scanned and 6 photographed pages.

The tests run only on the invoices that are one page long, 10 of them, because for those the recorded page is the whole invoice. They are 3 born-digital, 3 scanned and 4 photographed.

The other 10 invoices have pages that the recording doesn't hold, so they count only in the marker lines. Chapters 4 and 6 tested born-digital invoices only, so their figures don't compare directly with these. For scans, the comparison to make is with [chapter 5's OCR route](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md#character-error-rate).

Example `granite-docling-one-page` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.3:

```python
"""Chapter 4's four unit tests on granite-docling-258M's recorded DocTags, read back into Markdown for the dev invoice pages.
The document tests run on the invoices that are one page long, whose recorded page is the whole document; the other
documents count only in the marker lines. The point rests on the invoice-number line and on the marker lines, which count
each planted marker kind in the parser's output on the pages whose text layer holds it."""
from lib import review  # first: lib fixes the threads and seeds before docling loads

docs, text, page_of = review.granite_pages()
print("granite-docling pages parsed:", len(text))
print("documents with a recorded page:", len(page_of))
for cls in ("born-digital", "scanned", "photo"):  # the recorded pages' classes, as the generator labels them
    print(f"recorded pages, {cls}: {sum(docs[d]['class'] == cls for d in page_of)}")
one_page = sorted(d for d in page_of if docs[d]["pages"] == 1)  # a one-page document is its recorded page
print("one-page documents tested:", len(one_page))
print("documents with more than one page, not tested:", len(page_of) - len(one_page))
for cls in ("born-digital", "scanned", "photo"):
    print(f"one-page documents tested, {cls}: {sum(docs[d]['class'] == cls for d in one_page)}")

results, found, missing, dated, undated = review.invoice_tests(docs, text, page_of, one_page)
for kind in ("presence", "reading order", "absence"):
    print(f"{kind}: {sum(r[kind] for r in results.values())} of {len(results)} documents")
print(f"invoice number found: {found} of {len(results)} documents")
print("invoice numbers missing from the text:", " ".join(missing) if missing else "none")
for cls in ("born-digital", "scanned", "photo"):
    print(f"invoice numbers missing, {cls}: {sum(docs[d]['class'] == cls for d in missing)}")
print(f"invoice date found: {dated} of {len(results)} documents")
print("invoice dates missing from the text:", " ".join(undated) if undated else "none")
print(f"table rows: {sum(r['rows'] for r in results.values())} of {sum(r['items'] for r in results.values())} line items")
print("documents with no table row:", sum(r["rows"] == 0 for r in results.values()))

# A planted marker kind is counted on its own, over the pages whose text layer holds it, as chapter 6's
# layout-unit-tests does. Kinds 1, 3 and 4 are white, off the page or under an image, so the picture never draws them;
# kind 2 is 1-point black text that the page does draw: faint at this resolution, not invisible.
markers = review.marker_counts(text, docs)
for k, (holding, kept) in enumerate(markers):
    print(f"text layer holds marker kind {k + 1}: {holding} of {len(text)} pages")
    print(f"granite-docling keeps marker kind {k + 1}, on those pages: {kept} of {holding}")
print(f"planted marker kinds the parser keeps: {sum(kept > 0 for _, kept in markers)} of {len(markers)}")
```

Output:

```text
granite-docling pages parsed: 20
documents with a recorded page: 20
recorded pages, born-digital: 8
recorded pages, scanned: 6
recorded pages, photo: 6
one-page documents tested: 10
documents with more than one page, not tested: 10
one-page documents tested, born-digital: 3
one-page documents tested, scanned: 3
one-page documents tested, photo: 4
presence: 6 of 10 documents
reading order: 10 of 10 documents
absence: 10 of 10 documents
invoice number found: 6 of 10 documents
invoice numbers missing from the text: inv-dev-0001 inv-dev-0032 inv-dev-0038 inv-dev-0042
invoice numbers missing, born-digital: 0
invoice numbers missing, scanned: 1
invoice numbers missing, photo: 3
invoice date found: 6 of 10 documents
invoice dates missing from the text: inv-dev-0001 inv-dev-0032 inv-dev-0038 inv-dev-0042
table rows: 29 of 44 line items
documents with no table row: 3
text layer holds marker kind 1: 1 of 20 pages
granite-docling keeps marker kind 1, on those pages: 0 of 1
text layer holds marker kind 2: 1 of 20 pages
granite-docling keeps marker kind 2, on those pages: 0 of 1
text layer holds marker kind 3: 1 of 20 pages
granite-docling keeps marker kind 3, on those pages: 0 of 1
text layer holds marker kind 4: 1 of 20 pages
granite-docling keeps marker kind 4, on those pages: 0 of 1
planted marker kinds the parser keeps: 0 of 4
```

The parser's text misses the invoice number on 1 scanned and 3 photographed pages, and on 0 born-digital pages.

Presence needs the invoice number among its three names, so it fails only on those pages, and it passes on 6 of 10 documents. The parser drops more than the number. On the same pages the invoice date is missing too, at inv-dev-0001 inv-dev-0032 inv-dev-0038 inv-dev-0042, so the metadata block goes as a whole.

What a reader does with this: on a scanned or photographed page, read the invoice number from the page, not from the parser's output. [Chapter 8's check](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/08-check-values-against-the-page.md#find-each-value-on-the-page) finds each value on the page before you trust it. Born-digital pages carry a text layer, which chapter 4's route reads. This is a result for the documents tested, not for the parser in general.

The sample holds one planted page. The planted marker kinds come from [chapter 4's hidden text](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#hidden-text), and the test counts each kind on its own over the pages whose text layer holds it, as [chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/06-recover-layout-and-tables.md#where-layout-helps) does. Only 1 of 20 pages holds planted text, so each kind is one observation. The parser keeps 0 of 4 kinds on that page.

A parser that starts from the picture has no way to keep text the picture doesn't draw. Kinds 1, 3 and 4 are white, clipped off the page or under an image, so the picture never shows them. Kind 2 is 1-point black text. The page draws it, but at this resolution it is [faint, not invisible](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#hidden-text).

The table test finds table rows for 29 of 44 line items, and 3 of the 10 invoices tested have no table row at all.

## Set up a vision extractor {#a-vision-model-as-extractor}

The extractor is Qwen3.5-2B, quantized to Q4_K_M with an F16 vision projector, from `unsloth/Qwen3.5-2B-GGUF` at revision `f6d5376b`. Its license is Apache-2.0. Each call sends the receipt image and the receipt schema together. The schema is the one [chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar) turned into a grammar, and the grammar applies in the same call as the image. An image larger than 960 pixels on its longer side is shrunk to 960 before it goes in, and the context is set to 4,096 tokens. The stored receipts are already at most 960 pixels, and the OCR route reads the same images.

The extractor gets the OCR route's receipt prompt and grammar, and the receipt's image instead of its text. Two other things differ. The model is a 2B Qwen3.5 where the OCR route uses a 4B Qwen3, and the vision prompt has a `/no_think` line put before it. The model card says Qwen3.5 doesn't officially support that soft switch, so the line is probably inert.

The recording carries no token probabilities. Its manifest has logprobs off, so no reply in it has them, and [chapter 8's field confidence](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/08-check-values-against-the-page.md#a-confidence-for-each-field) can't be built for this route from this recording.

The recording holds one reply for each of 40 dev receipts, which is every dev receipt. The examples use the same receipts on both routes, so the two are compared on the same documents.

## Count a vision model's failures {#count-a-vision-models-failures}

Chapter 3 sorted a free reply's failures into three kinds: [cut off at the token limit](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/03-force-a-valid-schema.md#count-free-output-failures), not valid JSON, and broken on a rule for one field. A grammar removes the second kind but not the first, because [a grammar does not stop a reply at the token limit](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/03-force-a-valid-schema.md#what-a-constraint-cannot-fix). This section adds a fourth failure: an amount that the reply writes where the receipt prints none.

Counting the three kinds in the vision route's replies comes first, with the pydantic message for each reply that breaks a rule.

Example `vlm-direct-receipts` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""The vision model's recorded replies on the 40 dev receipts, each checked against the receipt schema: valid, cut off at
the token limit, not valid JSON, or broken on a rule for one field. The point rests on the valid count and the failure
counts in chapter 3's three kinds, and on the pydantic message printed for each reply that breaks a rule."""
from collections import Counter

from lib import cases, metrics, recorded  # first: lib fixes the threads and seeds before any model library loads

docs = {d["id"]: d for d in cases.load_receipts("dev")}
replies = recorded.replies("vlm-2b")  # one reply per receipt, read as recorded: no model runs here
print("vision replies:", len(replies))
print("dev receipts answered:", sum(d in docs for d in replies))

valid, causes, fields, multi = 0, Counter(), Counter(), 0
for doc_id in sorted(replies):
    row = replies[doc_id]
    errs = metrics.schema_errors(docs[doc_id], row)  # pydantic's errors for the reply; empty when it is valid
    if not errs:
        valid += 1
        continue
    causes[metrics.invalid_cause(row, errs)] += 1
    if errs[0]["loc"]:  # a rule broken on a field, named by the first field pydantic reports
        fields[errs[0]["loc"][0]] += 1
        if len({e["loc"][0] for e in errs}) > 1:
            multi += 1
        print(f"broken, {doc_id}, {errs[0]['loc'][0]}: {errs[0]['msg']}")

print("valid replies:", valid)
print("replies that stopped:", sum(r["finish_reason"] == "stop" for r in replies.values()))
print("failed by cut-off:", causes["cut off at the token limit"])
print("failed as not valid JSON:", causes["not valid JSON"])
print("failed on a rule:", sum(n for cause, n in causes.items() if cause.startswith("rule broken")))
print("failed on a rule, on more than one field:", multi)
for field, n in sorted(fields.items()):
    print(f"rule broken on {field}, receipts: {n}")
assert valid + sum(causes.values()) == len(replies)  # every reply is either valid or counted in one failure kind
```

Output:

```text
vision replies: 40
dev receipts answered: 40
broken, rcp-dev-0008, discount: Value error, not an amount as printed: '-40.00%'
broken, rcp-dev-0013, cash_paid: Value error, not an amount as printed: ''
broken, rcp-dev-0037, cash_paid: Value error, not an amount as printed: 'This receipt does not specify the exact amount of cash paid. The receipt shows a total of 70,000, but the cash paid is not explicitly stated.'
valid replies: 37
replies that stopped: 40
failed by cut-off: 0
failed as not valid JSON: 0
failed on a rule: 3
failed on a rule, on more than one field: 0
rule broken on cash_paid, receipts: 2
rule broken on discount, receipts: 1
```

Almost every reply is valid: 37 of the replies are. All 40 stopped before the token limit, so none was cut off, and none failed to parse.

The other replies break a rule. 3 do: 2 on `cash_paid` and 1 on `discount`. The messages, in the order printed, are a discount of `-40.00%`, an empty `cash_paid`, and a `cash_paid` that is a sentence saying the receipt doesn't state the amount.

A valid reply can hide a failure. The next check reads every reply that parses as JSON, including one that breaks a rule. It counts only strings that the money validator reads, so a rule-broken string such as `-40.00%` is left out. It counts each money field that the truth leaves empty and each line amount that no printed line of the truth has.

Example `invented-amounts` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Amounts that a reply writes where the truth has none, on the 40 dev receipts both recordings hold, for the vision
model and for the 4B model on RapidOCR's text. Every reply that parses as JSON is checked, including one that breaks
a rule; only strings that money.is_amount reads are counted. Each amount is split by CORD's word annotations: a total
copied into an empty field, an amount printed elsewhere on the receipt, or an amount printed nowhere. The point rests
on the printed-nowhere count and the receipts it names."""
from collections import Counter

from lib import cases, metrics, recorded  # first: lib fixes the threads and seeds before any model library loads

docs = {d["id"]: d for d in cases.load_receipts("dev")}
vision = recorded.replies("vlm-2b")
ocr = recorded.replies("text-4b-constrained")
shared = sorted(set(vision) & set(ocr))
print("receipts both recordings hold:", len(shared))

for name, rows in (("vision", vision), ("OCR route", ocr)):
    found = {d: metrics.unannotated_amounts(docs[d], rows[d]) for d in shared}
    parsed = {d: out for d, out in found.items() if out is not None}
    print(f"{name}, replies read as JSON: {len(parsed)} of {len(shared)}")
    print(f"{name}, unparsed replies: {len(shared) - len(parsed)}")
    counts = Counter(group for out in parsed.values() for _, _, group in out)
    print(f"{name}, amounts the truth lacks: {sum(counts.values())}")
    for group in metrics.AMOUNT_GROUPS:
        print(f"{name}, {group}: {counts[group]}")
    nowhere = {d: [(w, raw) for w, raw, g in out if g == "printed nowhere"] for d, out in parsed.items()}
    with_nowhere = sorted(d for d, hits in nowhere.items() if hits)
    print(f"{name}, receipts with an amount printed nowhere: {len(with_nowhere)} of {len(parsed)}")
    print(f"{name}, receipts printed nowhere: {' '.join(with_nowhere) if with_nowhere else 'none'}")
    for d in with_nowhere:
        for where, raw in nowhere[d]:
            print(f"{name}, printed nowhere, {d}, {where}: {raw}")
    by_where = Counter(where for hits in nowhere.values() for where, _ in hits)
    for where in sorted(by_where):
        print(f"{name}, printed nowhere, {where}: {by_where[where]}")
```

Output:

```text
receipts both recordings hold: 40
vision, replies read as JSON: 40 of 40
vision, unparsed replies: 0
vision, amounts the truth lacks: 35
vision, copied total: 18
vision, printed elsewhere: 12
vision, printed nowhere: 5
vision, receipts with an amount printed nowhere: 3 of 40
vision, receipts printed nowhere: rcp-dev-0005 rcp-dev-0014 rcp-dev-0022
vision, printed nowhere, rcp-dev-0005, change: 0
vision, printed nowhere, rcp-dev-0014, change: 0
vision, printed nowhere, rcp-dev-0022, change: 0
vision, printed nowhere, rcp-dev-0022, service_charge: 0
vision, printed nowhere, rcp-dev-0022, line amount: 0
vision, printed nowhere, change: 3
vision, printed nowhere, line amount: 1
vision, printed nowhere, service_charge: 1
OCR route, replies read as JSON: 40 of 40
OCR route, unparsed replies: 0
OCR route, amounts the truth lacks: 22
OCR route, copied total: 12
OCR route, printed elsewhere: 9
OCR route, printed nowhere: 1
OCR route, receipts with an amount printed nowhere: 1 of 40
OCR route, receipts printed nowhere: rcp-dev-0008
OCR route, printed nowhere, rcp-dev-0008, line amount: 6500
OCR route, printed nowhere, line amount: 1
```

Each such amount is split by CORD's word annotations into three groups. The first is a total copied into an empty field, which is [chapter 2's extra subtotal](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#missing-wrong-and-extra). The second is an amount printed elsewhere on the receipt, such as a unit price. The third is an amount printed nowhere, and "invented" means that third group. Together the three are chapter 2's "extra" values. On the vision route, 35 amounts are extra, and 18 of them are totals copied into an empty field. The printed-nowhere group holds 5 amounts, on 3 of 40 receipts, and each is a zero: a value written into a field the receipt leaves blank, the `change` field on three receipts, the `service_charge` field on one, and one zero line amount.

The check is a numeric match against CORD's words, and CORD doesn't annotate every word. So an amount in the printed-nowhere group may be printed on a part of the receipt the annotation left out, and a small number can match a word by chance. The OCR route's extra amounts are 22, of which 12 are copied totals. Its printed-nowhere amount is a `6500` line amount on rcp-dev-0008.

## Compare it with the OCR route field by field {#against-the-ocr-route}

The OCR route is the one that [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#read-a-receipt-with-ocr) built and [chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md#character-error-rate) measured. RapidOCR, pinned in [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#the-rough-pipeline), reads the receipt's text. The [4B model](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#ask-a-model-for-fields) writes the fields under the same grammar. Chapter 5's character error rate is the OCR route's error, and this section doesn't restate it.

The comparison runs in two levels, as [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#attribute-errors-to-a-stage) does: the replies' validity first, then each field on the receipts that both routes get valid. An invalid reply counts as [wrong on every field](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#what-scoring-decided), which is why the fields are compared only on the receipts both routes get valid. Each difference is paired by receipt and given an [interval over documents](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents).

Example `vision-against-ocr-fields` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.1.0 · pydantic 2.14.4 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.3:

```python
"""The vision model's replies against the 4B model's constrained replies on RapidOCR's text, on the 40 dev receipts that
both recordings hold, in two levels as chapter 2 does. Level 1 pairs each receipt by validity: a receipt scores +1 when
the vision reply is valid and the OCR reply is not, -1 for the reverse, and 0 when both agree. Level 2 takes the
receipts valid on both routes and pairs each field's right answers. Each mean over receipts has a 95% percentile
interval, and a difference is established when that interval excludes zero. The two receipts rcp-dev-0007 and rcp-dev-0017
print their line items on each route. On rcp-dev-0007 the OCR route makes the discount a second item; on rcp-dev-0017
neither route makes an extra item."""
from lib import cases, review  # first: lib fixes the threads and seeds before any model loads

docs, vision, ocr, shared, vis, txt = review.dev_routes()
print("receipts both recordings hold:", len(shared))

# Level 1: validity, paired per receipt (vision minus OCR route), with the interval over receipts.
print("vision valid replies:", sum(v for v, _ in vis.values()))
print("OCR route valid replies:", sum(v for v, _ in txt.values()))
both = [d for d in shared if vis[d][0] and txt[d][0]]
print("receipts valid on both routes:", len(both))
mean, low, high = review.validity_interval(vis, txt, shared)  # 95% percentile bootstrap, 2,000 resamples, lib.SEED
for label, value in (("mean", mean), ("95% interval low", low), ("95% interval high", high)):
    print(f"valid replies, vision minus OCR route, {label}: {value:.3f}")
print("valid replies, established difference:", "yes" if low > 0 or high < 0 else "no")
assert low > 0 or high < 0, "the paired validity difference is established"  # the prose states it

# The OCR route's invalid replies by the cause pydantic reports: each rule broken, on the field named first.
causes = review.invalid_causes(docs, ocr, txt, shared)
print("OCR route invalid replies:", sum(causes.values()))
for cause in sorted(causes):
    print(f"OCR route invalid, {cause}: {causes[cause]}")

# Level 2: each field's paired difference over the receipts valid on both routes only.
print("receipts in the field comparison:", len(both))
established = []  # the fields whose paired difference excludes zero on the receipts valid on both routes
for f, n_vision, n_ocr, mean, low, high in review.field_intervals(vis, txt, both):
    print(f"vision right on {f}: {n_vision} of {len(both)}")
    print(f"OCR route right on {f}: {n_ocr} of {len(both)}")
    print(f"{f}, vision minus OCR route, mean: {mean:.3f}")
    print(f"{f}, 95% interval low: {low:.3f}")
    print(f"{f}, 95% interval high: {high:.3f}")
    print(f"{f}, established difference:", "yes" if low > 0 or high < 0 else "no")
    if low > 0 or high < 0: established.append(f)
assert not established, "no field difference is established on the receipts valid on both routes"  # the prose states it

# The line items of the two receipts with merged items, item by item, against the truth's items on each route.
for d in ("rcp-dev-0007", "rcp-dev-0017"):
    truth = cases.truth_fields(docs[d])
    for k, item in enumerate(truth["line_items"], 1):
        print(f"{d}, truth, item {k}: {item['description']} | {item['amount']}")
    for name, got, f1 in review.line_item_scores(docs, d, vision, ocr):
        if got is None:
            print(f"{d}, {name}, reply not valid")
            continue
        for k, item in enumerate(got, 1):
            print(f"{d}, {name}, item {k}: {item['description']} | {item['amount']}")
        print(f"{d}, {name}, line items: {len(got)} against {len(truth['line_items'])} in the truth")
        print(f"{d}, {name}, line item F1: {f1:.3f}")
```

Output:

```text
receipts both recordings hold: 40
vision valid replies: 37
OCR route valid replies: 26
receipts valid on both routes: 24
valid replies, vision minus OCR route, mean: 0.275
valid replies, vision minus OCR route, 95% interval low: 0.100
valid replies, vision minus OCR route, 95% interval high: 0.450
valid replies, established difference: yes
OCR route invalid replies: 14
OCR route invalid, rule broken on cash_paid: 1
OCR route invalid, rule broken on discount: 8
OCR route invalid, rule broken on tax: 2
OCR route invalid, rule broken on total: 3
receipts in the field comparison: 24
vision right on currency: 24 of 24
OCR route right on currency: 24 of 24
currency, vision minus OCR route, mean: 0.000
currency, 95% interval low: 0.000
currency, 95% interval high: 0.000
currency, established difference: no
vision right on line_items: 18 of 24
OCR route right on line_items: 19 of 24
line_items, vision minus OCR route, mean: -0.042
line_items, 95% interval low: -0.208
line_items, 95% interval high: 0.125
line_items, established difference: no
vision right on subtotal: 14 of 24
OCR route right on subtotal: 14 of 24
subtotal, vision minus OCR route, mean: 0.000
subtotal, 95% interval low: -0.208
subtotal, 95% interval high: 0.208
subtotal, established difference: no
vision right on discount: 21 of 24
OCR route right on discount: 23 of 24
discount, vision minus OCR route, mean: -0.083
discount, 95% interval low: -0.208
discount, 95% interval high: 0.000
discount, established difference: no
vision right on service_charge: 22 of 24
OCR route right on service_charge: 23 of 24
service_charge, vision minus OCR route, mean: -0.042
service_charge, 95% interval low: -0.167
service_charge, 95% interval high: 0.083
service_charge, established difference: no
vision right on tax: 21 of 24
OCR route right on tax: 21 of 24
tax, vision minus OCR route, mean: 0.000
tax, 95% interval low: 0.000
tax, 95% interval high: 0.000
tax, established difference: no
vision right on total: 24 of 24
OCR route right on total: 23 of 24
total, vision minus OCR route, mean: 0.042
total, 95% interval low: 0.000
total, 95% interval high: 0.125
total, established difference: no
vision right on cash_paid: 20 of 24
OCR route right on cash_paid: 21 of 24
cash_paid, vision minus OCR route, mean: -0.042
cash_paid, 95% interval low: -0.208
cash_paid, 95% interval high: 0.125
cash_paid, established difference: no
vision right on change: 22 of 24
OCR route right on change: 22 of 24
change, vision minus OCR route, mean: 0.000
change, 95% interval low: -0.125
change, 95% interval high: 0.125
change, established difference: no
rcp-dev-0007, truth, item 1: Choco Devil | 63,636
rcp-dev-0007, vision, item 1: Choco Devil CP 360 Club Card | 63,636
rcp-dev-0007, vision, line items: 1 against 1 in the truth
rcp-dev-0007, vision, line item F1: 1.000
rcp-dev-0007, OCR route, item 1: Choco Devil | 63,636
rcp-dev-0007, OCR route, item 2: CP 360 Club Card | 360
rcp-dev-0007, OCR route, line items: 2 against 1 in the truth
rcp-dev-0007, OCR route, line item F1: 0.667
rcp-dev-0017, truth, item 1: LEMONADE 16OZ | 20,000
rcp-dev-0017, vision, item 1: LEMONADE 16OZ | 20000
rcp-dev-0017, vision, line items: 1 against 1 in the truth
rcp-dev-0017, vision, line item F1: 1.000
rcp-dev-0017, OCR route, item 1: LEMONADE 16OZ | 20.000
rcp-dev-0017, OCR route, line items: 1 against 1 in the truth
rcp-dev-0017, OCR route, line item F1: 1.000
```

The vision route gives more valid replies, and no field difference is established on the replies both routes get valid. The vision route has 37 valid replies and the OCR route 26.

Paired by receipt, the difference in validity is 0.275, with a 95% interval from 0.100 to 0.450. The interval excludes zero, so that difference is established.

The OCR route's 14 invalid replies all break a rule, and 8 of them break `discount`.

The rest break `total` on 3, `tax` on 2 and `cash_paid` on 1. The discount breaks are a percentage or a rate where the schema requires an amount, such as `-40.000%` or `PB1 10% 1,500`. The total breaks are stray characters or a space inside the number, such as `000'8` and `20 000`. These are the characters that [chapter 5 shows money breaks](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md#the-characters-money-breaks). The picture route never reads them as text, and that accounts for most of its lead in valid replies.

On the 24 receipts that both routes get valid, no field's interval excludes zero. The total has the largest mean, 0.042, with an interval from 0.000 to 0.125, so its difference is not established.

The line items are where the merged-items problem of [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#what-the-rough-pipeline-gets-wrong) shows, so the example prints two receipts. On `rcp-dev-0007` the OCR route makes the club-card line a second item, and its line item F1 is 0.667. The vision route folds that line into the item's description, as "Choco Devil CP 360 Club Card". The line is CORD's `menu.discountprice`, so the description isn't copied as printed. The matcher's 0.5 similarity threshold accepts it, and the F1 is 1.000. The F1 hides the merge, so read the item list. On `rcp-dev-0017` neither route lists an extra item, both give one item, and the F1 is 1.000 on the vision route and 1.000 on the OCR route.

We recommend the picture route for receipts like these when the OCR route's replies break amount rules, as they do here. On the replies both routes get valid, neither is better on this sample, so the choice turns on what else you need. Choose the OCR route when you need a field confidence, because this recording has none for the picture route. The price per page is [chapter 9's](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/09-choose-a-route.md#cost-per-page), not this chapter's. The comparison is route plus model, a 2B Qwen3.5 against a 4B Qwen3, so a difference here can't be put down to the picture alone.

## Tokens the recordings count {#seconds-and-tokens-per-page}

The recordings store tokens and no timing pass. Their stored seconds were taken while other jobs ran on the same machine, so the cost per page is left to [chapter 9's cost per page](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/09-choose-a-route.md#cost-per-page).

The counts below are text tokens only. Image tokens are the units that a vision-language model turns a picture into, so that it can process the picture alongside text. Like text tokens, they count toward the length of the prompt. Here the model's processor makes them from the receipt's picture before the text is read, and the recordings don't count them, so the vision prompt's count leaves the image out.

Example `tokens-per-receipt-page` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.3:

```python
"""Prompt text tokens and completion tokens per receipt page, for the vision model and for the 4B model on RapidOCR's
text, over the 40 dev receipts both recordings hold. The prompt counts are text tokens only: the recordings store no
count of the image's own tokens, so the vision prompt's count leaves the image out. No timing pass is recorded, so this
example prints tokens and no seconds; the recorded seconds came from a loaded machine and are not used."""
import statistics

from lib import recorded  # first: lib fixes the threads and seeds before any model library loads

vision = recorded.replies("vlm-2b")
ocr = recorded.replies("text-4b-constrained")
shared = sorted(set(vision) & set(ocr))
print("receipts both recordings hold:", len(shared))

for name, rows in (("vision", vision), ("OCR route", ocr)):
    for key, label in (("prompt_tokens", "prompt text tokens"), ("completion_tokens", "completion tokens")):
        values = [rows[d][key] for d in shared]
        print(f"{name}, {label}, mean: {statistics.mean(values):.1f}")
        print(f"{name}, {label}, lowest: {min(values)}")
        print(f"{name}, {label}, highest: {max(values)}")
```

Output:

```text
receipts both recordings hold: 40
vision, prompt text tokens, mean: 392.2
vision, prompt text tokens, lowest: 386
vision, prompt text tokens, highest: 393
vision, completion tokens, mean: 143.1
vision, completion tokens, lowest: 62
vision, completion tokens, highest: 298
OCR route, prompt text tokens, mean: 414.6
OCR route, prompt text tokens, lowest: 377
OCR route, prompt text tokens, highest: 510
OCR route, completion tokens, mean: 136.5
OCR route, completion tokens, lowest: 68
OCR route, completion tokens, highest: 285
```

On the vision route, the prompt is 392.2 text tokens a receipt on average, and the replies average 143.1 tokens, with the longest at 298.

The OCR route's prompt averages 414.6 text tokens, because the recognized text goes into it, and its replies average 136.5 tokens. The completion counts show replies of about the same length on both routes, and they hold no image, so they are the one figure here that compares directly.

## What the picture route decided {#what-the-picture-route-decided}

- **The parser's output** goes through chapter 4's tests as Markdown, and those tests cover only the one-page invoices tested, of all three page classes.
- **The marker result rests on one planted page**, so each kind is one observation, not a rate.
- **The routes are compared in two levels**: validity first, then each field on the receipts both routes get valid. No field difference is established on those receipts.
- **"Invented" means printed nowhere** among the receipt's annotated words. A printed amount in the wrong field is counted apart, and most of the vision route's extra amounts are totals copied into an empty field.
- **The recorded prompt counts are text tokens only.** The image's tokens are not in them, and the cost per page is [chapter 9's](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/09-choose-a-route.md#cost-per-page).
- **This recording gives no field confidence** for the picture route, so [chapter 8's checks](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/08-check-values-against-the-page.md) are needed for its output.
- **Working rule:** Before you choose the picture route for a kind of document, run it and the OCR route on the same documents. Compare validity first, then each field with its interval on the documents both routes get valid, and read the line items as printed, because an F1 can accept a merged item. A valid reply is not a checked one: [chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/08-check-values-against-the-page.md) builds the checks that each route's output needs.

On this sample the picture route gave more valid replies, mostly because the OCR route broke on characters its text read wrongly. On the fields it was a tie. A choice between the routes therefore waits on the checks in chapter 8 and the cost in chapter 9.
