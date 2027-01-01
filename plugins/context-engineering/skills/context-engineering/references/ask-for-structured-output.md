---
title: "Context Engineering"
chapter: "Ask for structured output and count what it costs"
chapter_id: ask-for-structured-output
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/ask-for-structured-output
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Ask for structured output and count what it costs,” chapter 8 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/ask-for-structured-output. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Ask for structured output and count what it costs

A program can use only an answer it can parse, so you can ask a model for its answer in a form a program can read, count how often each form comes back unreadable, and count what the form costs in tokens. You'll compare four output formats on the same items, keep validity apart from accuracy, see what a reasoning field does to the form of a reply, and count how many unreadable replies one retry repairs.

The travel assistant's answer doesn't stay in the chat window. The railway's code reads it. A scorer takes the value and compares it with the gold answer, and a program that stores a fare takes one field out of the reply. [Chapter 1](#where-the-first-version-breaks) showed how that goes wrong. The small model in chapter 1 sometimes opened a reply with a clause's header, its ID, version and date, where only the value belonged. The scorer marked those replies wrong.

So this chapter fixes the answer's form, and measures each form's validity and its cost. Validity, for structured output from a language model, is how often its replies can be parsed and have the format that was asked for, such as JSON with the right fields. It says nothing about whether the content is right. The cost is the schema the model reads on every call and the tokens each reply takes. Accuracy is a separate question, because a reply can parse and still be wrong, and the chapter keeps it apart from both.

## Four output formats {#four-output-formats}

