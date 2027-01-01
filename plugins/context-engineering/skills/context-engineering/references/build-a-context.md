---
title: "Context Engineering"
chapter: "Build a context and score what it gets right"
chapter_id: build-a-context
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/build-a-context
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Build a context and score what it gets right,” chapter 1 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/build-a-context. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Build a context and score what it gets right

By the end of this chapter you can assemble a first context for a travel assistant, count what each part of it costs in tokens, and score its answers in code. You'll also see where that first version breaks, and which later chapter fixes each break.

The assistant works for Ostrell Rail, a railway that this book invents for its case. Every answer has to come from the tariff, from a tool the assistant can call, or from the conversation so far. Getting the answer right is half the job. The other half is what the model is given to read, and what that costs.

## What the travel assistant must answer {#what-the-assistant-answers}

Ostrell Rail is generated, not copied. Its data comes from one seed, and no real operator, station, fare or person appears in it. Its tariff holds 160 numbered clauses in 12 parts. Each clause has an ID such as `7.12`, which means clause 12 of part 7. Each clause also belongs to one of two versions: `tariff-2027-01`, in force from 2027-01-04, and `tariff-2027-07`, in force from 2027-07-05. The second version changes the values of some clauses, so the same question can have a different answer depending on the date of the trip.

The generator writes each clause from a template, with variation in its wording. It also plants near misses: pairs of clauses on the same topic under different conditions, such as delay compensation on day lines against night lines, or refunds before departure against refunds after it. A [context](#build-the-first-context) that holds the wrong member of a pair answers a question about the wrong conditions. The tariff is also large. Counted with the [tokenizer](#count-with-the-pinned-tokenizer) of the recorded 4B (Qwen3-4B-Instruct-2507), a model whose replies were recorded once, so the examples replay them and run no model, its text runs to 26,299 tokens in the first version and 26,302 in the second.

The items the chapter scores come in four kinds. A `policy` item is a question the tariff answers, given as a value, a yes or no, or a clause ID; its correct reply may be a [decline](#score-the-answers) when the tariff is silent. A `tools` item calls for the assistant to do something through one of its tools. A `history` item concerns something said earlier in the conversation. A `memory` item concerns facts kept across sessions. Chapter 1 uses the first three kinds.

A policy item that the tariff answers also names its evidence. A gold clause is a clause of a document marked, in a test set, as holding the evidence for a question's right answer. Search is scored by whether it finds the gold clauses. In the tariff, they are the clauses that the item's answer rests on: one for most items, and two for a question that compares two fares or rules.

The items are divided into three splits: train, dev and held-out. The train items supply [chapter 4's examples](#shots-and-what-they-cost), since the book trains no model. A dev split, or validation split, is the part of a dataset used to compare versions and choose settings while a system is being built. It's kept apart from the training data and from the test split, which gives the final score. So the dev items are the ones you may read while choosing a context, and they're the only ones this chapter scores. No reply to a held-out item is scored until [chapter 10](#dev-gain-and-held-out). A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data.

Start with the case's counts: how many clauses each version holds, how long the tariff is in tokens, how many tools the first context offers, and how the items split. Every later example draws on these counts.

Example `load-the-railway` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The railway case as the book ships it: how many tariff clauses there are, how long each tariff text is in tokens, how
many tools the v0 list offers, and how many task items of each kind fall in each split. Every later example draws from
these, so the counts come first."""
from lib import context                         # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

SPLITS = ("dev", "held-out", "train")
KINDS = ("policy", "tools", "history", "memory")

clauses = context.load_clauses()
tok = Tokens("4b")  # the 4B's tokenizer: the same counts the recorded 4B was given
print("tariff clause records, both versions:", len(clauses))
for version in sorted({c["version"] for c in clauses}):
    print(f"clause records in {version}:", sum(c["version"] == version for c in clauses))
print("distinct clause IDs:", len({c["id"] for c in clauses}))
print("parts:", len({c["part"] for c in clauses}))
for version in sorted({c["version"] for c in clauses}):
    # The tariff as text, the way the prompt holds it; a token is what the tokenizer counts, not a word.
    text = (context.DATA / "tariff" / f"{version}.txt").read_text(encoding="utf-8")
    print(f"tokens in the {version} tariff text:", f"{tok.count(text):,}")
print("tools in the v0 list:", len(context.load_tools()))
for kind in KINDS:
    counts = {split: len(context.load_items(kind, split=split)) for split in SPLITS}
    print(f"{kind} items, dev {counts['dev']}, held-out {counts['held-out']}, train {counts['train']}")
```

Output:

```text
tariff clause records, both versions: 320
clause records in tariff-2027-01: 160
clause records in tariff-2027-07: 160
distinct clause IDs: 160
parts: 12
tokens in the tariff-2027-01 tariff text: 26,299
tokens in the tariff-2027-07 tariff text: 26,302
tools in the v0 list: 12
policy items, dev 100, held-out 50, train 50
tools items, dev 60, held-out 30, train 30
history items, dev 50, held-out 25, train 25
memory items, dev 30, held-out 15, train 15
```

The whole tariff, if it were sent, would be 26,299 tokens before any question is asked. The run also shows the context's tools: 12 of them, offered on every call. The tool list is part of the prompt, so it costs tokens on every question, whether or not a tool is needed.

## Build the first context by concatenation {#build-the-first-context}

A context, for a language model, is everything that the model reads on one call: the instructions, the descriptions of its tools, the conversation so far, any documents added and the question. Beyond its training, that's all it has to answer from. Here it runs from the system message to the question, rendered through the model's [chat template](#overhead-from-the-chat-template). The word means something narrower in one other Rolling Edition book, *A Primer on Search Relevance*, which uses it for the retrieved text placed in a prompt, one part of a context here. Anthropic's engineering post on context engineering, from Sep 29, 2025, describes the practice as choosing what goes into the tokens a model sees on each call, and treats context as a finite resource whose extra tokens earn less each time. [The post](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) is the framing this book starts from.

We call the first context v0. It's the only context this chapter builds, and it's built by concatenation: its parts are joined one after another, with nothing chosen beyond a simple rule. The system message holds three parts in this order: the instructions, the tariff clauses that a keyword filter keeps, and the list of all twelve tools. The conversation's turns follow as messages of their own. The question comes last, as the final user message, unless the last turn of the conversation already is the question, in which case it isn't asked twice.

The filter is deliberately simple. A clause is kept when one of its title's content words, lower-cased letters and digits without common English words, is also a content word of the question. Sixteen title words are left out as well: those that occur in more than a tenth of all clause titles, such as line, day, night, fee and refund. Kept clauses keep their ID order across both versions, so the order of the tariff, not the order of relevance, decides where each one lands. Each kept clause goes into the system message behind a header line in the form `[ID, version, in force from date]`, with its text after the header.

The instructions are short. They say what the assistant answers from, that a reply is the answer alone, in the form the question calls for, and that when the tariff is silent the reply is exactly `NOT IN TARIFF`. They also say when to call a tool. The text is written once and never compared with another version. Nothing in v0 tests it.

The chat template then turns those messages into the one string the model reads. The layout comes from the tokenizer files published with the recorded 4B's model, [Qwen3-4B-Instruct-2507 on the Hugging Face Hub](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507). Each message sits between role markers, and the reply opens with a marker of its own. Here is the shape of a prompt with a system message and one question:

```
<|im_start|>system
the instructions, the kept clauses and the tools<|im_end|>
<|im_start|>user
the question<|im_end|>
<|im_start|>assistant
```

The markers are tokens with fixed IDs in that tokenizer, so they count against the budget like any word of the text. The template adds them, so they never appear in any part that the code builds.

## Count what each part costs {#count-what-each-part-costs}

A [token](#what-a-token-is) is the unit a tokenizer cuts text into, and a count is how many of those units a text takes. Chapter 2 compares tokenizers; here a count is what the recorded 4B's tokenizer returns for a whole prompt, chat template included. In this book, the token bill is the number of tokens that each part of a prompt takes up, such as the instructions, the tools and the conversation, together with their total.

The pilot is the 40 dev items that the recording covers: policy, tools and history items. The next example counts one item's prompt part by part, then the total for every item in the pilot. It runs no model, so its numbers are the same on every run.

Example `context-v0-token-bill` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Context v0's token bill: the tokens in each part of one item's prompt, then the median and largest prompt over the 40
dev items of chapter 1's pilot. Counts only; no model runs, so the bill is the same on every run."""
from lib import context, pilot                  # lib first: threads and seeds are fixed before any library loads
import statistics

from lib.tokens import Tokens

tok = Tokens("4b")
items = pilot.pilot_items()
print("items in the pilot:", len(items))

# One policy item, part by part. The template line is what the chat format adds around the parts.
first = items[0]
for name, tokens in context.rows(context.build(first), tok):
    print(f"{name}, tokens for {first['item_id']}:", f"{tokens:,}")

# The whole prompt for every item. Only the total is kept per item: the parts are shown above for one.
built = [(item, context.build(item)) for item in items]
totals = {item["item_id"]: context.rows(ctx, tok)[-1][1] for item, ctx in built}
# With an even count the median falls between two items. median_low keeps the answer a whole number of tokens.
print("median total prompt over the pilot, tokens:", f"{statistics.median_low(totals.values()):,}")
smallest_id, smallest = min(totals.items(), key=lambda pair: (pair[1], pair[0]))
print("smallest total prompt over the pilot, tokens:", f"{smallest:,}", "for", smallest_id)
largest_id, largest = max(totals.items(), key=lambda pair: (pair[1], pair[0]))
print("largest total prompt over the pilot, tokens:", f"{largest:,}", "for", largest_id)

# Gold clauses: the items with gold clauses (policy and history items with clauses, not tools) whose kept clauses lack
# the gold clause, and of those, the ones that kept the other tariff version's copy of a gold clause instead.
with_gold = [(item, ctx) for item, ctx in built if context.gold_present(item, ctx) is not None]
missing = [(item, ctx) for item, ctx in with_gold if not context.gold_present(item, ctx)]
other_copy = [(item, ctx) for item, ctx in missing
              if any(c["id"] in item["gold_clauses"] and c["version"] != item["gold_version"] for c in ctx.kept_clauses)]
print("items with a gold clause whose kept clauses lack it:", f"{len(missing)} of {len(with_gold)}")
print("of those, items that kept the other version's copy of a gold clause:", f"{len(other_copy)} of {len(missing)}")
```

Output:

```text
items in the pilot: 40
instructions, tokens for policy-0001: 140
clauses, tokens for policy-0001: 10,516
tools, tokens for policy-0001: 1,829
conversation, tokens for policy-0001: 0
question, tokens for policy-0001: 27
template and joins, tokens for policy-0001: 19
total prompt, tokens for policy-0001: 12,531
median total prompt over the pilot, tokens: 7,611
smallest total prompt over the pilot, tokens: 2,019 for policy-0119
largest total prompt over the pilot, tokens: 14,514 for history-0072
items with a gold clause whose kept clauses lack it: 2 of 22
of those, items that kept the other version's copy of a gold clause: 0 of 2
```

The clauses are most of the first policy item's prompt: 10,516 of its 12,531 tokens. The instructions, the tools and the question make up most of the rest. The template and joins, the chat format's markers and the headings and line breaks that join the parts, take 19. The row is kept apart so that the markers stay visible as a cost of their own. A policy item has no conversation, so that row is empty.

The pilot shows that the size is not fixed. Across its forty items the median prompt holds 7,611 tokens. Counted in tokens, the smallest prompt is 2,019 for policy-0119 and the largest is 14,514 for history-0072, a history item. v0 sets no budget, so no rule caps how large one prompt may become.

## Score the answers in code {#score-the-answers}

A token count says what a context costs. It says nothing about whether the model answered well. For that, each reply is compared with the item's gold answer in code, and the matches are counted. A policy reply is right only when, trimmed of spaces and a final full stop, it equals the gold answer. Numbers are compared as numbers, and yes or no ignores case. A clause ID must match exactly (`examples/lib/score.py`). A tool item is right only when the tool name is right and every gold argument matches.

Some questions have no answer in the tariff, and the right reply says so. A decline is a reply in which a system says it can't answer from what it has, instead of guessing. Also called abstention, it's the right result for a question its data doesn't cover. The travel assistant has one fixed form for it, `NOT IN TARIFF`, and it is scored as an answer like any other.

An assistant that may decline can go wrong in two ways, and each is counted over its own denominator. A false decline, or false refusal, is a reply in which an assistant says it can't answer a question it should have answered. It's counted apart from false answers, because a change that makes one of them rarer often makes the other more common. Here a false decline is `NOT IN TARIFF` on an item the tariff does answer.

The opposite error is an answer where there is none to give. A false answer is a reply that gives an answer when the system should have declined, because its sources don't contain one. The rate of false answers shows how often a system answers anyway instead of declining. Here a false answer is any reply but the decline on an item the tariff doesn't answer.

The replies come from a recording made earlier. The recorded 4B was run on each exact prompt that [v0](#build-the-first-context) sends, and the example looks each prompt up, so it reads the replies and runs no model.

Example `score-v0-recorded` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Context v0's answers from the recorded 4B, scored in code: correct out of the 40 dev pilot items, by kind, with the two
declined-form errors counted apart. The replies come from the recording; no model runs, so the counts are the same on
every run. There is no interval yet; chapter 2 adds one."""
import json

from lib import context, pilot, score          # lib first: threads and seeds are fixed before any library loads

# The station IDs the railway has (network/stations.json), and the schema's pattern for a station argument.
STATIONS = {s["station_id"] for s in json.loads((context.DATA / "network" / "stations.json").read_text(encoding="utf-8"))}
STATION_PATTERN = "^st-[0-9]{3}$"
TOOLS = {tool["name"]: tool for tool in json.loads((context.DATA / "tools" / "catalogue.json").read_text(encoding="utf-8"))}


def station_arguments(item: dict, reply: str) -> list[tuple[str, bool]]:
    """Each station argument the schema of the item's right tool names, as the reply gives it, with whether it is a real
    station ID."""
    schema = TOOLS[item["tool"]]["parameters"]["properties"]
    call = score.parse_call(reply) or {}
    given = call.get("arguments") if isinstance(call.get("arguments"), dict) else {}
    return [(f"{name} {given[name]}", str(given[name]).strip() in STATIONS)
            for name, spec in schema.items() if spec.get("pattern") == STATION_PATTERN and name in given]


items = pilot.pilot_items()
replies = pilot.recorded_replies(items)
scores = pilot.score_pilot(items, replies)

whole = score.summarise(items, scores)
print(f"recorded 4B, v0, dev pilot, all kinds, correct out of {whole['items']}: {whole['correct']}")
for kind in ("policy", "tools", "history"):
    of_kind = [(it, s) for it, s in zip(items, scores) if it["kind"] == kind]
    counts = score.summarise([it for it, _ in of_kind], [s for _, s in of_kind])
    print(f"recorded 4B, v0, dev pilot, {kind}, correct out of {counts['items']}: {counts['correct']}")
    if kind == "tools":
        # A tool item is right when the tool name is right (tool) and every gold argument matches (args).
        print(f"recorded 4B, v0, dev pilot, tools, right tool out of {counts['items']}: {counts['tool']}")
        print(f"recorded 4B, v0, dev pilot, tools, right arguments out of {counts['items']}: {counts['args']}")
        # Each tool item's station arguments, as the reply gives them; an item is real when every one is a station ID.
        real = 0
        for item, reply in zip(items, replies):
            if item["kind"] != "tools":
                continue
            found = station_arguments(item, reply)
            real += bool(found) and all(ok for _, ok in found)
            labels = [f"{text} {'real' if ok else 'not real'}" for text, ok in found]
            print(f"{item['item_id']}, station arguments:", "; ".join(labels) or "none given")
        print("tool items whose station arguments are all real station IDs:", f"{real} of {counts['items']}")

# The declined form is counted two ways, each over its own denominator (plan 7.1).
print(f"answerable items: {whole['answerable']}")
print(f"false declines: {whole['false_declines']}")
print(f"false answers: {whole['false_answers']} of {whole['unanswerable']} unanswerable items")
```

Output:

```text
recorded 4B, v0, dev pilot, all kinds, correct out of 40: 18
recorded 4B, v0, dev pilot, policy, correct out of 25: 14
recorded 4B, v0, dev pilot, tools, correct out of 10: 0
recorded 4B, v0, dev pilot, tools, right tool out of 10: 6
recorded 4B, v0, dev pilot, tools, right arguments out of 10: 0
tools-0026, station arguments: destination st-452 not real; origin st-101 not real
tools-0040, station arguments: none given
tools-0044, station arguments: none given
tools-0051, station arguments: destination st-002 real; origin st-001 real
tools-0057, station arguments: destination st-002 real; origin st-001 real
tools-0058, station arguments: destination st-002 real; origin st-001 real
tools-0068, station arguments: none given
tools-0074, station arguments: destination st-452 not real; origin st-108 not real
tools-0089, station arguments: none given
tools-0112, station arguments: destination st-002 real; origin st-001 real
tool items whose station arguments are all real station IDs: 4 of 10
recorded 4B, v0, dev pilot, history, correct out of 5: 4
answerable items: 27
false declines: 4
false answers: 0 of 3 unanswerable items
```

The 4B answers a little over half of the policy items: 14 of the 25 are right, and 4 of the five history items.

Tools are where v0 fails outright. Every item gets all twelve tools, and the model picks the right tool on 6 of the 10. It gets the arguments right 0 times. Several tools take a station ID, and the tool schema requires one, such as `st-030`. v0 lists no stations, so the model has no list to copy from.

Only 4 of 10 tool items give station arguments that are all real IDs, and those four replies all give `st-002` and `st-001`.

The 4B declines 4 of its 27 answerable items, and the count covers policy and history items. Not every decline is the model's miss: the filter dropped the gold clause on 2 of 22 policy items with a gold clause, so the context held no answer for them. A false decline is the error a traveller meets first: the tariff answers, and the assistant says it's silent. Of the unanswerable items, the model gives a value on 0 of 3 unanswerable items, which is too few to show much.

One result needs its own reading, because it comes from a different model. The live 0.6B (Qwen3-0.6B) is not the recorded 4B. It's a much smaller model, run live in the example below on two threads, and it gets no tools. Its instructions drop the tool rule, the paragraph that tells the model when to call a tool and in what form, and its first sentence names only the clauses and the conversation. So the 0.6B gets `INSTRUCTIONS_NO_TOOLS`, and the clauses and the question are the same as the 4B's.

The four items are the four smallest dev policy items, by prompt size, whose kept clauses include the gold clause. A context without the gold clause gives the model nothing to answer from, so the example skips those items. It decodes greedily, so each run gives the same replies. The example runs four questions, because the run must finish in under 90 seconds on a small machine.

Example `live-small-model` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3 · torch 2.16.0+cpu · transformers 5.27.1), passing in Edition 2027.01.2:

```python
"""The live 0.6B answers four dev policy questions with no tools offered and the one-line instructions. Each reply is
printed beside its gold answer, then the count correct and the near ties: replies whose first answer token led the
runner-up by less than 0.2 logits. A tiny model's answers, not chapter 3's recorded 0.6B: expect about one right."""
from lib import SEED, context, score                        # lib first: threads and seeds are fixed before torch loads
import torch
from transformers import AutoModelForCausalLM

from lib.tokens import MODELS, Tokens, hf_file

NEAR_TIE = 0.2      # logits; provisional, set in the plan (6.3)
SHORT = 32          # new tokens at most: the pilot's limit for a short answer
torch.set_num_threads(2)                            # the live 0.6B runs at two threads, as the probe measured
torch.manual_seed(SEED)

tok = Tokens("0.6b")  # the 0.6B's own chat template, with thinking off
pool = context.eligible(context.load_items("policy", split="dev"))


def no_tools(item: dict) -> list[dict]:
    return context.build(item, tools=[], instructions=context.INSTRUCTIONS_NO_TOOLS).messages


# The four smallest prompts whose kept clauses include the gold clause: a context without it gives the model nothing
# to answer from. Sorted by prompt tokens, then item ID so ties come out the same on every run.
answerable = [item for item in pool if context.gold_present(item, context.build(item, tools=[]))]
sized = sorted(((tok.count_chat(no_tools(item)), item["item_id"], item) for item in answerable),
               key=lambda t: (t[0], t[1]))
chosen = sized[:4]
# Four, not six: six answerable prompts took over 90 s on this machine (2 threads), the gate for a live example.
print("largest of the four, prompt tokens:", f"{chosen[-1][0]:,}")

# Snapshot directory of the pinned 0.6B, read offline; the weights were fetched when the runtime was built.
revision = MODELS["0.6b"]["template_revision"]
weights = hf_file("Qwen/Qwen3-0.6B", revision, "model.safetensors").parent
model = AutoModelForCausalLM.from_pretrained(weights, dtype=torch.float32, local_files_only=True)
model.eval()

correct, near_ties = 0, 0
for count, item_id, item in chosen:
    ids = tok.encode_chat(no_tools(item))
    with torch.no_grad():
        # Greedy decoding: the same reply each run. Scores are kept so the margin of the first answer token can be read.
        out = model.generate(torch.tensor([ids]), max_new_tokens=SHORT, do_sample=False,
                             output_scores=True, return_dict_in_generate=True)
    reply = tok.tokenizer.decode(out.sequences[0][len(ids):].tolist(), skip_special_tokens=True)
    top_two = torch.topk(out.scores[0][0], 2).values
    margin = float(top_two[0] - top_two[1])
    near = margin < NEAR_TIE
    near_ties += near
    right = score.score_item(item, reply)["correct"]
    correct += right
    print(f"{item_id}, reply {reply.strip()!r}, gold {item['answer']!r}, "
          f"{'right' if right else 'wrong'}, prompt tokens {count:,}, {'near tie' if near else 'clear'}")

print("live 0.6B, no tools, correct out of 4:", correct)
print("near ties, first answer token under 0.2 logits apart, out of 4:", near_ties)
```

Output:

```text
largest of the four, prompt tokens: 2,175
policy-0140, reply 'yes', gold 'no', wrong, prompt tokens 1,011, clear
policy-0050, reply 'yes', gold '46', wrong, prompt tokens 1,765, clear
policy-0183, reply '[2.4, tariff-2027-01, in force from 2027-01-04] The published', gold '2.4', wrong, prompt tokens 2,142, clear
policy-0144, reply '[4.1, tariff-2027-01, in force from 2027-01-04] YES', gold '2.80', wrong, prompt tokens 2,175, clear
live 0.6B, no tools, correct out of 4: 0
near ties, first answer token under 0.2 logits apart, out of 4: 0
```

The live 0.6B got 0 of its four right. That is the result, and this chapter didn't tune the four to change it. Two of the replies open with a clause's header, with its ID, version and date, and then add words, where only the value belongs. Two are a bare `yes`: one where the gold answer is `no`, and one where it is `46`. None of the four is right. The header replies can't match, because the scorer takes only the bare value. Each prompt held the gold clause, which favours the model, and the near ties count is 0, so the model was not torn between answers either. The largest of the four prompts runs to 2,175 tokens.

Example `score-small-recorded` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The recorded 0.6B with no tools and the instructions without the tool rule, on the 25 dev pilot policy items: correct
out of 25, and how many replies give a clause ID or a clause header where a value is asked (clause-ID items excluded).
The replies come from the recording; no model runs, so the counts are the same on every run."""
import re

from lib import context, pilot, replay                  # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

HEADER = re.compile(r"^\[?\d+\.\d+,\s*tariff-")         # "[4.12, tariff-2027-01, in force from ...]" or "1.4, tariff-2027-01, ..."
CLAUSE_IDS = {clause["id"] for clause in context.load_clauses()}

items = [item for item in pilot.pilot_items() if item["kind"] == "policy"]
tok = Tokens("0.6b")                                     # thinking off, as the recording rendered it
recorded = replay.Replay(name="pilot-notoolrule-0-6b")
replies = [recorded.answer(tok.encode_chat(context.build(item, tools=[], instructions=context.INSTRUCTIONS_NO_TOOLS).messages))
           for item in items]
scores = pilot.score_pilot(items, replies)

print(f"recorded 0.6B, no tools, no tool rule, dev pilot, policy, correct out of {len(items)}:",
      sum(score["correct"] for score in scores))
valued = [reply for item, reply in zip(items, replies) if item["answer_type"] != "clause_id"]
names_clause = [reply for reply in valued if reply.strip() in CLAUSE_IDS or HEADER.match(reply.strip())]
print(f"recorded 0.6B, no tools, no tool rule, dev pilot, clause ID or header where a value is asked, out of {len(valued)}:",
      len(names_clause))
```

Output:

```text
recorded 0.6B, no tools, no tool rule, dev pilot, policy, correct out of 25: 5
recorded 0.6B, no tools, no tool rule, dev pilot, clause ID or header where a value is asked, out of 23: 15
```

The recorded 0.6B, given the instructions without the tool rule and no tools, gets 5 of the 25 policy questions right. Of the 23 questions whose answer is a value rather than a clause ID, its replies name a clause ID or a clause header in 15 of them. Most of its misses name the clause instead of reading it, so the instructions reach the form of its replies and not the value. The 4B carries the book's accuracy results, and the 0.6B shows what instructions, tools and examples do to a reply's form. A model too small to read the tariff is a finding about what a context requires of a model, not a flaw to hide.

Put the bill beside the scores. The next run takes the same forty items, counts each part's mean bill, and prints the means. Its figure follows the table.

Example `rough-token-bill` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · matplotlib 3.11.2 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""A rough view of chapter 1's token bill and accuracy in one figure: where v0's tokens go, on average over the 40 dev
pilot items, beside how often the recorded 4B was right by kind. The bill is counted here; the accuracy is read from the
same replay as score-v0-recorded. Prints the part that takes the most tokens."""
import statistics

from lib import pilot, score                   # lib first: threads and seeds are fixed before any library loads
from lib.figures import ACCENT, INK, MUTED, RULE, new_figure, save
from lib.tokens import Tokens

PARTS = ["instructions", "clauses", "tools", "conversation", "question", "template and joins"]
KINDS = ("policy", "tools", "history")

tok = Tokens("4b")
items = pilot.pilot_items()
bills = [pilot.token_bill(item, tok) for item in items]
means = {name: statistics.fmean(b[name] for b in bills) for name in PARTS}
for name in PARTS:
    print(f"mean tokens in {name}, over {len(items)} items:", f"{round(means[name]):,}")
# The conversation is empty for most items, so its mean over all of them understates it on a history item.
history = [b for item, b in zip(items, bills) if item["kind"] == "history"]
print("mean tokens in conversation, over {} history items:".format(len(history)),
      f"{round(statistics.fmean(b['conversation'] for b in history)):,}")
biggest = max(PARTS, key=lambda name: (means[name], name))
print("part with the most tokens, on average:", biggest, f"{round(means[biggest]):,}")
scores = pilot.score_pilot(items, pilot.recorded_replies(items))

# Left: one stacked bar of the mean bill. Right: accuracy by kind, from the same replay as score-v0-recorded.
fig, (bill_ax, acc_ax) = new_figure(columns=2, sharex=False)
bottom = 0.0
# lib.figures has four colours, so the last two bands are tints of two of them, with a hatch that tells them apart.
BANDS = ((MUTED, ""), (ACCENT, ""), (INK, ""), (RULE, ""), (ACCENT, "//"), (MUTED, "//"))
for name, (colour, hatch) in zip(PARTS, BANDS):
    bill_ax.bar(0, means[name], bottom=bottom, color=colour, hatch=hatch, edgecolor=INK, linewidth=0.5, label=name)
    bottom += means[name]
for position, kind in enumerate(KINDS):
    of_kind = [(item, s) for item, s in zip(items, scores) if item["kind"] == kind]
    counts = score.summarise([item for item, _ in of_kind], [s for _, s in of_kind])
    print(f"recorded 4B, v0, dev pilot, {kind}, correct out of {counts['items']}: {counts['correct']}")
    rate = counts["correct"] / counts["items"]  # each bar is labelled with its counts, since colour alone carries nothing
    acc_ax.bar(position, rate, color=ACCENT)
    acc_ax.text(position, rate, f"{counts['correct']} of {counts['items']}", ha="center", va="bottom")
bill_ax.set(ylabel="mean tokens per prompt", xticks=[])
bill_ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize="small")
acc_ax.set(xticks=range(len(KINDS)), xticklabels=KINDS, ylim=(0, 1), ylabel="share correct")
save(fig, "token-bill-and-accuracy")
```

Output:

```text
mean tokens in instructions, over 40 items: 140
mean tokens in clauses, over 40 items: 5,127
mean tokens in tools, over 40 items: 1,829
mean tokens in conversation, over 40 items: 636
mean tokens in question, over 40 items: 31
mean tokens in template and joins, over 40 items: 52
mean tokens in conversation, over 5 history items: 5,088
part with the most tokens, on average: clauses 5,127
recorded 4B, v0, dev pilot, policy, correct out of 25: 14
recorded 4B, v0, dev pilot, tools, correct out of 10: 0
recorded 4B, v0, dev pilot, history, correct out of 5: 4
figure: figures/token-bill-and-accuracy.svg
```

Averaged over the forty items, the parts of the bill come to these counts:

| Part | Mean tokens per prompt |
| --- | --- |
| instructions | 140 |
| clauses | 5,127 |
| tools | 1,829 |
| conversation | 636 |
| question | 31 |
| template and joins | 52 |

The clauses are the largest part on average, and the tools are the second. The figure draws the same bill as one stacked bar, and beside it the accuracy by kind from the same replay.

*Figure 1.1. The mean token bill per prompt, and the recorded 4B's accuracy by kind.*

![Clauses are the tallest band of the mean token bill, and no tool item is answered right beside it](https://rollingedition.ai/books/context-engineering/2027.01.2/figures/token-bill-and-accuracy.svg)

Read Figure 1.1 from left to right. In the right-hand panel the tool bar is at zero, beside the tallest band of the bill, which matches the zero right-argument count above.

The bill is large, and a large bill doesn't make the 4B right. The tools cost 1,829 tokens on average, a fraction of the clauses, and they still get no argument right. In production, two failures show first. The traveller is told the tariff is silent when it isn't, which is a false decline. And the assistant makes a tool call with a station ID the railway doesn't have, which the station check in this example marks as not real. Our working rule is to bill every part and score every kind before changing either.

## Where the first version breaks {#where-the-first-version-breaks}

Each number so far points at a part of v0 that a later chapter makes solid. The table below lists the breaks; each row names what chapter 1's numbers show and the chapter that fixes it. This chapter changes no part of v0. Its job is to show the failures plainly, so that each later chapter can fix one of them with evidence.

| Break | What chapter 1 shows | Fixed in |
| --- | --- | --- |
| v0's score has no interval | 18 of forty correct, no range | Chapter 2 |
| v0 has no budget | Prompts from 2,019 for policy-0119 to 14,514 for history-0072 tokens | Chapter 2 |
| Instructions written once | One set, never compared | Chapter 3 |
| No examples in the prompt | The [live 0.6B](#score-the-answers) copies a clause header | Chapter 4 |
| Keyword filter misses the gold clause | Gold clause dropped on 2 of 22 items | Chapter 5 |
| Every tool on every call | Right tool 6 of ten | Chapter 6 |
| Whole conversation every time | 636 tokens on average | Chapter 7 |
| Free-text answers, exact match | A gold ID inside a header scores wrong | Chapter 8 |
| Nothing laid out for a cache | Tools sit after the changing clauses | Chapter 9 |
| Prompt tuned by hand | Instructions never measured | Chapter 10 |

The detail behind each row follows. The pilot's prompts run from 2,019 for policy-0119 tokens to 14,514 for history-0072, with a median of 7,611. The filter drops the gold clause on 2 of 22 items with a gold clause, and both versions' clauses go in, so a question can sit beside the other version's value. The tools are the same on every call, so nothing after the instructions is shared between calls.

Chapter 1 made these decisions, and each one is open to challenge:

- v0 stays as it is: no station list, and its tool rule stays, because the tool items need that rule before any call can be right.
- The recorded 4B is the chapter's measuring instrument. The live 0.6B is reported as a separate, tiny-model result.
- The scores are counts. No interval is given until chapter 2 supplies one.
- The live four are the four smallest dev policy items, by prompt size, whose kept clauses include the gold clause, and each prompt is read as built.

A context is a set of choices about what the model reads. Every choice in v0 was made once, by hand, and none was checked against a number until this chapter counted it.
