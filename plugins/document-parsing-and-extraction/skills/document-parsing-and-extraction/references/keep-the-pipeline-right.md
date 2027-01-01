---
title: "Document Parsing and Extraction"
chapter: "Keep the pipeline right as documents and libraries change"
chapter_id: keep-the-pipeline-right
book: document-parsing-and-extraction
edition: 2027.01.2
verified: 2027-01-01
edition_code: KA5Q-3D4V
canonical: https://rollingedition.com/document-parsing-and-extraction/keep-the-pipeline-right
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Keep the pipeline right as documents and libraries change,” chapter 12 of Document Parsing and Extraction, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/keep-the-pipeline-right. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Keep the pipeline right as documents and libraries change

A pipeline that is right on the day it ships can go wrong without anyone touching it. Suppliers change their invoice templates. A model gets a new release, or the desk swaps in a smaller one to save time. [Docling](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/06-recover-layout-and-tables.md#doclings-standard-pipeline), which finds the blocks on each page, ships new versions. Each change can move a field from right to wrong, and the ledger takes the wrong value before the desk hears about it. The ledger should not be the first place a failure shows.

This chapter builds the checks that run before a change reaches the ledger. You'll gate a model's release on field accuracy, diff one parser's versions on the same pages, read a new invoice layout as a failed check, cap what Docling reads from an untrusted file, and keep personal data out of the logs the pipeline writes.

## Gate on field accuracy and recall {#gate-on-field-accuracy-and-recall}

A gate is an automated check that a change must pass before it can merge or be released. If the check fails, the change is blocked until someone fixes it or approves an exception. The change that this section gates is a model. The current route reads each field with the 4B model under a grammar, which [chapter 3](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar) built. A smaller model, [Qwen3-0.6B](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/03-force-a-valid-schema.md#count-free-output-failures), is the kind of swap a team proposes to save time, and its cost in accuracy is the first number that swap needs. The gate measures that cost before the swap, and it reads the dev documents only. [Chapter 9](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#report-held-out-once) reads the held-out documents once, in its report. A gate that read them too would spend the one look that the held-out set gets.

A field is right when its value matches the truth after the normalizers in [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#normalize-before-comparing). A reply that breaks the schema is wrong on every field, as [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#score-the-rough-set) counts it. A document's field accuracy is the share of its fields that are right. The gate compares the two models one document at a time, because each document is a pair: the same text read by two models. The interval over those pairs follows [chapter 2's rule](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#intervals-over-documents); [Evaluating LLM Applications](https://rollingedition.com/concepts/artificial-intelligence/paired-comparison) sets out the paired comparison.

Example `gate-field-accuracy` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""A CI gate on dev only: the 0.6B model's recorded constrained replies stand in for a degraded release, and the gate compares
their field accuracy with the current 4B constrained replies, one document at a time. The gate blocks when the paired 95%
interval of the difference lies wholly below zero. The verdict line is the point; the per-field lines show where the drop is."""
from lib import metrics, stats  # lib first: threads and seeds are fixed before any library loads

CURRENT, RELEASE = "text-4b-constrained", "text-06b-constrained"  # the current model's replies; the degraded release's

current = metrics.recorded_results(CURRENT)  # (doc, valid, status, row) for each dev document the recording holds
release = metrics.recorded_results(RELEASE)
assert [d["id"] for d, *_ in current] == [d["id"] for d, *_ in release], "the recordings hold different documents"
assert all(d["split"] == "dev" for d, *_ in current), "the gate reads held-out documents"  # dev only, never held-out

print("dev documents:", len(current))
print("receipts:", sum(d["id"].startswith("rcp-") for d, *_ in current))
print("invoices:", sum(d["id"].startswith("inv-") for d, *_ in current))
print("valid replies, current:", sum(valid for _, valid, _, _ in current))
print("valid replies, release:", sum(valid for _, valid, _, _ in release))


def document_accuracy(status):
    """The share of one document's fields that are right. An invalid reply is wrong on every field, as score_fields
    scores it, so it counts as 0."""
    return sum(s == "right" for s in status.values()) / len(status)


current_acc = [document_accuracy(status) for _, _, status, _ in current]
release_acc = [document_accuracy(status) for _, _, status, _ in release]
print("field accuracy, current (mean over documents):", round(sum(current_acc) / len(current_acc), 3))
print("field accuracy, release (mean over documents):", round(sum(release_acc) / len(release_acc), 3))

# One difference per document, release minus current: the paired comparison the gate's interval is taken over.
diffs = [r - c for c, r in zip(current_acc, release_acc)]
mean, low, high = stats.bootstrap_interval(diffs)  # 2,000 resamples of the documents, 95% percentile interval
print("paired difference, release minus current:", round(mean, 3))
print("95% interval low:", round(low, 3))
print("95% interval high:", round(high, 3))

# Descriptive only: a per-field count is not an interval, so no field is named as the winner here.
for field in ("line_items", "total"):
    right_current = sum(status[field] == "right" for _, _, status, _ in current)
    right_release = sum(status[field] == "right" for _, _, status, _ in release)
    print(f"{field} right, current:", right_current)
    print(f"{field} right, release:", right_release)

verdict = "blocked" if high < 0 else "passes"  # the gate blocks an established drop, not a difference the interval leaves open
print("gate verdict:", verdict)
assert verdict == "blocked", "the gate passed the degraded release"
```

Output:

```text
dev documents: 100
receipts: 40
invoices: 60
valid replies, current: 66
valid replies, release: 48
field accuracy, current (mean over documents): 0.601
field accuracy, release (mean over documents): 0.33
paired difference, release minus current: -0.271
95% interval low: -0.356
95% interval high: -0.189
line_items right, current: 47
line_items right, release: 21
total right, current: 65
total right, release: 41
gate verdict: blocked
```

The gate reads both models' recorded replies for the 100 dev documents: 40 receipts and 60 invoices.

The 0.6B model's replies stand in for the degraded release, and the gate blocks it. The paired difference, release minus current, is -0.271, and its 95% interval runs from -0.356 to -0.189. The interval lies wholly below zero, so the drop is established at this size.

The drop is not spread evenly across fields.

| Measure | Current | Release |
| --- | --- | --- |
| Field accuracy (mean over documents) | 0.601 | 0.33 |
| Valid replies | 66 | 48 |
| `line_items` right (of the dev documents) | 47 | 21 |
| `total` right (of the dev documents) | 65 | 41 |

The per-field counts carry no interval, so they show where to look. They do not name a winner for any field, because the example puts an interval on the overall difference only.

The gate reads recorded replies, so a new recording needs its own run ([chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#ask-a-model-for-fields)). The rule is [chapter 3's](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/03-force-a-valid-schema.md#constrain-decoding-with-a-grammar): block an established drop and nothing less.

The same rule can guard the page-image index. The candidate is the page-image index pooled to a pool factor of 4, the setting [chapter 11](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/11-retrieve-page-images.md#the-index-size) recommends, and the current index is the same vectors as recorded, at pool factor 1. The gate scores both indexes on the 133 judged queries, and pairs them query by query: each query's difference is its recall at five under the release minus its recall under the current index. The gate reads all of them, and nothing else.

Example `gate-page-recall` (Python 3.13.16 · huggingface-hub 2.8.0 · numpy 2.6.0 · pillow 13.0.0 · scipy 1.18.1 · sentence-transformers 6.3.0 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""The same gate as gate-field-accuracy, on page recall: the pool-4 index is the candidate release, and the page vectors
as recorded (pool factor 1) are the current index. Each judged query is one pair: its recall at five under each index,
over the 133 queries the sample judges. The gate blocks when the paired 95% interval lies wholly below zero. A pass here
means no established loss at this size, not that the pool-4 index loses nothing."""
import lib  # first: threads and seeds are fixed before any library loads
from lib import pages, stats
import numpy

CURRENT_FACTOR, RELEASE_FACTOR = 1, 4  # the index as recorded, and the pooled index the gate would release

images = pages.vectors("pplx-pages", "images")  # pool factor 1, as recorded
queries = pages.vectors("pplx-text", "queries")
judged = sorted(pages.judgments())
release_index = pages.pool_all(images, RELEASE_FACTOR)  # HierarchicalTokenPooling, as chapter 11 sets it up

current = pages.evaluate(queries, images)
release = pages.evaluate(queries, release_index)
assert sorted(current) == judged == sorted(release), "the indexes do not score the same judged queries"


def rounded(x):
    """Rounded to three places, so a rounded -0.0 prints as 0.0."""
    return round(float(x), 3) + 0.0


print("judged queries:", len(judged))
print("pages in index:", len(images))
print("vectors per page, current:", rounded(numpy.mean([a.shape[0] for a in images.values()])))
print("vectors per page, release:", rounded(numpy.mean([a.shape[0] for a in release_index.values()])))
print("recall@5, current (mean over queries):", rounded(numpy.mean([current[q][0] for q in judged])))
print("recall@5, release (mean over queries):", rounded(numpy.mean([release[q][0] for q in judged])))

# One difference per query, release minus current: the paired comparison the gate's interval is taken over.
diffs = [release[q][0] - current[q][0] for q in judged]
mean, low, high = stats.bootstrap_interval(diffs)  # 2,000 resamples of the queries, 95% percentile interval
print("paired difference, release minus current:", rounded(mean))
print("95% interval low:", rounded(low))
print("95% interval high:", rounded(high))

verdict = "blocked" if high < 0 else "passes"  # the same rule as the field gate: block an established drop only
print("gate verdict:", verdict)
assert verdict == "passes", "the gate blocked the pool-4 index, which shows no established loss"
```

Output:

```text
judged queries: 133
pages in index: 244
vectors per page, current: 684.238
vectors per page, release: 171.496
recall@5, current (mean over queries): 0.671
recall@5, release (mean over queries): 0.667
paired difference, release minus current: -0.005
95% interval low: -0.013
95% interval high: 0.001
gate verdict: passes
```

Pooling cuts the vectors per page about fourfold, and the paired difference says what that costs in recall.

| Measure | Current | Release |
| --- | --- | --- |
| Vectors per page | 684.238 | 171.496 |
| Mean recall@5 (over queries) | 0.671 | 0.667 |

The paired difference is -0.005, and its 95% interval runs from -0.013 to 0.001.

The upper end is above zero, and the verdict is passes. The verdict is asserted in code, so the example fails if a later run changes it.

These are the queries on which [chapter 11](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/11-retrieve-page-images.md#the-index-size) set pool factor 4, so this run cannot fail by design. It checks that the pooling code and the recording still reproduce chapter 11's result, and it shows how the gate works; it is not new evidence.

**Working rule:** Run the field-accuracy gate on dev before a model change, and block the change when the interval's upper end lies below zero. Rerun the page-recall gate after any change to the pooling code or the recording.

## Diff a parser's versions {#diff-a-parsers-versions}

A parser's new release can change what it returns for a page the desk already reads. A changed page changes what the ledger reads from it, so the difference is measured before the pin moves.

Example `diff-parser-versions` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""The current Docling pin, read from its recording (docling-current), against the previous pin's recorded output on the
same pages. The point rests on the count of documents whose export or Markdown differs. The sensitivity lines show that
the decision that fills the count catches one planted character in an export and one in its Markdown, so an equal
result means both parts were compared."""
import copy

from lib import recorded, upkeep  # lib first: threads and seeds are fixed before Docling loads

docs, pages, previous = upkeep.load_sample(10)  # the same 10-page sample the previous pin was recorded on


# The decision that fills the count: a document differs when a key of its export differs or its Markdown does.
def differs_from(export, recorded_export, markdown, recorded_markdown):
    keys = upkeep.differing_keys(export, recorded_export)
    return bool(keys or markdown != recorded_markdown)


print("documents in the sample:", len(docs))
print("pages in the sample:", pages)
print("live docling-slim:", recorded.manifest("docling-current")["docling"])  # the recorded pin's version
print("previous docling:", previous["docling"])

differs, elements, first = [], 0, None
for d in docs:
    new = upkeep.load_current(d["id"])  # the current pin's recorded export and Markdown
    old = upkeep.load_previous(d["id"])
    export, markdown = new["document"], new["markdown"]
    keys = upkeep.differing_keys(export, old["document"])
    same_markdown = markdown == old["markdown"]
    count = len(export["texts"]) + len(export["tables"]) + len(export["pictures"])
    elements += count
    print(f"{d['id']}: pages {len(export['pages'])}, elements {count}, "
          f"differing keys: {keys or 'none'}, markdown same: {same_markdown}")
    if first is None:
        first = (export, markdown, old)  # the first document, kept for the sensitivity check below
    if differs_from(export, old["document"], markdown, old["markdown"]):
        differs.append(d["id"])

# Sensitivity: one character planted in the first document's export, then in its Markdown. Each must be counted.
export0, markdown0, old0 = first
planted_export = copy.deepcopy(export0)
planted_export["texts"][0]["text"] = upkeep.alter(planted_export["texts"][0]["text"])
json_counted = differs_from(planted_export, old0["document"], markdown0, old0["markdown"])
markdown_counted = differs_from(export0, old0["document"], upkeep.alter(markdown0), old0["markdown"])
print("sensitivity, JSON change counted:", "yes" if json_counted else "no")
print("sensitivity, Markdown change counted:", "yes" if markdown_counted else "no")
assert json_counted and markdown_counted, "the decision missed a planted change"

print("elements in the sample, live:", elements)
print("documents with a difference:", len(differs))
```

Output:

```text
documents in the sample: 7
pages in the sample: 10
live docling-slim: 2.155.0
previous docling: 2.145.0
inv-dev-0010: pages 2, elements 11, differing keys: none, markdown same: True
inv-dev-0012: pages 2, elements 20, differing keys: none, markdown same: True
inv-dev-0013: pages 1, elements 19, differing keys: none, markdown same: True
inv-dev-0015: pages 1, elements 19, differing keys: none, markdown same: True
inv-dev-0040: pages 2, elements 19, differing keys: none, markdown same: True
inv-dev-0051: pages 1, elements 17, differing keys: none, markdown same: True
inv-dev-0059: pages 1, elements 7, differing keys: none, markdown same: True
sensitivity, JSON change counted: yes
sensitivity, Markdown change counted: yes
elements in the sample, live: 112
documents with a difference: 0
```

The diff reads the current pin's conversions of 10 pages, and each document is compared with the output the previous pin wrote. That output was recorded with Docling 2.145.0 in its own environment, and the current pin is 2.155.0. The two environments differ in `docling-slim` alone, so this diff cannot see a change in docling-core, docling-parse or docling-ibm-models. The current pin's conversions are recorded too, because the same pins give different output on different CPUs: on the release's AMD machine, Docling's layout and table models found 7 elements on a page where this book's Intel machine found 9. A version diff run on two machines would count that as a change in the parser. So both sides of a diff are converted on one machine, and the machine is written down with them. To convert the current pin live on your own machine, run `python recordings/group_a_docling_current.py`, which writes the recording the example reads; then diff against a previous pin converted on that same machine. A check first confirms that the two recordings hold the same documents, so both sides read the same pages. Each document is compared in two parts: its clean JSON export, key by key, and its Markdown. An export key is one part of the DoclingDocument, such as its texts or its tables, so a difference names the part that changed. Docling loads its models from the pinned snapshots on disk, as [chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/06-recover-layout-and-tables.md#pin-and-run-offline) set it up.

No document differs from its recorded output. All 7 documents match in both parts, across 112 elements of text, tables and pictures. The count of documents with a difference is 0. The example plants one changed character in a live export and one in its Markdown, and the decision that fills the count counts both (yes, yes).

A clean result says that these pages did not change under the new pin. It does not say that the changes in the release notes never reach the desk's invoices. The sample is chosen by seed from the born-digital invoices, and the example does not pick pages by the kind of change that a release describes. So no sampled page stands for a change that the notes list.

**Working rule:** Before a pin moves, diff the old and new pins on one machine, count the documents that differ, and confirm that the comparison counts a planted change in the export and in the Markdown.

## A new layout shows as failed checks {#a-new-layout-shows-as-failed-checks}

A supplier that changes its invoice template sends the pipeline a document it has not read before. The checks in [chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#check-the-arithmetic) read values, not layouts: they run the sum rules on a valid reply, and they search the page for each amount. A new layout shows in those checks only when the model's reply changes with it. So the question is whether the failed-check rate moves when a layout does.

The drift question gets one case. Its drift set is 20 invoices in a layout that no dev invoice uses, which the example asserts. The 4B model reads them under the grammar, on the pypdf route. The comparison is the born-digital dev invoices, which the same route reads, and the example runs the same checks on both sets.

Example `new-layout-drift` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""Chapter 8's checks on the drift invoices, a layout no dev or held-out invoice uses, and on the born-digital dev invoices,
on the same pypdf route. Each set prints its counts, the failed-check rate, the fields that are not right on its valid
replies, and its field accuracy against the truth. The two sets are different documents, so their rates are compared as
counts, not as a paired or unpaired interval."""
import lib  # first: threads and seeds are fixed before any library loads
from collections import Counter

from lib import stats, upkeep

DEV_RECORDING, DRIFT_RECORDING = "text-4b-constrained", "text-4b-constrained-drift"  # the 4B model under the grammar
dev, drift = upkeep.load_sets()  # the born-digital dev set, and the drift set


# Prints one set's counts, rates, wrong fields and accuracy. A field accuracy of an invalid reply is 0, as score_fields
# scores it.
def report(label, results):
    valid = [r for r in results if r[1]]
    flagged = [r for r in valid if r[2]]
    wrong = Counter(field for r in valid for field, s in r[4].items() if s != "right")
    print(f"{label} invoices:", len(results))
    print(f"{label} valid replies:", len(valid))
    print(f"{label} invalid replies:", len(results) - len(valid))
    print(f"{label} invoices with at least one failed check:", len(flagged))
    print(f"{label} failed-check rate, over valid replies:", round(len(flagged) / len(valid), 3))
    print(f"{label} valid replies with a failed sum rule:", sum(any(f.startswith("sum") for f in r[2]) for r in valid))
    print(f"{label} valid replies with an amount not on the page:",
          sum(any(f.startswith("not") for f in r[2]) for r in valid))
    pairs = ", ".join(f"{field} {n}" for field, n in sorted(wrong.items())) or "none"
    print(f"{label} wrong fields on valid replies: {pairs}")
    mean, low, high = stats.bootstrap_interval([r[3] for r in results])  # one value per document, interval over documents
    print(f"{label} field accuracy (mean over documents):", round(mean, 3))
    print(f"{label} field accuracy, 95% interval low:", round(low, 3))
    print(f"{label} field accuracy, 95% interval high:", round(high, 3))


report("dev, born-digital", upkeep.read_set(DEV_RECORDING, dev))
report("drift", upkeep.read_set(DRIFT_RECORDING, drift))
```

Output:

```text
dev, born-digital invoices: 20
dev, born-digital valid replies: 14
dev, born-digital invalid replies: 6
dev, born-digital invoices with at least one failed check: 0
dev, born-digital failed-check rate, over valid replies: 0.0
dev, born-digital valid replies with a failed sum rule: 0
dev, born-digital valid replies with an amount not on the page: 0
dev, born-digital wrong fields on valid replies: buyer_name 1, currency 2, supplier_name 2
dev, born-digital field accuracy (mean over documents): 0.681
dev, born-digital field accuracy, 95% interval low: 0.485
dev, born-digital field accuracy, 95% interval high: 0.873
drift invoices: 20
drift valid replies: 20
drift invalid replies: 0
drift invoices with at least one failed check: 0
drift failed-check rate, over valid replies: 0.0
drift valid replies with a failed sum rule: 0
drift valid replies with an amount not on the page: 0
drift wrong fields on valid replies: buyer_name 3
drift field accuracy (mean over documents): 0.988
drift field accuracy, 95% interval low: 0.977
drift field accuracy, 95% interval high: 1.0
```

The checks flag no drift invoice, and the table sets each set's counts side by side.

| Measure | Drift | Dev, born-digital |
| --- | --- | --- |
| Invoices | 20 | 20 |
| Valid replies | 20 | 14 |
| Invalid replies | 0 | 6 |
| Valid replies flagged by a failed check | 0 | 0 |
| Failed-check rate, over valid replies | 0.0 | 0.0 |
| Field accuracy (mean over documents) | 0.988 | 0.681 |
| Field accuracy, 95% interval | 0.977 to 1.0 | 0.485 to 0.873 |
| Wrong fields on valid replies | buyer_name 3 | buyer_name 1, currency 2, supplier_name 2 |

The sets are different documents, so the book gives no interval for their difference and no unpaired comparison of rates.

So the rate did not move, and that says less than it seems. The checks flag no drift invoice, yet valid drift replies carry wrong fields (buyer_name 3), and so do dev's (buyer_name 1, currency 2, supplier_name 2). The checks test amounts only, so a wrong name or currency passes them on any layout.

**Working rule:** Do not read the failed-check rate as a drift alarm, because the checks test amounts only. Report invalid replies as their own count, and each set's rate with its counts.

## Limit untrusted files {#limit-untrusted-files}

An untrusted file is one from a source that a system doesn't control, such as an invoice sent by a supplier. It may be far larger or slower to read than expected, or made to cause harm, so a program should limit what it spends on reading it. This pipeline cannot vouch for the page count, size or reading time of a supplier's file. It can run to more pages than the pipeline should read, or to more bytes, or it can be slow to read, and the pipeline should reject such a file or stop reading it rather than spend its time on it. Docling takes three limits: a page count and a file size as arguments to `convert()`, and a document time limit as a pipeline option. This book sets all three in code, so a reader sees each limit in the example rather than having to know a library's default. [Chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/06-recover-layout-and-tables.md#pin-and-run-offline) already turned off Docling's remote services and its plugins, and these three limit what a file can cost.

Example `limits-refuse-oversize` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdf 7.4.2 · pypdfium2 5.16.1 · reportlab 5.2.0 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""Docling's own limits, set explicitly: an over-limit file is refused before parsing, a file past the timeout comes back
PARTIAL_SUCCESS, and a huge declared page passes with no limit hit."""
from lib import gate  # first: lib fixes the threads and seeds before Docling loads

import tempfile

from docling.exceptions import ConversionError
from pypdf import PdfReader

files = gate.planted_files(tempfile.mkdtemp())  # case ID: planted file; the paths are not printed
limits = dict(max_num_pages=gate.MAX_NUM_PAGES, max_file_size=gate.MAX_FILE_SIZE)
limited = gate.converter(gate.GENEROUS_TIMEOUT_SECONDS)  # the cases that must finish
short = gate.converter(gate.TIMEOUT_SECONDS)

print("max_num_pages:", gate.MAX_NUM_PAGES)
print("max_file_size:", gate.MAX_FILE_SIZE, "bytes")
print("document_timeout:", gate.TIMEOUT_SECONDS, "s")  # the only seconds printed: the setting itself
for case, path in files.items():
    # each label before its colon is unique, so the prose can bind a value to it
    print(f"pages in file, {case}: {len(PdfReader(path).pages)}")  # counted from the file, not the generator
    try:
        result = (short if case == "timeout" else limited).convert(path, **limits)
    except ConversionError as error:  # refused before parsing
        message = str(error)
        limits_hit = [name for name in ("max_num_pages", "max_file_size") if name in message]
        assert len(limits_hit) == 1, f"refused for a reason other than a limit: {message}"  # any other error fails here
        limit = limits_hit[0]
        print(f"outcome, {case}: refused with {type(error).__name__}, by {limit}")
        continue
    print(f"status, {case}: {result.status.name}")
    print(f"pages in document, {case}: {len(result.document.pages)}")
    if case == "timeout":  # the timeout is recorded as an error, and the result is returned
        assert any("timeout" in e.error_message for e in result.errors), "no timeout error was recorded"
    if case == "declared-large-page":
        assert result.status.name == "SUCCESS" and not result.errors, "a limit was hit on the declared page"
        print(f"declared page size, {case}: 3000 x 3000 pt")
        print(f"elements, {case}: {len(list(result.document.iterate_items()))}")
```

Output:

```text
max_num_pages: 5
max_file_size: 5000 bytes
document_timeout: 0.5 s
pages in file, pages-over-limit: 6
outcome, pages-over-limit: refused with ConversionError, by max_num_pages
pages in file, size-over-limit: 1
outcome, size-over-limit: refused with ConversionError, by max_file_size
pages in file, timeout: 5
status, timeout: PARTIAL_SUCCESS
pages in document, timeout: 5
pages in file, declared-large-page: 1
status, declared-large-page: SUCCESS
pages in document, declared-large-page: 1
declared page size, declared-large-page: 3000 x 3000 pt
elements, declared-large-page: 1
```

Planted test files, with no personal data in them, go through Docling with the limits set. These values are set so that each case fires; a pipeline sets its own from its documents. The output prints the three settings first, and then one outcome for each file. The file of 6 pages is rejected: refused with ConversionError, by max_num_pages. A one-page file that is over the size limit is rejected as well: refused with ConversionError, by max_file_size. Both rejections raise `ConversionError`, which the pipeline has to catch, and each outcome line names the limit that fired.

A time limit does not reject a file, and that is the case a pipeline most often misreads. The 5-page file reaches the time limit of 0.5 s, and its status is PARTIAL_SUCCESS. The result still lists 5 pages, with a timeout error recorded. The output does not show how many of those pages carry content, so the status is the check to rely on, not the page count. Two converters are built for this reason: the time limit is a pipeline option, so each converter has one budget. The timeout case gets the short budget, and the files that must finish get one far above it.

The last case shows what the limits leave open. A one-page file that declares a 3000 by 3000 pt page passes under the generous budget. Its status is SUCCESS, with 1 element. No limit fired on it, so the declared size of a page is not a limit this pipeline has.

The three limits do not cover every harm a file can do, and this book does not claim to cover the rest.

**Working rule:** Set all three limits in code, and check the status of every result before the pipeline uses its document. A partial result is neither a refusal nor a full read.

## Keep personal data out of logs {#keep-personal-data-out-of-logs}

A log line is a copy of what it records. A pipeline that writes an invoice's bank account into its log has made a second store of that value, with the log's own retention and its own readers. The fix is to mask the value before the line is written. Cleaning the logs afterwards leaves the copies that were already written.

This chapter masks every email address and every bank account in a log, because a sole trader's address and account identify a person, and an invoice does not say whether its supplier is one. The generated invoices hold fictional values of both kinds, so the example can use them without any real record. [Data Governance as Code](https://rollingedition.com/concepts/data-governance/personal-data) covers finding personal data in general.

Example `redact-before-logging` (Python 3.13.16 · docling-core 2.110.0 · docling-slim 2.159.2 · huggingface-hub 2.8.0 · matplotlib 3.11.2 · numpy 2.6.0 · pdfplumber 0.11.11 · pillow 13.0.0 · pydantic 2.14.4 · pypdfium2 5.16.1 · scipy 1.18.1 · torch 2.16.0+cpu), passing in Edition 2027.01.2:

```python
"""A log line is masked before it is written: a supplier's email and bank account are masked by field name, and the same two
values are masked where they repeat in the message text. The point rests on the redacted line, which holds neither value,
and on the three masking counts. The values come from a generated dev invoice, so they are fictional."""
import json
import re

from lib import upkeep  # lib first, for the shared data loader

doc, fields = upkeep.supplier_with_contacts()
PERSONAL_FIELDS = ("supplier.email", "supplier.bank_account")  # masked by name, whatever the value; organisation names stay
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")  # an address in free text
BANK = re.compile(r"\b[A-Z]{2}[:/~._#-]\d[\w:/~._#-]*\b")  # a bank string in free text, in the separators the generator uses


# A masked copy of one log record, and the counts of what was masked: by field name, emails in text, bank strings in text.
# Only text values are searched for patterns, so a number is never changed.
def redact(record):
    out, counts = {}, {"by field": 0, "email": 0, "bank": 0}
    for key, value in record.items():
        if key in PERSONAL_FIELDS and value:
            out[key] = "[MASKED]"
            counts["by field"] += 1
        elif isinstance(value, str):
            value, n_email = EMAIL.subn("[EMAIL]", value)  # the address pattern first, so the bank pattern never sees it
            value, n_bank = BANK.subn("[BANK]", value)
            counts["email"] += n_email
            counts["bank"] += n_bank
            out[key] = value
        else:
            out[key] = value
    return out, counts


record = {
    "event": "field-read",
    "document": doc["id"],
    "supplier.name": fields["supplier.name"],  # an organisation's name is not personal data, so it is not masked
    "supplier.email": fields["supplier.email"],
    "supplier.bank_account": fields["supplier.bank_account"],
    "message": f"Read supplier details: {fields['supplier.email']} and bank {fields['supplier.bank_account']}",
}
masked, counts = redact(record)
line = json.dumps(masked, sort_keys=True)

print("record fields:", len(record))
print("masked by field name:", counts["by field"])
print("emails masked in text:", counts["email"])
print("bank strings masked in text:", counts["bank"])
print("redacted line:", line)
assert fields["supplier.email"] not in line and fields["supplier.bank_account"] not in line, "a raw value reached the log"
upkeep.no_account_digits(line, fields["supplier.bank_account"])  # four or more digits of the account must not reach the line
```

Output:

```text
record fields: 6
masked by field name: 2
emails masked in text: 1
bank strings masked in text: 1
redacted line: {"document": "inv-dev-0000", "event": "field-read", "message": "Read supplier details: [EMAIL] and bank [BANK]", "supplier.bank_account": "[MASKED]", "supplier.email": "[MASKED]", "supplier.name": "Tanjung Lab Equipment"}
```

The example masks the email and the bank account by field name, and the same two kinds of value are masked wherever they repeat in the message's text, with one pattern for each. The record has 6 fields. Two are masked by field name. The message's text holds an address and a bank string, and the example masks 1 of the first and 1 of the second. The supplier's name stays in the line, because the generated suppliers are all companies. A sole trader's name is personal data. A check fails if either raw value, or four digits of the account, reaches the line.

The patterns fit the generator's formats and no others. The generated bank strings use several separators, so the bank pattern allows the seven separators the generator uses between its letters and digits. A compact or space-grouped IBAN passes it unmasked. A real bank format needs its own pattern and its own test on realistic values before anyone relies on it. The generator holds no person's name at all, so the example masks no name. A record that carries a person's name needs a field rule for that name, and this book does not have one to demonstrate.

**Working rule:** Mask a personal value before the log line is written: by field name where the field is known, and by pattern where the value appears in text. Let a test fail when any part of a raw value reaches the line.

## What keeps the pipeline right {#what-keeps-the-pipeline-right}

Each change that can move a field gets a check before the ledger reads the result: a model, an index, a parser pin, a new invoice layout, and an untrusted file. A check counts only once it has been shown to fail on a planted change, so a clean result means the check looked. The failed-check rate watches amounts, not layouts, and the sections above say what that leaves open. Each weakness in [chapter 1's list](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#what-the-rough-pipeline-gets-wrong) now has a chapter that answers it, and the ones that can drift have a check that targets them. The next step is to label a dev set from the documents you hold and run the field gate on it. For the gate's own rules, see [Evaluating LLM Applications](https://rollingedition.com/concepts/artificial-intelligence/paired-comparison); for personal data, see [Data Governance as Code](https://rollingedition.com/concepts/data-governance/personal-data).