The four forms differ in what the prompt requires and in what the decoder allows. In free text, the reply is one line that holds the answer. In JSON with the schema in the prompt, the reply is one object whose only key is `answer`, and the schema is printed in the prompt so the model can follow it. The grammar form requires the same object and also constrains decoding: llama.cpp takes a GBNF string and lets the model pick only tokens that keep the reply inside the object's shape. [Chapter 6](#masking-or-removing-a-tool) introduces grammars; here one constrains a whole reply. The XML-style form wraps the answer in `<answer>` and `</answer>`. It is the form that DSPy's implicit default adapter writes, at version 3.5.1, the [adapter](#adapters-and-library-updates) used when none is configured; the adapter's source, at the pinned version, shows it. Chapter 10 introduces DSPy.

Every form runs on the same 20 answerable dev policy items, the same in every arm. Every arm states the same answer form: the answer alone, in the form the question calls for, a number, yes or no, a clause ID, a station or traveller ID, a date as YYYY-MM-DD, or one word. Each item gets the same question and the same five clauses, the five that BM25 ranks highest, with no tools offered. Because every arm uses the same answer form, a difference in validity or accuracy belongs to the wrapper, not to what the answer was asked to be. The items are shared too, so the arms are paired. The free-text arm's instruction has three extra words, "Do not explain.", and the JSON and XML arms' instructions say "and nothing else" in their place. Apart from that, only the wrapper changes. The recorded 0.6B (Qwen3-0.6B) ran all four forms. The recorded 4B (Qwen3-4B-Instruct-2507) ran the free, JSON and grammar forms.

Validity here is a count of form. A free-text reply is valid when it is one non-empty line. A JSON or grammar reply is valid when it parses as an object with the right key and a string answer, and an XML-style reply is valid when it holds exactly one `answer` element. A reply that stops at the token limit is counted as cut off in any form, and the example counts those apart. A cut-off JSON, grammar or XML reply is invalid. A cut-off free-text reply is still valid when it is one line, so the example counts it as stopped at the limit but valid. Running all four forms on the 0.6B, and the three on the 4B, over the same items, gives an invalid count and a cut-off count for each arm.

Example `four-formats-validity` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Validity of each format's replies: the 0.6B on all four formats, the 4B on three, on the same 20 dev items. Validity is
a form count, not an accuracy: a reply is invalid when its format does not parse. A reply that stopped at the token limit
is counted as cut off in any format, from the recorded finish_reason; a cut-off reply is invalid unless its format still
parses it. The 0.6B's JSON and grammar arms are compared as paired invalid rates. The grammar arm must have no invalid
reply except a cut-off one, so that is asserted rather than printed as a result."""
from lib import formats, score, stats   # lib first: threads and seeds are fixed before any library loads
from lib.replay import Replay

LABEL = "ask-for-structured-output/four-formats-validity"
items = formats.items()
n = len(items)
small, four = Replay(name="formats-0-6b"), Replay(name="formats-4b")
invalid, json_replies = {}, []
for setting in ("free", "json", "grammar", "xml"):
    replies = formats.recorded(small, "0.6b", setting, items)
    counts = formats.form_counts(setting, replies, formats.recorded_finishes(small, "0.6b", setting, items))
    print(f"0.6B, {setting}: invalid replies {counts['invalid']} of {n} (cut off {counts['cut_off']}; "
          f"stopped at the limit but valid {counts['cut_off_valid']}; recorded 0.6B; dev, 20 items)")
    invalid[setting] = [formats.parse(setting, reply) is None for reply in replies]
    if setting == "json":
        json_replies = replies

# The 0.6B's unconstrained JSON arm against its grammar arm, on the same items: each arm's invalid rate, then the difference.
for setting in ("json", "grammar"):
    rate, lo, hi = stats.rate_interval(invalid[setting], f"{LABEL}/0.6B {setting}, invalid rate")
    print(f"0.6B, {setting}, invalid rate: " + stats.fmt_rate(rate, lo, hi, n, "recorded 0.6B", "dev, 20 items"))
diff, lo, hi = stats.paired_difference(invalid["json"], invalid["grammar"], f"{LABEL}/0.6B json minus grammar")
print("0.6B, invalid rate, JSON minus grammar: " + stats.fmt_diff(diff, lo, hi, n, "recorded 0.6B", "dev, 20 items"))

# The first invalid 0.6B JSON reply: its item, how many keys it holds against the schema's one, and the reason the
# check gives. The reply itself is printed last, as it was recorded, for the reader to see.
if True in invalid["json"]:
    first = invalid["json"].index(True)
    bad = json_replies[first]
    obj = score.parse_call(bad)          # the first JSON object in the reply, or None
    keys = len(obj) if obj else 0
    print(f"0.6B, json, first invalid reply: {items[first]['item_id']}, an object with {keys} distinct keys where the "
          f"schema allows 1; invalid because {formats.invalid_reason('json', bad)}")
    print("0.6B, json, first invalid reply, as recorded:")
    print(bad)

for setting in ("free", "json", "grammar"):
    replies = formats.recorded(four, "4b", setting, items)
    counts = formats.form_counts(setting, replies, formats.recorded_finishes(four, "4b", setting, items))
    print(f"4B, {setting}: invalid replies {counts['invalid']} of {n} (cut off {counts['cut_off']}; "
          f"stopped at the limit but valid {counts['cut_off_valid']}; recorded 4B; dev, 20 items)")
    if setting == "grammar":
        # A constrained reply parses by construction; only a reply cut off at the token limit can fail to parse.
        assert counts["invalid"] == counts["cut_off"], "a grammar reply that finished did not parse"
```

Output:

```text
0.6B, free: invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 1; recorded 0.6B; dev, 20 items)
0.6B, json: invalid replies 4 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items)
0.6B, grammar: invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items)
0.6B, xml: invalid replies 1 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items)
0.6B, json, invalid rate: 0.200 (95% interval 0.050 to 0.400; n = 20; recorded 0.6B; dev, 20 items)
0.6B, grammar, invalid rate: 0.000 (95% interval 0.000 to 0.000; n = 20; recorded 0.6B; dev, 20 items)
0.6B, invalid rate, JSON minus grammar: +0.200 (95% interval 0.050 to 0.400; n = 20 paired; recorded 0.6B; dev, 20 items)
0.6B, json, first invalid reply: policy-0010, an object with 8 distinct keys where the schema allows 1; invalid because the object must have exactly the keys answer
0.6B, json, first invalid reply, as recorded:
{
  "answer": "8.2",
  "date": "2027-06-09",
  "station": "Mardell",
  "clause": "8.2",
  "type": "number",
  "yes/no": "yes",
  "clause_id": "8.2",
  "station_or_traveller_id": "Mardell",
  "date": "2027-06-09"
}
4B, free: invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 4B; dev, 20 items)
4B, json: invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 4B; dev, 20 items)
4B, grammar: invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 4B; dev, 20 items)
```

The 0.6B is the arm to read first, because the forms differ there. Its unconstrained JSON arm had the most invalid replies: invalid replies 4 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items). Its grammar arm: invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items). Free text: invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 1; recorded 0.6B; dev, 20 items). The XML-style arm: invalid replies 1 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items).

The failure looks like this. The example prints the first invalid JSON reply from the 0.6B as it was recorded, below its other lines: policy-0010, an object with 8 distinct keys where the schema allows 1; invalid because the object must have exactly the keys answer. It parses as JSON, but beside `answer` the model wrote a key for each answer form the instruction lists, and one of them twice, so the check rejects it.

The paired comparison runs the two JSON arms on the same 20 items. The unconstrained JSON arm's invalid rate is 0.200 (95% interval 0.050 to 0.400; n = 20; recorded 0.6B; dev, 20 items), and the grammar arm's is 0.000 (95% interval 0.000 to 0.000; n = 20; recorded 0.6B; dev, 20 items). The paired difference, JSON minus grammar, is +0.200 (95% interval 0.050 to 0.400; n = 20 paired; recorded 0.6B; dev, 20 items). Its interval excludes zero, so in this run the unconstrained JSON arm had more invalid replies than the grammar arm on the same items.

A grammar reply that finishes parses by construction, so the grammar arm's zero is what the grammar guarantees, and it tells you little more. The count worth testing is the unconstrained JSON arm's, and the paired difference above tests it on the same items. Its unreadable replies are the ones a program would have had to handle, and the constraint removes exactly that case. On the 4B, no reply in any arm was invalid. Its counts were invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 4B; dev, 20 items), invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 4B; dev, 20 items) and invalid replies 0 of 20 (cut off 0; stopped at the limit but valid 0; recorded 4B; dev, 20 items).

These are form results. The book sets a floor for accuracy on a small model, and the 0.6B is below it, so this chapter makes no accuracy claim for the 0.6B. Its form counts stand whatever its accuracy. [Chapter 3](#where-a-rule-goes) gives the floor and the reason for it.

## What the schema costs {#what-the-schema-costs}

A structured form costs in two places. The schema's text sits in every prompt, and every reply is charged for the tokens it takes. The next example counts both: the prompt on the 4B's tokenizer, with the chat template around it, and each arm's replies on that model's own tokenizer.

Start with the prompt. The schema text is one short line of JSON. On the 4B's tokenizer it counts 23 tokens. With the chat template around each prompt, the free-text prompt averages 914 tokens, and the JSON prompt averages 951. The JSON form adds 37 prompt tokens per call on average. That is the schema and its instruction, less the free-text line they replace.

Replies cost more or less depending on the form, and a budget has to reserve room for the reply as well as for the prompt.

On the 0.6B, a JSON reply averaged 23 output tokens. Free text averaged 6, the grammar arm 10 and the XML-style arm 8.

On the 4B, free text averaged 2 output tokens, JSON 8 and grammar 8.

Example `schema-tokens` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""What the schema costs on each side of the call: its tokens in the prompt, and the output tokens each format's replies
take. Counted on each model's own tokenizer; the prompt figures are counted on the 4B's tokenizer, with the chat template
around each prompt. The output counts are the recorded replies' tokens, averaged over the same 20 dev items."""
from lib import formats   # lib first: threads and seeds are fixed before any library loads
from lib.replay import Replay
from lib.tokens import Tokens

items = formats.items()
n = len(items)
tk = Tokens("4b")
prompt = {s: sum(tk.count_chat(formats.messages(item, s)) for item in items) / n for s in ("free", "json")}
print(f"schema text, tokens, 4B tokenizer: {tk.count(formats.SCHEMA_TEXT):,}")
print(f"prompt tokens, free text, mean, 4B tokenizer with chat template: {round(prompt['free']):,}")
print(f"prompt tokens, JSON with the schema, mean, 4B tokenizer with chat template: {round(prompt['json']):,}")
print(f"prompt tokens, JSON minus free text, mean, 4B tokenizer: {round(prompt['json'] - prompt['free']):,}")
recordings = {"0.6b": (Replay(name="formats-0-6b"), ("free", "json", "grammar", "xml")),
              "4b": (Replay(name="formats-4b"), ("free", "json", "grammar"))}
for model, (replay, settings) in recordings.items():
    counter = Tokens(model)
    for setting in settings:
        replies = formats.recorded(replay, model, setting, items)
        print(f"output tokens, {model}, {setting}, mean: {round(sum(counter.count(r) for r in replies) / n):,}")
```

Output:

```text
schema text, tokens, 4B tokenizer: 23
prompt tokens, free text, mean, 4B tokenizer with chat template: 914
prompt tokens, JSON with the schema, mean, 4B tokenizer with chat template: 951
prompt tokens, JSON minus free text, mean, 4B tokenizer: 37
output tokens, 0.6b, free, mean: 6
output tokens, 0.6b, json, mean: 23
output tokens, 0.6b, grammar, mean: 10
output tokens, 0.6b, xml, mean: 8
output tokens, 4b, free, mean: 2
output tokens, 4b, json, mean: 8
output tokens, 4b, grammar, mean: 8
```

The counts measure what each arm wrote, spacing included, and they don't separate spacing from content. So a gap between arms shows what each reply cost, not what a form requires. The 0.6B's unconstrained JSON arm also wrote extra keys in some replies, as the invalid reply above shows, and the grammar arm can't write them. Read the 4B's line first, where the JSON and grammar replies cost the same, before you read the 0.6B's gap as a property of the form.

For a budget, the two costs land in different places. The schema is part of the prompt, so it counts against the prompt's share of the window, as a row of its own in the token bill. The reply counts against the reserve that [chapter 2](#a-budget-belongs-to-a-model) keeps for the answer. Measure the reply's tokens on the model you will run, because the same form cost the 0.6B more than it cost the 4B.

## Validity against accuracy {#form-against-accuracy}

A reply that parses can still hold a wrong value, and a right value can sit in a reply that a program can't read. The two need separate measures. Validity measures whether the reply parses. Accuracy measures whether its value matches the gold answer.

The literature puts the question in a sharper form. A 2024 study, [Tam and colleagues](https://aclanthology.org/2024.emnlp-industry.91), reported a significant decline in reasoning under format restrictions, and found the decline larger under stricter formats. A rebuttal from dottxt, a company that sells structured generation, [argued](https://blog.dottxt.ai/say-what-you-mean.html) that structured generation does better once the prompts are matched, on a Last Letter task with Llama-3-8B-Instruct, scored by strict regex parsing where the paper used a model as its parser. The two differ in prompt and parser, and the rebuttal isn't peer-reviewed. This chapter tests a narrower question: on the 4B, does the wrapper change the accuracy of the same 20 items?

We expect this run to detect no difference at n = 20. Twenty items can't show a difference of a few items, so that is the result to expect, and it isn't a failure of the run. Accuracy here is the normalised match on the parsed value, and an invalid reply counts as wrong.

Example `validity-against-accuracy` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The 4B's accuracy under each format on the same 20 dev items, scored by the normalised match on the parsed value. An
invalid reply scores wrong. Differences are paired against free text. The memo expects no difference at n = 20: a
difference whose interval includes zero is printed as no difference this run can detect."""
from lib import formats, stats   # lib first: threads and seeds are fixed before any library loads
from lib.replay import Replay

LABEL = "ask-for-structured-output/validity-against-accuracy"
items = formats.items()
n = len(items)
four = Replay(name="formats-4b")
correct = {}
for setting in ("free", "json", "grammar"):
    values = [formats.parse(setting, reply) for reply in formats.recorded(four, "4b", setting, items)]
    correct[setting] = [int(v is not None and formats.normalised_match(item["answer"], v, item["answer_type"]))
                        for item, v in zip(items, values)]
    rate, lo, hi = stats.rate_interval(correct[setting], f"{LABEL}/rate-{setting}")
    print(f"accuracy, {setting}:", stats.fmt_rate(rate, lo, hi, n, "recorded 4B", "dev, 20 items"))
for setting in ("json", "grammar"):
    diff, lo, hi = stats.paired_difference(correct[setting], correct["free"], f"{LABEL}/diff-{setting}")
    print(f"accuracy, {setting} minus free text:", stats.fmt_diff(diff, lo, hi, n, "recorded 4B", "dev, 20 items"))
```

Output:

```text
accuracy, free: 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev, 20 items)
accuracy, json: 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev, 20 items)
accuracy, grammar: 0.600 (95% interval 0.350 to 0.800; n = 20; recorded 4B; dev, 20 items)
accuracy, json minus free text: no difference this run can detect at n = 20: +0.000 (95% interval -0.150 to 0.150; n = 20 paired; recorded 4B; dev, 20 items)
accuracy, grammar minus free text: no difference this run can detect at n = 20: +0.000 (95% interval -0.150 to 0.150; n = 20 paired; recorded 4B; dev, 20 items)
```

Free text scored 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev, 20 items). JSON scored 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev, 20 items), and the grammar arm 0.600 (95% interval 0.350 to 0.800; n = 20; recorded 4B; dev, 20 items).

