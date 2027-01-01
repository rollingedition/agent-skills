---
title: "Document Parsing and Extraction"
chapter: "Force the output into a valid schema"
chapter_id: force-a-valid-schema
book: document-parsing-and-extraction
edition: 2027.01.2
verified: 2027-01-01
edition_code: KA5Q-3D4V
canonical: https://rollingedition.com/document-parsing-and-extraction/force-a-valid-schema
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Force the output into a valid schema,” chapter 3 of Document Parsing and Extraction, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/force-a-valid-schema. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Force the output into a valid schema

A model asked for JSON can return a reply that no program can read, and then the finance desk gets no fields from that document at all. [Chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#replay-the-cut-off-reply) showed one such reply. The invoice has 42 line items, the model began writing each one in full, and the reply reached the 1024-token limit before the list closed, so no field could be read from it.

The obvious fix is a grammar built from the schema, which lets the model choose only tokens that fit the schema. That fix promises a reply that always parses. This chapter measures how far the promise holds. A free reply can fail in three ways: it can reach the token limit, it can fail to parse, or it can parse and break at least one rule. The sections below show which of these a grammar removes, which it leaves to a check, and what it changes on the documents where the two routes differ.

## A schema for receipts and invoices {#a-schema-for-receipts-and-invoices}

The question this chapter turns on is what a [grammar](#constrain-decoding-with-a-grammar) built from this schema forces a reply to write. Every key must appear. The keys that allow null may write `null`, and the rest must hold a value.

The schema is the one [chapter 1 introduced](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#ask-a-model-for-fields): a `Receipt` with 9 keys and an `Invoice` with 13 keys, each a Pydantic model. This chapter builds on [constrained decoding](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#ask-a-model-for-fields), which chapter 1 defined: the model may choose only tokens that keep the reply valid against a grammar. The grammar is built from the schema, so what the schema allows is what the grammar lets the model write.

## The JSON Schema that pydantic writes {#the-json-schema-pydantic-writes}

The grammar does not read Python classes. It reads the JSON Schema that pydantic writes from them, and pydantic documents that output as compliant with Draft 2020-12 of JSON Schema ([pydantic's JSON Schema page](https://pydantic.dev/docs/validation/latest/concepts/json_schema/)). The page describes pydantic's output in general, and the example runs pydantic 2.14.4. So what the example prints is what the grammar is built from, once the book has sorted the keys.

Example `schema-to-json-schema` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4), passing in Edition 2027.01.2:

```python
"""What pydantic writes for the book's receipt and invoice models, which is the schema the grammar is built from. The
points rest on three things: every key is listed as required, null is what makes a field optional, and the book sorts
the keys before it builds the grammar, while pydantic declares them in another order. The invoice's money fields come
after its line items in both orders, so the order of the keys is a choice the schema makes."""
from lib import receipts, schemas  # first: lib fixes the threads and seeds

from decimal import Decimal
import json

from pydantic import BaseModel


class DecimalProbe(BaseModel):
    """Why amounts are strings: a Decimal field's schema carries both a number and a string."""
    total: Decimal


for name, model in receipts.MODELS.items():
    schema = schemas.json_schema(model)
    props = schema["properties"]
    nullable = [k for k, v in props.items() if schemas.allows_null(v)]
    print(f"{name} fields: {len(props)}")
    print(f"{name} listed as required: {len(schema['required'])}")
    print(f"{name} allowing null: {len(nullable)}")
    print(f"{name} must hold a value: {len(receipts.required_fields(model))}")
    print(f"{name} enum fields: {', '.join(schemas.enum_fields(schema))}")
    # the book sorts the keys before the grammar is built (schemas.dumps), so the order below is the sort's, not pydantic's
    print(f"{name} key order after the book's sort: {', '.join(schemas.sorted_properties(model))}")

# no pattern or format keyword: llama-cpp-python mistranslates pattern and has not been tested with format
used = schemas.keywords_used(receipts.Receipt.model_json_schema(), {"pattern", "format"}) | \
    schemas.keywords_used(receipts.Invoice.model_json_schema(), {"pattern", "format"})
print("pattern or format keywords:", len(used))
assert not used

order = schemas.sorted_properties(receipts.Invoice)
# the keys the grammar writes after line_items: the invoice's money fields come among them, as the prose says
after = order[order.index("line_items") + 1:]
money_after = [k for k in after if k in ("subtotal", "tax", "total")]
print(f"invoice fields after line_items: {len(after)}")
print(f"money fields after line_items: {len(money_after)}")
print(f"money fields after line_items, names: {', '.join(money_after)}")
assert set(money_after) == {"subtotal", "tax", "total"}
# pydantic's declared order, before the book's sort: the money fields come after line_items there too
declared = list(receipts.Invoice.model_json_schema()["properties"])
declared_money_after = [k for k in declared[declared.index("line_items") + 1:] if k in ("subtotal", "tax", "total")]  # + 1: the fields after line_items, not line_items itself
print(f"money fields after line_items as pydantic declares them: {len(declared_money_after)}")
assert set(declared_money_after) == {"subtotal", "tax", "total"}

branches = [b["type"] for b in DecimalProbe.model_json_schema()["properties"]["total"]["anyOf"]]
print("Decimal field branches:", ", ".join(branches))
```

Output:

```text
receipt fields: 9
receipt listed as required: 9
receipt allowing null: 6
receipt must hold a value: 3
receipt enum fields: currency
receipt key order after the book's sort: cash_paid, change, currency, discount, line_items, service_charge, subtotal, tax, total
invoice fields: 13
invoice listed as required: 13
invoice allowing null: 4
invoice must hold a value: 9
invoice enum fields: currency
invoice key order after the book's sort: buyer_name, currency, due_date, invoice_date, invoice_number, line_items, purchase_order, subtotal, supplier_bank_account, supplier_email, supplier_name, tax, total
pattern or format keywords: 0
invoice fields after line_items: 7
money fields after line_items: 3
money fields after line_items, names: subtotal, tax, total
money fields after line_items as pydantic declares them: 3
Decimal field branches: number, string
```

Pydantic lists every key as required, because no field has a default, and a field with a default would drop out of that list. So the required list cannot tell the optional keys apart, and null can. 6 of the receipt's keys allow null, and 4 of the invoice's do. The rest must hold a value: 3 of the receipt's and 9 of the invoice's.

Currency is the only enum, which pydantic writes as a list of allowed values. The schema has no `pattern` or `format` keyword, and the reason lies in the runtime, not the schema. In llama-cpp-python 0.3.38, the converter turns a `pattern` into a rule that does not match an amount such as `138.195`, and its `format: date` rule checks the month and the day range but not the days in each month. The two translations are `_visit_pattern` and `STRING_FORMAT_RULES` in the package's `llama_grammar.py`, and a probe on the pinned version confirmed the mismatch. The [book's validators](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#ask-a-model-for-fields) check those shapes instead.

Amounts are strings, as [chapter 1 sets them](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#ask-a-model-for-fields), because a `Decimal` field has a different schema. It has two branches, a number and a string, so a reply could write its amount as a JSON number. A number would lose the amount as printed before the normalizer reads it. Printed in the schema example, the two branches come from a one-field model built to show the difference.

The grammar takes its key order from the schema, and the book sorts that order. `schemas.dumps` writes the schema with its keys sorted before the grammar is built, and the converter keeps the order it is given. The sorted order puts `line_items` before the invoice's money fields: 3 of the 7 keys after `line_items` are `subtotal`, `tax` and `total`. Pydantic declares its fields in another order, and it too puts those three after `line_items` (3 of them). So the position of the totals comes from the schema, not from the grammar. The reader can change it. Declaring `subtotal`, `tax` and `total` before `line_items`, or passing the converter a property order, would put the totals ahead of the items, so a reply cut off inside the items would still hold them. That is advice, not a measurement: this book has no recording of that schema. The [last section](#what-a-constraint-cannot-fix) returns to what the order costs.

## Count free output failures {#count-free-output-failures}

Chapter 1's free route is a prompt that describes the schema in words and asks for JSON, with nothing to constrain the reply. The 4B model's free recording holds 100 replies, one for each of the [dev](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#what-this-chapter-decided) documents, and this chapter runs on all of them. Chapter 1 scored 30 of those documents. The [recordings](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#ask-a-model-for-fields) keep every reply, including the ones that reached the limit, so each failure can be counted.

The 0.6B model is Qwen3-0.6B, a smaller model from the same family. We run its GGUF file, `Qwen3-0.6B-Q8_0`, from the Qwen/Qwen3-0.6B-GGUF repository at revision 23749fef (Apache-2.0), on llama-cpp-python, with thinking turned off by a `/no_think` line. It is here for one reason. It is the one model in this chapter whose free replies fail to parse, so a grammar's parse guarantee matters most for it. It also has a constrained recording, on the same 100 documents, so the guarantee is tested where it should count most.

Example `free-output-failures` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Why free replies fail, by cause and class, for every text model with recorded replies. The 0.6B model opens each
reply with a think block, so its replies are stripped before parsing; the counts before and after show that the strip
is the only change. Cut-off replies are counted first, then parse failures, then rule breaks by the first field pydantic
reports. One broken 4B reply is printed in full, with the field it breaks and pydantic's message."""
from lib import decoding  # first: lib fixes the threads and seeds

docs = decoding.dev_docs()
for name in ("text-4b-free", "text-06b-free"):
    r = decoding.free_failures(docs, name)
    print(f"{name} replies: {r['replies']}")
    print(f"{name} with a think block: {r['think']}")  # the replies that differ once the think block is stripped
    print(f"{name} with a non-empty think block: {r['think_body']}")
    print(f"{name} read as JSON before stripping: {r['json_before']}")
    print(f"{name} read as JSON after stripping: {r['json_after']}")
    print(f"{name} valid: {r['valid']}")
    print(f"{name}, reached the token limit: {r['limit']}")
    print(f"{name}, cut off at the token limit but valid: {r['complete']}")
    print(f"{name}, cut off at the token limit but valid, IDs: {', '.join(r['whole']) or 'none'}")
    print(f"{name}, failed by cut-off: {r['cut_off']}")
    print(f"{name}, failed as not valid JSON: {r['not_json']}")
    print(f"{name}, failed on a rule: {r['rule']}")
    print(f"{name}, failed on a rule, on more than one field: {r['multi']}")
    for (cause, group), n in r["causes"]:
        print(f"{name}, {cause}, {group}: {n}")

# one broken reply, in full: the first 4B receipt whose first pydantic error is on discount
found = decoding.first_broken_reply(docs, "text-4b-free")  # None when no reply has that error
if found:
    print(f"broken reply, text-4b-free, {found[0]}, reply line: {found[1]}")
    print(f"broken reply, text-4b-free, {found[0]}, pydantic: {found[2]}")
```

Output:

```text
text-4b-free replies: 100
text-4b-free with a think block: 0
text-4b-free with a non-empty think block: 0
text-4b-free read as JSON before stripping: 82
text-4b-free read as JSON after stripping: 82
text-4b-free valid: 64
text-4b-free, reached the token limit: 18
text-4b-free, cut off at the token limit but valid: 0
text-4b-free, cut off at the token limit but valid, IDs: none
text-4b-free, failed by cut-off: 18
text-4b-free, failed as not valid JSON: 0
text-4b-free, failed on a rule: 18
text-4b-free, failed on a rule, on more than one field: 3
text-4b-free, cut off at the token limit, invoices: 18
text-4b-free, rule broken on cash_paid, receipts: 2
text-4b-free, rule broken on discount, receipts: 6
text-4b-free, rule broken on line_items, invoices: 2
text-4b-free, rule broken on service_charge, receipts: 2
text-4b-free, rule broken on tax, invoices: 1
text-4b-free, rule broken on tax, receipts: 2
text-4b-free, rule broken on total, receipts: 3
text-06b-free replies: 100
text-06b-free with a think block: 100
text-06b-free with a non-empty think block: 0
text-06b-free read as JSON before stripping: 0
text-06b-free read as JSON after stripping: 81
text-06b-free valid: 45
text-06b-free, reached the token limit: 16
text-06b-free, cut off at the token limit but valid: 1
text-06b-free, cut off at the token limit but valid, IDs: inv-dev-0005
text-06b-free, failed by cut-off: 15
text-06b-free, failed as not valid JSON: 4
text-06b-free, failed on a rule: 36
text-06b-free, failed on a rule, on more than one field: 26
text-06b-free, cut off at the token limit, invoices: 15
text-06b-free, not valid JSON, receipts: 4
text-06b-free, rule broken on cash_paid, receipts: 1
text-06b-free, rule broken on discount, receipts: 11
text-06b-free, rule broken on invoice_date, invoices: 19
text-06b-free, rule broken on line_items, invoices: 4
text-06b-free, rule broken on subtotal, receipts: 1
broken reply, text-4b-free, rcp-dev-0002, reply line: "discount": "50%",
broken reply, text-4b-free, rcp-dev-0002, pydantic: Value error, not an amount as printed: '50%'
```

Count the think block first, because it is a failure of its own. A think block is the `<think>…</think>` span in which Qwen3 writes its reasoning before its answer. The `/no_think` line is meant to turn that reasoning off, but the 0.6B model's replies still open with a block: all 100 of them do. None of those blocks holds any text, since 0 are non-empty, so the strip removes only the tags. Before the block is stripped, 0 of its replies parse. With a one-line strip that removes the block, 81 parse. The 4B model writes no block, 0 of its replies, so its replies need no strip.

The 4B model's free replies fail in two ways, and they are about as common as each other. 18 broke at least one rule, and 6 of them broke it on `discount` in receipts. 18 reached the token limit before their JSON closed, all of them invoices. 64 replies are valid.

A rule break is simple to state. The discount must be a money string, as the document prints it, and a percentage is not one. Here is one reply from the 4B free recording, cut to the line that breaks the rule, for `rcp-dev-0002`, a receipt:

```
"discount": "50%",
```

pydantic's message is `Value error, not an amount as printed: '50%'`. The message comes from the book's amount validator, which accepts a string only when it parses as money in the document's currency. The shape is right, since `discount` is a string, and a grammar that says "string" lets this reply through. Only a check on the value catches it.

Each rule break is counted under the first field that pydantic reports, and that undercounts the breaks. 3 of the 4B model's rule breaks touch a second field, and 26 of the 0.6B model's do.

The 0.6B model fails more often, and by breaking a rule most often. Its rule breaks most often fall on `invoice_date`, in 19 invoices. 15 replies reached the token limit before their JSON closed, all of them invoices, and 4 receipts do not parse. One more reply reached the limit, inv-dev-0005, but its JSON closed in time and it passes the schema, so it counts as valid.

## Constrain decoding with a grammar {#constrain-decoding-with-a-grammar}

A grammar, for a language model's output, is a set of rules for which tokens may come next, used to force a reply into a format such as valid JSON. It controls the form of the answer, not whether the answer is right. At each step the decoder keeps only the tokens that the grammar allows next, and the model chooses among those. Geng and colleagues describe this as pruning the model's next-token distribution to the tokens that an incremental parser allows ([Geng et al., 2023](https://arxiv.org/abs/2305.13971)). Their paper, published at EMNLP 2023, tested three tasks: information extraction, entity disambiguation and constituency parsing. None of them is about receipts or invoices, so the book measures the effect on its own documents.

The constrained recording builds its grammar from the sorted schema of the previous section, with llama-cpp-python's `LlamaGrammar.from_json_schema`. It shares its prompts with the free recording, and it decodes at the same settings and the same token limit. The 0.6B model has a constrained recording at the same settings, compared at the end of the chapter.

Example `constrained-against-free` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Constrained decoding against free decoding on the dev documents that both 4B recordings hold, with the same model,
prompts and OCR text. The point rests on the paired difference in the share of valid replies, with its 95% percentile
bootstrap interval over documents, and on the six documents where the two routes differ, printed one by one with the
first error each route makes. The cut-off constrained replies stop inside line_items and never reach the money fields."""
from lib import SEED, decoding, recorded, stats  # first: lib fixes the threads and seeds

docs = decoding.dev_docs()
free = recorded.replies("text-4b-free")
constrained = recorded.replies("text-4b-constrained")
shared, fv, cv = decoding.paired(docs, free, constrained)  # all 100 dev documents, which both recordings hold
pairs = list(zip(fv, cv))
diffs = [c - f for f, c in pairs]  # one difference per document, constrained minus free
mean, low, high = stats.bootstrap_interval(diffs)  # 95% percentile interval, 2,000 resamples of the documents
for label, value in [
    ("replies in the free recording:", len(free)),
    ("replies in the constrained recording:", len(constrained)),
    ("documents both recordings hold:", len(shared)),
    ("valid replies, free, on those documents:", sum(fv)),
    ("valid replies, constrained, on those documents:", sum(cv)),
    ("documents where both routes are valid:", sum(f and c for f, c in pairs)),
    ("documents where both routes are invalid:", sum(not f and not c for f, c in pairs)),
    ("bootstrap seed:", SEED),
    ("paired difference in the valid share, constrained minus free:", f"{mean:.3f}"),
    ("95% interval low:", f"{low:.3f}"),
    ("95% interval high:", f"{high:.3f}"),
    ("established difference:", "yes" if low > 0 or high < 0 else "no"),  # the interval must exclude zero
]:
    print(label, value)

# the six documents where the routes differ, and the first error each route makes on them
discordant = decoding.discordant(docs, free, constrained, shared, pairs)
print("discordant documents:", len(discordant))
print("discordant documents valid only under the grammar:", sum(c for f, c in pairs if f != c))
print("discordant documents valid only free:", sum(f for f, c in pairs if f != c))
for d, free_text, constrained_text in discordant:
    print(f"discordant, {d}, free: {free_text}; constrained: {constrained_text}")
print("free replies with a type error, string_type:", decoding.string_type_count(docs, free, shared))
print("constrained replies with a type error, string_type:", decoding.string_type_count(docs, constrained, shared))

# the first 4B receipt whose free reply breaks a rule on discount, with the grammar route's reply for it
found = decoding.first_discount(docs, free, constrained)  # None when no receipt has that error
if found:
    print(f"same document, text-4b-constrained, {found[0]}, reply line: {found[1]}")
    print(f"same document, text-4b-constrained, {found[0]}, pydantic: {found[2]}")

# the grammar route's counts, then the 0.6B pairing, in the order the chapter quotes them
for label, value in decoding.grammar_rows(docs, free, constrained, shared) + decoding.small_rows(docs):
    print(label, value)
```

Output:

```text
replies in the free recording: 100
replies in the constrained recording: 100
documents both recordings hold: 100
valid replies, free, on those documents: 64
valid replies, constrained, on those documents: 66
documents where both routes are valid: 62
documents where both routes are invalid: 32
bootstrap seed: 0
paired difference in the valid share, constrained minus free: 0.020
95% interval low: -0.030
95% interval high: 0.070
established difference: no
discordant documents: 6
discordant documents valid only under the grammar: 4
discordant documents valid only free: 2
discordant, inv-dev-0016, free: rule broken on line_items (Value error, not an amount as printed: '1399.500'); constrained: valid
discordant, inv-dev-0019, free: valid; constrained: rule broken on line_items (Value error, not an amount as printed: '5 133.500')
discordant, inv-dev-0046, free: rule broken on tax (Input should be a valid string); constrained: valid
discordant, rcp-dev-0020, free: valid; constrained: rule broken on discount (Value error, not an amount as printed: 'PB1 10% 1,500')
discordant, rcp-dev-0021, free: rule broken on discount (Value error, not an amount as printed: '15% -Rp34,363'); constrained: valid
discordant, rcp-dev-0022, free: rule broken on service_charge (Value error, not an amount as printed: 'PB1 28,000'); constrained: valid
free replies with a type error, string_type: 1
constrained replies with a type error, string_type: 0
same document, text-4b-constrained, rcp-dev-0002, reply line: "discount": "50%"
same document, text-4b-constrained, rcp-dev-0002, pydantic: Value error, not an amount as printed: '50%'
valid replies, constrained, on all its documents: 66
constrained replies read as JSON: 82
parsing replies are the replies that stopped: yes
constrained replies that stopped: 82
stopped constrained replies in grammar key order: 82
constrained replies that stopped and broke a rule: 16
constrained, rule broken on cash_paid, receipts: 1
constrained, rule broken on discount, receipts: 8
constrained, rule broken on line_items, invoices: 2
constrained, rule broken on tax, receipts: 2
constrained, rule broken on total, receipts: 3
constrained replies cut off at the token limit: 18
cut-off constrained replies that are invoices: 18
cut-off constrained replies whose last key is line_items: 18
cut-off constrained replies that reach subtotal, tax or total: 0
0.6B, documents both recordings hold: 100
0.6B, free replies read as JSON after stripping: 81
0.6B, constrained replies read as JSON: 82
0.6B, constrained replies cut off at the token limit: 18
0.6B, valid replies, free after stripping: 45
0.6B, valid replies, constrained: 48
0.6B, paired difference in the valid share, constrained minus free: 0.030
0.6B, 95% interval low: -0.060
0.6B, 95% interval high: 0.120
0.6B, established difference: no
```

The pairing uses the 100 dev documents that the two routes share, with the same text, from the same text reader, on each. On the 100 documents, the grammar makes no difference that the data can establish: 64 replies are valid without it and 66 with it, and the interval for the difference runs from -0.030 to 0.070, so it includes zero.

That comparison is made document by document. A paired difference is the gap between two systems' scores, or two versions' of one system, on the same item, usually averaged over all the items. Because both versions face the same items, differences in how hard the items are cancel out. Here the items are documents: each one gives one difference, constrained minus free, in whether its reply is valid, and we take the mean of those differences. On these documents that mean is 0.020. Its interval is a 95% percentile bootstrap over the documents, with 2,000 resamples drawn from a generator seeded with 0, and a difference is established only when the interval excludes zero. The idea of an interval over documents is the one [chapter 2 introduces](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#intervals-over-documents), and [chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/06-recover-layout-and-tables.md#table-structure) applies the same rule to its paired comparison of table structure.

The difference rests on the documents where the routes disagree. Most land the same way: both routes are valid on 62 documents, and both are invalid on 32. The other 6 differ. Four are valid only under the grammar, and two only on the free route. Printed one by one, these are the first errors the two routes make on the six.

One of the six is a type that the grammar fixed. On `inv-dev-0046`, the free reply writes `tax` in a form that pydantic reports as `Input should be a valid string`, and the grammar's reply is valid. The grammar cannot write that error at all: the free route has 1 reply with a string-type error across these documents, and the constrained route has 0.

The other five differ in amounts. Each one fails on a string that the validator does not read as money, such as `1399.500` on `inv-dev-0016` or `PB1 10% 1,500` on `rcp-dev-0020`. The grammar checks no amount, so those errors come from two decodes that disagree, not from the grammar. Three of the flips go one way and two go the other. We read them as noise from a different decode, not as a gain. The paired difference of 0.020 is the net of four documents one way and two the other.

The grammar does not repair the discount break above either. On `rcp-dev-0002` the constrained reply writes the same `"discount": "50%"`, and pydantic gives the same message.

On the 4B documents, the free route already parsed every reply that stopped: 0 of its replies failed to parse. So the grammar's guarantee covered a failure that did not occur here, and the measured change is the paired difference and nothing else. What the grammar does guarantee is wider than parsing. A reply that stops parses, has every key, has the right types, and uses only the values of `currency`'s enum. It checks no amount. Here, "valid against the grammar" names what the grammar guarantees, and "valid" alone means that the reply passes the validators.

As on the free route, every constrained reply that stopped also parses, and each lists its keys in the order the schema gave the grammar. A check in the script confirms that the replies that parse are the replies that stopped, document for document. 82 constrained replies parse, and 82 of the 82 that stopped list their keys in the grammar's order.

## Validate and retry with Instructor {#validate-and-retry-with-instructor}

Instructor is a Python library, version 1.18.0, released under the MIT license. It wraps a model call with a Pydantic model: it sends the schema with the request and validates the reply. When a reply fails, Instructor can run a retry loop. A retry loop is code that repeats a failed request until it succeeds or a set limit is reached. With a language model, it can send the invalid reply back with the error message, so that the model can correct it. Here the error message is pydantic's, a request succeeds when its reply validates, and the caller sets the limit. Each repair is one more request, so the retry loop trades requests for valid replies.

The recording runs Instructor in TOOLS mode against the llama.cpp server, because that is the only Instructor mode that worked at this version against that server. Its receipts are the first dev receipts, read from the same [OCR](#detect-rotate-recognize) text as chapter 1. The example prints each receipt's attempts, the finish reason and error of each attempt, and the forced retry that follows.

Example `instructor-retries` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Instructor's retry loop on the recorded HTTP exchanges: the attempts each receipt takes, the finish reason and error of
each attempt, and the forced-truncation retry, where the first reply is cut off at 24 tokens and Instructor asks again
with the validation message. Every final result is scored against the truth with chapter 2's field scores."""
from lib import SEED, decoding  # first: lib fixes the threads and seeds

LIMIT = 160  # characters of Instructor's retry message the chapter quotes
docs = decoding.dev_docs()
rows = decoding.instructor_rows()
for row in rows:
    exchanges = row["exchanges"]
    print(f"{row['doc_id']} {row['route']}: attempts {row['attempts']}, requests {len(exchanges)}")
    for number, exchange in enumerate(exchanges, 1):
        finish = decoding.choice(exchange)["finish_reason"]
        print(f"  attempt {number}: finish {finish}, {decoding.outcome(row, number)}")

# the forced retry: its first request is capped at 24 tokens, so the reply stops inside its arguments
forced = decoding.forced_row(rows)
first = forced["exchanges"][0]
message = " ".join(decoding.retry_message(forced["exchanges"][1]).split())  # the retry message on one line
print("forced first reply, finish reason:", decoding.choice(first)["finish_reason"])
print("forced first reply, completion tokens:", first["response"]["usage"]["completion_tokens"])
print("forced first reply, arguments characters:", len(decoding.arguments(first)))
print("forced retry message limit, characters:", LIMIT)
print("forced retry message:", message[:LIMIT])
print("forced second attempt validated:", "yes" if forced["error"] is None else "no")

ids = sorted({row["doc_id"] for row in rows})
print("requests across the 5 rows:", sum(len(row["exchanges"]) for row in rows))
print("attempts across the 5 rows:", sum(row["attempts"] for row in rows))
print("distinct receipts:", len(ids))
print("receipts that needed a retry:", sum(row["attempts"] > 1 for row in decoding.main_rows(rows)))

# the grammar route on the same receipts: one reply per receipt, recorded with the library, on the same OCR text
same, valid = decoding.grammar_route(docs, rows, ids)
print("same OCR text on the grammar route:", "yes" if same else "no")
print("grammar route, valid replies on the same receipts:", valid)
print("grammar route, requests on the same receipts:", len(ids))

# final results scored against the truth, field by field, with chapter 2's metrics
final = [decoding.score_final(docs, row) for row in rows]
for row, (ok, right, total) in zip(rows, final):
    print(f"final result, {row['doc_id']} {row['route']}: valid {ok}, right fields {right} of {total}")
print("final results valid:", sum(ok for ok, _, _ in final))
print("final results:", len(rows))
print("final fields right:", sum(right for _, right, _ in final))
print("final fields:", sum(total for _, _, total in final))
print(f"scoring seed: {SEED}")
```

Output:

```text
rcp-dev-0000 instructor-tools: attempts 1, requests 1
  attempt 1: finish tool_calls, validated
rcp-dev-0001 instructor-tools: attempts 1, requests 1
  attempt 1: finish tool_calls, validated
rcp-dev-0002 instructor-tools: attempts 2, requests 2
  attempt 1: finish tool_calls, error value_error, value_error
  attempt 2: finish tool_calls, validated
rcp-dev-0003 instructor-tools: attempts 2, requests 2
  attempt 1: finish tool_calls, error value_error
  attempt 2: finish tool_calls, validated
rcp-dev-0000 instructor-tools-forced-truncation: attempts 2, requests 2
  attempt 1: finish tool_calls, error json_invalid
  attempt 2: finish tool_calls, validated
forced first reply, finish reason: tool_calls
forced first reply, completion tokens: 24
forced first reply, arguments characters: 80
forced retry message limit, characters: 160
forced retry message: Validation Error found: 1 validation error for Receipt Invalid JSON: EOF while parsing a value at line 1 column 80 [type=json_invalid, input_value='{"currency":
forced second attempt validated: yes
requests across the 5 rows: 8
attempts across the 5 rows: 8
distinct receipts: 4
receipts that needed a retry: 2
same OCR text on the grammar route: yes
grammar route, valid replies on the same receipts: 2
grammar route, requests on the same receipts: 4
final result, rcp-dev-0000 instructor-tools: valid True, right fields 8 of 9
final result, rcp-dev-0001 instructor-tools: valid True, right fields 8 of 9
final result, rcp-dev-0002 instructor-tools: valid True, right fields 8 of 9
final result, rcp-dev-0003 instructor-tools: valid True, right fields 8 of 9
final result, rcp-dev-0000 instructor-tools-forced-truncation: valid True, right fields 8 of 9
final results valid: 5
final results: 5
final fields right: 40
final fields: 45
scoring seed: 0
```

The recorded rows take 8 requests, one for each attempt. Two of the 4 receipts needed a retry, and both first replies broke the same rule as chapter 1's free route: each wrote its discount as a percentage, `50%` on `rcp-dev-0002` and `70%` on `rcp-dev-0003`. Pydantic rejected both with `not an amount as printed`, and the second attempt validated in each case.

To test a retry on a reply that cannot parse, the example caps the first request on `rcp-dev-0000` at 24 tokens. The reply stops inside its arguments after 80 characters and is not valid JSON. The server reports that reply's finish reason as `tool_calls`, not as a length limit. On this route, then, the finish-reason check in this chapter's working rule would not have seen the cut-off, and the parse error did. The message Instructor adds, trimmed to 160 characters, starts with `Validation Error found` and carries the JSON parser's error. The second attempt validated.

The grammar route is the constrained recording, which uses the library path rather than the server, on the same receipts and the same OCR text. It gives 2 valid replies out of 4, one request each, and the two invalid ones are the discount breaks shown above. A grammar guarantees that a reply parses and has the right shape. It checks no value, so `50%` passes the grammar and fails the validator. The retry loop repairs that kind of break, at the cost of a second request.

The two routes therefore do different jobs. The grammar stops a reply that cannot be read, and leaves a value break to a check. The retry loop repairs a value break that a check has caught, and it cannot prevent the reply from failing in the first place.

These 4 receipts establish nothing about how often either route fails. With one run each and no interval, the counts above are not a rate. The final results all validate, and they score 40 of 45 fields right against the truth with chapter 2's field scores. That scores the final results, not either route's failure rate. This section does not measure time.

**Working rule:** Use a retry loop for a reply that parses and breaks a rule, and count its requests beside the valid share it buys. A grammar still removes replies that cannot be read, so keep it where the runtime offers one. Where the runtime reports no cut-off in its finish reason, the validator's parse error is the check, and the token limit must be high enough that a reply is not cut off to begin with.

## What a constraint cannot fix {#what-a-constraint-cannot-fix}

A grammar does not stop a reply at the token limit. The constrained route has 18 cut-off replies. All 18 are invoices that stop inside `line_items`, and none reaches the totals: 0 of them reach `subtotal`, `tax` or `total`. The order from the schema explains it, as the [JSON Schema section](#the-json-schema-pydantic-writes) shows. The money fields come after `line_items`, so a reply that runs out inside the items cannot have written the totals. The [replay in chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#replay-the-cut-off-reply) stopped in the same place.

The book does not raise the limit to fix this. Every route uses the same 1024 tokens, so the routes compare on equal terms. A grammar cannot supply the closing brackets that the limit withholds.

A grammar also leaves values to the validators. Of the 82 replies that stopped, 16 still break a rule, 8 of them on `discount` in receipts, the failure shown above.

Example `required-field-invented` (Python 3.13.16 · numpy 2.6.0 · pydantic 2.14.4), passing in Edition 2027.01.2:

```python
"""Fields the reply fills where the truth says the document has no value, counted apart for required and optional fields,
on the free 4B route and on the constrained 4B route. The point rests on the two counts of invented values: a required
field must hold a value, so the model fills it, while an optional field can stay null. Only the replies that parse as
JSON have fields to count, so the cut-off replies are left out of both routes."""
from lib import cases, receipts, recorded  # first: lib fixes the threads and seeds

import json

docs = {d["id"]: d for d in cases.load_receipts("dev") + cases.load_invoices("dev")}

for route in ("text-4b-free", "text-4b-constrained"):
    path = recorded.RECORDED / route / "replies.jsonl"  # every row the recording holds, not a chosen subset
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    print(f"{route} replies recorded: {len(rows)}")
    read = []
    for row in rows:
        try:
            read.append((docs[row["doc_id"]], json.loads(row["reply"])))
        except json.JSONDecodeError:  # a cut-off or otherwise broken reply: no fields to count
            pass
    print(f"{route} replies read as JSON: {len(read)}")

    absent = {"required": 0, "optional": 0}  # (document, field) pairs where the truth has no value
    invented = {"required": [], "optional": []}  # the same pairs where the reply fills the field anyway
    for doc, reply in read:
        model = receipts.Receipt if doc["id"].startswith("rcp-") else receipts.Invoice
        truth = cases.truth_fields(doc)
        required = set(receipts.required_fields(model))
        for field in model.model_fields:
            if field == "line_items" or truth[field] is not None:  # line items are scored elsewhere
                continue
            kind = "required" if field in required else "optional"
            absent[kind] += 1
            if reply.get(field) is not None:
                invented[kind].append(f"{doc['id']}.{field}")

    for kind in ("required", "optional"):
        print(f"{route}, {kind} fields the truth says absent: {absent[kind]}")
        print(f"{route}, {kind} fields the reply fills anyway: {len(invented[kind])}")
        print(f"{route}, {kind} fields filled, IDs: {', '.join(sorted(invented[kind])) or 'none'}")
```

Output:

```text
text-4b-free replies recorded: 100
text-4b-free replies read as JSON: 82
text-4b-free, required fields the truth says absent: 1
text-4b-free, required fields the reply fills anyway: 1
text-4b-free, required fields filled, IDs: rcp-dev-0029.total
text-4b-free, optional fields the truth says absent: 142
text-4b-free, optional fields the reply fills anyway: 17
text-4b-free, optional fields filled, IDs: rcp-dev-0001.subtotal, rcp-dev-0002.discount, rcp-dev-0003.discount, rcp-dev-0008.discount, rcp-dev-0011.cash_paid, rcp-dev-0011.discount, rcp-dev-0012.subtotal, rcp-dev-0014.cash_paid, rcp-dev-0018.subtotal, rcp-dev-0021.discount, rcp-dev-0022.service_charge, rcp-dev-0023.change, rcp-dev-0024.subtotal, rcp-dev-0028.subtotal, rcp-dev-0031.subtotal, rcp-dev-0036.discount, rcp-dev-0043.subtotal
text-4b-constrained replies recorded: 100
text-4b-constrained replies read as JSON: 82
text-4b-constrained, required fields the truth says absent: 1
text-4b-constrained, required fields the reply fills anyway: 1
text-4b-constrained, required fields filled, IDs: rcp-dev-0029.total
text-4b-constrained, optional fields the truth says absent: 142
text-4b-constrained, optional fields the reply fills anyway: 24
text-4b-constrained, optional fields filled, IDs: inv-dev-0046.due_date, rcp-dev-0000.subtotal, rcp-dev-0001.subtotal, rcp-dev-0002.discount, rcp-dev-0003.discount, rcp-dev-0008.discount, rcp-dev-0009.subtotal, rcp-dev-0010.subtotal, rcp-dev-0011.cash_paid, rcp-dev-0011.discount, rcp-dev-0012.cash_paid, rcp-dev-0012.subtotal, rcp-dev-0014.cash_paid, rcp-dev-0018.subtotal, rcp-dev-0020.discount, rcp-dev-0021.cash_paid, rcp-dev-0021.discount, rcp-dev-0024.subtotal, rcp-dev-0025.cash_paid, rcp-dev-0025.change, rcp-dev-0028.subtotal, rcp-dev-0031.subtotal, rcp-dev-0035.discount, rcp-dev-0036.discount
```

The grammar also changes how many keys a reply fills, because it makes the reply write every key. We counted the invented keys on both routes. On the 4B documents, the reply fills 24 optional keys that the truth leaves empty under the grammar, against 17 on the free route. Both routes fill the same 1 required key: `total` on `rcp-dev-0029`, the only dev receipt with no total. The schema forces a value there, and both replies write one. That is one document, not a rate. The discount breaks go from 6 on the free route to 8 under the grammar, and these counts do not say why. A required key whose value the document lacks has to be filled, with or without a grammar. Only a [check against the page](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#find-each-value-on-the-page) can catch that, and the validators in this chapter do not make that comparison. An optional field can be left null, and [chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#not-found-is-an-answer) treats that null as an answer: the page has no such value.

**Working rule:** Keep the grammar where the runtime offers one, because it removes replies that cannot parse and replies with a wrong type. Do not count on it for completeness or for values. Check `finish_reason` before reading any reply, and also try to parse it, because in TOOLS mode a cut-off reply reported `tool_calls`, not `length`. Count the cut-off replies apart from the rule breaks, and run the schema's validators on every reply, whatever decoding produced it. Where the runtime offers no grammar, the checks stay the same, and a reply that cannot be read counts as a failure. Even for a model whose free replies fail to parse, such as the 0.6B model here, stripping the think block recovers about as much as the grammar does. The grammar's speed is not measured in this chapter.

## What this chapter decided {#what-the-chapter-decided}

Later chapters take five of this chapter's choices as settled, and they are set out here.

- A reply is read only after its `finish_reason` is checked and it parses, because a reply at the token limit can look like a broken one, and in TOOLS mode the finish reason alone missed a cut-off.
- Cut-off replies are counted apart from parse failures and rule breaks, since a grammar does not fix them.
- Every route uses the same token limit, so the routes compare on equal terms.
- The key order is the schema's. The book sorts it, and a reader who wants the totals to survive a cut-off reply can declare them before the items. That is untested here.
- Every reply goes through the validators, whatever decoding produced it.

What the chapter learned is narrower than the grammar's promise. On the 4B documents the free route already parsed every reply that stopped, so the grammar's parse guarantee changed nothing there, and it removed one type error. The 0.6B model is where the guarantee should count, and it barely moves the count there either. Its grammar replies are cut off at the token limit as often as the free ones, so with the think block stripped the two routes parse about as many replies. The grammar gives 48 valid replies against 45 free, with an interval from -0.060 to 0.120 on the paired difference, so no gain is established for the smaller model either.
