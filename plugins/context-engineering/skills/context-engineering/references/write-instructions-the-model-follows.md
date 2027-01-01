---
title: "Context Engineering"
chapter: "Write instructions the model can follow"
chapter_id: write-instructions-the-model-follows
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/write-instructions-the-model-follows
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Write instructions the model can follow,” chapter 3 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/write-instructions-the-model-follows. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Write instructions the model can follow

Where a rule sits in an instruction, how long it runs and what form it takes each change the replies, and this chapter shows how to place a rule, choose its length and its form, and make a model say when a tariff is silent. You'll also measure the two ways an assistant gets a tariff question wrong.

The assistant answers fare questions from one tariff. Every call gives it the tariff's clauses, the traveller's question and an instruction that you write. Some questions the tariff doesn't answer. A traveller who asks about a group rate the tariff never mentions should hear that the tariff is silent about it. An assistant that answers anyway gives an answer the railway never set. An assistant that calls the tariff silent about a fare it does list sends the traveller away with a wrong answer. Both failures can come from the instruction, and a single reply read by eye shows neither. Only counts over many items do. [Chapter 1](#score-the-answers) defines the two errors, and [chapter 1's table of breaks](#where-the-first-version-breaks) lists where the first instruction failed.

Most results in this chapter come from one instruction, which the chapter calls the chapter 3 instruction. The pilot's tool rule is the exception, and its section says so. Chapters 4 to 9 keep the chapter 3 instruction, so read it once, in full. The system message holds it, then the five clauses the prompt keeps. The question follows as the user's message.

```
You are the travel assistant for Ostrell Rail. Answer the traveller's question using only the tariff clauses and the conversation below.
Reply with the answer alone, in the form the question asks: a number, yes or no, a clause ID, a station or traveller ID, a date as YYYY-MM-DD, or one word. Do not explain.
If the tariff does not say, reply exactly: NOT IN TARIFF
```

## Where a rule goes {#where-a-rule-goes}

Does a rule change what the model writes, and does its place in the instruction change it? This section answers both for the chapter's two rules: the tool rule and the decline line. It doesn't compare a rule in the system message with the same rule in the user message. We didn't measure that, so the chapter makes no claim about it.

An arm is one of the versions being compared in an experiment, such as the current version or a proposed change, together with the users or items that get it. Here each arm is one version of the prompt, and every arm runs on the same items. From this chapter on, policy items get the top five clauses by BM25, a lexical score that rates a clause by the words it shares with the question, with rarer words weighing more. [Chapter 5 builds the ranking](#rank-the-clauses). Policy items also get no tool list and no tool rule, so the instruction is the only thing that varies between arms, and every result below is about the instruction alone.

The comparison uses 20 dev policy items, the same for every arm and for both the recorded 4B (Qwen3-4B-Instruct-2507) and the 0.6B. Every unanswerable dev item is in it. An unanswerable item has no gold clause, so its answer is the decline. The rest are answerable items drawn with a seed, so a rerun draws the same ones. The unanswerable items are only 5 distinct questions, because the same question asked on different dates counts as one question here. So a clean result on them is fewer independent questions than it looks.

The first evidence is the pilot in [chapter 1](#where-the-first-version-breaks), and it runs on a different set. The pilot's instruction asked, for a request to search, quote, book, refund, claim or arrange something, for one JSON tool call. The recorded 0.6B (Qwen3-0.6B) got that rule with no tools to call, on 25 dev pilot policy items. It is a pilot recording, and every 0.6B count in this chapter comes from a recording.

Example `tool-rule-on-the-small-model` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The recorded 0.6B's policy answers with and without the tool rule, on the same 25 dev pilot items and with no tool list:
the replies that are tool calls, and the correct answers. The correct counts are the small model's floor, given once, with
no interval. Replies come from the recordings; no model runs, so the counts are the same on every run."""
from lib import context, instructions, pilot, replay, score   # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

items = [item for item in pilot.pilot_items() if item["kind"] == "policy"]
tok = Tokens("0.6b")   # thinking off, as the recordings rendered it


def replies(recording: str, **build_args) -> list[str]:
    """The recorded reply to each item's prompt, built with context.build's arguments for that recording."""
    recorded = replay.Replay(name=recording)
    return [recorded.answer(tok.encode_chat(context.build(item, **build_args).messages)) for item in items]


with_rule = replies("pilot-notools-0-6b", tools=[])                                    # tool rule, no tools offered
without_rule = replies("pilot-notoolrule-0-6b", tools=[], instructions=context.INSTRUCTIONS_NO_TOOLS)

for label, values in (("tool rule, no tools offered", with_rule),
                      ("no tool rule, no tools offered", without_rule)):
    correct = sum(score.score_item(item, reply)["correct"] for item, reply in zip(items, values))
    print(f"recorded 0.6B, {label}, dev pilot policy, correct out of {len(items)}: {correct}")
for label, values in (("tool rule, no tools offered", with_rule), ("no tool rule, no tools offered", without_rule)):
    calls = sum(instructions.is_tool_call(reply) for reply in values)   # a reply opening a JSON object, as a tool call
    print(f"recorded 0.6B, {label}, replies that are tool calls, out of {len(items)}: {calls}")
```

Output:

```text
recorded 0.6B, tool rule, no tools offered, dev pilot policy, correct out of 25: 0
recorded 0.6B, no tool rule, no tools offered, dev pilot policy, correct out of 25: 5
recorded 0.6B, tool rule, no tools offered, replies that are tool calls, out of 25: 25
recorded 0.6B, no tool rule, no tools offered, replies that are tool calls, out of 25: 0
```

Read the two tool-call lines against each other. With the tool rule and no tools to call, 25 of 25 replies were tool calls. Without the rule, 0 were. A reply counts as a tool call when it opens with a JSON object, so a call cut off at the reply limit counts too. The arm without the rule also drops the role line's mention of tools, so the two arms differ in that line as well as in the rule. Even so, a rule about a capability the request can't use changed what the model wrote: it wrote a call to a tool that was never offered.

The same pilot counted correct answers. The 0.6B is below the 0.300 accuracy floor this book sets for a small model on dev items, so its correct counts are a floor, not an accuracy, and carry no interval. With the rule, it answered 0 of 25 correctly. Without it, 5 of 25. That is the only accuracy this chapter gives the 0.6B. Every other 0.6B count here counts the form of its replies.

Placement is the next question: where the decline line sits. The chapter 3 instruction puts it last. Moving it first, on the same 20 items, changed the 0.6B's replies.

Example `rule-placement` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Where the decline line sits in the prompt, first or last, and what each place does to the 0.6B's replies on the same 20
dev items: tool-call replies, clause IDs or headers where a value is asked, declines (split by item kind), and the correct
count once, for the prose arm, labelled as below the accuracy floor. A clause ID and a decimal value can look the same,
so the clause-or-header count is a form count."""
from lib import instructions   # lib first: threads and seeds are fixed before any library loads

items = instructions.items()
PLACES = (("last", "prose"), ("first", "rule-first"))   # "prose" is the chapter 3 instruction, with the decline line last
n = len(items)
n_unanswerable = sum(instructions.is_unanswerable(item) for item in items)
n_answerable = n - n_unanswerable

for place, arm in PLACES:
    replies = instructions.recorded_replies("instructions-0-6b", "0.6b", instructions.ARMS_06B[arm], items)
    counts = instructions.form_counts(items, replies)
    by_kind = instructions.declines_by_kind(replies, items)
    print(f"recorded 0.6B, decline line {place}, tool-call replies, out of {n}: {counts['tool_call']}")
    print(f"recorded 0.6B, decline line {place}, clause IDs or headers where a value is asked (clause-ID items "
          f"excluded), out of {n}: {counts['clause_or_header']}")
    print(f"recorded 0.6B, decline line {place}, declines, out of {n}: {counts['declined']}")
    print(f"recorded 0.6B, decline line {place}, declines on unanswerable items, out of {n_unanswerable}: "
          f"{by_kind['unanswerable']}")
    print(f"recorded 0.6B, decline line {place}, declines on answerable items, out of {n_answerable}: "
          f"{by_kind['answerable']}")
    if place == "last":   # printed once: the prose arm, below the floor, with no accuracy claim
        correct = sum(instructions.arm_scores("instructions-0-6b", "0.6b", instructions.ARMS_06B[arm], items)["correct"])
        print(f"recorded 0.6B, decline line last, correct out of {n} (below the 0.3 floor; no accuracy claim): {correct}")
```

Output:

```text
recorded 0.6B, decline line last, tool-call replies, out of 20: 0
recorded 0.6B, decline line last, clause IDs or headers where a value is asked (clause-ID items excluded), out of 20: 2
recorded 0.6B, decline line last, declines, out of 20: 1
recorded 0.6B, decline line last, declines on unanswerable items, out of 10: 1
recorded 0.6B, decline line last, declines on answerable items, out of 10: 0
recorded 0.6B, decline line last, correct out of 20 (below the 0.3 floor; no accuracy claim): 2
recorded 0.6B, decline line first, tool-call replies, out of 20: 0
recorded 0.6B, decline line first, clause IDs or headers where a value is asked (clause-ID items excluded), out of 20: 7
recorded 0.6B, decline line first, declines, out of 20: 13
recorded 0.6B, decline line first, declines on unanswerable items, out of 10: 10
recorded 0.6B, decline line first, declines on answerable items, out of 10: 3
```

Moving the decline line first raised the 0.6B's declines from 1 to 13 of 20.

Split by item kind, the line last gave 1 declines on the unanswerable items and 0 on the answerable ones. The line first gave 10 and 3.

The line first also raised the replies that give a clause ID or a header where a value is asked, from 2 to 7. A clause ID and a decimal value can look the same, so that count is a form count and may include a value that happens to match a clause ID. Tool-call replies were 0 with the line last and 0 with it first.

For the 0.6B, the counts by kind favour the line first for its form: it declined 10 of the unanswerable items, where the line last declined 1. On the answerable items, the line first gave declines that the chapter's definition calls false declines, and the line last gave none. The 0.6B's accuracy is below the floor, so the run doesn't say which placement answers better. The 0.6B's correct count with the line last is 2. That is below the 0.300 floor, so it is printed and makes no accuracy claim.

The chapter 3 instruction keeps the decline line last because the 4B was measured with the line last, not because the 0.6B declined less. Placement was not run on the 4B, because its run budget went to the arms in the next two sections.

**Working rule:** Keep the decline line where you measured it, and before you move it on your own model, count the declines on unanswerable and on answerable items for each placement. Put a tool rule in the instruction only when the request offers tools, since the 0.6B wrote tool calls to a tool that was never offered.

## Short against long {#short-against-long}

A longer instruction says more, and every call pays for every word of it. The instruction is a small part of each prompt. [Chapter 1's token count](#count-what-each-part-costs) shows that the clauses take most of the tokens. Three lengths of the same rules show how little the instruction's length moves the whole.

The short version drops the word "only" from the role, and drops "in the form the question asks" from the answer sentence. The long version keeps every rule and adds two sentences: one forbids general rail knowledge beyond the clauses, and one says a scoring program reads only the answer. Neither version adds a rule or changes the decline line.

Example `instruction-length` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The same rules written short, at the chapter 3 length, and long, on the 0.6B: the prompt's size in tokens and the form
errors its replies make, on the same 20 dev items. The 0.6B is under the accuracy floor, so the example counts form and
size and compares no accuracy."""
from lib import instructions   # lib first: threads and seeds are fixed before any library loads

items = instructions.items()
LENGTHS = (("short", "short"), ("chapter 3 length", "prose"), ("long", "long"))

for length, arm in LENGTHS:
    text = instructions.ARMS_06B[arm]
    replies = instructions.recorded_replies("instructions-0-6b", "0.6b", text, items)
    counts = instructions.form_counts(items, replies)
    print(f"prompt tokens, {length}, mean on the 0.6B tokenizer: {instructions.mean_prompt_tokens('0.6b', text, items):.0f}")
    print(f"recorded 0.6B, {length}, tool-call replies, out of {len(items)}: {counts['tool_call']}")
    print(f"recorded 0.6B, {length}, declines, out of {len(items)}: {counts['declined']}")
```

Output:

```text
prompt tokens, short, mean on the 0.6B tokenizer: 941
recorded 0.6B, short, tool-call replies, out of 20: 0
recorded 0.6B, short, declines, out of 20: 12
prompt tokens, chapter 3 length, mean on the 0.6B tokenizer: 952
recorded 0.6B, chapter 3 length, tool-call replies, out of 20: 0
recorded 0.6B, chapter 3 length, declines, out of 20: 1
prompt tokens, long, mean on the 0.6B tokenizer: 980
recorded 0.6B, long, tool-call replies, out of 20: 0
recorded 0.6B, long, declines, out of 20: 1
```

Length barely changed the prompt, but it changed the declines a great deal. The mean prompt was 941 tokens in the short version, 952 at the chapter 3 length and 980 in the long one, on the 0.6B's tokenizer. The spread is a few dozen tokens in a prompt of close to a thousand.

The 0.6B's declines on the same 20 items were 12 with the short version, 1 with the chapter 3 length and 1 with the long one. We read the short version's declines as coming mostly from its dropped "only". That is our reading, not a measurement. A change of a few words can shift how often the model declines, and a shift like that looks like a fix until you count the errors on the other side.

This run can't say whether the short version's declines were right. The 0.6B's accuracy is below the floor, and these are counts of form. The chapter keeps the chapter 3 length, because the 4B results use that text, and no measurement here favours another length.

## Structure and format sensitivity {#structure-and-format-sensitivity}

The same rules can be written as prose, as XML tags or as JSON. The paper reports that changing only the format of a prompt moved accuracy by up to 76 accuracy points on one open model, LLaMA-2-13B, and across several widely used open-source models ([Sclar and colleagues, ICLR 2024](https://arxiv.org/abs/2310.11324)). Anthropic's prompting guide, read on Dec 18, 2026, recommends XML tags to separate instructions from context ([the guide](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)). That guide is about the vendor's own models, and its advice is about clarity. This chapter doesn't measure clarity. It tests prose, XML tags and JSON, and it doesn't test Markdown headings.

The 0.6B ran all three forms. The 4B (Qwen3-4B-Instruct-2507) ran prose and JSON only, on the same 20 dev items, and the accuracy comparison below uses those items.

Example `four-structures` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The same rules written as prose, as XML tags and as JSON: each structure's prompt size, the 0.6B's form errors, and the
4B's accuracy on prose against JSON, with its paired interval, on the same 20 dev items. The 0.6B is under the accuracy
floor, so its replies give form and size only; XML is not run on the 4B (the adapter comparison is chapter 10's)."""
from lib import instructions, stats   # lib first: threads and seeds are fixed before any library loads

CH, EX = instructions.CHAPTER, "four-structures"
items = instructions.items()

for name in ("prose", "xml", "json"):
    text = instructions.ARMS_06B[name]
    replies = instructions.recorded_replies("instructions-0-6b", "0.6b", text, items)
    counts = instructions.form_counts(items, replies)
    print(f"prompt tokens, {name}, mean on the 0.6B tokenizer: {instructions.mean_prompt_tokens('0.6b', text, items):.0f}")
    print(f"recorded 0.6B, {name}, tool-call replies, out of {len(items)}: {counts['tool_call']}")
    print(f"recorded 0.6B, {name}, declines, out of {len(items)}: {counts['declined']}")

prose = instructions.arm_scores("instructions-4b", "4b", instructions.ARMS_4B["prose"], items)["correct"]
as_json = instructions.arm_scores("instructions-4b", "4b", instructions.ARMS_4B["json"], items)["correct"]
rate, lo, hi = stats.rate_interval(prose, f"{CH}/{EX}/prose-accuracy")
print("recorded 4B, prose, accuracy:", stats.fmt_rate(rate, lo, hi, len(items), "recorded 4B", "dev"))
rate, lo, hi = stats.rate_interval(as_json, f"{CH}/{EX}/json-accuracy")
print("recorded 4B, JSON, accuracy:", stats.fmt_rate(rate, lo, hi, len(items), "recorded 4B", "dev"))
diff, lo, hi = stats.paired_difference(as_json, prose, f"{CH}/{EX}/json-minus-prose")   # variant minus baseline (prose)
print("recorded 4B, JSON minus prose, paired:", stats.fmt_diff(diff, lo, hi, len(items), "recorded 4B", "dev"))
```

Output:

```text
prompt tokens, prose, mean on the 0.6B tokenizer: 952
recorded 0.6B, prose, tool-call replies, out of 20: 0
recorded 0.6B, prose, declines, out of 20: 1
prompt tokens, xml, mean on the 0.6B tokenizer: 971
recorded 0.6B, xml, tool-call replies, out of 20: 0
recorded 0.6B, xml, declines, out of 20: 0
prompt tokens, json, mean on the 0.6B tokenizer: 969
recorded 0.6B, json, tool-call replies, out of 20: 0
recorded 0.6B, json, declines, out of 20: 2
recorded 4B, prose, accuracy: 0.650 (95% interval 0.450 to 0.850; n = 20; recorded 4B; dev)
recorded 4B, JSON, accuracy: 0.750 (95% interval 0.550 to 0.900; n = 20; recorded 4B; dev)
recorded 4B, JSON minus prose, paired: no difference this run can detect at n = 20: +0.100 (95% interval 0.000 to 0.250; n = 20 paired; recorded 4B; dev)
```

On the 0.6B, structure moved the declines by at most one against prose. The prose instruction got 1 decline out of 20 items, the XML one got 0 declines out of 20 and the JSON one got 2 declines out of 20. No reply in any form was a tool call.

The three forms cost almost the same to send. Their prompts averaged 952 tokens as prose, 971 as XML and 969 as JSON. The JSON arm wrote the same three rules as JSON keys: a role, the answer form, and a key for the silent tariff that holds the decline wording. The XML arm wrapped each rule in its own tag. The rules say the same thing in every form, and the reply the model is asked for is the same too.

The 4B's accuracy is the comparison that counts here. Prose scored 0.650 (95% interval 0.450 to 0.850; n = 20; recorded 4B; dev). JSON scored 0.750 (95% interval 0.550 to 0.900; n = 20; recorded 4B; dev). Their paired difference, JSON minus prose, was no difference this run can detect at n = 20: +0.100 (95% interval 0.000 to 0.250; n = 20 paired; recorded 4B; dev). [Chapter 2's intervals](#intervals-over-items) explain how these intervals are drawn.

So on the 4B, this run detects no difference between the two forms. The interval on the difference starts at zero, and 20 items can't tell a small gain from none. The chapter doesn't claim JSON is better, and it doesn't claim prose is.

**Working rule:** Write the rules in whichever form your team maintains. This run found no accuracy difference between prose and JSON rules on the 4B. A program that reads the reply is a separate question: ask for a JSON reply, and check that it parses. Chapter 8 covers that, and this run doesn't test it. The chapter keeps prose because chapters 4 to 9 use it, not because a measurement favours it.

## Saying when the tariff is silent {#saying-when-the-tariff-is-silent}

A tariff answers some questions and not others. Questions it doesn't answer should get one fixed reply, `NOT IN TARIFF`, and the instruction says so in its last line. A decline is an answer, scored like any other. [Chapter 1](#score-the-answers) defines the two errors this section measures, and it uses them as defined there. Each error has its own denominator: the rate of false answers is over the unanswerable items, and the rate of false declines is over the answerable ones.

Measuring both is the point. A rule that makes a model decline more lowers false answers and raises false declines, and an accuracy score over both kinds of item can't show which error changed. Abstention research makes the same point. A 2025 preprint, [AbstentionBench](https://arxiv.org/abs/2506.09038), reports that reasoning fine-tuning makes models abstain less, and that a carefully written system prompt raises abstention in practice without resolving the underlying problem.

Example `decline-both-errors` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The 4B's two errors on the same 20 dev items: false answers on the 10 unanswerable items, with the decline rule and without
it, and false declines on the 10 answerable items. Each rate is over its own denominator, with its interval; each
difference is paired on the same items and prints as no difference where its interval covers zero. Accuracy is over all 20.
The unanswerable items are five underlying questions asked on different dates; the printed counts say which replies the
false answers were, and whether the gold clause of each false decline was in the top five clauses the prompt held."""
from lib import instructions, stats   # lib first: threads and seeds are fixed before any library loads

CH, EX = instructions.CHAPTER, "decline-both-errors"
items = instructions.items()
arms = {name: instructions.arm_scores("instructions-4b", "4b", text, items) for name, text in instructions.ARMS_4B.items()}
prose, bare = arms["prose"], arms["prose-no-decline"]


instructions.print_error_counts(items, prose, bare)
rate, diff = instructions.printers(f"{CH}/{EX}", "recorded 4B")
rate("false answers, unanswerable, with the decline rule", "unanswerable-false-answers-prose",
     instructions.subset(prose["false_answer"], items, True), "dev, unanswerable")
rate("false answers, unanswerable, without the decline rule", "unanswerable-false-answers-bare",
     instructions.subset(bare["false_answer"], items, True), "dev, unanswerable")
diff("false answers, without the rule minus with it", "unanswerable-false-answers-difference",
     instructions.subset(bare["false_answer"], items, True), instructions.subset(prose["false_answer"], items, True),
     "dev, unanswerable")
rate("false declines, answerable, with the decline rule", "answerable-false-declines-prose",
     instructions.subset(prose["false_decline"], items, False), "dev, answerable")
rate("false declines, answerable, without the decline rule", "answerable-false-declines-bare",
     instructions.subset(bare["false_decline"], items, False), "dev, answerable")
diff("false declines, without the rule minus with it", "answerable-false-declines-difference",
     instructions.subset(bare["false_decline"], items, False), instructions.subset(prose["false_decline"], items, False),
     "dev, answerable")
rate("accuracy, prose with the decline rule", "accuracy-prose", prose["correct"], "dev, all 20")
rate("accuracy, JSON with the decline rule", "accuracy-json", arms["json"]["correct"], "dev, all 20")
rate("accuracy, without the decline rule", "accuracy-bare", bare["correct"], "dev, all 20")
diff("accuracy, JSON minus prose", "accuracy-json-difference", arms["json"]["correct"], prose["correct"], "dev, all 20")
diff("accuracy, without the rule minus prose", "accuracy-bare-difference", bare["correct"], prose["correct"], "dev, all 20")
```

Output:

```text
recorded 4B, dev items in the comparison: 20
recorded 4B, dev items in the comparison, unanswerable: 10
recorded 4B, dev items in the comparison, answerable: 10
recorded 4B, unanswerable items, distinct underlying questions, out of 10: 5
recorded 4B, false answers without the decline rule, replies that are no, out of 10: 10
recorded 4B, false answers without the decline rule, other replies, out of 10: 0
recorded 4B, false declines with the decline rule, answerable items, out of 10: 4
recorded 4B, false declines with the decline rule, gold clause in the top five, out of 4: 1
false answers, unanswerable, with the decline rule: 0.000 (95% interval 0.000 to 0.000; n = 10; recorded 4B; dev, unanswerable)
false answers, unanswerable, without the decline rule: 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, unanswerable)
false answers, without the rule minus with it: +1.000 (95% interval 1.000 to 1.000; n = 10 paired; recorded 4B; dev, unanswerable)
false declines, answerable, with the decline rule: 0.400 (95% interval 0.100 to 0.700; n = 10; recorded 4B; dev, answerable)
false declines, answerable, without the decline rule: 0.000 (95% interval 0.000 to 0.000; n = 10; recorded 4B; dev, answerable)
false declines, without the rule minus with it: -0.400 (95% interval -0.700 to -0.100; n = 10 paired; recorded 4B; dev, answerable)
accuracy, prose with the decline rule: 0.650 (95% interval 0.450 to 0.850; n = 20; recorded 4B; dev, all 20)
accuracy, JSON with the decline rule: 0.750 (95% interval 0.550 to 0.900; n = 20; recorded 4B; dev, all 20)
accuracy, without the decline rule: 0.300 (95% interval 0.100 to 0.500; n = 20; recorded 4B; dev, all 20)
accuracy, JSON minus prose: no difference this run can detect at n = 20: +0.100 (95% interval 0.000 to 0.250; n = 20 paired; recorded 4B; dev, all 20)
accuracy, without the rule minus prose: no difference this run can detect at n = 20: -0.350 (95% interval -0.650 to 0.000; n = 20 paired; recorded 4B; dev, all 20)
```

Without the decline rule, the 4B's replies to the unanswerable items were all false answers: the false-answer rate was 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, unanswerable). The interval is a single point at 1.000 because every unanswerable item is a false answer, and a bootstrap can't express doubt when every item falls on one side. With a set this small, the true rate could still be well below 1. With the rule, the same items gave 0.000 (95% interval 0.000 to 0.000; n = 10; recorded 4B; dev, unanswerable).

The replies themselves were the reply `no`: 10 of 10 were `no`, and 0 were anything else. Most of the unanswerable questions are yes-or-no questions about an offer the tariff never mentions, such as whether there is a discount for passengers who arrive by taxi. The two questions that need a value, a fare for a hoverboard and a coach replacement fee, also got `no`. For a question like the taxi one, `no` and `NOT IN TARIFF` are close, and only the item set says which one is right. Under the book's definition, all of these are false answers, because each is a reply other than the decline. A false answer is the harder error to catch in production, because its reply reads like any other answer. Here it was a plain `no`, and a reviewer has to check it against the tariff.

A false decline is easier to count, because the decline is one fixed string that a log can search for.

The rule has a price, and it falls on the answerable items. With the rule, the 4B declined answerable items at a false-decline rate of 0.400 (95% interval 0.100 to 0.700; n = 10; recorded 4B; dev, answerable). Without the rule it declined none: 0.000 (95% interval 0.000 to 0.000; n = 10; recorded 4B; dev, answerable). The interval on that rate is wide, and this set can't say whether the price is small or large. Of the 4 false declines, 1 had a gold clause among the five clauses the prompt held. For the others, the model didn't see the clause that answers the question, so the decline may be the honest reply to what it was given. Chapter 5 measures how often the top five keep the gold clause.

The two paired differences keep the result in the errors' own terms. Without the rule, false answers were higher by +1.000 (95% interval 1.000 to 1.000; n = 10 paired; recorded 4B; dev, unanswerable). Without the rule, false declines changed by -0.400 (95% interval -0.700 to -0.100; n = 10 paired; recorded 4B; dev, answerable). Both intervals exclude zero, so the rule's effect on each error is a difference this run can detect.

Accuracy over all the items is the number a dashboard shows, and it can't show the trade inside the two errors. Prose with the rule scored 0.650 (95% interval 0.450 to 0.850; n = 20; recorded 4B; dev, all 20), and the same instruction without the rule scored 0.300 (95% interval 0.100 to 0.500; n = 20; recorded 4B; dev, all 20). Their paired difference is no difference this run can detect at n = 20: -0.350 (95% interval -0.650 to 0.000; n = 20 paired; recorded 4B; dev, all 20). The printed line says no difference this run can detect at n = 20, and its interval reaches zero. So accuracy shows no difference here, though the rule removed every false answer on the unanswerable items and added 4 false declines on the answerable ones.

**Working rule:** Give the model one fixed reply for the items the tariff doesn't answer, state that reply in the instruction, and count both errors, each over its own items, before you keep the change. A rule that cuts false answers can cost false declines, so both numbers belong in the result. Accuracy alone doesn't say which error you bought.

## Delimiters and untrusted text {#delimiters-and-untrusted-text}

A delimiter marks where a block of text, such as a tool result, starts and ends. The instruction in this chapter is plain sentences and needs none. From chapter 6 on, each tool result enters the prompt as a tool message, which the pinned chat template wraps in one pair of markers; [chapter 6](#tool-results-in-the-context) shows them. There the purpose is clarity: a delimiter shows where a block stops, and it doesn't show that the block is safe to follow. For prompt injection, meaning instructions planted in text the assistant reads, including text from outside the conversation, read [Securing LLM Applications and Agents' chapter 4](https://rollingedition.com/securing-llm-applications-and-agents/s/delimiters-and-spotlighting) before you rely on delimiters. This chapter doesn't test it.

## Which instruction to keep {#which-instruction-to-keep}

Keep the chapter 3 instruction: the role, the answer forms in prose, and the decline line last. Its last line reads `If the tariff does not say, reply exactly: NOT IN TARIFF`. Four sections support its parts, and each support is a count of form or of errors, not an accuracy claim.

- The decline rule stays, as [the silent-tariff section](#saying-when-the-tariff-is-silent) shows. Without it, the 4B's replies to the unanswerable items were all false answers. Its cost is the false declines, which the working rule tells you to count.
- Prose stays as the form, as [the structure section](#structure-and-format-sensitivity) shows. On the 4B it showed no difference from JSON that this run can detect.
- The decline line stays last, as [the placement section](#where-a-rule-goes) shows. The 4B was measured with it last, and the 0.6B's counts by kind don't show that last is better.
- The chapter 3 length stays, as [the length section](#short-against-long) shows. The 4B results use that text, and no measurement here favours another length.

Production goes wrong in four ways, and a casual read of one reply catches none of them. The first is the rule that goes missing: the assistant gives a value for a question the tariff doesn't answer. No log marks that reply, so label a sample of replies to questions the tariff doesn't answer. The second is the rule that overcorrects, so the traveller is told the tariff is silent about a fare it lists. Count the declines on answerable items and check a sample against the tariff. The third is the tool rule that outlives its tools: a tool rule with no tools offered gave tool calls on every reply in the pilot, so count replies that open a JSON object on a plain question. The fourth is a change judged by accuracy alone. A change can move the declines in one direction and the false answers in the other, so count both errors.

Unlike chapter 2's, these results rest on two models, and the 0.6B's are counts of form. On another model, the decline rule is still the first thing to measure. Run the decline items with and without the line, and count both errors, each over its own items. The 0.6B's placement and length counts describe its own form habits, so they don't carry over to a model that writes differently.

The decisions this chapter made:

- The decline rule stays, and it separates a silent tariff from an answer the tariff never gave.
- A tool rule is decided by whether the request offers tools.
- The instruction is in prose, with the decline line last, because the 4B was measured that way. Write the rules in the form your team maintains, and ask for a JSON reply only when a program parses it.
- The chapter 3 instruction is the one chapters 4 to 9 use. Chapter 10 may change it, on measurements.
- A change to the instruction is judged on both errors, not on accuracy alone.