The paired differences, each against free text on the same items, read no difference this run can detect at n = 20: +0.000 (95% interval -0.150 to 0.150; n = 20 paired; recorded 4B; dev, 20 items) and no difference this run can detect at n = 20: +0.000 (95% interval -0.150 to 0.150; n = 20 paired; recorded 4B; dev, 20 items).

So on the 4B, accuracy by format showed no difference this run can detect at n = 20. This run can't show that a wrapper raised the 4B's accuracy, and it can't show that one lowered it. The chapter doesn't claim that JSON or the grammar is more accurate than free text, and it doesn't claim the reverse. A form that parses every time leaves a wrong value as wrong as it was.

Chapter 3 ran a different comparison, and its result says nothing about this one. There, the instruction was written in prose or in JSON, and the 4B's accuracy showed no difference this run can detect. That compared the rules in the prompt, not the reply the model writes. [Chapter 3's structure section](#structure-and-format-sensitivity) says so. A JSON rule in the prompt tells you nothing about whether a JSON reply parses, and this section tests the reply.

Whatever counts as right is set by the scorer, so the scorer gets a check of its own. The next example scores the recorded 4B's replies to the dev policy items that chapter 1 scored, with two scorers. Exact match compares the parsed value with the gold answer character for character. Normalised match accepts a value that differs only in form, such as the case of a yes or no, or `2.0` for `2`. IDs and dates must still match exactly.

Example `scorer-exact-against-parsed` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Exact match against the parsed value, and the normalised match, on recorded replies to chapter 1's 25 dev policy items.
Exact match marks a right value wrong when its case or form differs from the gold; a reply that opens with a clause
header is wrong on both scorers, because the value inside it is never the answer. Both are printed, with each case, and
each header reply the recorded 4B gave is printed with its gold answer."""
from lib import formats, pilot, stats, instructions   # lib first: threads and seeds are fixed before any library loads
from lib.replay import Replay
from lib.tokens import Tokens
from lib import context

LABEL = "ask-for-structured-output/scorer-exact-against-parsed"
items = [item for item in pilot.pilot_items() if item["kind"] == "policy"]
n = len(items)

# The 4B's chapter 1 replies. Each is parsed as a free-text answer (one line), then scored two ways.
replies = pilot.recorded_replies(items)
values = [formats.parse("free", reply) for reply in replies]
exact = [int(value is not None and formats.exact_match(item["answer"], value)) for item, value in zip(items, values)]
normal = [int(value is not None and formats.normalised_match(item["answer"], value, item["answer_type"]))
          for item, value in zip(items, values)]
for name, scores in (("exact match", exact), ("normalised match", normal)):
    rate, lo, hi = stats.rate_interval(scores, f"{LABEL}/{name}")
    print(f"{name}:", stats.fmt_rate(rate, lo, hi, n, "recorded 4B", "dev, chapter 1 policy"))

# Right under the normalised match, marked wrong by exact match: the scorer's own error, shown case by case.
marked = [k for k in range(n) if normal[k] and not exact[k]]
print(f"recorded 4B, right values exact match marks wrong: {len(marked)} of {n}")
for k in marked:
    print(f"  {items[k]['item_id']}: gold {items[k]['answer']!r}, parsed {values[k]!r}")

# A reply that opens with a clause header: the value is inside the header, so both scorers mark it wrong.
headers = [k for k in range(n) if instructions.HEADER.match(replies[k].strip())]
print(f"recorded 4B, replies that open with a clause header, wrong on both scorers: "
      f"{sum(1 for k in headers if not normal[k])} of {n}")
for k in headers:
    print(f"recorded 4B, {items[k]['item_id']}: gold {items[k]['answer']!r}, reply {replies[k].strip()!r}")

# Chapter 1's live 0.6B: the same items, the recording replayed under the 0.6B's own tokenizer (P1-8's instance).
small_tk, small = Tokens("0.6b"), Replay(name="pilot-v0-0-6b")
for item in items:
    reply = small.answer(small_tk.encode_chat(context.build(item).messages))
    if instructions.HEADER.match(reply.strip()):
        value = formats.parse("free", reply)
        print(f"recorded 0.6B, {item['item_id']}: gold {item['answer']!r}, reply {reply!r}, parsed {value!r}, "
              f"normalised right: {formats.normalised_match(item['answer'], value, item['answer_type'])}")
```

Output:

```text
exact match: 0.520 (95% interval 0.320 to 0.720; n = 25; recorded 4B; dev, chapter 1 policy)
normalised match: 0.560 (95% interval 0.360 to 0.760; n = 25; recorded 4B; dev, chapter 1 policy)
recorded 4B, right values exact match marks wrong: 1 of 25
  policy-0074: gold 'no', parsed 'NO'
recorded 4B, replies that open with a clause header, wrong on both scorers: 2 of 25
recorded 4B, policy-0016: gold '2.1', reply '[2.1, tariff-2027-07]'
recorded 4B, policy-0063: gold '7.5', reply '[7.5, tariff-2027-07]'
recorded 0.6B, policy-0001: gold '1', reply '1.12, tariff-2027-01, in force from 2027-01-04', parsed '1.12, tariff-2027-01, in force from 2027-01-04', normalised right: False
recorded 0.6B, policy-0025: gold '1', reply '1.12, tariff-2027-01, in force from 2027-01-04', parsed '1.12, tariff-2027-01, in force from 2027-01-04', normalised right: False
```

Exact match scored 0.520 (95% interval 0.320 to 0.720; n = 25; recorded 4B; dev, chapter 1 policy). Normalised match scored 0.560 (95% interval 0.360 to 0.760; n = 25; recorded 4B; dev, chapter 1 policy). The gap is a right value that exact match marks wrong, and the count is 1 of 25. The item is one of the dev items. Its gold answer is 'no' and its reply is capitalised 'NO', which only the normalised scorer reads as right. Compare the parsed value after the same normalising the gold answer gets (case and spacing), so that a reply's layout can't turn a right value into a wrong one.

Replies that open with a clause header are wrong on both scorers: 2 of 25. On clause-ID items, the two 4B replies hold the gold value inside the header: gold '2.1', reply '[2.1, tariff-2027-07]', and gold '7.5', reply '[7.5, tariff-2027-07]'. A header is not the answer, so both are wrong. That is chapter 1's problem again. The 0.6B's reply to policy-0001 is the clause header 1.12 with no answer after it, so neither scorer marks it right.

## Reasoning before the answer {#reasoning-before-the-answer}

A reasoning field lets the model work from the clauses before it writes the answer, and the field's place in the object matters. Both reasoning arms are unconstrained JSON with the schema in the prompt, and no grammar constrains them. So the key order comes from the prompt, which lists the keys in order. Under the recommended grammar the answer must be a string, so this type failure can't occur; a grammar with a reasoning field was not run. Whether reasoning first raises accuracy is not measured in this chapter. This section measures what it does to the form of the 0.6B's replies, and what each reply costs in output tokens.

The 0.6B gets the same 20 items in two orders, once with the reasoning field first and once with the answer field first. The run counts each arm's invalid replies, the reason each one fails, and the mean output tokens. The reason comes from the same check the retry uses, so it names what the reply got wrong.

Example `reason-then-answer` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The 0.6B's validity with the reasoning field first against the answer field first, on the same 20 dev items, and what
the reasoning costs in output tokens. The result is a form count only: this example makes no accuracy claim for the
0.6B, whose floor rule is in chapter 3."""
import json
from collections import Counter

from lib import formats, stats   # lib first: threads and seeds are fixed before any library loads
from lib.replay import Replay
from lib.tokens import Tokens

LABEL = "ask-for-structured-output/reason-then-answer"
items = formats.items()
n = len(items)
replay, tk = Replay(name="formats-0-6b"), Tokens("0.6b")


def number_answer(reply: str) -> bool:
    """True when the reply is a JSON object whose answer holds a number (an int or a float, not a bool)."""
    try:
        value = json.loads(reply.strip())
    except ValueError:
        return False
    answer = value.get("answer") if isinstance(value, dict) else None
    return isinstance(answer, (int, float)) and not isinstance(answer, bool)


invalid = {}
for setting in ("reason-first", "answer-first"):
    replies = formats.recorded(replay, "0.6b", setting, items)
    counts = formats.form_counts(setting, replies, formats.recorded_finishes(replay, "0.6b", setting, items))
    print(f"{setting}, invalid replies: {counts['invalid']} of {n} (cut off {counts['cut_off']}; "
          f"stopped at the limit but valid {counts['cut_off_valid']}; recorded 0.6B; dev, 20 items)")
    print(f"{setting}, output tokens, mean: {round(sum(tk.count(r) for r in replies) / n):,}")
    invalid[setting] = [formats.parse(setting, r) is None for r in replies]
    numbers = sum(1 for r, bad in zip(replies, invalid[setting]) if bad and number_answer(r))
    print(f"{setting}, invalid replies whose answer is a number (int or float): {numbers} of {counts['invalid']}")
    reasons = Counter(formats.invalid_reason(setting, r) for r, bad in zip(replies, invalid[setting]) if bad)
    for reason, count in sorted(reasons.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{setting}, invalid because {reason}: {count} of {n}")

diff, lo, hi = stats.paired_difference(invalid["answer-first"], invalid["reason-first"], f"{LABEL}/invalid, answer-first minus reason-first")
print("invalid rate, answer-first minus reason-first, 0.6B: " + stats.fmt_diff(diff, lo, hi, n, "recorded 0.6B", "dev, 20 items"))
```

Output:

```text
reason-first, invalid replies: 3 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items)
reason-first, output tokens, mean: 69
reason-first, invalid replies whose answer is a number (int or float): 3 of 3
reason-first, invalid because the answer must be a string: 3 of 20
answer-first, invalid replies: 20 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items)
answer-first, output tokens, mean: 56
answer-first, invalid replies whose answer is a number (int or float): 20 of 20
answer-first, invalid because the answer must be a string: 20 of 20
invalid rate, answer-first minus reason-first, 0.6B: +0.850 (95% interval 0.700 to 1.000; n = 20 paired; recorded 0.6B; dev, 20 items)
```

Answer first broke the 0.6B's form. Its replies were invalid on 20 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items). With the reasoning first, they were invalid on 3 of 20 (cut off 0; stopped at the limit but valid 0; recorded 0.6B; dev, 20 items). The paired difference in invalid rate, answer first minus reason first, is +0.850 (95% interval 0.700 to 1.000; n = 20 paired; recorded 0.6B; dev, 20 items).

The reason for every invalid reply is that the answer key didn't hold a string, and the output names it for each arm. The output also counts the invalid replies whose answer holds a number, int or float: For the reasoning-first arm that count is 3 of 3, and for the answer-first arm it is 20 of 20. A number where the schema requires a string is a wrong type, not a wrong value.

The reasoning costs output. The reasoning-first replies averaged 69 output tokens, and the answer-first replies 56. The 0.6B's plain JSON replies, on the same items, averaged 23, so the reasoning adds roughly the difference between those figures. Both arms write their reasoning, so these figures are what each reply cost.

**Working rule:** When a small model has to reason and you ask for unconstrained JSON, put the reasoning field first, and check the form of every reply before you read its answer. Don't write the answer field first on a model this small. On the 0.6B it failed on every item here.

## Retry, and what it adds {#retry-and-what-it-adds}

A failed reply can sometimes be repaired by asking once more. A retry sends the bad reply back with its reason, so the model sees what it wrote wrong, and asks again. Each retry costs a second call whose prompt is longer than the first, because it holds the first prompt, the bad reply and the reason. Pricing comes first, before any retry runs, and then the run counts how many replies a retry made valid.

Example `retry-counts` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""How many of the 0.6B's invalid JSON replies a retry makes valid. The retry is priced first: one call per invalid reply,
its prompt the first call's prompt plus that reply and the reason. Each invalid reply's reason is printed, so the reader
sees what the retry was asked to repair. The retry replies, recorded in formats-retry-0-6b, are then counted: a retry is
counted, not claimed as accuracy."""
from collections import Counter

from lib import formats   # lib first: threads and seeds are fixed before any library loads
from lib.replay import Replay
from lib.tokens import Tokens

items = formats.items()
n = len(items)
tk = Tokens("0.6b")
replies = formats.recorded(Replay(name="formats-0-6b"), "0.6b", "json", items)
invalid = [(item, reply) for item, reply in zip(items, replies) if formats.parse("json", reply) is None]
print(f"invalid JSON replies, 0.6B: {len(invalid)} of {n} (recorded 0.6B; dev, 20 items)")
reasons = Counter(formats.invalid_reason("json", reply) for _, reply in invalid)
for reason, count in sorted(reasons.items(), key=lambda kv: (-kv[1], kv[0])):
    print(f"invalid JSON replies, 0.6B, because {reason}: {count} of {len(invalid)}")
retry_prompts = [tk.count_chat(formats.retry_messages(item, "json", reply)) for item, reply in invalid]
print(f"retry calls to price: {len(retry_prompts)}")
print(f"retry prompt tokens, total: {sum(retry_prompts):,}")
print(f"retry prompt tokens, largest: {max(retry_prompts, default=0):,}")
retry = Replay(name="formats-retry-0-6b")
made_valid = [formats.parse("json", retry.answer(tk.encode_chat(formats.retry_messages(item, "json", reply)))) is not None
              for item, reply in invalid]
print(f"invalid replies a retry made valid: {sum(made_valid)} of {len(invalid)} (recorded 0.6B retries; dev)")
```

