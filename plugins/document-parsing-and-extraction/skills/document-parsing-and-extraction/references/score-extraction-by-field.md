---
title: "Document Parsing and Extraction"
chapter: "Score extraction field by field"
chapter_id: score-extraction-by-field
book: document-parsing-and-extraction
edition: 2027.01.3
verified: 2027-01-01
edition_code: 1867-0GH4
canonical: https://rollingedition.com/document-parsing-and-extraction/score-extraction-by-field
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Score extraction field by field,” chapter 2 of Document Parsing and Extraction, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/score-extraction-by-field. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Score extraction field by field

[Chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#what-this-chapter-decided) counted how often five fields came out right, and the count was a useful start. It did not say which fields were wrong, whether a wrong field was left out or invented, or whether the [reading step](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#read-text-from-each-document), which turns a page into text, or the model caused it. This chapter turns that count into a score the finance desk can act on: every field of a reply checked against the truth, each wrong field traced to reading or to the model, and each figure given the interval its sample allows.

The nonprofit's finance desk keys each expense into the ledger by hand, and a wrong field books a wrong expense. A count of right fields shows the desk how often that happens, but not what to do about it. If a total is wrong because the text was misread, the fix is in the reading step. If the total is wrong although the reading step gave the model the right words, the fix is in the model. A score that cannot tell these apart sends the desk and the people who maintain the pipeline to the wrong place.

## What a truth holds {#the-truths-shape}

Every score in this chapter compares a reply with a truth, which is the set of values that a person reads off the document. Each document has its own truth. A receipt and an invoice carry different fields: a receipt has the money fields and its line items, and an invoice has the supplier, the buyer, the dates, the invoice and order numbers, and no cash fields. Chapter 1 scored five fields, and this chapter scores every field in each document's schema.

The numbers here come from the dev split, the set this book tunes on. The dev split holds 40 receipts from CORD and 60 invoices that the book generated. The recording `text-4b-free` holds a reply for each of the 100 documents: the 4B model's free reply to the text that the reading step gives it, as [chapter 1's model step](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#ask-a-model-for-fields) describes. Chapter 1's 30 documents are part of these 100. The held-out split stays unread until the book's one final check, so none of these numbers is a result on unseen documents.

Two facts about the truth shape what the scorer can do. The first is that the money in a truth is text, as printed. A total can read `Rp 45.500` on one receipt and `45,500` on another, and the scorer needs the currency to call them the same. The second is that the labels come from people and from a generator. CORD's [README](https://github.com/clovaai/cord) says its labels were corrected after release, and it does not say which errors remain, so a truth is a best reading and not a certainty. Every score below is only as good as its truth, and the attribution section returns to that point.

## Normalize before comparing {#normalize-before-comparing}

Two strings can name the same money. In rupiah the dot groups thousands, so `Rp 45.500` is 45,500 rupiah, and the same figure can be written `45,500`. In euros the separators run the other way: `1.250,00` is a euro figure with a decimal part. A string comparison calls each of these pairs different, and a reply that writes the figure in the document's own style is then marked wrong. So the scorer reads every amount as a number in its document's currency before it compares two amounts.

Before any reply is scored, the first question is whether the money validator, the function that reads an amount string as a number in its currency, can read the truth at all. A truth amount that the validator rejects can never be matched, so the example reads every amount string in the truth of the dev documents and prints each one it cannot read.

Example `normalize-amounts` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Reads every amount string in the truth of the 100 dev documents the free recording holds with the money validator, and shows that
amounts written in different styles compare equal once normalised in the document's currency. The point rests on
the unread lines: two amount strings do not read, and each is printed by ID, not hidden."""
from lib import cases, metrics, money  # first: lib fixes the threads and seeds

MONEY_FIELDS = ("subtotal", "discount", "service_charge", "tax", "total", "cash_paid", "change")

amounts, unread, by_currency = 0, [], {}
for doc in metrics.recorded_docs():
    truth = cases.truth_fields(doc)
    cur = truth["currency"]
    values = [truth.get(f) for f in MONEY_FIELDS]  # invoices have no discount, service charge or cash fields
    values += [i["amount"] for i in truth["line_items"]]
    values += [i["unit_price"] for i in truth["line_items"] if "unit_price" in i]  # invoices only: CORD has no unit price here
    for text in values:
        if text is None:  # the truth has no value here: nothing to read
            continue
        amounts += 1
        by_currency[cur] = by_currency.get(cur, 0) + 1
        if not money.is_amount(text, cur):
            unread.append((doc["id"], text))

print("documents:", len(metrics.recorded_docs()))
print("amount strings in the truth:", amounts)
print("amount strings the validator reads:", amounts - len(unread))
print("amount strings it does not read:", len(unread))
for doc_id, text in unread:
    print(f"unread: {doc_id} {text!r}")
for cur in sorted(by_currency):
    print(f"amount strings in {cur}: {by_currency[cur]}")

# The same money, written in two styles, normalises to one value in its currency (round half up for IDR's decimal part)
assert money.parse_amount("Rp 45.500", "IDR") == money.parse_amount("45,500", "IDR")
print("Rp 45.500 as IDR:", money.parse_amount("Rp 45.500", "IDR"))
print("45500.5 as IDR, rounded half up:", money.parse_amount("45500.5", "IDR"))
print("1.250,00 as EUR:", money.parse_amount("1.250,00", "EUR"))
print("1,250.50 as USD:", money.parse_amount("1,250.50", "USD"))
```

Output:

```text
documents: 100
amount strings in the truth: 2456
amount strings the validator reads: 2454
amount strings it does not read: 2
unread: rcp-dev-0004 ':9,000'
unread: rcp-dev-0029 'Discount(0%)'
amount strings in EUR: 250
amount strings in IDR: 1431
amount strings in USD: 775
Rp 45.500 as IDR: 45500
45500.5 as IDR, rounded half up: 45501
1.250,00 as EUR: 1250.00
1,250.50 as USD: 1250.50
```

The truth holds 2456 amount strings across the money fields, the line-item amounts and the unit prices on invoices. The validator reads 2454 of them. The two it does not read are printed by ID: `:9,000` on `rcp-dev-0004` and `Discount(0%)` on `rcp-dev-0029`. We have not checked the two receipts' images, so the label and the money validator both remain possible causes. The count covers the schema's money fields, the amounts of line items and the unit prices on invoices. CORD's unit prices, written with an `@`, are not mapped to the schema, so they are not counted at all.

The same money in two styles reads to one value. `Rp 45.500` reads to 45500 rupiah, the value that the example checks against `45,500`. In IDR a decimal part rounds half up, so 45501 is the whole rupiah. In EUR, `1.250,00` reads to 1250.00, and in USD, `1,250.50` reads to 1250.50.

Working rule: read every amount as a number in its document's currency before you compare it. An amount in the truth that does not read can never be matched. A reply that gives a value for it is wrong, and a reply that leaves it out is missing. Print its document's ID, so that someone can check the string against the image. A reply's own amount that does not read breaks the schema, and the whole reply is then invalid.

## A match rule for each field {#a-match-rule-for-each-field}

Normalizing gives each amount a value, but the schema has more than amounts, and each kind of field needs its own rule. The scorer, in the function `field_status` in `examples/lib/metrics.py`, compares two kinds of value. An amount is right when its number equals the truth's number in the document's currency. Every other field is compared as text: it is right when it equals the truth after the spaces at both ends are trimmed, with its case kept, so `LEMONADE` and `Lemonade` are different strings. Dates are in that second group, and the schema has already checked them: it accepts only the ISO form, so comparing them as text is safe. Line items have their own rule, which the next section covers.

For a valid reply, each field gets one of four statuses. When the truth and the reply are both blank, or their values match, the field is right. The other three statuses are errors, and they differ in which side has a value.

A missing value, in document extraction, is an error in which the correct answer has a value for a field and the system returned none. In data work generally, it means any empty entry in a dataset. Here the correct answer is the truth and the system's output is the reply, and the scorer marks the field missing. A wrong value, in document extraction, is an error in which the system returned a value for a field and the correct answer has a different one. Both sides have a value and the two differ, so the field is wrong. In the last case the reply has a value and the truth has none, and the field is [extra](#missing-wrong-and-extra). Chapter 1 counted a value with no truth as wrong, and this chapter keeps it apart as extra.

The rule for a blank is the one that most often surprises you. A reply that writes a value into a blank field scores lower than a reply that leaves the field blank, even when the value is plausible. That is intended. The truth has no value for that field, so whatever the reply writes there is extra.

## Match line items one to one {#match-line-items-one-to-one}

A line item is one entry in the list of goods or services on an invoice, receipt or order, with details such as its description, quantity and amount. Of these details, the scorer compares two, the description and the amount. A reply can get a list of line items wrong in several ways. It can write the truth's items in another order, split one item over two lines, or add a line that is not an item at all. A score that compares the list position by position would punish every one of these, so the scorer pairs each reply item with at most one truth item, and finds the pairs that cost least overall.

The book's code calls SciPy's `linear_sum_assignment` for that choice. The SciPy reference says its implementation is "a modified Jonker-Volgenant algorithm with no initialization" ([SciPy's linear_sum_assignment](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html)). The Hungarian method and the Jonker-Volgenant algorithm both find a minimum-cost assignment, so the name changes no result. The cost of a pair is one minus the similarity of the two descriptions, plus one when their amounts differ. A pair counts as a match only when its amounts are equal and its descriptions are at least half alike. The half is our judgment, and nothing in the chapter tunes it. Descriptions are compared ignoring case, unlike the text fields, where `LEMONADE` and `Lemonade` differ. From the matches, precision and recall give an F1, which is the line-item score for the receipt. In the field counts, `line_items` is right only when its F1 is 1. It is scored on invoices too, and it is never missing or extra.

Example `match-line-items` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Matches each valid receipt reply's line items to the truth's one to one, and scores them as line-item F1. The point
rests on the receipts whose line-item F1 is below 1: their reply and truth line counts, matched pairs and F1 are printed
under the receipt's ID, and the rest agree exactly."""
from lib import metrics  # first: lib fixes the threads and seeds

rows = [(doc, row) for doc, valid, _, row in metrics.recorded_results() if doc["id"].startswith("rcp-") and valid]
print("valid receipt replies:", len(rows))
exact = 0
below = 0
for doc, row in rows:
    f1, reply_lines, truth_lines, matched = metrics.line_items_for(doc, row["reply"])
    exact += f1 == 1.0
    if f1 < 1.0:  # the receipts that a line-item rule can get wrong are the ones printed, under their IDs
        below += 1
        print(f"{doc['id']} reply line items: {reply_lines}")
        print(f"{doc['id']} truth line items: {truth_lines}")
        print(f"{doc['id']} matched pairs: {matched}")
        print(f"{doc['id']} line-item F1: {f1:.3f}")
print("valid receipt replies with line-item F1 below 1:", below)
print("valid receipt replies with line-item F1 of 1:", exact)
```

Output:

```text
valid receipt replies: 25
rcp-dev-0007 reply line items: 2
rcp-dev-0007 truth line items: 1
rcp-dev-0007 matched pairs: 1
rcp-dev-0007 line-item F1: 0.667
rcp-dev-0017 reply line items: 2
rcp-dev-0017 truth line items: 1
rcp-dev-0017 matched pairs: 0
rcp-dev-0017 line-item F1: 0.000
rcp-dev-0037 reply line items: 2
rcp-dev-0037 truth line items: 2
rcp-dev-0037 matched pairs: 0
rcp-dev-0037 line-item F1: 0.000
rcp-dev-0040 reply line items: 6
rcp-dev-0040 truth line items: 3
rcp-dev-0040 matched pairs: 3
rcp-dev-0040 line-item F1: 0.667
valid receipt replies with line-item F1 below 1: 4
valid receipt replies with line-item F1 of 1: 21
```

The matcher runs on the receipts whose reply parses and passes the schema. 21 of the 25 valid replies match exactly. The other 4 are the ones the example prints, and the causes come in two kinds.

Extra lines lower precision, as on `rcp-dev-0007` and `rcp-dev-0040`. On `rcp-dev-0007`, the reply adds a second line, a card discount written as a negative amount, which the truth keeps in its discount field. The reply has two items against the truth's one, so the matched pair gives precision of one half and full recall, and the F1 is 0.667. On `rcp-dev-0040`, the reply splits the names and prices of three items across six lines. Three of its lines carry an amount and match the truth. The other three give a name with no amount, match nothing, and count against precision. The reply has 6 lines against 3 truth lines, and the F1 is 0.667.

Lines without an amount match nothing, as on `rcp-dev-0017` and `rcp-dev-0037`. On `rcp-dev-0017`, the reply gives the right name, `LEMONADE 16OZ`, with no amount, and then reads the quantity line `1 × 20,000` as an item with the amount `20.000`. The amount matches the truth, but the description is not similar enough to the truth's name, so no pair qualifies, and the F1 is 0.000. On `rcp-dev-0037`, the reply names both items and gives neither an amount. No pair has equal amounts, so nothing matches, and the F1 is 0.000, even though both counts agree. [Chapter 1's count rule](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#what-this-chapter-decided) would have scored this receipt's line items right.

Working rule: score line items as one-to-one matches, and count a line only when it carries both its amount and a similar description. Report the F1 together with the receipts that fall below one.

## Count missing, wrong and extra apart {#missing-wrong-and-extra}

The [match rule](#a-match-rule-for-each-field) gives each field of a valid reply one of four statuses, and this section counts them apart, because each one points to a different fix. A wrong value is a question of reading or of the model's choice. A missing value is a question of whether the model was asked for it at all. The third error is a value that should not be there. In this book, an extra value is an extraction error in which the system returned a value for a field where the correct answer has none. It is the opposite of a missing value. For such a field, the right reply is null.

A reply that fails the schema is not read field by field, because the scorer cannot read its fields. [Chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#what-this-chapter-decided) counts such a reply as wrong on every field, and this chapter keeps that rule. So an invalid reply is wrong on every field, and its wrong fields are counted apart from the wrong values in valid replies. That is why the next example reports the invalid replies before the field counts.

Example `field-scores-with-intervals` (Python 3.13.16 · numpy 2.6.0 · pillow 13.1.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Scores every field of the 100 recorded replies against the truth, counting missing, wrong and extra apart, then gives
document accuracy and the all-fields-right rate with 95% bootstrap intervals over documents. It also prints where the
wrong fields sit, the extra subtotals beside the truth's total, and chapter 1's 30 documents with the same interval.
The point rests on the document accuracy line and its interval; the field lines show where the wrong answers sit."""
from lib import metrics, stats  # first: lib fixes the threads and seeds


def report(name, values):
    """A mean and its 95% percentile bootstrap interval over documents, printed on three labelled lines."""
    mean, low, high = stats.bootstrap_interval(values)  # 2,000 resamples, lib.SEED
    print(f"{name}: {mean:.3f}")
    print(f"{name}, 95% interval low: {low:.3f}")
    print(f"{name}, 95% interval high: {high:.3f}")


results = metrics.recorded_results()
print("documents scored:", len(results))
print("receipts:", sum(doc["id"].startswith("rcp-") for doc, *_ in results))
print("invoices:", sum(doc["id"].startswith("inv-") for doc, *_ in results))
print("invalid replies:", sum(not valid for _, valid, *_ in results))

statuses = [st for _, _, st, _ in results for st in st.values()]
print("scored fields:", len(statuses))
for kind in ("right", "wrong", "missing", "extra"):
    print(f"{kind} fields:", statuses.count(kind))

# An invalid reply is wrong on every field, so its wrong fields are counted apart from the valid replies' wrong values
wrong_on = lambda valid: sum(list(st.values()).count("wrong") for _, v, st, _ in results if v == valid)
print("wrong fields on invalid replies:", wrong_on(False))
print("wrong fields on valid replies:", wrong_on(True))

for doc, reply, total in metrics.extra_subtotals(results):  # the reply's subtotal, beside the truth's total
    print(f"extra subtotal: {doc['id']} reply {reply!r}, truth total {total!r}")

for field in sorted({f for _, _, st, _ in results for f in st}):  # one line per field, over the documents that have it
    field_statuses = [st[field] for _, _, st, _ in results if field in st]
    counts = {k: field_statuses.count(k) for k in ("right", "missing", "wrong", "extra")}
    print(f"{field}: right {counts['right']} of {len(field_statuses)} "
          f"(missing {counts['missing']}, wrong {counts['wrong']}, extra {counts['extra']})")

doc_acc = [sum(s == "right" for s in st.values()) / len(st) for _, _, st, _ in results]  # share of right fields per document
all_right = [float(all(s == "right" for s in st.values())) for _, _, st, _ in results]
report("document accuracy", doc_acc)
report("all-fields-right rate", all_right)
report("receipts, document accuracy", [a for (doc, *_), a in zip(results, doc_acc) if doc["id"].startswith("rcp-")])

c1_acc = metrics.chapter1_accuracies()  # chapter 1's 30 documents, on its five fields
print("chapter 1 documents:", len(c1_acc))
report("chapter 1 document accuracy", c1_acc)
```

Output:

```text
documents scored: 100
receipts: 40
invoices: 60
invalid replies: 36
scored fields: 1140
right fields: 678
wrong fields: 452
missing fields: 3
extra fields: 7
wrong fields on invalid replies: 408
wrong fields on valid replies: 44
extra subtotal: rcp-dev-0001 reply '23.000', truth total '23.000'
extra subtotal: rcp-dev-0012 reply '72.000', truth total '72.000'
extra subtotal: rcp-dev-0018 reply '25,000', truth total '25,000'
extra subtotal: rcp-dev-0024 reply '80,500', truth total '80,500'
extra subtotal: rcp-dev-0028 reply '22,000', truth total '22,000'
extra subtotal: rcp-dev-0031 reply '24,000', truth total '24,000'
extra subtotal: rcp-dev-0043 reply '278.000', truth total '278.000'
buyer_name: right 39 of 60 (missing 0, wrong 21, extra 0)
cash_paid: right 25 of 40 (missing 0, wrong 15, extra 0)
change: right 24 of 40 (missing 0, wrong 16, extra 0)
currency: right 51 of 100 (missing 0, wrong 49, extra 0)
discount: right 25 of 40 (missing 0, wrong 15, extra 0)
due_date: right 39 of 60 (missing 0, wrong 21, extra 0)
invoice_date: right 39 of 60 (missing 0, wrong 21, extra 0)
invoice_number: right 39 of 60 (missing 0, wrong 21, extra 0)
line_items: right 46 of 100 (missing 0, wrong 54, extra 0)
purchase_order: right 33 of 60 (missing 0, wrong 27, extra 0)
service_charge: right 24 of 40 (missing 0, wrong 16, extra 0)
subtotal: right 57 of 100 (missing 0, wrong 36, extra 7)
supplier_bank_account: right 39 of 60 (missing 0, wrong 21, extra 0)
supplier_email: right 39 of 60 (missing 0, wrong 21, extra 0)
supplier_name: right 35 of 60 (missing 0, wrong 25, extra 0)
tax: right 61 of 100 (missing 3, wrong 36, extra 0)
total: right 63 of 100 (missing 0, wrong 37, extra 0)
document accuracy: 0.593
document accuracy, 95% interval low: 0.508
document accuracy, 95% interval high: 0.681
all-fields-right rate: 0.230
all-fields-right rate, 95% interval low: 0.150
all-fields-right rate, 95% interval high: 0.310
receipts, document accuracy: 0.578
receipts, document accuracy, 95% interval low: 0.436
receipts, document accuracy, 95% interval high: 0.717
chapter 1 documents: 30
chapter 1 document accuracy: 0.493
chapter 1 document accuracy, 95% interval low: 0.333
chapter 1 document accuracy, 95% interval high: 0.653
```

Scoring covers every scored field of the recorded replies against the truth. Its totals cover all 100 documents, of which 36 replies are invalid. Across the 1140 scored fields, 678 are right.

Most of the fields that are not right belong to invalid replies: 408 of the 452 wrong fields are in those replies.

Among the valid replies, wrong values still outnumber the rest, at 44 wrong against 3 missing and 7 extra.

The three missing fields are all `tax`. The seven extra fields are all `subtotal`, and each one repeats the total that the truth gives its receipt. Printed beside that total, each reply's subtotal is the same amount in every case, so the reply has copied the total into a subtotal that the truth leaves empty. A count of right fields alone would hide that split.

In production, the three kinds of error reach a reviewer in three shapes, and among valid replies the split shows the reviewer what to look for. A wrong value needs the figure found on the page. A missing value needs someone to read the figure off the page and type it in. An extra value needs the reviewer to confirm that the page shows nothing there, and it is the one to fear most, since it can book an amount the document does not show. A team that collapses the three into one error rate sends every reviewer to the same search.

Working rule: report right, wrong, missing and extra as four separate counts, and treat an invalid reply as wrong on every field. A score that adds them into one number shows the desk how often a reply fails, but not what kind of failure to fix.

## Put an interval on every score {#intervals-over-documents}

A score on 100 documents comes from a sample, and another set of documents of the same kind would give a somewhat different score. An interval, short for confidence interval, is a range of plausible values for the true figure behind a measurement, such as a system's pass rate. It allows for chance in which cases were sampled, and a wider range means less certainty. Here the measurement is the score, and the cases are the documents that happened to be in the sample.

To find that range, we resample the documents we have. The bootstrap is a way to measure the uncertainty of an estimate: draw many samples of the same size from the data, with replacement, and recompute the estimate each time. The spread of the results gives a confidence interval. The interval here is a 95% percentile bootstrap over documents, which follows the companion book *Evaluating LLM Applications*, chapter 8: we draw the documents with replacement, 2,000 times, take the mean of each draw, and report the 2.5th and 97.5th percentiles of those means. The generator is seeded with the book's seed, so the interval is the same on every run and on every machine.

The table gives each score beside its interval. In this book, document accuracy is the share of each document's fields that a system got right, averaged over all the documents. The share of documents with every field right is a stricter measure. The table calls that one the all-fields-right rate. The receipts row repeats document accuracy for the receipts alone, and the last row gives chapter 1's 30 documents on chapter 1's five fields.

| Measure | Score | 95% interval, low | 95% interval, high |
| --- | --- | --- | --- |
| Document accuracy | 0.593 | 0.508 | 0.681 |
| All-fields-right rate | 0.230 | 0.150 | 0.310 |
| Receipts, document accuracy | 0.578 | 0.436 | 0.717 |
| Chapter 1's 30 documents, document accuracy on five fields | 0.493 | 0.333 | 0.653 |

Fewer documents make a wider interval. The receipts are 40 of the 100 documents, and their row is wider than the document accuracy row, so the receipts alone leave a range from 0.436 to 0.717 that a score could sit anywhere in.

The same holds for chapter 1's 30 documents. Their interval runs from 0.333 to 0.653, against 0.508 to 0.681 over all the documents here. The chapter 1 score counts five fields and this one counts every field, so the two are different measures, and only the width of their intervals is compared here.

An interval over documents covers one thing: the documents in the sample could have been other documents of the same kind. It does not cover a different prompt, a different model or a different engine for reading. It also assumes the documents are a fair sample of the case, and a sample of dev documents is only that. The fields of one document are scored together, so an interval over fields would look narrower than the evidence allows. [Chapter 5's resolution sweep](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/05-read-scans-with-ocr.md#resolution-and-rotation-measured) reads 10 scans, and [chapter 6's table comparison](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/06-recover-layout-and-tables.md#table-structure) is smaller still, so their intervals are wider still.

The interval also shows whether a difference is real. When two systems are scored on the same documents, the honest comparison is the difference for each document, paired, rather than the difference of two averages. [Chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/03-force-a-valid-schema.md) applies that rule, and a difference is established only when its interval excludes zero. Two separate intervals that overlap say nothing about a [paired difference](#constrain-decoding-with-a-grammar); only the interval of the paired difference does.

In production the same trap appears after launch. A team that reports one dev score will see it move from one month's documents to the next, and the move can be inside the interval it never printed. Report each number with its interval, and say which documents it covers.

## Attribute errors to a stage {#attribute-errors-to-a-stage}

A wrong field has two possible causes. The reading step may have given the model the wrong text, for instance by misreading a digit or losing a line. Or the model may get a field wrong although the reading step gave it the right words. The two look the same in the score. They can be separated by giving the model the true words, so that only the model's own work is left, and seeing which wrong fields come right.

The recording `text-4b-perfect` does this for the receipts. It runs the same model and prompt as `text-4b-free`, the recording the scores read, but its input is the true words of each receipt: CORD's word annotations, grouped into lines by row and read from top to bottom. We call that input the perfect reading. The true words and the truth both come from CORD's labels, so the perfect reading is an upper bound for reading and not an independent check: it is only as true as those labels. There is no perfect reading for invoices, so this section covers the 40 receipts only.

The attribution has two levels, and they answer different questions. The first is per receipt, by validity, since a reply that breaks the schema has no fields to attribute. Each receipt falls into one of four groups: valid on both inputs; invalid on the [OCR](#detect-rotate-recognize) text only, which means the misread broke the reply; invalid on the true words only; or invalid on both. The second is per field, on the receipts valid on both inputs only. A field wrong on the OCR text and right on the true words is a reading error. A field wrong on both is a model error, which we define as a field still wrong when the model is given the true words. A field right on the OCR text and wrong on the true words is one that the true words break. Some fields that stay wrong are not model errors at all. On `rcp-dev-0029`, the discount label `Discount(0%)` is not an amount the money validator reads, so a reply that copies it breaks the schema and is counted in the first level.

Example `attribute-errors` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Attributes the receipt fields that the 4B model gets wrong on OCR text, in two levels. Level 1 sorts each receipt by
whether its reply is valid on the OCR text and on the true words, and gives the paired difference in valid replies.
Level 2 takes the receipts valid both ways and attributes each wrong field: a reading error is wrong on the OCR text and
right on the true words, and a model error stays wrong on the true words. The point rests on the level 1 counts and its
interval, and on the level 2 counts and its interval."""
from lib import metrics, stats  # first: lib fixes the threads and seeds

OCR, TRUE = metrics.RECORDING, "text-4b-perfect"  # the same model and prompt; only the input text differs

# Each recording's receipts, keyed by document ID. The true-words recording holds the 40 dev receipts only.
ocr = {doc["id"]: (valid, status) for doc, valid, status, _ in metrics.recorded_results(OCR)}
true = {doc["id"]: (valid, status) for doc, valid, status, _ in metrics.recorded_results(TRUE)}
ids = sorted(true)
assert all(i in ocr for i in ids), "every receipt with a true-words reply has an OCR reply"


def accuracy(status):
    return sum(s == "right" for s in status.values()) / len(status)


# Level 1: each receipt by validity on the two inputs. A receipt in the last group is invalid both ways.
both_valid = [i for i in ids if ocr[i][0] and true[i][0]]
ocr_only = [i for i in ids if not ocr[i][0] and true[i][0]]  # the misread broke the reply
true_only = [i for i in ids if ocr[i][0] and not true[i][0]]
both_invalid = [i for i in ids if not ocr[i][0] and not true[i][0]]
print("receipts paired:", len(ids))
print("valid both ways:", len(both_valid))
print("invalid on OCR only:", len(ocr_only))
print("invalid on the true words only:", len(true_only))
print("invalid both ways:", len(both_invalid))
print("invalid replies, OCR:", len(ids) - sum(ocr[i][0] for i in ids))
print("invalid replies, true words:", len(ids) - sum(true[i][0] for i in ids))
# Where the wrong receipt fields with OCR come from: an invalid reply is wrong on every field, so it fills its row
# of the count, and the rest are wrong on a reply that parses.
print("receipt fields wrong with OCR, all receipts:", sum(s != "right" for i in ids for s in ocr[i][1].values()))
print("receipt fields wrong with OCR, on invalid replies:", sum(len(ocr[i][1]) for i in ids if not ocr[i][0]))

# The paired difference in valid replies, per receipt: 1 when the true-words reply is valid and the OCR reply is not, and
# so on. Each receipt counts once in the interval, which is the bootstrap over receipts.
valid_diff = [float(true[i][0]) - float(ocr[i][0]) for i in ids]
mean, low, high = stats.bootstrap_interval(valid_diff)  # 95% percentile bootstrap, 2,000 resamples, lib.SEED
print(f"valid replies, paired difference (true words minus OCR): {mean:.3f}")
print(f"valid replies, paired difference, 95% interval low: {low:.3f}")
print(f"valid replies, paired difference, 95% interval high: {high:.3f}")

# Level 2: each wrong field on the receipts valid both ways, attributed to reading or to the model
counts, by_field = metrics.attribute_errors([(ocr[i][1], true[i][1]) for i in both_valid])
print("fields scored, valid both ways:", counts["scored"])
print("fields wrong with OCR, valid both ways:", counts["wrong_with_ocr"])
print("reading error (wrong on OCR, right on the true words):", counts["reading"])
print("model error (wrong on both):", counts["model"])
print("wrong only on the true words (right on OCR):", counts["right_only_with_true"])
for field in sorted(by_field):  # the receipt fields, in alphabetical order
    wrong, reading, model = by_field[field]
    print(f"{field}: wrong with OCR {wrong}, reading {reading}, model {model}")

# The paired difference in field accuracy over the same receipts: the share of right fields per receipt, true words minus
# OCR, with its own interval over these receipts.
acc_diff = [accuracy(true[i][1]) - accuracy(ocr[i][1]) for i in both_valid]
mean, low, high = stats.bootstrap_interval(acc_diff)
print(f"field accuracy, valid both ways, paired difference (true words minus OCR): {mean:.3f}")
print(f"field accuracy, valid both ways, paired difference, 95% interval low: {low:.3f}")
print(f"field accuracy, valid both ways, paired difference, 95% interval high: {high:.3f}")
```

Output:

```text
receipts paired: 40
valid both ways: 25
invalid on OCR only: 5
invalid on the true words only: 0
invalid both ways: 10
invalid replies, OCR: 15
invalid replies, true words: 10
receipt fields wrong with OCR, all receipts: 152
receipt fields wrong with OCR, on invalid replies: 135
valid replies, paired difference (true words minus OCR): 0.125
valid replies, paired difference, 95% interval low: 0.025
valid replies, paired difference, 95% interval high: 0.225
fields scored, valid both ways: 225
fields wrong with OCR, valid both ways: 17
reading error (wrong on OCR, right on the true words): 2
model error (wrong on both): 15
wrong only on the true words (right on OCR): 6
cash_paid: wrong with OCR 0, reading 0, model 0
change: wrong with OCR 1, reading 0, model 1
currency: wrong with OCR 0, reading 0, model 0
discount: wrong with OCR 0, reading 0, model 0
line_items: wrong with OCR 4, reading 1, model 3
service_charge: wrong with OCR 1, reading 1, model 0
subtotal: wrong with OCR 7, reading 0, model 7
tax: wrong with OCR 3, reading 0, model 3
total: wrong with OCR 1, reading 0, model 1
field accuracy, valid both ways, paired difference (true words minus OCR): -0.018
field accuracy, valid both ways, paired difference, 95% interval low: -0.053
field accuracy, valid both ways, paired difference, 95% interval high: 0.009
```

Most of the wrong receipt fields come from whole replies that broke the schema, not from fields that were misread: 135 of the 152 wrong fields sit in the 15 replies the OCR text broke. A misread character that breaks an amount rule voids the whole reply, and a field count alone would turn that one break into a row of attributions. That is why the invalid replies have their own level.

The paired difference in valid replies, per receipt, is 0.125, with an interval from 0.025 to 0.225. That interval excludes zero, so this difference is established.

The true words repair 5 replies that the OCR text broke, and they break 0 that it left valid.

On the 25 receipts valid on both inputs, 17 fields are wrong on the OCR text.

Most of them stay wrong with the true words: 15 are model errors, and only 2 are reading errors. The true words also break 6 fields that the OCR text had right.

The paired difference in field accuracy on those receipts is -0.018, with an interval from -0.053 to 0.009. The interval holds zero, so this field-level difference is not established. The reading gain is established as validity, and not yet as field accuracy. What the true words do establish is that misread characters, such as `000'8` and `20 000`, break the amount rule and void the whole reply. [Chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/03-force-a-valid-schema.md) counts validity on its own.

The perfect reading also removes the line breaks that an OCR engine introduces, so it tests the model on clean lines. A field that the true words fix may therefore still go wrong in production, where the lines come from an engine and not from a label. The attribution says where an error starts, and it does not say how much text the engine gets wrong. How large the OCR error is, and which engine makes less of it, is the subject of chapter 5's [character error rate](#character-error-rate). This section does not need that number, because attribution uses only which wrong fields the true words fix.

Working rule: attribute a wrong field to reading only when the true words make it right, and treat a reading gain as established only when its paired interval excludes zero.

## What scoring decided {#what-scoring-decided}

- Amounts are compared by value in their currency, and other text after trimming, with case kept. Dates are text too, since the schema has already checked their form.
- A valid reply's field has one of four statuses: right, wrong, missing or extra. An invalid reply is wrong on every field, and its wrong fields are counted apart from the wrong values in valid replies.
- Line items are matched one to one, and a receipt's line items are right only at an F1 of 1. This replaces the [count rule of chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/2b40bb150c1216527940cb63a57fdf1fbb61c524/01-receipt-to-checked-fields.md#what-this-chapter-decided), which counted lines alone.
- Every score over documents comes with a 95% percentile bootstrap interval over documents, with 2,000 resamples and the book's seed.
- Two systems scored on the same documents are compared by their paired difference per document, and a difference is established only when its interval excludes zero.
- Attribution works in two levels: validity per receipt, and fields per receipt valid on both inputs. The validity difference is established, and the field difference is not.
- All of it is on the dev split, and the held-out split stays unread.

The scores show one thing that the field counts alone would hide: most of a receipt's wrong fields come from a broken reply, not from a field misread on its own. The per-field view still tells the desk which fields to check, but a change between two runs needs its paired interval before anyone reads it as real.
