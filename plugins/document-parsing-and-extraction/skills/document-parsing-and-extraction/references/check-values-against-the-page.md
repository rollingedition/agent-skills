---
title: "Document Parsing and Extraction"
chapter: "Check extracted values against the page and each other"
chapter_id: check-values-against-the-page
book: document-parsing-and-extraction
edition: 2027.01.2
verified: 2027-01-01
edition_code: KA5Q-3D4V
canonical: https://rollingedition.com/document-parsing-and-extraction/check-values-against-the-page
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Check extracted values against the page and each other,” chapter 8 of Document Parsing and Extraction, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/check-values-against-the-page. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Check extracted values against the page and each other

A reply can pass the schema and still be wrong. [Chapter 7](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/07-read-pages-with-a-vision-model.md#what-the-picture-route-decided) ended on that point: the picture route gave more valid replies than the OCR route, and on the fields the two shared the difference was too small to call. Validity says the reply has the right shape. It does not say that the amounts match the receipt. A person could read every document to find out, but the finance desk cannot open every receipt and invoice to check its amounts. So the checks have to pick out which documents and fields a person sees.

This chapter builds four tools and one scoring rule, in order. Two sum rules test the amounts against each other. A search finds each amount on the page. A null is scored against the truth, as an answer of its own. Two signals give each field a confidence: the score of the best-scoring OCR box that holds the amount, and the model's token probabilities. A review queue combines them, says which fields to send to a person, and reports how many wrong fields that catches. In this chapter a field is wrong when it is not right: wrong, missing or extra, as [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#missing-wrong-and-extra) scores them.

The replies are the 4B model under the grammar from [chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar). Receipts are read through RapidOCR, and born-digital invoices through their text layer. The sum rules and the search read the recording text-4b-constrained, which gives a reply for each of the 100 dev documents; 66 of 100 are valid. The confidence and the queue read text-4b-constrained-lp, the same replies with token logprobs, kept for 45 documents: the 40 dev receipts and the first 5 born-digital dev invoices. Recording logprobs for every document made the long invoices far slower. All 45 of those replies are identical to text-4b-constrained's, so the two recordings make the same calls. Every count is measured on the dev documents. The held-out run belongs to [chapter 9](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#report-held-out-once).

## Check the arithmetic {#check-the-arithmetic}

A total is a sum of its parts, and a sum gives a check that needs neither the page nor the truth. On a receipt, the line amounts add up to the subtotal, and the subtotal with tax and service charge, less the discount, makes the total. An invoice has the same two rules without the service charge and the discount. When a reply breaks one of them, one of three things is true: an amount is wrong, the page's own arithmetic does not add up, or the rule does not fit how the document prices, such as tax included in the line prices. The rule cannot show which.

Two details matter. The amounts are read by the normalizer from [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#normalize-before-comparing) and held as whole minor units: rupiah for IDR, cents for USD and EUR. The sums are integer sums, so no float enters a check. The rules allow one unit of rounding, because a printed total can be one rupiah or one cent off its parts. A discount is taken by its size, since some receipts print it with a minus sign.

Each rule is measured three ways. On the truth, a correct document should pass, so every flag on one is a false flag. The [invoice generator](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/04-read-born-digital-pdf.md#triage-the-inbox) labelled some invoices in its truth as having a planted total mismatch, a printed total off its arithmetic, and the total rule should flag each one. The third test injects an error into one field of a correct document, one field at a time, which shows which fields the rules can see at all. Each injected error adds 1,000 minor units to one value, a thousand rupiah or ten dollars, far above the one-unit allowance. All three run in one script.

The output answers two questions: how often a rule flags a correct document, and which fields the rules reach.

Example `cross-field-checks` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""Two sum rules on the dev documents: first on the truth, where a flag on a correct document is a false flag, then on the
recorded replies. The printed counts rest on the false flags, the injected errors caught, and the replies flagged. A flag
is a reason to look at a document, not proof that a value is wrong."""
from lib import checks, metrics, review  # first: lib fixes the threads and seeds before numpy loads

docs, readable, unreadable = review.dev_truth()
print("dev documents:", len(docs))
print("truth documents left out, unreadable amounts:", len(unreadable))
receipts = [values for doc, values, _ in readable if doc["id"].startswith("rcp-")]
print("receipts, correct documents readable:", len(receipts))
print("receipts, correct documents with no subtotal in the truth:", sum(v["subtotal"] is None for v in receipts))

for kind, prefix in (("receipts", "rcp-"), ("invoices", "inv-")):
    rules, flags, rate, low, high = review.flag_rates(readable, prefix)  # 95% percentile bootstrap over documents
    print(f"{kind}, correct documents with a rule that can run: {len(rules)}")
    print(f"{kind}, correct documents flagged by a rule: {sum(flags)}")
    print(f"{kind}, false-flag rate on correct documents: {rate:.3f}")
    print(f"{kind}, false-flag rate, 95% interval low: {low:.3f}")
    print(f"{kind}, false-flag rate, 95% interval high: {high:.3f}")
    if not any(flags):  # zero flags give the bootstrap interval 0 to 0, which bounds nothing: the rule of three does
        print(f"{kind}, rule of three, 95% upper bound on the rate: {3 / len(rules):.3f}")
    print(f"{kind}, correct documents failing the lines rule: {sum(r['lines'] is False for r in rules)}")
    print(f"{kind}, correct documents failing the total rule: {sum(r['total'] is False for r in rules)}")

planted = checks.planted_outcomes(readable)  # the generator's labelled total mismatches, and one injected error per field
print("planted total mismatches, caught by the total rule:", f"{planted['labelled caught']} of {planted['labelled']}")
print("planted total mismatches, flagged by any rule:", f"{planted['labelled flagged']} of {planted['labelled']}")
for name in sorted(planted["planted"]):
    print(f"injected error in {name}, caught: {planted['caught'][name]} of {planted['planted'][name]}")
read, unread = review.split_planted(planted)  # the fields a sum rule reads, and the fields none reads
print("injected errors in fields a rule reads, caught:",
      f"{sum(planted['caught'][n] for n in read)} of {sum(planted['planted'][n] for n in read)}")
print("injected errors in fields a rule reads, missed on a document with no subtotal:", planted["missed without subtotal"])
print("injected errors in fields no rule reads, caught:",
      f"{sum(planted['caught'][n] for n in unread)} of {sum(planted['planted'][n] for n in unread)}")
print("fields no rule reads:", ", ".join(sorted(unread)))

results = metrics.recorded_results("text-4b-constrained")  # 100 dev documents, each with its recorded reply
valid, counts = checks.reply_outcomes(results)  # counted apart here; chapter 1 scores an invalid reply wrong on every field
print("recorded replies, valid:", valid, "of", len(results))
for outcome in ("flagged, with a wrong field", "flagged, right, on a planted page error",
                "flagged, right, no page error (false flags)", "not flagged, with a wrong field (missed)",
                "not flagged, all fields right"):
    print(f"valid replies {outcome}: {counts[outcome]}")
missed = checks.missed_by_reach(results)  # the missed replies, split by whether a sum rule reads a wrong field
for reach in ("missed, with a wrong field that a rule reads", "missed, wrong only in fields no rule reads"):
    print(f"valid replies {reach}: {missed[reach]}")
```

Output:

```text
dev documents: 100
truth documents left out, unreadable amounts: 2
receipts, correct documents readable: 38
receipts, correct documents with no subtotal in the truth: 16
receipts, correct documents with a rule that can run: 22
receipts, correct documents flagged by a rule: 3
receipts, false-flag rate on correct documents: 0.136
receipts, false-flag rate, 95% interval low: 0.000
receipts, false-flag rate, 95% interval high: 0.273
receipts, correct documents failing the lines rule: 3
receipts, correct documents failing the total rule: 0
invoices, correct documents with a rule that can run: 48
invoices, correct documents flagged by a rule: 0
invoices, false-flag rate on correct documents: 0.000
invoices, false-flag rate, 95% interval low: 0.000
invoices, false-flag rate, 95% interval high: 0.000
invoices, rule of three, 95% upper bound on the rate: 0.062
invoices, correct documents failing the lines rule: 0
invoices, correct documents failing the total rule: 0
planted total mismatches, caught by the total rule: 12 of 12
planted total mismatches, flagged by any rule: 12 of 12
injected error in cash_paid, caught: 0 of 23
injected error in change, caught: 0 of 22
injected error in discount, caught: 2 of 2
injected error in lines, caught: 67 of 83
injected error in service_charge, caught: 4 of 4
injected error in subtotal, caught: 67 of 67
injected error in tax, caught: 65 of 65
injected error in total, caught: 67 of 83
injected errors in fields a rule reads, caught: 272 of 304
injected errors in fields a rule reads, missed on a document with no subtotal: 32
injected errors in fields no rule reads, caught: 0 of 45
fields no rule reads: cash_paid, change
recorded replies, valid: 66 of 100
valid replies flagged, with a wrong field: 16
valid replies flagged, right, on a planted page error: 1
valid replies flagged, right, no page error (false flags): 0
valid replies not flagged, with a wrong field (missed): 26
valid replies not flagged, all fields right: 23
valid replies missed, with a wrong field that a rule reads: 14
valid replies missed, wrong only in fields no rule reads: 12
```

On the recorded replies, the rules flag 16 valid replies that have a wrong field and miss 26 that have one. Of the misses, 14 have a wrong field that a rule reads and still pass: a sum rule passes any reply whose amounts add up, right or wrong. The other 12 are wrong only in fields that no rule reads. No flag falls on a reply with every field right and a clean page: the false-flag count on replies is 0. A flag is a reason to send a document to a person, not a finding that a value is wrong. A flag on a page whose own total is wrong is the rule working, and that document should go to a person whatever its reply says.

On the truth, the sum rules flag some correct receipts: 3 of the 22 correct receipts whose rules can run. That is a false-flag rate of 0.136, with a 95 percent interval from 0.000 to 0.273. The interval is wide for the reason [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#intervals-over-documents) gives for intervals over a few documents. The rules can run on 22 of the 38 readable correct receipts, because 16 have no subtotal in the truth. All 3 flags fail the lines rule, and 0 fail the total rule. On these receipts, a pricing basis that the rule does not model is one cause it allows; the example doesn't isolate which applies.

On the invoices the rules flag nothing: 0 of 48 correct invoices. A bootstrap of zero flags is the interval from zero to zero, which bounds nothing, so the rule of three is given too. With no flags in that many documents, an approximate one-sided 95 percent upper bound on the false-flag rate is 0.062.

The total rule catches 12 of 12 planted total mismatches. The rules catch 272 of 304 injected errors in the fields a rule reads, and every miss is on a document without a printed subtotal, where neither rule has a sum to test against: 32 of them.

The rules catch 0 of 45 injected errors in the two fields no rule reads, cash paid and change. A sum rule protects only the fields it adds up.

**Working rule:** Run the sum rules on every valid reply, state the rounding allowance, and measure each rule on the truth before it sends any document. A rule that flags many correct documents needs the document's pricing basis before it can be trusted.

## Find each value on the page {#find-each-value-on-the-page}

A value that the model writes should appear on the page. If it does not, the model produced it, and a sum rule cannot see that, because an invented amount can still add up. [Chapter 7](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/07-read-pages-with-a-vision-model.md#against-the-ocr-route) counted an amount as invented when it was printed nowhere among CORD's annotated words. Here the search reads RapidOCR's boxes instead, and it reports where each amount is found.

The search reads two sources. For a receipt it reads the text boxes RapidOCR finds on the page, and it reports each box and its score. For a born-digital invoice it reads the text layer, and it reports the page and line. Both comparisons use the normalizer, so one amount matches each form it is printed in, with its separators and its currency mark. Scanned and photographed invoices are not in this example. Each one needs OCR of every rendered page, which would take too long for a single example.

Finding a value is not seeing it. The text layer of a born-digital invoice can hold text the page does not show, such as the hidden markers that [chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/04-read-born-digital-pdf.md#hidden-text) found, so a match there shows that the text is in the file. The same limit holds for the boxes: a box can hold a printed amount that is not the field's value.

The printed lines show where the search found each total, and how often a wrong amount is on the page at all, which decides whether a search can catch wrong values.

Example `ground-each-value` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · pypdf 7.4.2 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Finds each amount of the valid recorded replies on the page: receipts in RapidOCR's word boxes, born-digital invoices in
their text layer. Scanned and photographed invoices are left out, because each needs OCR of every rendered page. The point
rests on the found shares for right amounts and for wrong ones, and on the null answers counted against the truth. A value
found in the text layer is in the file, not necessarily seen on the page."""
from lib import checks, metrics  # first: lib fixes the threads and seeds before RapidOCR loads

results = metrics.recorded_results("text-4b-constrained")
counts, shown = checks.ground_outcomes(results)

for doc_id, where, score in shown:  # the first three totals of each kind, with where each was found
    kind = "box" if doc_id.startswith("rcp-") else "page and line"
    if where is None:
        print(f"{doc_id}, total: not found")
    elif score is None:
        print(f"{doc_id}, total: found, {kind} {where}")
    else:
        print(f"{doc_id}, total: found, {kind} {where}, score {score:.3f}")

print("amounts on the page, right values, found:", counts["amounts on the page, right values, found"])
print("amounts on the page, right values, not found:", counts["amounts on the page, right values, not found"])
print("amounts on the page, wrong values, found:", counts["amounts on the page, wrong values, found"])
print("amounts on the page, wrong values, not found:", counts["amounts on the page, wrong values, not found"])
right = counts["amounts on the page, right values, found"] + counts["amounts on the page, right values, not found"]
wrong = counts["amounts on the page, wrong values, found"] + counts["amounts on the page, wrong values, not found"]
print("wrong values not on the page, share:", f"{counts['amounts on the page, wrong values, not found'] / wrong:.3f}")
print("right values not on the page, share:", f"{counts['amounts on the page, right values, not found'] / right:.3f}")
print("invoice numbers found in the text layer:", f"{counts['invoice numbers, found']} of {counts['invoice numbers, checked']}")
print("null answers, extra (reply has a value, truth none):", counts["extra (reply has a value, truth none)"])
print("null answers, missing (truth has a value, reply none):", counts["missing (truth has a value, reply none)"])
extra = checks.extra_found(results)  # the extra amounts only: the search's reach on the values the truth lacks
print("extra amounts, found:", extra["extra amounts, found"])
print("extra amounts, not found:", extra["extra amounts, not found"])
```

Output:

```text
rcp-dev-0000, total: found, box (363, 500, 498, 552), score 1.000
rcp-dev-0001, total: found, box (522, 645, 591, 674), score 1.000
rcp-dev-0004, total: found, box (46, 602, 251, 679), score 0.986
inv-dev-0009, total: found, page and line (0, 17)
inv-dev-0013, total: found, page and line (0, 21)
inv-dev-0014, total: found, page and line (0, 19)
amounts on the page, right values, found: 119
amounts on the page, right values, not found: 2
amounts on the page, wrong values, found: 16
amounts on the page, wrong values, not found: 1
wrong values not on the page, share: 0.059
right values not on the page, share: 0.017
invoice numbers found in the text layer: 14 of 14
null answers, extra (reply has a value, truth none): 14
null answers, missing (truth has a value, reply none): 4
extra amounts, found: 13
extra amounts, not found: 1
```

Most wrong amounts are printed on the page, so a search for the value rarely flags one. Of the wrong amounts, 16 are on the page and 1 is not. Of the right amounts, 119 are found and 2 are not.

The search therefore tests whether a value is anywhere in the document, not whether it sits in its field. A search cannot tell a reader which field a printed amount belongs in, and that is the job of the sum rules and the confidence. Each total that the example prints comes with where the search found it: a box with its score on a receipt, and a page and line on an invoice. A person who wants to see an amount opens the page there.

Invoice numbers are a text check, not an amount. The search joins the text layer's pages, removes every space, and looks for each invoice number anywhere in that text. It finds 14 of 14 invoice numbers.

**Working rule:** Use the search to test whether a value is on the page at all, and never as the test of its field. A value that is found still needs the sum rules and a confidence before it is trusted in its field. An amount that is not found goes to a person, because such amounts are rare, 1 wrong and 2 right, and a look at one costs little.

## Not found is an answer {#not-found-is-an-answer}

Most of the schema's optional fields can be null, and a null is an answer: the page has no such value. [Chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#missing-wrong-and-extra) scores it by the truth: right when the truth has no value either, missing when the truth has one and the reply does not, and extra when the reply gives a value the truth lacks.

Abstaining has a cost on each side. A model that answers null more often invents fewer values and misses more printed ones, the trade that selective prediction makes explicit: a classifier can reject inputs it is unsure of, and a lower risk on the inputs it accepts comes at the price of coverage ([Geifman and El-Yaniv, 2017](https://arxiv.org/abs/1705.08500)). The benchmarks we could find for unanswerable questions on document images test question answering, not extraction into fields, so a null in an extraction field is under-tested ([Napolitano and colleagues, 2025](https://arxiv.org/abs/2511.11468)).

On the replies whose values the search looked for, the model left 4 fields null where the truth had a value, and gave 14 values where the truth had none. Extra values are the commonest error: 14 of the 23 wrong scalar fields on valid replies. The search finds most of them on the page, 13 of the 14 extra amounts, so an extra is usually a printed amount in the wrong place, and the search cannot tell that from a right value. 9 of the extra fields are subtotals. A subtotal copied from elsewhere on the page can still add up, so the sum rules may pass it, and the confidence is the check left for it.

**Working rule:** Score a null as an answer of its own, count missing and extra apart, and judge an extra by the field it lands in, not only by whether its value is on the page.

## A confidence for each field {#a-confidence-for-each-field}

The [sum rules](#check-the-arithmetic) and the [search](#find-each-value-on-the-page) flag some wrong fields and pass others, and neither says how much to trust a field that passes. A confidence for each field is a score given to every field extracted from a document, used to rank the fields so that a person can check the least certain ones. By itself, it gives an order, not the chance that a value is right. In this chapter a queue uses that order to send the least certain fields to a person. There are two signals, and each is limited.

The first is the OCR score. [Chapter 5](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/05-read-scans-with-ocr.md#trust-ocr-confidence) explains that a box's score orders boxes and is not a probability, and that boxes scored below 0.5 never arrive. This chapter does not recount those bands. For each amount it takes the score of the best-scoring box that holds the amount, and an amount that is not on the page gets zero.

The second is the value's own token probability. Token probabilities exist for 45 documents only, so what follows is in effect a result on receipts. The recording keeps them for those alone. This chapter reads no token probability for the other dev documents: the scanned and photographed invoices, the other born-digital invoices, and the replies of the other routes. Receipts get both signals, and the born-digital invoices get the probability and the text-layer search.

A field's probability is the product of the probabilities of the tokens that overlap its value. Each token's probability is the one the model gave it, conditional on the prompt and the tokens before it, so the product is the model's confidence in what it was shown. It reflects the text the model was shown, not the page: an amount that the OCR misread can be copied with a high probability. A longer value has more tokens to multiply, so it scores lower, other things equal. The probabilities are taken before the grammar's mask, and this matters, because a mask can make a token look unlikely. On the first token of one receipt, the token the reply takes is one that the model ranked second, at a probability of 0.018, when its top choice had 0.982. Later in the same reply, the grammar's choice `cash` has a logprob of -24.47, where the model's top choice was `currency`. Inside the value tokens the picture is calmer. The grammar's choice was the model's top choice for all but 1 of 1129 value tokens, so on these replies the mask changed little.

The stream of token texts is missing 405 tokens: the standalone comma tokens, which the recording does not hold. Tokens that hold a comma with other text are kept. Joined, the texts equal the reply without those standalone commas, which are every comma inside an amount and some of the commas between fields. An amount's probability therefore leaves out the probability of its commas. All 45 replies are checked to fit their text, valid or not, and a token that does not fit raises an error.

The output ranks the fields by each signal, and sets the two side by side on the receipts' amounts. That comparison matters most here, because the OCR score should help most on those amounts.

Example `calibrate-field-confidence` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdfium2 5.16.1 · rapidocr 3.10.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""Two confidences for each scalar field of the 45 recorded replies that have token logprobs: the probability of the field's
value tokens, and for receipts the OCR score of the box its amount was found in (0 when not on the page). Each signal ranks right
fields above wrong ones by an area under the ROC curve. The point rests on the two areas over the receipts' amounts, their
paired difference and its 95% bootstrap interval over receipts. The logprobs are the model's probabilities before the grammar's
mask, so they are rankings, not calibrated chances."""
from lib import checks, review  # first: lib fixes the threads and seeds before RapidOCR loads

rows, base, docs = review.logprob_replies()
print("documents with logprobs:", len(rows))
print("receipts:", sum(i.startswith("rcp-") for i in rows))
print("born-digital invoices:", sum(i.startswith("inv-") for i in rows))
print("replies identical to text-4b-constrained:", sum(base[i]["reply"] == rows[i]["reply"] for i in rows))
print("generated tokens, summed over the replies:", sum(r["completion_tokens"] for r in rows.values()))
print("logprob entries, summed over the replies:", sum(len(r["logprobs"]) for r in rows.values()))

# The first token of one receipt: the grammar's choice, and the model's top choice, before the mask.
chosen, top, forced = review.first_tokens(rows)
print("first token, rcp-dev-0000, chosen:", f"{chosen:.3f}")
print("first token, rcp-dev-0000, top choice:", f"{top:.3f}")
# The second token is one the grammar forces. Its logprob is taken before the mask, so it is far below zero, not zero.
print("forced token, rcp-dev-0000, text:", repr(forced["token"]))
print("forced token, rcp-dev-0000, logprob:", f"{forced['logprob']:.2f}")
print("forced token, rcp-dev-0000, model's top choice:", repr(forced["top_logprobs"][0]["token"]))

c, split = review.calibration(rows, docs)  # the scalar fields, and the same fields by status
print("generated tokens missing from the stream:", sum(r["completion_tokens"] - len(r["logprobs"]) for r in rows.values()))
print("replies whose tokens fit their text:", c["fitted"])  # every reply, valid or not: a mismatch raises above
print("valid replies:", c["valid"])
print("invalid replies, counted apart:", c["invalid"])
print("scalar fields scored on valid replies:", len(c["single"]))
print("wrong scalar fields:", sum(w for _, w in c["single"]))
for kind in ("wrong", "missing", "extra"):
    print(f"wrong scalar fields, {kind}:", split[kind])
print("extra scalar fields that are subtotals:", split["extra subtotals"])
print("valid invoice replies with logprobs:", split["valid invoice replies"])
print("value tokens:", c["tokens"])
print("value tokens the model did not rank first before the grammar:", c["not_top"])

print(f"area under the ROC curve, value probability, all scalar fields: {review.scalar_auc(c):.3f}")
print("wrong fields with value probability below 0.50:", sum(1 for p, w in c["single"] if w and p < 0.5))
print("right fields with value probability below 0.50:", sum(1 for p, w in c["single"] if not w and p < 0.5))

a_all, b_all, w_all = review.receipt_signals(c["paired"])  # receipts only: the same amounts scored two ways
print("receipt amounts paired, both signals:", len(a_all))
print("receipt amounts paired, wrong:", sum(w_all))
print("receipt amounts paired, wrong, in boxes scored 0.99 or more:", sum(1 for s, w in zip(b_all, w_all) if w and s >= 0.99))
print(f"area under the ROC curve, value probability, receipt amounts: {checks.auc(a_all, w_all):.3f}")
print(f"area under the ROC curve, OCR score, receipt amounts: {checks.auc(b_all, w_all):.3f}")
gap, low, high = checks.paired_auc_gap(c["paired"])  # 95% percentile bootstrap over receipts, 2,000 resamples, lib.SEED
for label, value in (("value probability minus OCR score", gap), ("95% interval low", low), ("95% interval high", high)):
    print(f"area difference, {label}: {value:.3f}")
assert low > 0 or high < 0, "the interval includes zero"  # the established-difference rule: the interval must exclude zero
```

Output:

```text
documents with logprobs: 45
receipts: 40
born-digital invoices: 5
replies identical to text-4b-constrained: 45
generated tokens, summed over the replies: 9307
logprob entries, summed over the replies: 8902
first token, rcp-dev-0000, chosen: 0.018
first token, rcp-dev-0000, top choice: 0.982
forced token, rcp-dev-0000, text: 'cash'
forced token, rcp-dev-0000, logprob: -24.47
forced token, rcp-dev-0000, model's top choice: 'currency'
generated tokens missing from the stream: 405
replies whose tokens fit their text: 45
valid replies: 28
invalid replies, counted apart: 17
scalar fields scored on valid replies: 232
wrong scalar fields: 23
wrong scalar fields, wrong: 5
wrong scalar fields, missing: 4
wrong scalar fields, extra: 14
extra scalar fields that are subtotals: 9
valid invoice replies with logprobs: 2
value tokens: 1129
value tokens the model did not rank first before the grammar: 1
area under the ROC curve, value probability, all scalar fields: 0.784
wrong fields with value probability below 0.50: 1
right fields with value probability below 0.50: 0
receipt amounts paired, both signals: 96
receipt amounts paired, wrong: 17
receipt amounts paired, wrong, in boxes scored 0.99 or more: 15
area under the ROC curve, value probability, receipt amounts: 0.844
area under the ROC curve, OCR score, receipt amounts: 0.467
area difference, value probability minus OCR score: 0.377
area difference, 95% interval low: 0.174
area difference, 95% interval high: 0.625
```

The probability ranks right fields above wrong ones: across all scalar fields its area under the ROC curve is 0.784, the chance that a random right field scores above a random wrong one, with ties counted as half.

Most wrong fields still look confident, though. Of the 232 scalar fields on the 28 valid replies, 23 are wrong: 5 wrong, 4 missing and 14 extra, and 9 of the extras are subtotals. Only 1 wrong field falls below a probability of one half, and 0 right fields do. The pooled area partly ranks field types, since currency and null fields are nearly always right and sit near one.

The signal ranks fields. It is not a threshold, and a queue that cuts on the probability has to choose its level on dev.

For the receipts' amounts both signals can be scored on the same fields: 96 amounts, 17 of them wrong. The probability gives an area of 0.844, and the OCR score gives 0.467, no better than a coin toss. Most wrong amounts sit in boxes that the OCR read with high confidence: 15 of the 17 are in boxes scored 0.99 or more. They are printed numbers that the OCR read cleanly and that sit in the wrong field, so a score about the reading cannot separate them from right amounts.

The difference is 0.377, with a 95 percent interval from 0.174 to 0.625. The interval excludes zero, which the example asserts, so by the rule in [chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar), the difference is established on these documents. The logprob signal exists on 45 documents, of which 5 are invoices and only 2 are valid invoice replies. Nothing here says the ranking holds on invoices or on the held-out documents.

**Working rule:** Read a token probability as a ranking of a field's values, not as the chance that the field is right. Choose any cut on the dev documents, and say which documents have each signal.

## A review queue {#a-review-queue}

Each check gives a number or a flag, and the desk needs one rule for which fields a person opens. The queue runs on the 45 documents that have logprobs, the same ones the confidence section reads. Of them, 28 replies are valid, and the 17 invalid ones are sent whole. A field goes to a person when its surprisal is above a cut, or when a sum rule it sits in fails.

The confidence is the lower of two parts: the value's probability, and its OCR part. The OCR part is the box score for an amount found on the page, zero for an amount not found, and one where there is no box score, as for a value found in a text layer or a field that is not an amount. Surprisal is the negative log of that confidence, in nats. Surprisal orders the fields exactly as the probability does. We use it because a grid of cuts near one is easier to read in nats than in probabilities. An invalid reply goes to a person whole and is counted apart from the fields.

The cut has to be chosen somewhere. We choose it on the dev documents by a rule stated before the numbers are read: the highest cut that catches at least two in three of the wrong fields. Two in three is our judgement, not a measured cost. The cut is per field and set on dev. That makes it a different kind of number from [chapter 1's 0.8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#read-a-receipt-with-ocr), which is an illustration, and from [chapter 5's 0.95](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/05-read-scans-with-ocr.md#trust-ocr-confidence), which is a band edge for each box.

Example `review-queue` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · rapidocr 3.10.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""A review queue over the 45 recorded replies that have token logprobs, on the dev documents only. A scalar field goes to a
person when its surprisal (the negative log of its confidence, in nats) is above a cut, or when a sum rule it sits in fails.
The confidence is the lower of the value's probability and its OCR part. An invalid reply goes to a person whole. The cut
is chosen on these dev documents by the rule in lib, so these are dev counts; the held-out run is chapter 9's. The figure
plots the grid's documents sent against the wrong fields caught, with the chosen cut marked."""
import math

from lib import checks, review  # first: lib fixes the threads and seeds before RapidOCR loads

rows, fields, invalid = review.queue_setup()
wrong_total = sum(w for _, _, w, _ in fields)
valid = len(dict.fromkeys(d for d, _, _, _ in fields))
print("valid replies:", valid)
print("invalid replies, sent whole and counted apart:", len(invalid))
print("scalar fields on valid replies:", len(fields))
print("wrong scalar fields on valid replies:", wrong_total)
print("valid replies with a failed sum rule:", len(dict.fromkeys(d for d, _, _, rule in fields if rule)))

grid = [0.0, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 3.0]  # surprisal cuts, in nats
curve = []
for cut in grid:
    sent, caught, documents = checks.queue_at(fields, invalid, cut)
    curve.append((documents, caught))
    print(f"cut {cut:.3f} nats, fields sent: {sent}")
    print(f"cut {cut:.3f} nats, wrong fields caught: {caught} of {wrong_total}")
    print(f"cut {cut:.3f} nats, documents sent: {documents} of {len(rows)}")

chosen = checks.choose_cut(fields, invalid, grid)  # the highest cut that catches two in three wrong fields
sent, caught, documents = checks.queue_at(fields, invalid, chosen)
print("chosen cut, the highest that catches 2 in 3 wrong fields (nats):", f"{chosen:.3f}")
print("chosen cut, value probability:", f"{math.exp(-chosen):.3f}")
print("at the chosen cut, fields sent:", f"{sent} of {len(fields)}")
print("at the chosen cut, wrong fields caught:", f"{caught} of {wrong_total}")
print("at the chosen cut, wrong fields missed:", wrong_total - caught)
print("at the chosen cut, right fields sent (false alarms):", sent - caught)
print("at the chosen cut, documents sent:", f"{documents} of {len(rows)}")
valid_sent = len(dict.fromkeys(d for d, c, _, rule in fields if checks.surprisal(c) > chosen or rule))
print("at the chosen cut, valid replies sent:", f"{valid_sent} of {valid}")
print("documents sent whole, invalid replies:", len(invalid))
print("sum rules alone catch wrong fields:", f"{sum(1 for _, _, w, rule in fields if rule and w)} of {wrong_total}")

review.draw_trade(curve, chosen, documents, caught, len(rows), wrong_total)
```

Output:

```text
valid replies: 28
invalid replies, sent whole and counted apart: 17
scalar fields on valid replies: 232
wrong scalar fields on valid replies: 23
valid replies with a failed sum rule: 5
cut 0.000 nats, fields sent: 150
cut 0.000 nats, wrong fields caught: 23 of 23
cut 0.000 nats, documents sent: 45 of 45
cut 0.001 nats, fields sent: 56
cut 0.001 nats, wrong fields caught: 17 of 23
cut 0.001 nats, documents sent: 39 of 45
cut 0.002 nats, fields sent: 53
cut 0.002 nats, wrong fields caught: 17 of 23
cut 0.002 nats, documents sent: 38 of 45
cut 0.005 nats, fields sent: 46
cut 0.005 nats, wrong fields caught: 15 of 23
cut 0.005 nats, documents sent: 35 of 45
cut 0.010 nats, fields sent: 41
cut 0.010 nats, wrong fields caught: 13 of 23
cut 0.010 nats, documents sent: 33 of 45
cut 0.020 nats, fields sent: 38
cut 0.020 nats, wrong fields caught: 13 of 23
cut 0.020 nats, documents sent: 32 of 45
cut 0.050 nats, fields sent: 34
cut 0.050 nats, wrong fields caught: 11 of 23
cut 0.050 nats, documents sent: 30 of 45
cut 0.100 nats, fields sent: 30
cut 0.100 nats, wrong fields caught: 9 of 23
cut 0.100 nats, documents sent: 29 of 45
cut 0.200 nats, fields sent: 28
cut 0.200 nats, wrong fields caught: 8 of 23
cut 0.200 nats, documents sent: 28 of 45
cut 0.500 nats, fields sent: 26
cut 0.500 nats, wrong fields caught: 8 of 23
cut 0.500 nats, documents sent: 26 of 45
cut 1.000 nats, fields sent: 24
cut 1.000 nats, wrong fields caught: 7 of 23
cut 1.000 nats, documents sent: 25 of 45
cut 2.000 nats, fields sent: 24
cut 2.000 nats, wrong fields caught: 7 of 23
cut 2.000 nats, documents sent: 25 of 45
cut 3.000 nats, fields sent: 23
cut 3.000 nats, wrong fields caught: 6 of 23
cut 3.000 nats, documents sent: 24 of 45
chosen cut, the highest that catches 2 in 3 wrong fields (nats): 0.002
chosen cut, value probability: 0.998
at the chosen cut, fields sent: 53 of 232
at the chosen cut, wrong fields caught: 17 of 23
at the chosen cut, wrong fields missed: 6
at the chosen cut, right fields sent (false alarms): 36
at the chosen cut, documents sent: 38 of 45
at the chosen cut, valid replies sent: 21 of 28
documents sent whole, invalid replies: 17
sum rules alone catch wrong fields: 5 of 23
figure: figures/review-queue-trade.svg
```

The queue catches 17 of 23 wrong fields only by sending most documents, 38 of 45, and it sends 36 right fields as false alarms. Figure 8.1 plots that trade for every cut on the grid, with the chosen cut marked, so the reader can see the documents each catch costs.

*Figure 8.1. Wrong fields caught against documents sent, for each surprisal cut on the grid, with the chosen cut marked.*

![Curve of wrong fields caught against documents sent, rising from the lower left to the upper right, with the chosen cut marked as a separate point on the curve](https://rollingedition.ai/books/document-parsing-and-extraction/2027.01.2/figures/review-queue-trade.svg)

The field counts understate the work, because a person reads documents. The queue sends 38 of 45 documents. Its 17 invalid replies go to a person whole, and even among the valid replies the queue sends 21 of 28, so the invalid replies are not the whole reason for the count. The sum rules alone catch 5 of 23 wrong fields. The confidence catches more, and 6 wrong fields still pass into the output.

The chosen cut is the highest on the grid that catches two in three: 0.002 nats, a value probability of 0.998. At that cut the queue sends 53 of 232 fields. This cut is measured on the documents it was chosen on, so the held-out run in [chapter 9](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#report-held-out-once) is the first test on new documents.

**Working rule:** Before you choose a queue's cut, count the documents that the invalid replies send whole, and report fields and documents as separate counts. Choose the cut on dev under a rule you can state before you read the numbers, and treat two in three as our judgement. Raise the catch target when a wrong value that passes costs more than a look, and lower it when looks are the scarce resource.

## What the checks decided {#what-the-checks-decided}

The sum rules run on valid replies only, with one unit of rounding, and each is measured on the truth first, so its false flags are counted before it sends a document to a person. The rules see the fields they add up and nothing else, so cash paid and change go unchecked until a rule reads them. The search tests whether a value is on the page, and it never tests the field in which the value sits. A null is an answer of its own, scored against the truth, and an extra value is judged by its field.

The confidence is a ranking, not a probability of being right. The OCR part and the probability answer different questions, so the queue takes the lower of the two. The picture route's replies come to these checks too, through [chapter 7](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/07-read-pages-with-a-vision-model.md#what-the-picture-route-decided). The sum rules and the search run on any route's valid reply, and the picture route has no field confidence, so for its replies they are all there is.

[Chapter 9](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#report-held-out-once) takes the queue with its cut fixed at 0.002 nats, tested on the held-out receipts only. Invoices have no held-out logprobs, so they fall back to the checks.

The queue sends the fields that a check fails or the confidence ranks low, and it sends every invalid reply whole. Its document count is therefore the number to watch: at the chosen cut it is 38 of 45. A check that flags a correct document costs a person a look, and a check that passes a wrong one costs a wrong value in the output.