Output:

```text
invalid JSON replies, 0.6B: 4 of 20 (recorded 0.6B; dev, 20 items)
invalid JSON replies, 0.6B, because the object must have exactly the keys answer: 4 of 4
retry calls to price: 4
retry prompt tokens, total: 4,410
retry prompt tokens, largest: 1,143
invalid replies a retry made valid: 4 of 4 (recorded 0.6B retries; dev)
```

The 0.6B's JSON replies were invalid on 4 of 20 (recorded 0.6B; dev, 20 items). Each invalid reply's reason is printed as a count: 4 of 4. Pricing one retry for each invalid reply gave 4 calls, with 4,410 prompt tokens in all. The output also gives the largest single retry prompt.

Then the retries ran, and they made 4 of 4 (recorded 0.6B retries; dev) valid.

Those are counts of form. A repaired reply can still hold a wrong value, and this run didn't score the values the retries returned. Every retried reply failed on extra keys, so this run says nothing about whether a retry repairs a wrong type: none was tried.

The retry also has a cost the count above doesn't show. A repaired reply used one more call, and a reply that the retry didn't repair still used that call. Budget the retries before you turn them on, and keep the first reply's failure in the log, so a retry never hides how often the first reply was invalid.

**Working rule:** Retry a reply once, and only for a form error that the retry can fix: one that `invalid_reason` names, such as a wrong key set or an answer that isn't a string. Count the retry calls in the budget, and if the retried reply is still invalid, record it as invalid. Don't retry it again. In this run one retry made every invalid reply valid, so a second retry had nothing left to repair; it was not measured.

