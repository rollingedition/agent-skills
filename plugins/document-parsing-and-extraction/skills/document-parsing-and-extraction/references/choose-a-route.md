---
title: "Document Parsing and Extraction"
chapter: "Choose a route for each document and field"
chapter_id: choose-a-route
book: document-parsing-and-extraction
edition: 2027.01.3
verified: 2027-01-01
edition_code: 1867-0GH4
canonical: https://rollingedition.com/document-parsing-and-extraction/choose-a-route
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Choose a route for each document and field,” chapter 9 of Document Parsing and Extraction, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/choose-a-route. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Choose a route for each document and field

Receipts, born-digital invoices and scanned invoices each suit a different reader, and no single route can be trusted for all three until it has been measured on each. This chapter compares several routes on the same documents, says which differences between them are real, and builds a router that sends each kind of document to the route that reads it best on the dev set. Then it runs that router once on the held-out set and reports what that run did, including where it could not test the router at all.

The finance desk, which we call the desk, reads an inbox that holds more than one kind of document. Receipts are photographs taken at a register. Born-digital invoices arrive with a text layer. Scanned and photographed invoices are page images with no text layer, and [chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#triage-the-inbox) sorts both as image-only, so this chapter calls the two groups together invoice images. Chapters 1 to 8 built the readers, the schema, the checks and the review queue, and each was measured on one route at a time. A route that reads receipts well can read scans badly, so the question for the desk is which route should read each kind of document, and whether that choice holds on documents it was not picked on.

## Routes side by side {#routes-side-by-side}

The routes here are the [routes](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#the-rough-pipeline) chapter 1 first set up: a reader turns the file into text or into a picture, a model answers, and a decoding sets how it writes. Four routes run on the dev set of 100 documents, which are 40 receipts and 60 invoices. The 4B route is the chapter 1 route with Qwen3-4B-Instruct-2507 under the grammar from [chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar). It reads every dev document, with RapidOCR 3.10.1 on receipts and scans, and the text layer through pypdf 7.4.2 on born-digital invoices. The 0.6B route is the same chapter 1 route with the smaller Qwen3-0.6B model. Docling, pinned as docling-slim 2.159.2, reads the invoices, and the 4B model answers from its text. The vision model route is [chapter 7's picture route](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/07-read-pages-with-a-vision-model.md#what-the-picture-route-decided): Qwen3.5-2B reads a photo of the receipt directly, with no text reader before it. When Docling finds no table on an invoice, the fallback to text lines that [chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/06-recover-layout-and-tables.md#table-structure) sets out applies to that invoice. Tesseract is not one of the routes; [chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md#character-error-rate) measured it alone. Pins and licenses for the libraries are in [chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/06-recover-layout-and-tables.md#pin-and-run-offline). In the code the routes carry the names `chapter-1-4b`, `chapter-1-06b`, `docling-4b` and `vlm-2b`, and the prose uses the reader's names for them.

Example `route-scoreboard` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Every route on the 100 dev documents, each paired against the best single route on the documents both cover. Validity
comes first, then document accuracy, then the fields of the documents valid both ways, as chapter 2 counts them. The
per-class lines pair each route with the best single route within one class; a difference is established only where its
95% interval excludes zero, and the interval is printed beside it so the reader can check."""
from lib import SEED, choose, routes  # first: lib fixes the threads and seeds

docs, scored = choose.dev_scores()
covering, best = choose.best_single(docs, scored)
print("dev documents:", len(docs))
print("routes covering every dev document:", ", ".join(covering))
print("best single route:", best)
print(f"seed: {SEED}")  # the bootstrap's seed, printed so the intervals can be reproduced

for route in routes.ROUTES:
    choose.route_lines(route, scored[route])
    if route == best:
        continue  # the reference has no difference from itself
    label = f"{route} minus {best}"
    shared = sorted(scored[route])  # every document this route covers, which the best single route covers too
    choose.validity(label, scored[route], scored[best], shared)
    choose.accuracy(label, scored[route], scored[best], shared)
    choose.both_valid(label, scored[route], scored[best], shared)

choose.class_lines(docs, scored, best)
```

Output:

```text
dev documents: 100
routes covering every dev document: chapter-1-4b, chapter-1-06b
best single route: chapter-1-4b
seed: 0
chapter-1-4b, documents covered: 100
chapter-1-4b, valid replies: 66
chapter-1-4b, valid share: 0.660
chapter-1-4b, cut-off replies (stopped at 1,024 tokens): 18
chapter-1-4b, document accuracy: 0.601
chapter-1-06b, documents covered: 100
chapter-1-06b, valid replies: 48
chapter-1-06b, valid share: 0.480
chapter-1-06b, cut-off replies (stopped at 1,024 tokens): 18
chapter-1-06b, document accuracy: 0.330
chapter-1-06b minus chapter-1-4b, validity difference: -0.180
chapter-1-06b minus chapter-1-4b, validity difference, 95% interval low: -0.270
chapter-1-06b minus chapter-1-4b, validity difference, 95% interval high: -0.080
chapter-1-06b minus chapter-1-4b, document accuracy difference: -0.271
chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval low: -0.349
chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval high: -0.184
chapter-1-06b minus chapter-1-4b, documents valid both ways: 43
chapter-1-06b minus chapter-1-4b, field accuracy difference on documents valid both ways: -0.176
chapter-1-06b minus chapter-1-4b, field accuracy difference on documents valid both ways, 95% interval low: -0.236
chapter-1-06b minus chapter-1-4b, field accuracy difference on documents valid both ways, 95% interval high: -0.119
docling-4b, documents covered: 60
docling-4b, valid replies: 39
docling-4b, valid share: 0.650
docling-4b, cut-off replies (stopped at 1,024 tokens): 18
docling-4b, document accuracy: 0.579
docling-4b minus chapter-1-4b, validity difference: -0.017
docling-4b minus chapter-1-4b, validity difference, 95% interval low: -0.083
docling-4b minus chapter-1-4b, validity difference, 95% interval high: 0.050
docling-4b minus chapter-1-4b, document accuracy difference: -0.037
docling-4b minus chapter-1-4b, document accuracy difference, 95% interval low: -0.099
docling-4b minus chapter-1-4b, document accuracy difference, 95% interval high: 0.022
docling-4b minus chapter-1-4b, documents valid both ways: 37
docling-4b minus chapter-1-4b, field accuracy difference on documents valid both ways: -0.037
docling-4b minus chapter-1-4b, field accuracy difference on documents valid both ways, 95% interval low: -0.058
docling-4b minus chapter-1-4b, field accuracy difference on documents valid both ways, 95% interval high: -0.019
vlm-2b, documents covered: 40
vlm-2b, valid replies: 37
vlm-2b, valid share: 0.925
vlm-2b, cut-off replies (stopped at 1,024 tokens): 0
vlm-2b, document accuracy: 0.783
vlm-2b minus chapter-1-4b, validity difference: 0.275
vlm-2b minus chapter-1-4b, validity difference, 95% interval low: 0.100
vlm-2b minus chapter-1-4b, validity difference, 95% interval high: 0.450
vlm-2b minus chapter-1-4b, document accuracy difference: 0.206
vlm-2b minus chapter-1-4b, document accuracy difference, 95% interval low: 0.053
vlm-2b minus chapter-1-4b, document accuracy difference, 95% interval high: 0.356
vlm-2b minus chapter-1-4b, documents valid both ways: 24
vlm-2b minus chapter-1-4b, field accuracy difference on documents valid both ways: -0.019
vlm-2b minus chapter-1-4b, field accuracy difference on documents valid both ways, 95% interval low: -0.069
vlm-2b minus chapter-1-4b, field accuracy difference on documents valid both ways, 95% interval high: 0.032
receipt, dev documents: 40
receipt, chapter-1-06b, documents: 40
receipt, chapter-1-06b minus chapter-1-4b, document accuracy difference: -0.164
receipt, chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval low: -0.256
receipt, chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval high: -0.078
receipt, vlm-2b, documents: 40
receipt, vlm-2b minus chapter-1-4b, document accuracy difference: 0.206
receipt, vlm-2b minus chapter-1-4b, document accuracy difference, 95% interval low: 0.053
receipt, vlm-2b minus chapter-1-4b, document accuracy difference, 95% interval high: 0.356
receipt, chapter-1-4b, document accuracy: 0.578
born-digital, dev documents: 20
born-digital, chapter-1-06b, documents: 20
born-digital, chapter-1-06b minus chapter-1-4b, document accuracy difference: -0.542
born-digital, chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval low: -0.735
born-digital, chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval high: -0.342
born-digital, docling-4b, documents: 20
born-digital, docling-4b minus chapter-1-4b, document accuracy difference: -0.019
born-digital, docling-4b minus chapter-1-4b, document accuracy difference, 95% interval low: -0.038
born-digital, docling-4b minus chapter-1-4b, document accuracy difference, 95% interval high: -0.004
born-digital, chapter-1-4b, document accuracy: 0.681
scan, dev documents: 40
scan, chapter-1-06b, documents: 40
scan, chapter-1-06b minus chapter-1-4b, document accuracy difference: -0.242
scan, chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval low: -0.381
scan, chapter-1-06b minus chapter-1-4b, document accuracy difference, 95% interval high: -0.106
scan, docling-4b, documents: 40
scan, docling-4b minus chapter-1-4b, document accuracy difference: -0.046
scan, docling-4b minus chapter-1-4b, document accuracy difference, 95% interval low: -0.142
scan, docling-4b minus chapter-1-4b, document accuracy difference, 95% interval high: 0.044
scan, chapter-1-4b, document accuracy: 0.585
```

The scoreboard scores every route with the rules of [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents). A reply is valid or not, as [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#score-the-rough-set) set out, and an invalid reply counts wrong on every field. Document accuracy here is the measure [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents) defines. The table holds each route's counts, which the example prints in full. The replies are recordings made on our machine, not live calls, as [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#ask-a-model-for-fields) says.

| Route | Documents | Valid replies | Cut off at the 1024-token limit |
| --- | --- | --- | --- |
| 4B route | 100 | 66 of 100 | 18 of 100 |
| 0.6B route | 100 | 48 of 100 | 18 of 100 |
| Docling | 60 | 39 of 60 | 18 of 60 |
| Vision model | 40 | 37 of 40 | 0 of 40 |

The 4B route is the best single route. It covers every dev document, and of the two routes that cover them all it has the higher document accuracy, at 0.601. Every cut-off reply is invalid, so each one counts wrong on every field. The 4B route and Docling were cut off on the same 18 invoices, and the 0.6B route had 18 cut-off replies. The vision model had none. [Chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#replay-the-cut-off-reply) explains how a cut-off reply is handled in the pipeline.

The 0.6B route is there to test a narrower question: whether a smaller model on the same reader is enough. On these dev documents it is not, and the rest of the chapter keeps the 4B route as the reference. The difference in document accuracy, 0.6B minus 4B, is -0.271, and it gives fewer valid replies, by -0.180. A difference counts as established only where its interval excludes zero, the rule [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/02-score-extraction-by-field.md#intervals-over-documents) sets out, and both of these do. The table below gives each paired difference with its interval.

Docling is a different case. On all 60 invoices, Docling minus the 4B route is -0.037 in document accuracy, and the two routes are not established as different on it. Restrict the comparison to the 37 documents where both routes give a valid reply, and the field difference is -0.037. On the documents that both routes parse, the 4B route gets more of the fields right. On the whole set, the scoreboard shows no established difference.

| Comparison, dev | Measure | Difference | 95% interval | Documents |
| --- | --- | --- | --- | --- |
| 0.6B route minus 4B route | validity | -0.180 | -0.270 to -0.080 | 100 |
| 0.6B route minus 4B route | document accuracy | -0.271 | -0.349 to -0.184 | 100 |
| Docling minus 4B route | document accuracy | -0.037 | -0.099 to 0.022 | 60 |
| Docling minus 4B route | field accuracy, documents valid both ways | -0.037 | -0.058 to -0.019 | 37 |

## Winners by field and class {#winners-by-field-and-class}

Pairing by document is what lets a class be judged on its own: both routes score the same documents, and each difference is taken over those documents. Each class gets its own lines, with the count of documents beside them. The paired intervals in the scoreboard name a winner where they exclude zero, for validity, for document accuracy, and for fields on the documents both routes parse validly. The per-field counts in the class example are descriptive: each field's right count sits beside the number of documents, and no field gets a winner from them.

Example `route-by-class` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Each field's right count per class and route on the dev documents: descriptive, with the count of documents beside every
figure and no interval. The per-field tables do not name a winner; the paired intervals in route-scoreboard do, and only
for document accuracy. A field counts right on a document only when the reply is valid and the value matches the truth,
so an invalid reply counts wrong on every field, as chapter 2 counts it."""
from lib import routes  # first: lib fixes the threads and seeds before any numerical library loads

docs = routes.dev_docs()
by_id = {d["id"]: d for d in docs}

for cls in routes.CLASSES:
    ids = [d["id"] for d in docs if routes.doc_class(by_id[d["id"]]) == cls]
    print(f"{cls}, dev documents: {len(ids)}")
    for route in routes.ROUTES:
        scored = routes.scores(route, docs)
        here = {d: scored[d] for d in ids if d in scored}
        if not here:
            continue  # the route does not read this class
        n = len(here)
        print(f"{cls}, {route}, documents: {n}")
        print(f"{cls}, {route}, valid replies: {sum(x['valid'] for x in here.values())} of {n}")
        print(f"{cls}, {route}, cut-off replies: {sum(x['cut_off'] for x in here.values())} of {n}")
        fields = list(next(iter(here.values()))["status"])
        for field in fields:
            right = sum(x["status"][field] == "right" for x in here.values())
            print(f"{cls}, {route}, {field}: right {right} of {n}")
```

Output:

```text
receipt, dev documents: 40
receipt, chapter-1-4b, documents: 40
receipt, chapter-1-4b, valid replies: 26 of 40
receipt, chapter-1-4b, cut-off replies: 0 of 40
receipt, chapter-1-4b, currency: right 26 of 40
receipt, chapter-1-4b, line_items: right 21 of 40
receipt, chapter-1-4b, subtotal: right 16 of 40
receipt, chapter-1-4b, discount: right 25 of 40
receipt, chapter-1-4b, service_charge: right 25 of 40
receipt, chapter-1-4b, tax: right 23 of 40
receipt, chapter-1-4b, total: right 25 of 40
receipt, chapter-1-4b, cash_paid: right 23 of 40
receipt, chapter-1-4b, change: right 24 of 40
receipt, chapter-1-06b, documents: 40
receipt, chapter-1-06b, valid replies: 28 of 40
receipt, chapter-1-06b, cut-off replies: 2 of 40
receipt, chapter-1-06b, currency: right 28 of 40
receipt, chapter-1-06b, line_items: right 15 of 40
receipt, chapter-1-06b, subtotal: right 13 of 40
receipt, chapter-1-06b, discount: right 2 of 40
receipt, chapter-1-06b, service_charge: right 18 of 40
receipt, chapter-1-06b, tax: right 18 of 40
receipt, chapter-1-06b, total: right 22 of 40
receipt, chapter-1-06b, cash_paid: right 17 of 40
receipt, chapter-1-06b, change: right 16 of 40
receipt, vlm-2b, documents: 40
receipt, vlm-2b, valid replies: 37 of 40
receipt, vlm-2b, cut-off replies: 0 of 40
receipt, vlm-2b, currency: right 37 of 40
receipt, vlm-2b, line_items: right 27 of 40
receipt, vlm-2b, subtotal: right 25 of 40
receipt, vlm-2b, discount: right 32 of 40
receipt, vlm-2b, service_charge: right 35 of 40
receipt, vlm-2b, tax: right 27 of 40
receipt, vlm-2b, total: right 36 of 40
receipt, vlm-2b, cash_paid: right 31 of 40
receipt, vlm-2b, change: right 32 of 40
born-digital, dev documents: 20
born-digital, chapter-1-4b, documents: 20
born-digital, chapter-1-4b, valid replies: 14 of 20
born-digital, chapter-1-4b, cut-off replies: 6 of 20
born-digital, chapter-1-4b, invoice_number: right 14 of 20
born-digital, chapter-1-4b, invoice_date: right 14 of 20
born-digital, chapter-1-4b, due_date: right 14 of 20
born-digital, chapter-1-4b, purchase_order: right 14 of 20
born-digital, chapter-1-4b, supplier_name: right 12 of 20
born-digital, chapter-1-4b, supplier_email: right 14 of 20
born-digital, chapter-1-4b, supplier_bank_account: right 14 of 20
born-digital, chapter-1-4b, buyer_name: right 13 of 20
born-digital, chapter-1-4b, currency: right 12 of 20
born-digital, chapter-1-4b, line_items: right 14 of 20
born-digital, chapter-1-4b, subtotal: right 14 of 20
born-digital, chapter-1-4b, tax: right 14 of 20
born-digital, chapter-1-4b, total: right 14 of 20
born-digital, chapter-1-06b, documents: 20
born-digital, chapter-1-06b, valid replies: 3 of 20
born-digital, chapter-1-06b, cut-off replies: 8 of 20
born-digital, chapter-1-06b, invoice_number: right 3 of 20
born-digital, chapter-1-06b, invoice_date: right 3 of 20
born-digital, chapter-1-06b, due_date: right 3 of 20
born-digital, chapter-1-06b, purchase_order: right 3 of 20
born-digital, chapter-1-06b, supplier_name: right 2 of 20
born-digital, chapter-1-06b, supplier_email: right 2 of 20
born-digital, chapter-1-06b, supplier_bank_account: right 3 of 20
born-digital, chapter-1-06b, buyer_name: right 2 of 20
born-digital, chapter-1-06b, currency: right 3 of 20
born-digital, chapter-1-06b, line_items: right 3 of 20
born-digital, chapter-1-06b, subtotal: right 3 of 20
born-digital, chapter-1-06b, tax: right 3 of 20
born-digital, chapter-1-06b, total: right 3 of 20
born-digital, docling-4b, documents: 20
born-digital, docling-4b, valid replies: 14 of 20
born-digital, docling-4b, cut-off replies: 6 of 20
born-digital, docling-4b, invoice_number: right 14 of 20
born-digital, docling-4b, invoice_date: right 14 of 20
born-digital, docling-4b, due_date: right 14 of 20
born-digital, docling-4b, purchase_order: right 14 of 20
born-digital, docling-4b, supplier_name: right 14 of 20
born-digital, docling-4b, supplier_email: right 14 of 20
born-digital, docling-4b, supplier_bank_account: right 14 of 20
born-digital, docling-4b, buyer_name: right 6 of 20
born-digital, docling-4b, currency: right 12 of 20
born-digital, docling-4b, line_items: right 14 of 20
born-digital, docling-4b, subtotal: right 14 of 20
born-digital, docling-4b, tax: right 14 of 20
born-digital, docling-4b, total: right 14 of 20
scan, dev documents: 40
scan, chapter-1-4b, documents: 40
scan, chapter-1-4b, valid replies: 26 of 40
scan, chapter-1-4b, cut-off replies: 12 of 40
scan, chapter-1-4b, invoice_number: right 26 of 40
scan, chapter-1-4b, invoice_date: right 26 of 40
scan, chapter-1-4b, due_date: right 25 of 40
scan, chapter-1-4b, purchase_order: right 20 of 40
scan, chapter-1-4b, supplier_name: right 25 of 40
scan, chapter-1-4b, supplier_email: right 26 of 40
scan, chapter-1-4b, supplier_bank_account: right 26 of 40
scan, chapter-1-4b, buyer_name: right 26 of 40
scan, chapter-1-4b, currency: right 16 of 40
scan, chapter-1-4b, line_items: right 12 of 40
scan, chapter-1-4b, subtotal: right 25 of 40
scan, chapter-1-4b, tax: right 25 of 40
scan, chapter-1-4b, total: right 26 of 40
scan, chapter-1-06b, documents: 40
scan, chapter-1-06b, valid replies: 17 of 40
scan, chapter-1-06b, cut-off replies: 8 of 40
scan, chapter-1-06b, invoice_number: right 17 of 40
scan, chapter-1-06b, invoice_date: right 17 of 40
scan, chapter-1-06b, due_date: right 14 of 40
scan, chapter-1-06b, purchase_order: right 11 of 40
scan, chapter-1-06b, supplier_name: right 14 of 40
scan, chapter-1-06b, supplier_email: right 17 of 40
scan, chapter-1-06b, supplier_bank_account: right 17 of 40
scan, chapter-1-06b, buyer_name: right 15 of 40
scan, chapter-1-06b, currency: right 7 of 40
scan, chapter-1-06b, line_items: right 3 of 40
scan, chapter-1-06b, subtotal: right 15 of 40
scan, chapter-1-06b, tax: right 15 of 40
scan, chapter-1-06b, total: right 16 of 40
scan, docling-4b, documents: 40
scan, docling-4b, valid replies: 25 of 40
scan, docling-4b, cut-off replies: 12 of 40
scan, docling-4b, invoice_number: right 25 of 40
scan, docling-4b, invoice_date: right 25 of 40
scan, docling-4b, due_date: right 25 of 40
scan, docling-4b, purchase_order: right 18 of 40
scan, docling-4b, supplier_name: right 20 of 40
scan, docling-4b, supplier_email: right 25 of 40
scan, docling-4b, supplier_bank_account: right 25 of 40
scan, docling-4b, buyer_name: right 14 of 40
scan, docling-4b, currency: right 14 of 40
scan, docling-4b, line_items: right 14 of 40
scan, docling-4b, subtotal: right 25 of 40
scan, docling-4b, tax: right 25 of 40
scan, docling-4b, total: right 25 of 40
```

On receipts, the vision model beats the 4B route on document accuracy, by 0.206, and that difference is established.

The lead is in valid replies, not in reading fields. The validity difference is 0.275, and the field difference on the 24 documents that both routes read validly is -0.019. The class table gives both intervals.

The vision route changes the model as well as the input, so this compares route and model together, as [chapter 7](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/07-read-pages-with-a-vision-model.md#what-the-picture-route-decided) found. The 0.6B route is behind the 4B route on receipts too, by -0.164.

On born-digital invoices, the 4B route leads Docling. Docling minus the 4B route is -0.019. That lead is established, but it is a small difference that a larger set could move.

The 0.6B route is far behind on these invoices, at -0.542, and it is the weakest route here. Of its replies on these invoices, 8 of 20 were cut off at the token limit.

On invoice images, the 4B route and Docling are not separated. Docling minus the 4B route is -0.046, and its interval includes zero.

Triage sent every scanned and photographed invoice to the image-only route: 20 of 20 scanned, and 20 of 20 photographed.

The 0.6B route is behind, at -0.242. Both the 4B route and Docling cut off many replies on invoice images: 12 of 40 for the 4B route, and 12 of 40 for Docling.

| Class and comparison | Measure | Difference | 95% interval | Documents |
| --- | --- | --- | --- | --- |
| Receipts, vision model minus 4B route | validity | 0.275 | 0.100 to 0.450 | 40 |
| Receipts, vision model minus 4B route | document accuracy | 0.206 | 0.053 to 0.356 | 40 |
| Receipts, vision model minus 4B route | field accuracy, documents valid both ways | -0.019 | -0.069 to 0.032 | 24 |
| Receipts, 0.6B route minus 4B route | document accuracy | -0.164 | -0.256 to -0.078 | 40 |
| Born-digital, Docling minus 4B route | document accuracy | -0.019 | -0.038 to -0.004 | 20 |
| Born-digital, 0.6B route minus 4B route | document accuracy | -0.542 | -0.735 to -0.342 | 20 |
| Invoice images, Docling minus 4B route | document accuracy | -0.046 | -0.142 to 0.044 | 40 |
| Invoice images, 0.6B route minus 4B route | document accuracy | -0.242 | -0.381 to -0.106 | 40 |

On the dev set, then, the 4B route has the higher mean on invoice images, though its lead over Docling is not established. The [router's rule](#route-with-triage) takes the route with the highest mean, so it sends invoice images to the 4B route. That is a choice made under uncertainty. The data do not separate the two routes on invoice images, and the [held-out run](#report-held-out-once) shows what the choice does and does not show.

## Cost per page {#cost-per-page}

This section prices each route in seconds per page, and counts the vision route's image tokens, which [chapter 7](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/07-read-pages-with-a-vision-model.md#what-the-picture-route-decided) left for this chapter. The seconds come from a timing pass recorded after the other recordings, on a machine with 4 vCPUs, 4 threads. They count model calls only, per page. Reading the file, by OCR or by Docling, is not in the timing pass, so each number is the model's share of a page and not the whole route's cost. The vision route and the 0.6B route were each timed on 39 of the 40 receipts.

Example `seconds-per-page` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""What each route costs per page, from the timing pass: the median seconds, prompt tokens and completion tokens per page
for each class a route reads, the image tokens for the vision route, and the router's seconds per page on the dev mix.
Seconds count model calls only: reading the file (OCR, Docling) is not in the timing pass."""
from lib import choose, recorded, routes  # first: lib fixes the threads and seeds before any numerical library loads

machine = recorded.manifest(choose.TIMING)["machine"]
print(f"machine: {machine['vcpus']} vCPUs, {machine['threads']} threads")
print("seconds count model calls only; reading the file (OCR, Docling) is not in the timing pass")
docs, dev = choose.dev_scores()
choice = routes.best_by_class(dev, docs)
for route, (_, classes) in routes.ROUTES.items():
    for cls in classes:
        c = choose.cost(route, cls, docs)
        print(f"{route}, {cls}, documents timed: {c['n']}")
        print(f"{route}, {cls}, median seconds per page: {choose.fixed(c['seconds'])}")
        print(f"{route}, {cls}, median prompt tokens per page: {choose.fixed(c['prompt'], 1)}")
        print(f"{route}, {cls}, median completion tokens per page: {choose.fixed(c['completion'], 1)}")
        if c["image"] is not None:
            print(f"{route}, {cls}, median image tokens per page: {choose.fixed(c['image'], 1)}")
mix = {cls: choose.cost(choice[cls], cls, docs) for cls in routes.CLASSES}  # the router's route for each class
for cls in routes.CLASSES:
    print(f"router, {cls}, route {choice[cls]}, median seconds per page: {choose.fixed(mix[cls]['seconds'])}")
weighted = sum(sum(routes.doc_class(d) == cls for d in docs) * mix[cls]["seconds"] for cls in routes.CLASSES) / len(docs)
print(f"router, dev-weighted mean seconds per page, over {len(docs)} documents: {choose.fixed(weighted)}")
```

Output:

```text
machine: 4 vCPUs, 4 threads
seconds count model calls only; reading the file (OCR, Docling) is not in the timing pass
chapter-1-4b, receipt, documents timed: 40
chapter-1-4b, receipt, median seconds per page: 22.33
chapter-1-4b, receipt, median prompt tokens per page: 406.5
chapter-1-4b, receipt, median completion tokens per page: 127.5
chapter-1-4b, born-digital, documents timed: 20
chapter-1-4b, born-digital, median seconds per page: 90.08
chapter-1-4b, born-digital, median prompt tokens per page: 780.0
chapter-1-4b, born-digital, median completion tokens per page: 451.0
chapter-1-4b, scan, documents timed: 40
chapter-1-4b, scan, median seconds per page: 93.72
chapter-1-4b, scan, median prompt tokens per page: 750.0
chapter-1-4b, scan, median completion tokens per page: 453.5
chapter-1-06b, receipt, documents timed: 39
chapter-1-06b, receipt, median seconds per page: 10.63
chapter-1-06b, receipt, median prompt tokens per page: 411.0
chapter-1-06b, receipt, median completion tokens per page: 144.0
chapter-1-06b, born-digital, documents timed: 20
chapter-1-06b, born-digital, median seconds per page: 45.25
chapter-1-06b, born-digital, median prompt tokens per page: 784.0
chapter-1-06b, born-digital, median completion tokens per page: 493.3
chapter-1-06b, scan, documents timed: 40
chapter-1-06b, scan, median seconds per page: 38.17
chapter-1-06b, scan, median prompt tokens per page: 754.0
chapter-1-06b, scan, median completion tokens per page: 413.0
docling-4b, born-digital, documents timed: 20
docling-4b, born-digital, median seconds per page: 95.18
docling-4b, born-digital, median prompt tokens per page: 814.0
docling-4b, born-digital, median completion tokens per page: 456.5
docling-4b, scan, documents timed: 40
docling-4b, scan, median seconds per page: 97.66
docling-4b, scan, median prompt tokens per page: 833.5
docling-4b, scan, median completion tokens per page: 455.5
vlm-2b, receipt, documents timed: 39
vlm-2b, receipt, median seconds per page: 45.92
vlm-2b, receipt, median prompt tokens per page: 393.0
vlm-2b, receipt, median completion tokens per page: 133.0
vlm-2b, receipt, median image tokens per page: 510.0
router, receipt, route vlm-2b, median seconds per page: 45.92
router, born-digital, route chapter-1-4b, median seconds per page: 90.08
router, scan, route chapter-1-4b, median seconds per page: 93.72
router, dev-weighted mean seconds per page, over 100 documents: 73.87
```

The recordings from earlier chapters hold tokens but no timing pass, and [chapter 7](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/07-read-pages-with-a-vision-model.md#what-the-picture-route-decided) notes that their stored seconds were taken while other jobs ran on the same machine. This section therefore uses only the timing pass. Seconds from a loaded machine would overstate the routes by different amounts, and no comparison between them could be trusted.

On receipts, the vision route takes 45.92 seconds per page at the median, against 22.33 for the 4B route. The 0.6B route is faster still, at 10.63 seconds, and it is the weakest reader on receipts.

On born-digital invoices the 4B route takes 90.08 seconds, and Docling takes 95.18. On invoice images the 4B route takes 93.72 and Docling takes 97.66.

Docling is not established as different from the 4B route on invoice images. Its model calls take a few seconds longer per page, a gap with no interval, and Docling's own reading time is not in the timing pass, so the choice of the 4B route rests on its higher mean and its shorter pipeline, not on a measured speed.

The vision route's prompt is the picture plus text. Its receipts send a median of 510.0 image tokens, beside a median of 393.0 text prompt tokens. The 4B route's receipts carry 406.5 text prompt tokens and no image, so the two prompts cannot be compared by their text alone.

The router sends receipts to the vision route and invoices to the 4B route. Its dev-weighted mean is 73.87 seconds per page over the dev documents.

Example `route-accuracy-by-seconds` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pillow 13.1.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Dev document accuracy against median seconds per page, one point per route and class, from the timing recording without
its after-load rows. The router's route for each class is drawn in the accent; the other routes are ink, dashed and hollow.
The seconds count model calls only (seconds-per-page prints the full cost)."""
from lib import choose, routes  # first: lib fixes the threads and seeds before any numerical library loads

from lib.figures import ACCENT, INK, new_figure, save  # the book's figure style, shared by every figure

docs, scored = choose.dev_scores()
choice = routes.best_by_class(scored, docs)
fig, ax = new_figure()
for route, (_, classes) in routes.ROUTES.items():
    for cls in classes:
        c = choose.cost(route, cls, docs)
        accuracy = choose.class_accuracy(route, cls, docs, scored)
        print(f"{route}, {cls}, documents timed: {c['n']}")
        print(f"{route}, {cls}, median seconds per page: {choose.fixed(c['seconds'])}")
        print(f"{route}, {cls}, document accuracy: {accuracy:.3f}")
        x, y = float(c["seconds"]), accuracy  # plotting only: the printed values are exact
        if choice[cls] == route:
            ax.scatter([x], [y], color=ACCENT, s=36)
        else:
            ax.scatter([x], [y], facecolors="none", edgecolors=INK, linestyles="--", s=36)
        ax.annotate(f"{route}, {cls}", (x, y), color=INK, xytext=(6, 4), textcoords="offset points")
ax.set_xlabel("median seconds per page")
ax.set_ylabel("document accuracy on dev")
save(fig, "route-accuracy-by-seconds")
```

Output:

```text
chapter-1-4b, receipt, documents timed: 40
chapter-1-4b, receipt, median seconds per page: 22.33
chapter-1-4b, receipt, document accuracy: 0.578
chapter-1-4b, born-digital, documents timed: 20
chapter-1-4b, born-digital, median seconds per page: 90.08
chapter-1-4b, born-digital, document accuracy: 0.681
chapter-1-4b, scan, documents timed: 40
chapter-1-4b, scan, median seconds per page: 93.72
chapter-1-4b, scan, document accuracy: 0.585
chapter-1-06b, receipt, documents timed: 39
chapter-1-06b, receipt, median seconds per page: 10.63
chapter-1-06b, receipt, document accuracy: 0.414
chapter-1-06b, born-digital, documents timed: 20
chapter-1-06b, born-digital, median seconds per page: 45.25
chapter-1-06b, born-digital, document accuracy: 0.138
chapter-1-06b, scan, documents timed: 40
chapter-1-06b, scan, median seconds per page: 38.17
chapter-1-06b, scan, document accuracy: 0.342
docling-4b, born-digital, documents timed: 20
docling-4b, born-digital, median seconds per page: 95.18
docling-4b, born-digital, document accuracy: 0.662
docling-4b, scan, documents timed: 40
docling-4b, scan, median seconds per page: 97.66
docling-4b, scan, document accuracy: 0.538
vlm-2b, receipt, documents timed: 39
vlm-2b, receipt, median seconds per page: 45.92
vlm-2b, receipt, document accuracy: 0.783
figure: figures/route-accuracy-by-seconds.svg
```

*Figure 9.1. Document accuracy against median seconds per page, one point per route and class, with the documents timed beside each median.*

![Dots of dev document accuracy against median seconds per page, one per route and class](https://rollingedition.ai/books/document-parsing-and-extraction/2027.01.3/figures/route-accuracy-by-seconds.svg)

Figure 9.1 places each route and class at its dev document accuracy and its median seconds per page, with the documents timed beside each median. The router's routes are in the accent color, so the choices can be read off the figure.

The receipt gain costs the vision route 45.92 seconds per page against 22.33 for the 4B route. That is the price of the receipt choice. On held-out, the [held-out run](#report-held-out-once) shows that the router's lead is in validity, not in fields, so the extra seconds buy validity and no measured gain in fields. For [chapter 11](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/11-retrieve-page-images.md) to weigh, extraction's cost per page on the dev set is the router's dev-weighted mean of 73.87 seconds per page of model time; reading the file comes on top.

## Route with triage {#route-with-triage}

A router is the part of a system that looks at each input, such as a message or a document, and sends it to one of several handlers: a model, a processing pipeline, a team or a person. This chapter's router is a rule that reads a document's class and sends the document to one route. For each document it looks up the route for that class and keeps that route's reply, so every document gets exactly one reply. The rule here comes straight from the dev scores: for each class, take the route with the highest mean document accuracy on that class's dev documents, and where two routes tie, take the one listed first. A route is a candidate for a class only if it covers every document of that class. Docling reads invoices alone, so it is never a candidate for receipts, and the vision model is a candidate for receipts alone. On dev, that gives the vision model for receipts, and the 4B route for born-digital and invoice images. The [comparison by class](#winners-by-field-and-class) found the receipt result to be established. The invoice-image result is the one the router takes on a higher mean alone.

The rule takes the mean, not the paired interval, because a router has to name one route for each class, and a class with no established winner still needs one. Where the interval does not separate the routes, the rule takes the higher mean and says so. The held-out run is the only test of that choice in this chapter, and the router's result there is reported with the same care as any other.

The examples take each document's class from the labels in the example data, not from a detector. A production router needs a detector for the class, and that detector is the part this chapter does not build. [Chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/04-read-born-digital-pdf.md#triage-the-inbox) is the place to start, because a born-digital invoice carries a text layer that a reader can check before any model runs. Receipts and invoice images are all page images, and telling them apart is a separate job.

The router's review step is the queue from [chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/08-check-values-against-the-page.md#a-review-queue). The queue combines the search of the page with the model's token probabilities, and it sends a document to a person when a field's signal passes a cut, or when a sum rule flags it. The queue reads the logprobs of the 4B route's receipt replies, so it covers receipts only. The held-out run below applies the queue at a cut read from dev.

## Report the held-out set once {#report-held-out-once}

A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data. In this book it is a share of the documents: no rule or cut is set on it, and it is read only for the book's final check. It holds 100 documents in the same proportions as dev: 40 receipts, 20 born-digital invoices and 40 scans. The rule and the cut are read from dev and were not changed after held-out was seen.

Example `held-out-once` (Python 3.13.16 · numpy 2.6.0 · pillow 13.1.0 · pydantic 2.14.4 · pypdf 7.4.2 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""The router and the best single route on the 100 held-out documents, paired as route-scoreboard pairs them, and the review
queue on the 40 receipts with logprobs, at the cut chosen on dev. The rule and the cut are read from dev, and nothing here
is tuned on held-out; a dev route with no held-out recording for its class stops the run."""
from lib import SEED, choose, routes, stats  # first: lib fixes the threads and seeds before any numerical library loads

docs, dev = choose.dev_scores()
choice = routes.best_by_class(dev, docs)  # the router's rule, chosen on dev
for cls in routes.CLASSES:
    print(f"dev route, {cls}: {choice[cls]}")

held = routes.held_docs()
print("held-out documents:", len(held))
for cls in routes.CLASSES:
    print(f"held-out documents, {cls}: {sum(routes.doc_class(d) == cls for d in held)}")

router_route, router = choose.held_router(choice, held)
name = routes.recording_for(router_route["receipt"], "receipt", "held")
has_logprobs = all(row.get("logprobs") is not None for row in routes.replies(name).values())  # the router's receipt route
print(f"router receipt route, logprobs on held-out: {'yes' if has_logprobs else 'no'}")

single = routes.scores("chapter-1-4b", held, "held")
print("single route, documents covered:", len(single))
print("single route, valid replies:", sum(x["valid"] for x in single.values()))
print("single route, document accuracy:", f"{routes.mean_accuracy(single):.3f}")
print("router, documents covered:", len(router))
print("router, valid replies:", sum(x["valid"] for x in router.values()))
print("router, document accuracy:", f"{routes.mean_accuracy(router):.3f}")
ids = sorted(single)  # the same documents for both: every held-out document, which both cover
mean, low, high = stats.bootstrap_interval([router[d]["accuracy"] - single[d]["accuracy"] for d in ids])
print(f"router minus single route, document accuracy difference: {mean:.3f}")
print(f"router minus single route, 95% interval low: {low:.3f}")
print(f"router minus single route, 95% interval high: {high:.3f}")
choose.validity("router minus single route", router, single, ids)
choose.both_valid("router minus single route", router, single, ids)
print(f"bootstrap seed: {SEED}")
choose.print_queue(docs, held, single, has_logprobs)
```

Output:

```text
dev route, receipt: vlm-2b
dev route, born-digital: chapter-1-4b
dev route, scan: chapter-1-4b
held-out documents: 100
held-out documents, receipt: 40
held-out documents, born-digital: 20
held-out documents, scan: 40
held-out route, receipt: vlm-2b
held-out replies, receipt: recording vlm-2b-heldout, documents 40
held-out route, born-digital: chapter-1-4b
held-out replies, born-digital: recording text-4b-constrained-heldout, documents 20
held-out route, scan: chapter-1-4b
held-out replies, scan: recording text-4b-constrained-heldout, documents 40
router receipt route, logprobs on held-out: no
single route, documents covered: 100
single route, valid replies: 63
single route, document accuracy: 0.566
router, documents covered: 100
router, valid replies: 74
router, document accuracy: 0.654
router minus single route, document accuracy difference: 0.088
router minus single route, 95% interval low: 0.031
router minus single route, 95% interval high: 0.146
router minus single route, validity difference: 0.110
router minus single route, validity difference, 95% interval low: 0.050
router minus single route, validity difference, 95% interval high: 0.180
router minus single route, documents valid both ways: 62
router minus single route, field accuracy difference on documents valid both ways: -0.002
router minus single route, field accuracy difference on documents valid both ways, 95% interval low: -0.020
router minus single route, field accuracy difference on documents valid both ways, 95% interval high: 0.018
bootstrap seed: 0
dev cut, nats (chosen on dev): 0.002
dev cut target, wrong fields caught: 2 in 3
QUEUE (4B receipts, text-4b-constrained-heldout-lp, not the router's route)
queue, router receipt route has no logprobs; the queue runs on the 4B receipts only
queue, receipts with logprobs, queue runs here: 40
queue, invoices, queue not run (no logprobs): 60
receipts, valid replies: 25
receipts, invalid replies sent whole: 15
receipts sent to a person: 35
valid receipts sent at the cut: 20
wrong scalar fields on valid receipts: 14
wrong fields caught by the queue: 7
wrong fields missed by the queue: 7
receipts with a wrong field, single route, no queue: 32
receipts with a wrong field passing the queue unsent: 4
receipts with a wrong field left unsent by a random pick of the same size (expected): 4.0
queue minus no queue, receipts with a wrong field passing: -0.700
queue minus no queue, 95% interval low: -0.825
queue minus no queue, 95% interval high: -0.550
```

This example ran twice. The first run read the single route and the queue on held-out and fell back to the single route for receipts, so it tested no router. The vision model was then recorded on the 40 held-out receipts, the fallback became a stop, and the example ran again. The rule and the cut did not change, so held-out was read twice, and the second run is the one reported here.

The router runs each class on its dev route: the vision model on the 40 receipts, and the 4B route on the invoices. The router and the single route each cover all 100 documents, and the single route, the 4B route, reads the same held-out receipt replies that the queue reads.

The router has 74 valid replies, against 63 for the single route. Its document accuracy is higher by 0.088, and that difference is established.

The lead is in validity, not in fields: on the 62 documents valid both ways, the field difference includes zero, as it does on dev.

This is the router with the true class of every document. A detector that misclassifies documents would do worse, and this run does not measure by how much. On the invoices the two runs are the same route, so the whole difference comes from the receipts.

| Measure, held-out | Difference | 95% interval | Documents |
| --- | --- | --- | --- |
| Valid replies, router minus single route | 0.110 | 0.050 to 0.180 | 100 |
| Document accuracy, router minus single route | 0.088 | 0.031 to 0.146 | 100 |
| Field accuracy, documents valid both ways, router minus single route | -0.002 | -0.020 to 0.018 | 62 |

The queue can run on held-out, but only on receipts, and only on the 4B route. The vision model's receipts have no logprobs, so the queue reads the 4B receipts as its own result, apart from the router. It runs on 40 receipts, the only held-out documents with logprobs, and not on the 60 invoices, which have none.

The dev cut is the highest grid cut that catches at least 2 in 3 of the wrong fields on dev, and it is 0.002 nats. That cut sits near the bottom of the grid that the example searched, so the queue sends a receipt whenever any field carries even a little surprisal.

The queue sends almost every held-out receipt, and the cut is only half the reason. Of the 35 receipts sent, 15 are invalid replies. Those go to a person whole at any cut, because an invalid reply has no fields for the queue to score. The other 20 are valid receipts sent at the cut.

On the valid receipts, 14 scalar fields are wrong. These are the fields that hold one value, not the line items. The queue catches 7 of them and misses 7 (not sent by its own signal or a sum rule); some missed fields sit in receipts that a person reads anyway.

The number a reader should weigh is the receipts that pass unread with a wrong field. Without the queue, 32 receipts have a wrong field on the 4B route, and with it 4 do.

The queue minus no queue difference is -0.700, with an interval from -0.825 to -0.550. Its price is the count of documents it sends to a person.

A random pick of the same 35 receipts would leave 4.0 unsent, as many as the queue does. So on held-out the queue's effect comes from how many receipts it sends, not from its ranking. Invalid replies go to a person at any cut, and the outcome counts line items, which the queue does not score.

| Queue measure, held-out receipts | Count |
| --- | --- |
| Receipts sent to a person | 35 |
| Invalid replies sent whole | 15 |
| Valid receipts sent at the cut | 20 |
| Wrong scalar fields on valid receipts | 14 |
| Wrong fields caught by the queue | 7 |
| Wrong fields missed by the queue | 7 |
| Receipts with a wrong field, no queue | 32 |
| Receipts with a wrong field passing the queue unsent | 4 |
| Receipts with a wrong field left unsent by a random pick of the same size (expected) | 4.0 |

## What routing decided {#what-routing-decided}

The four points below each come from a section above, and none rests on a number that the chapter does not print. The held-out run is where a router meets documents it was not picked on, so the last point is the one a reader should check first.

- The router takes one route per class, from dev means: the vision model for receipts, and the 4B route for born-digital and invoice images.
- The receipt choice rests on valid replies, not on fields. The lead is in validity, and the fields on the documents both routes read validly do not separate them.
- The invoice-image choice rests on a higher mean alone. Docling is not established as different from the 4B route there.
- On held-out the queue does no better than a random pick of the same size, so its effect comes from how many receipts it sends.

The held-out run is one sample of 100 documents, so its intervals are as wide as that sample allows. Running the same recordings again would not test the router again. Only new held-out documents would.

**Working rule:** Report a router on held-out only after every route it names has been recorded on held-out, and beside the single route with its paired interval. Where a route it names has no recording there, report the single route as the held-out result, and the router's dev rule as untested. Run a queue at a cut chosen on dev, count the documents it sends to a person beside the wrong fields it catches, and compare it against a random pick of the same size. When the cut sends nearly every document, the queue is not a review step, and it needs a higher cut or a second signal before anyone relies on it.