## Which format to ask for {#which-format-to-ask-for}

We recommend a grammar-constrained JSON reply when a program reads the answer. The grammar arm had no invalid reply on either model in this run, and the unconstrained JSON arm had invalid replies on the 0.6B. On the 4B, accuracy by format showed no difference this run can detect at n = 20, so the choice rests on form, not on accuracy.

For a person who reads the answer, one line of free text is enough. It parsed on both models in this run, and on the 4B its accuracy showed no difference this run can detect from the JSON form's.

When the model has to reason and you ask for unconstrained JSON, put the reasoning field first, and check every reply's form before you use its answer. The XML-style form has a 0.6B count above and no 4B result, so the chapter makes no claim for it beyond that count. [Chapter 10](#adapters-and-library-updates) shows what DSPy's default adapter writes for this case, which is why the form is named here at all.

Before you choose a format for accuracy, measure accuracy on your own items.

### What goes wrong in production {#what-goes-wrong-with-a-format}

The first failure is a reply that parses and holds a wrong value. A constrained reply has the right shape, and the shape says nothing about the value. A schema check wouldn't catch a wrong fare that arrives in the right place.

The second is a reply cut off at the token limit. A cut-off JSON, grammar or XML reply doesn't parse. A free-text reply cut off mid-line can still parse, as the 0.6B's free reply did, so the cut-off count is kept apart from the invalid count above. A longer question or a longer answer can reach the limit, so count cut-offs in production as their own line.

The third is a value of the wrong type. The small model wrote a number where the schema requires a string, in both reasoning arms. The retry section retried only extra-key errors, and this run never retried a wrong-type reply, so it doesn't show whether a retry repairs one. A retry is a second call and a second place to go wrong.

The fourth is the header. A reply that opens with a clause header fails the scorer. Chapter 1 showed the scorer reading one wrong. Every arm here already states that the answer is the value alone, so when a header comes anyway it is a model failure, not a prompt gap, and no example here shows an instruction that removes it.

### Decisions {#format-decisions}

- A reply a program reads is a grammar-constrained JSON reply, with the schema in the prompt. On the 0.6B, the unconstrained JSON arm had invalid replies and the grammar arm had none.
- A reply a person reads is one line of free text.
- When the model reasons in unconstrained JSON, the reasoning field comes first, and every reply's form is checked before its answer is used.
- Validity and accuracy are counted apart. Accuracy is claimed for the 4B only. The 0.6B's results are form results.
- A retry is counted as a repair of form, not of accuracy.
- The XML-style form is compared on the 0.6B only. DSPy's implicit default adapter writes it, which its source shows at the pinned version, and [chapter 10](#adapters-and-library-updates) shows what it writes for this case.

A reply's form and the accuracy of its value are separate results. This chapter measured the form on both models and the accuracy on one, and only the accuracy says whether the answer is right.
