---
title: "Context Engineering"
chapter: "Optimise the prompt with DSPy, and check it on held-out items"
chapter_id: optimise-the-prompt-with-dspy
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/optimise-the-prompt-with-dspy
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Optimise the prompt with DSPy, and check it on held-out items,” chapter 10 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/optimise-the-prompt-with-dspy. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Optimise the prompt with DSPy, and check it on held-out items

The travel assistant's task can be written as a DSPy program with a metric, and a small optimiser run over train and dev items shows what the optimiser spends in tokens. You will also see what a library's default adapter does to the prompt's shape and to the replies the program can read.

The problem is the one that [chapter 1](#where-the-first-version-breaks) left open. Its instruction was written by hand and never measured. Each chapter since has changed one part of the context by a choice the book measured. This chapter tests whether an optimiser can make such choices instead. An optimiser, for prompts, is a program that searches for better instructions or examples by trying versions and scoring each with a metric on a set of sample items. The gain it reports is on the items it searched, so it needs confirming on others. So the chapter does three things in order. It writes the task as a program with a metric. It runs two optimisers on small budgets. It then compares the final spec with the hand-tuned program on held-out items, which are read once.

The held-out read does not test what the optimiser produced. At 40 metric calls GEPA made no change to the instruction, so its output is the hand-tuned program: DSPy's build of chapter 3's instruction and the same context, rendered by DSPy's default adapter. The held-out read therefore compares two builds of the same choices. One is the final spec, the book's build of them through `lib.spec`. The other is the hand-tuned program, DSPy's build. The read is reported as it came out, and it is the chapter's one held-out result.

Every accuracy figure here is the recorded 4B's (Qwen3-4B-Instruct-2507), on a stated subset. The 0.6B (Qwen3-0.6B) appears only as form or as a trace. It is below the book's [floor](#where-a-rule-goes) for accuracy, 0.3 on its baseline arm, so no 0.6B accuracy is claimed anywhere in this chapter.

## The task as a DSPy program {#the-task-as-a-dspy-program}

A DSPy program is Python code, written with the DSPy library, that calls a language model through declared modules instead of prompts assembled by hand. An optimiser can change the instructions and examples in those modules to raise the program's score on a chosen metric. [The DSPy paper](https://arxiv.org/abs/2310.03714) sets out the idea, and calls the part that makes those changes a compiler. For this book the program has one module. What the module does is set by its signature. A signature, in the DSPy library, is a short declaration of what a language model call takes in and gives back, by name, with an instruction in plain text. DSPy builds the prompt from it, so the prompt can change without rewriting the program. This module's signature names two inputs, `context` and `question`, and one output, `answer`. The module sends the prompt to the model, and the metric scores the reply.

The hand-tuned program is this module with chapter 3's instruction and the same context that the final spec sends. DSPy renders it with its default adapter, which [the adapters section](#adapters-and-library-updates) describes.

The metric is chapter 1's check for the answer's type. A number is correct when its value matches the gold value, so `4.5` is correct for `4.50`, and `45` is not. A declined answer is wrong against a gold number. The metric alone says what a good answer is, so it has to be right before anything is optimised against it.

Below, the program's inputs and the metric run on three answers whose correctness is settled by hand. Nothing in them calls a model, so they need no recording.

Example `program-and-metric` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Chapter 10's DSPy program and its metric, shown on the dev items with no model: what the program's inputs are, how
many tokens they take, and the metric on three checked answers. Counts and checks only; nothing is called."""
from lib import optimise, stats  # lib first: threads and seeds are fixed before any library loads
import dspy

from lib.tokens import Tokens

tk = Tokens("4b")
program = optimise.Policy()
sig = program.answer.signature
print("inputs:", ", ".join(sig.input_fields), "| output:", ", ".join(sig.output_fields))
print("instruction (chapter 3's prose, the one policy calls carry):", sig.instructions[:70] + "...")
dev = optimise.to_examples(optimise.dev_items())
print("dev subset: 20 answerable policy items of split dev, in item-ID order, n =", len(dev))
sizes = sorted(tk.count(ex.context) for ex in dev)
print("context tokens over the dev subset: median", sizes[len(sizes) // 2], "largest", sizes[-1])
print("question tokens over the dev subset: largest", max(tk.count(ex.question) for ex in dev))

# The metric on three answers whose correctness is settled by hand: a number that matches in value, a number that does
# not, and a declined answer against a gold number.
cases = [(dspy.Example(answer="4.50", answer_type="number"), "4.5", True),
         (dspy.Example(answer="4.50", answer_type="number"), "45", False),
         (dspy.Example(answer="4.50", answer_type="number"), "I cannot say", False)]
for gold, reply, want in cases:
    got = optimise.metric(gold, dspy.Prediction(answer=reply))
    print(f"metric: gold {gold.answer!r}, reply {reply!r} -> {got} (checked by hand: {want})")
    assert got == want
print("metric checks passed:", len(cases), "of", len(cases))
```

Output:

```text
inputs: context, question | output: answer
instruction (chapter 3's prose, the one policy calls carry): You are the travel assistant for Ostrell Rail. Answer the traveller's ...
dev subset: 20 answerable policy items of split dev, in item-ID order, n = 20
context tokens over the dev subset: median 1359 largest 1483
question tokens over the dev subset: largest 41
metric: gold '4.50', reply '4.5' -> True (checked by hand: True)
metric: gold '4.50', reply '45' -> False (checked by hand: False)
metric: gold '4.50', reply 'I cannot say' -> False (checked by hand: False)
metric checks passed: 3 of 3
```

The program's dev subset is 20 answerable policy items of split dev, in item-ID order, n = 20. The metric passes 3 of 3 hand-checked cases. Those checks are assertions, so a change to the metric fails the run instead of printing a different answer. The printed instruction is chapter 3's prose, the one the policy calls carry, cut to its first seventy characters.

**Working rule:** Write the metric before the optimiser, and check it on a few answers you have judged by hand. An optimiser raises the metric's score wherever the metric is wrong, so a metric that accepted `45` for `4.50` would reward the optimiser for writing `45`.

## What the optimisers changed {#what-the-optimiser-changed}

An optimiser proposes candidate instructions or demonstrations, scores them on a set of items, and keeps the best. MIPRO proposes free-form instructions and few-shot demonstrations for every module, and it selects among them with a surrogate model fitted to mini-batch scores (Opsahl-Ong and colleagues, [the MIPRO paper](https://arxiv.org/abs/2406.11695)). DSPy implements it as the class `MIPROv2`.

GEPA takes a different route. It reflects in natural language on traces of its own attempts, and it keeps a Pareto frontier of them (Agrawal and colleagues, [the GEPA paper](https://arxiv.org/abs/2507.19457), a 2025 preprint). Its authors report gains over GRPO and over the leading prompt optimiser of their comparison. This book has not reproduced those gains, and it does not repeat them as its own results.

This chapter runs GEPA and BootstrapFewShot. MIPROv2 is described and not run, and no hosted model is called anywhere in this chapter.

The run that matters here is GEPA on the recorded 4B, with a budget of 40 metric calls, seed 0 and one thread. It replays from the recording, so the reader sees what GEPA changed and what it scored without any model call.

Example `gepa-replayed` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Chapter 10's optimiser, replayed: GEPA on the 4B with 40 metric calls, seed 0, one thread, from its recording
(gepa-4b). It prints what GEPA changed in the instruction as a short diff, its dev score per candidate as GEPA logs it
(the 20 dev policy items), the metric calls used and the prompt tokens spent. The claim is a small-budget result: 40 metric
calls is one run of a small search, not a tuned optimum. No model runs."""
from lib import optimise  # lib first: threads and seeds are fixed before any library loads
import difflib

program, engine = optimise.replay_gepa("gepa-4b")
before = optimise.INSTRUCTION
after = program.answer.signature.instructions
print("instruction, what GEPA changed (sentences, '-' removed, '+' added; unchanged lines left out):")
steps = difflib.unified_diff(before.split(". "), after.split(". "), lineterm="", n=0)
changed = [line for line in steps if line[:1] in "+-" and line[:3] not in ("+++", "---")]
print("\n".join(changed[:12]) if changed else "no change: GEPA kept the hand-tuned instruction")
log = program.detailed_results
for idx, score in enumerate(log.val_aggregate_scores):
    print(f"candidate {idx}: dev score {score:.3f} (n = 20 dev policy items)")
print(f"metric calls used: {log.total_metric_calls} of 40 (max_metric_calls = 40); seed 0; one thread")
print(f"calls answered from the recording: {engine.answered}")
print(f"prompt tokens spent by the optimiser: {engine.prompt_tokens:,}")
print(f"prompt tokens per call, mean over the calls answered: {engine.prompt_tokens / engine.answered:,.0f}")
```

Output:

```text
instruction, what GEPA changed (sentences, '-' removed, '+' added; unchanged lines left out):
no change: GEPA kept the hand-tuned instruction
candidate 0: dev score 0.550 (n = 20 dev policy items)
metric calls used: 44 of 40 (max_metric_calls = 40); seed 0; one thread
calls answered from the recording: 52
prompt tokens spent by the optimiser: 97,247
prompt tokens per call, mean over the calls answered: 1,870
```

GEPA made no change at that budget. Its one candidate is the hand-tuned instruction, and it has dev score 0.550 (n = 20 dev policy items). The run used 44 of 40 (max_metric_calls = 40); seed 0; one thread. The count is over the budget because GEPA checks the budget before each step, so its last step runs past it. The pinned source shows this.

Read this as a small-budget result. Forty metric calls is one run of a small search. The result does not show that GEPA cannot improve a prompt, and a larger budget or a different seed might find a change. What the run shows is that, at this budget and on these items, the search found nothing better than the instruction the book measured. The recording answered 52 of the run's calls. Those calls used 97,247 prompt tokens, which is 1,870 on average. That is the optimiser's own bill, and this chapter counts it apart from the spec's prompts. The output does not split the calls into metric calls and others, so it does not show what the calls beyond the counted metric calls were.

The second optimiser run is a trace, not a result. `BootstrapFewShot` runs on the 0.6B over the train items. It keeps up to two demonstrations whose trace passes the metric.

Example `bootstrap-replayed` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Chapter 10's bootstrap, replayed: BootstrapFewShot on the 0.6B over the train items, from its recording
(bootstrap-0-6b). It prints the demonstrations the bootstrap kept, which is a trace, not a claim: the 0.6B is below the
floor, so no accuracy is printed or claimed here. No model runs."""
from lib import optimise, dspylm  # lib first: threads and seeds are fixed before any library loads

rep = optimise.open_recording("bootstrap-0-6b")
lm = dspylm.replay_lm("0.6b", rep)
train = optimise.to_examples(optimise.train_items())
print(f"bootstrap train items: {len(train)} answerable policy items of the train split, in item-ID order")
program = optimise.run_bootstrap(lm, train)
assert lm.engine.misses == 0, "bootstrap-0-6b is missing calls for this run"

ids = {(ex.context, ex.question): ex.item_id for ex in train}
demos = program.answer.demos
kept = [ids.get((d.context, d.question), "unmatched") for d in demos]
print(f"demonstrations kept: {len(demos)} (at most 2; the 0.6B is below the floor, so this is a trace, not a claim)")
print("item IDs of the kept demonstrations:", ", ".join(kept) if kept else "none")
print(f"calls answered from the recording: {lm.engine.answered}")
print(f"prompt tokens: {lm.engine.prompt_tokens:,}")
```

Output:

```text
bootstrap train items: 40 answerable policy items of the train split, in item-ID order
Bootstrapped 1 full traces after 39 examples for up to 1 rounds, amounting to 40 attempts.
demonstrations kept: 1 (at most 2; the 0.6B is below the floor, so this is a trace, not a claim)
item IDs of the kept demonstrations: policy-0084
calls answered from the recording: 40
prompt tokens: 63,951
```

It searched 40 answerable policy items of the train split, in item-ID order, and it kept one demonstration, policy-0084. Nothing printed here is an accuracy, and this chapter makes no accuracy claim for it, because the 0.6B is below [the floor](#where-a-rule-goes). The trace shows what the bootstrap kept with this model, and nothing about how well the model answers. The recording answered 40 of its calls.

## Dev gain and held-out {#dev-gain-and-held-out}

Dev items are the items on which the book's choices were made. Chapters 3 to 9 set the instruction, the examples, the passages, the tools, the history policy and the layout by looking at dev results, as [chapter 6](#which-tools-to-offer) says of its own choice. So a gain on dev shows what the spec does on the items it was tuned against, and it is optimistic for any other items. Held-out items were kept out of every choice. Each is read once, for one claim, and the read is logged.

The dev comparison comes first. It runs the final spec and v0 on the same pilot items, from their recordings on the 4B. Five of the forty pilot items are history items, and no final-spec reply was recorded for them, so the comparison covers 35 items.

Example `final-against-v0-dev` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The final spec against v0 on chapter 1's pilot items, dev and not held-out: the final spec's recorded replies
(final-dev-4b, the 4B) against v0's recorded replies (pilot-v0-4b, the same 4B on v0's prompts), on the items both cover.
The pilot's 5 history items are skipped: the spec's builder carries no conversation, so they have no final-spec reply.
Tokens per call for each, accuracy with its interval, and the paired difference. No model runs."""
from lib import context, pilot, optimise, replay, spec as specs, stats  # lib first: threads and seeds are fixed before any library loads
import statistics

from lib.tokens import Tokens

tk = Tokens("4b")
SPEC = specs.check(specs.load())
items_all = pilot.pilot_items()
items = [item for item in items_all if item["kind"] != "history"]
print(f"pilot items: {len(items_all)}; history items skipped (no final-spec reply exists): {len(items_all) - len(items)}")
print(f"items both cover: n = {len(items)} (policy {sum(i['kind'] == 'policy' for i in items)}, "
      f"tools {sum(i['kind'] == 'tools' for i in items)}); dev, not held-out")

final_rep = optimise.open_recording("final-dev-4b")
final_msgs = [specs.messages(SPEC, item, tool_request=item["kind"] == "tools") for item in items]
final_replies = [final_rep.answer(tk.encode(tk.render(m))) for m in final_msgs]
v0_replies = pilot.recorded_replies(items, recording="pilot-v0-4b")
final_scores, v0_scores = pilot.score_pilot(items, final_replies), pilot.score_pilot(items, v0_replies)

def tokens_line(label, counts):
    return f"{label}, tokens per call: median {statistics.median_low(counts):,}, largest {max(counts):,}"

print(tokens_line("final spec", [tk.count_chat(m) for m in final_msgs]))
print(tokens_line("v0", [tk.count_chat(context.build(item).messages) for item in items]))
final_ok = [s["correct"] for s in final_scores]
v0_ok = [s["correct"] for s in v0_scores]
rate, lo, hi = stats.rate_interval(final_ok, "final-against-v0-dev/final")
print("final spec, dev accuracy:", stats.fmt_rate(rate, lo, hi, len(items), "recorded 4B", "dev, not held-out"))
rate, lo, hi = stats.rate_interval(v0_ok, "final-against-v0-dev/v0")
print("v0, dev accuracy:", stats.fmt_rate(rate, lo, hi, len(items), "recorded 4B", "dev, not held-out"))
diff, lo, hi = stats.paired_difference(final_ok, v0_ok, "final-against-v0-dev/paired")
print("final spec minus v0, accuracy:", stats.fmt_diff(diff, lo, hi, len(items), "recorded 4B", "dev, not held-out"))
```

Output:

```text
pilot items: 40; history items skipped (no final-spec reply exists): 5
items both cover: n = 35 (policy 25, tools 10); dev, not held-out
final spec, tokens per call: median 1,552, largest 1,672
v0, tokens per call: median 6,851, largest 13,044
final spec, dev accuracy: 0.743 (95% interval 0.600 to 0.886; n = 35; recorded 4B; dev, not held-out)
v0, dev accuracy: 0.400 (95% interval 0.257 to 0.571; n = 35; recorded 4B; dev, not held-out)
final spec minus v0, accuracy: +0.343 (95% interval 0.171 to 0.514; n = 35 paired; recorded 4B; dev, not held-out)
```

On those 35 dev items, the final spec scored 0.743 (95% interval 0.600 to 0.886; n = 35; recorded 4B; dev, not held-out), and v0 scored 0.400 (95% interval 0.257 to 0.571; n = 35; recorded 4B; dev, not held-out). The paired difference was +0.343 (95% interval 0.171 to 0.514; n = 35 paired; recorded 4B; dev, not held-out). That is a dev result. v0 was not run on held-out, so this dev gain has no held-out test. The held-out read below compares the final spec with the hand-tuned program, not with v0.

The spec's prompts are also much smaller. Per call, the final spec's prompts had median 1,552, largest 1,672 tokens, and v0's had median 6,851, largest 13,044 tokens.

Held-out is the test that counts for the spec, and it has one read. The 4B's read uses 20 answerable policy items, drawn for this read from the held-out policy items. The split holds these held-out items by kind: policy 50, tools 30, history 25, memory 15. Only the policy kind was read on the 4B, so the held-out result below is a policy result.

v0 was not run on the 4B held-out, because its prompts are long. Its held-out cost appears only as tokens, further down this section.

Example `final-spec-against-v0` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · matplotlib 3.11.2 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Chapter 10's final spec against the hand-tuned program on held-out, and its figure: the 4B's accuracy on 20 answerable
policy items drawn for the one held-out read (heldout-4b), for the final spec (lib.spec's messages) and for the hand-tuned
program (DSPy's rendering of the same instruction and context; also what GEPA returned at 40 metric calls). The figure's
dev points are the same 20 dev policy items for both contexts (dev-4b and final-dev-4b). v0 was not run on the 4B
held-out (its prompts are long; decision 1 of plan-resize); its tokens are in token-bill-final-against-v0. The held-out
read was made once, when heldout-4b was recorded, and is logged in notes/heldout-log.md; this example replays it."""
from lib import context, dspylm, optimise, pilot, spec as specs, stats  # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens
import re, statistics

SPEC = specs.check(specs.load())
rep = optimise.open_recording("heldout-4b")  # checked before any held-out read
kinds = {k: len(context.load_items(k, split="held-out")) for k in ("policy", "tools", "history", "memory")}
print("held-out items by kind:", ", ".join(f"{k} {v}" for k, v in kinds.items()))
held = optimise.heldout_items(20)
print(f"held-out subset: 20 answerable policy items; n = {len(held)}")
tk = Tokens("4b")
final_msgs = [optimise.spec_messages(item, tool_request=False) for item in held]
final_replies = [rep.answer(tk.encode(tk.render(m))) for m in final_msgs]
final_scores = pilot.score_pilot(held, final_replies)
lm = dspylm.replay_lm("4b", rep)
hand = optimise.run_dev(lm, optimise.to_examples(held), optimise.Policy(), {"run": "heldout-4b", "split": "held-out",
                                                                           "setting": "hand-tuned"})
assert lm.engine.misses == 0, "heldout-4b is missing calls for this run"
final_ok, hand_ok = [s["correct"] for s in final_scores], [r["correct"] for r in hand]
for name, tag, ok in (("final spec", "final", final_ok), ("hand-tuned", "hand", hand_ok)):
    rate, lo, hi = stats.rate_interval(ok, f"final-spec-against-v0/{tag}")
    print(f"{name}, held-out accuracy:", stats.fmt_rate(rate, lo, hi, len(held), "recorded 4B", "held-out"))
diff, dlo, dhi = stats.paired_difference(final_ok, hand_ok, "final-spec-against-v0/paired")
print("expected before the number: no difference this run can detect at n = 20 (a paired difference of about 0.3 or more would show)")
print("final spec minus hand-tuned, accuracy:", stats.fmt_diff(diff, dlo, dhi, len(held), "recorded 4B", "held-out"))
def reword(m: re.Match) -> str:
    """The item lines end in 'same value yes/no; final spec reply has words yes/no'; print the words, not the keys."""
    return f"; {'same value' if m[1] == 'yes' else 'different value'}; final spec reply {'adds a unit word' if m[2] == 'yes' else 'adds no unit word'}"


for line in optimise.held_out_lines(held, final_scores, final_replies, hand, lm.engine.answered):
    print(re.sub(r"; same value (yes|no); final spec reply has words (yes|no)$", reword, line))
final_tokens, hand_tokens = [tk.count_chat(m) for m in final_msgs], [row["tokens"] for row in hand]
print(f"final spec, prompt tokens (n = {len(held)}): median {statistics.median_low(final_tokens):,}, largest {max(final_tokens):,}")
print(f"hand-tuned, prompt tokens (n = {len(held)}): median {statistics.median_low(hand_tokens):,}, largest {max(hand_tokens):,}")

# The figure: dev and held-out accuracy by context, 4B only. The dev points are the same 20 dev policy items for both.
dev_hand_ok, dev_final_ok = optimise.dev_points(tk)
for name, tag, ok in (("hand-tuned", "hand-tuned", dev_hand_ok), ("final spec", "final-spec", dev_final_ok)):
    rate, lo, hi = stats.rate_interval(ok, f"chapter10/dev/{tag}")
    print(f"{name}, dev accuracy:", stats.fmt_rate(rate, lo, hi, len(dev_hand_ok), "recorded 4B", "dev"))
optimise.draw_by_context({
    "hand-tuned": {"dev": (dev_hand_ok, "chapter10/dev/hand-tuned"), "held-out": (hand_ok, "final-spec-against-v0/hand")},
    "final spec": {"dev": (dev_final_ok, "chapter10/dev/final-spec"), "held-out": (final_ok, "final-spec-against-v0/final")},
})
```

Output:

```text
held-out items by kind: policy 50, tools 30, history 25, memory 15
held-out subset: 20 answerable policy items; n = 20
final spec, held-out accuracy: 0.300 (95% interval 0.100 to 0.500; n = 20; recorded 4B; held-out)
hand-tuned, held-out accuracy: 0.500 (95% interval 0.250 to 0.700; n = 20; recorded 4B; held-out)
expected before the number: no difference this run can detect at n = 20 (a paired difference of about 0.3 or more would show)
final spec minus hand-tuned, accuracy: -0.200 (95% interval -0.400 to -0.050; n = 20 paired; recorded 4B; held-out)
final spec, false declines over these 20 answerable items: 5
hand-tuned, false declines over these 20 answerable items: 6
held-out items both arms declined: 5 of 20
hand-tuned, calls answered from the recording: 24 for 20 items; 4 extra calls (JSON fallback after a reply XML did not parse)
held-out items where the arms disagree: 4 of 20
disagreeing item policy-0060: gold 45; final spec '45 minutes'; hand-tuned '45'; same value; final spec reply adds a unit word
disagreeing item policy-0070: gold 60; final spec '60 minutes'; hand-tuned '60'; same value; final spec reply adds a unit word
disagreeing item policy-0087: gold 15; final spec '15 days'; hand-tuned '15'; same value; final spec reply adds a unit word
disagreeing item policy-0189: gold 96; final spec '96 hours'; hand-tuned '96'; same value; final spec reply adds a unit word
disagreeing items that favour the final spec: 0
disagreeing items that favour the hand-tuned program: 4
final spec, prompt tokens (n = 20): median 1,473, largest 1,607
hand-tuned, prompt tokens (n = 20): median 1,588, largest 1,736
hand-tuned, dev accuracy: 0.550 (95% interval 0.300 to 0.750; n = 20; recorded 4B; dev)
final spec, dev accuracy: 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev)
figure: figures/dev-and-held-out-by-context.svg
```

The held-out subset is 20 answerable policy items; n = 20. On it, the final spec scored 0.300 (95% interval 0.100 to 0.500; n = 20; recorded 4B; held-out), and the hand-tuned program scored 0.500 (95% interval 0.250 to 0.700; n = 20; recorded 4B; held-out). The final spec minus the hand-tuned program was -0.200 (95% interval -0.400 to -0.050; n = 20 paired; recorded 4B; held-out). The interval lies below zero.

The run printed its expectation before the number: no difference this run can detect at n = 20. The result did not meet that expectation. On these 20 items the final spec scored below the hand-tuned program. The chapter reports that as the result, and it does not explain it away.

The declines do not explain the gap. The final spec declined 5 of these answerable items, and the hand-tuned program declined 6. The two arms declined together on 5 of 20 items; the hand-tuned program declined one more than the final spec. So every decline of the final spec is also a decline of the hand-tuned program, which declined more items than the final spec did.

The hand-tuned program ran under DSPy's default adapter with its JSON fallback on. A reply that XML did not parse was asked again in JSON, and the calls below include those retries. Its calls were 24 for 20 items; 4 extra calls (JSON fallback after a reply XML did not parse).

The two prompts carry the same instruction words, framed differently. The hand-tuned prompt puts them in a system message after a field list and an output template, and it wraps the context and the question in tags. The final spec's system message holds the instruction, the directory and the passages, and its user message is the question alone. The hand-tuned prompt is also the longer one: its prompt tokens were median 1,588, largest 1,736, against median 1,473, largest 1,607 for the final spec. The run does not show which of these differences produces the gap, and it does not show which prompt difference makes the final spec add units.

The arms disagree on 4 of 20 items. The run prints each one with its gold value and both replies:

- gold 45; final spec '45 minutes'; hand-tuned '45'; same value; final spec reply adds a unit word
- gold 60; final spec '60 minutes'; hand-tuned '60'; same value; final spec reply adds a unit word
- gold 15; final spec '15 days'; hand-tuned '15'; same value; final spec reply adds a unit word
- gold 96; final spec '96 hours'; hand-tuned '96'; same value; final spec reply adds a unit word

On each of the four, the two arms gave the same value. The final spec added a unit word, which the number check of [the program's metric](#the-task-as-a-dspy-program) counts as wrong. The hand-tuned program gave the bare number. This is the exact-match break that [chapter 8](#form-against-accuracy) measures, and it is failure 8 in [chapter 1's table of breaks](#where-the-first-version-breaks). The result stands as scored: on these four items the final spec gave the gold value with a unit word, and the scorer counted the reply wrong. Of the disagreeing items, 0 favour the final spec, and 4 favour the hand-tuned program.

The read was made once, and the held-out log records it. The same claim cannot be read again on these items, and this chapter makes no second read. The lines above print more from the same recorded replies, which is part of that one logged read.

Dev is the other half of the comparison. The final spec and the hand-tuned program were also run on the same 20 dev policy items: the hand-tuned program from its recording on dev, and the final spec from its recording on those items.

Example `final-against-hand-tuned-dev` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Chapter 10's paired dev comparison of the final spec and the hand-tuned program on the same 20 dev policy items: the
final spec's recorded replies (final-dev-4b, the 4B) against the hand-tuned program's (dev-4b, the 4B). Dev, not held-out:
the held-out read is in final-spec-against-v0. The intervals use the same labels as final-spec-against-v0's dev points,
so the figure and this output agree. No model runs."""
from lib import dspylm, optimise, pilot, stats  # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

tk = Tokens("4b")
dev = optimise.dev_items()
print(f"dev subset: 20 answerable policy items of split dev, in item-ID order; n = {len(dev)}")
lm = dspylm.replay_lm("4b", optimise.open_recording("dev-4b"))
hand = optimise.run_dev(lm, optimise.to_examples(dev), optimise.Policy(), {"run": "dev-4b", "split": "dev",
                                                                          "setting": "hand-tuned"})
assert lm.engine.misses == 0, "dev-4b is missing calls for this run"
final_rep = optimise.open_recording("final-dev-4b")
final = pilot.score_pilot(dev, [final_rep.answer(tk.encode(tk.render(optimise.spec_messages(i, tool_request=False))))
                                for i in dev])
hand_ok, final_ok = [r["correct"] for r in hand], [s["correct"] for s in final]
rate, lo, hi = stats.rate_interval(final_ok, "chapter10/dev/final-spec")
print("final spec, dev accuracy:", stats.fmt_rate(rate, lo, hi, len(dev), "recorded 4B", "dev"))
rate, lo, hi = stats.rate_interval(hand_ok, "chapter10/dev/hand-tuned")
print("hand-tuned, dev accuracy:", stats.fmt_rate(rate, lo, hi, len(dev), "recorded 4B", "dev"))
diff, lo, hi = stats.paired_difference(final_ok, hand_ok, "final-against-hand-tuned-dev/paired")
print("final spec minus hand-tuned, accuracy:", stats.fmt_diff(diff, lo, hi, len(dev), "recorded 4B", "dev"))
```

Output:

```text
dev subset: 20 answerable policy items of split dev, in item-ID order; n = 20
final spec, dev accuracy: 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev)
hand-tuned, dev accuracy: 0.550 (95% interval 0.300 to 0.750; n = 20; recorded 4B; dev)
final spec minus hand-tuned, accuracy: no difference this run can detect at n = 20: +0.050 (95% interval 0.000 to 0.150; n = 20 paired; recorded 4B; dev)
```

On these items the final spec scored 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev), and the hand-tuned program scored 0.550 (95% interval 0.300 to 0.750; n = 20; recorded 4B; dev). The paired difference, final spec minus hand-tuned program, was no difference this run can detect at n = 20: +0.050 (95% interval 0.000 to 0.150; n = 20 paired; recorded 4B; dev).

Set beside the held-out difference, which was -0.200 (95% interval -0.400 to -0.050; n = 20 paired; recorded 4B; held-out), the dev difference says the gap was not there to see on dev: on the items the hand choices were made on, the two builds could not be told apart, and on new items the book's own build lost four answers to a unit word. Both are paired differences on the same two contexts, but on different items, so read them side by side, never subtract one from the other. Dev could not have warned you; only the one held-out read did.

Figure 10.1 draws the four accuracies in these two sections: the hand-tuned program and the final spec, each on dev and on held-out, with its 95% interval. Each context has 20 dev items and 20 held-out items, and the axis labels give those counts. The intervals are the printed ones, and the figure's dev points are the printed dev lines of the example that draws it: the hand-tuned program, 0.550 (95% interval 0.300 to 0.750; n = 20; recorded 4B; dev); the final spec, 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 4B; dev). The figure prints no values of its own.

*Figure 10.1. Accuracy on the 4B, dev and held-out, for the hand-tuned program and the final spec.*

![Accuracy with 95% intervals for the hand-tuned program and the final spec, on dev and on held-out; each context's dev and held-out counts are on its axis label](https://rollingedition.ai/books/context-engineering/2027.01.2/figures/dev-and-held-out-by-context.svg)

The token bill needs no model, so it covers every held-out policy item and not only the 20 the 4B read.

Example `token-bill-final-against-v0` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The final spec's token bill against v0's, on every held-out policy item, by part. Counts only: no model runs, and
the held-out items' text is read here for their token counts alone (not a held-out model read, not a log claim)."""
from lib import context, cache, optimise, spec as specs  # lib first: threads and seeds are fixed before any library loads
import statistics

from lib.tokens import Tokens

tk = Tokens("4b")
SPEC = specs.check(specs.load())
kinds = {k: len(context.load_items(k, split="held-out")) for k in ("policy", "tools", "history", "memory")}
print("held-out items by kind:", ", ".join(f"{k} {v}" for k, v in kinds.items()))
items = optimise.answerable("held-out")
print("held-out policy items answerable and eligible (the set the final spec is billed on): n =", len(items))

final_totals, v0_totals, final_parts, v0_parts = [], [], {}, {}
for item in items:
    parts = cache.policy_parts(item)
    messages = specs.messages(SPEC, item)
    final_totals.append(tk.count_chat(messages))
    for name, text in parts.items():
        if text:
            final_parts.setdefault(name, []).append(tk.count(text))
    rows = context.rows(context.build(item), tk)
    v0_totals.append(rows[-1][1])
    for name, count in rows[:-1]:
        v0_parts.setdefault(name, []).append(count)

def line(label, values):
    return f"{label}: median {statistics.median_low(values):,}, largest {max(values):,}"

for name in sorted(final_parts):
    print("final part", name, "-", line("tokens", final_parts[name]))
for name in sorted(v0_parts):
    print("v0 part", name, "-", line("tokens", v0_parts[name]))
print(line("final spec, whole prompt", final_totals))
print(line("v0, whole prompt", v0_totals))
diff = [f - v for f, v in zip(final_totals, v0_totals)]
print(f"final minus v0 per item: fewer on {sum(d < 0 for d in diff)}, more on {sum(d > 0 for d in diff)}, "
      f"equal on {sum(d == 0 for d in diff)}; n = {len(diff)}")
```

Output:

```text
held-out items by kind: policy 50, tools 30, history 25, memory 15
held-out policy items answerable and eligible (the set the final spec is billed on): n = 50
final part directory - tokens: median 565, largest 565
final part instruction - tokens: median 85, largest 85
final part passages - tokens: median 772, largest 1,022
final part question - tokens: median 31, largest 37
v0 part clauses - tokens: median 4,825, largest 10,845
v0 part conversation - tokens: median 0, largest 0
v0 part instructions - tokens: median 140, largest 140
v0 part question - tokens: median 31, largest 37
v0 part template and joins - tokens: median 19, largest 19
v0 part tools - tokens: median 1,829, largest 1,829
final spec, whole prompt: median 1,469, largest 1,720
v0, whole prompt: median 6,844, largest 12,865
final minus v0 per item: fewer on 50, more on 0, equal on 0; n = 50
```

On every eligible held-out policy item (n = 50), the final spec's whole prompt ran median 1,469, largest 1,720 tokens, and v0's ran median 6,844, largest 12,865 tokens. Per item, the final spec's prompt was smaller than v0's on every item: fewer on 50, more on 0, equal on 0; n = 50. Each part's count is printed, and the two that differ most are v0's clauses and its tool list. The token difference is deterministic, and it is the largest difference this chapter measures in tokens. It is not an accuracy result.

**Working rule:** Read held-out items once, for one claim, and log the read before you report it. A dev gain is a claim on the items it was made on. If a dev lead reverses on held-out, report the held-out result as the result, and treat the dev lead as what the search or the comparison found on the items it used.

## Adapters and library updates {#adapters-and-library-updates}

An adapter, in the DSPy library, is the component that turns a signature, a declared set of inputs and outputs, into the prompt a model receives, then parses the reply back into those outputs. The prompt it writes is a list of chat messages. A reply the adapter cannot parse counts as wrong in this chapter's runs. `ChatAdapter` writes its output fields with field markers. `XMLAdapter` writes each output field as an XML-style element.

With no adapter set, DSPy's default adapter, at version 3.5.1, is `XMLAdapter` with native function calling on. The pinned source shows this in its implicit default, in the adapter utilities, and DSPy's adapters may adjust that for the model they call. [The 3.5.0 release notes](https://github.com/stanfordnlp/dspy/releases/tag/3.5.0) record the same change. This is the default that [chapter 8](#format-decisions) names. The run below prints the default's name, and then the start of the prompt each of the two adapters renders for one dev item. Rendering is local, so no model is called.

Example `adapter-swap` (Python 3.13.16 · bm25s 0.3.18 · dspy 3.5.1 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Chapter 10's adapter swap: the hand-tuned program under DSPy's ChatAdapter and under its XMLAdapter, on the same 20 dev
policy items, replayed from the recorded 4B (adapter-swap-4b). It first prints DSPy's default adapter and the start of each
adapter's rendered prompt for one dev item (rendered locally, no model). The claims are prompt tokens and validity (replies
the adapter could parse). Accuracy is expected to show no difference at n = 20, and the paired line says so before its
number. No model runs."""
from lib import optimise, dspylm, stats  # lib first: threads and seeds are fixed before any library loads
import statistics

dev = optimise.to_examples(optimise.dev_items())
print(f"dev subset: 20 answerable policy items of split dev, in item-ID order; n = {len(dev)}")
print("scoring: an unparsed reply counts as wrong")
print("rendered for the first dev item, no model call:")
for line in optimise.rendered_lines(dev[0]):
    print(line)

rep = optimise.open_recording("adapter-swap-4b")
lm = dspylm.replay_lm("4b", rep)
arms = optimise.run_adapter_swap(lm, dev, {"run": "adapter-swap", "split": "dev"})
assert lm.engine.misses == 0, "adapter-swap-4b is missing calls for this run"
for name, label in (("chat", "ChatAdapter"), ("xml", "XMLAdapter")):
    rows = arms[name]
    tokens = [row["tokens"] for row in rows]
    parsed = sum(row["parsed"] is True for row in rows)
    print(f"{label}, prompt tokens: median {statistics.median_low(tokens):,}, largest {max(tokens):,} (n = {len(rows)})")
    print(f"{label}, replies parsed: {parsed} of {len(rows)}")
    rate, lo, hi = stats.rate_interval([row["correct"] for row in rows], f"adapter-swap/{name}")
    print(f"{label}, accuracy:", stats.fmt_rate(rate, lo, hi, len(rows), "recorded 4B", "dev"))

chat, xml = arms["chat"], arms["xml"]
per_item = [b["tokens"] - a["tokens"] for a, b in zip(chat, xml)]
print(f"prompt tokens, XMLAdapter minus ChatAdapter, per item: fewer on {sum(d < 0 for d in per_item)}, "
      f"more on {sum(d > 0 for d in per_item)}, equal on {sum(d == 0 for d in per_item)}; n = {len(per_item)}")
print("expected before the number: a paired difference on 20 items is not expected to show at n = 20 (about 0.3 or more would)")
diff, lo, hi = stats.paired_difference([row["correct"] for row in xml], [row["correct"] for row in chat],
                                       "adapter-swap/paired")
print("accuracy, XMLAdapter minus ChatAdapter:", stats.fmt_diff(diff, lo, hi, len(xml), "recorded 4B", "dev"))
```

Output:

```text
dev subset: 20 answerable policy items of split dev, in item-ID order; n = 20
scoring: an unparsed reply counts as wrong
rendered for the first dev item, no model call:
default adapter with no adapter set: XMLAdapter, use_native_function_calling = True
ChatAdapter, system message lines: 21
ChatAdapter, instruction starts at system line: 19
ChatAdapter, system message first lines: Your input fields are: | 1. `context` (str):  | 2. `question` (str):
ChatAdapter, user message first line: '[[ ## context ## ]]'
ChatAdapter, user message last line: 'Respond with the corresponding output fields, starting with '
XMLAdapter, system message lines: 13
XMLAdapter, instruction starts at system line: 11
XMLAdapter, system message first lines: Your input fields are: | 1. `context` (str):  | 2. `question` (str):
XMLAdapter, user message first line: '<context>'
XMLAdapter, user message last line: 'Use this format for text outputs. Put field tags on separate'
ChatAdapter, prompt tokens: median 1,619, largest 1,760 (n = 20)
ChatAdapter, replies parsed: 20 of 20
ChatAdapter, accuracy: 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 4B; dev)
XMLAdapter, prompt tokens: median 1,597, largest 1,738 (n = 20)
XMLAdapter, replies parsed: 17 of 20
XMLAdapter, accuracy: 0.550 (95% interval 0.300 to 0.750; n = 20; recorded 4B; dev)
prompt tokens, XMLAdapter minus ChatAdapter, per item: fewer on 20, more on 0, equal on 0; n = 20
expected before the number: a paired difference on 20 items is not expected to show at n = 20 (about 0.3 or more would)
accuracy, XMLAdapter minus ChatAdapter: no difference this run can detect at n = 20: +0.000 (95% interval -0.200 to 0.200; n = 20 paired; recorded 4B; dev)
```

For the first dev item, the run prints the default as XMLAdapter, use_native_function_calling = True, and the start of each adapter's prompt. In both adapters the system message lists the input fields first, `context` and `question`, and the instruction comes after the field list. The chat system message is the longer of the two; the output gives each one's length and the line where its instruction starts. The ChatAdapter's user message begins with a `[[ ## context ## ]]` marker. The XMLAdapter's user message begins with `<context>`, and its last line is the instruction to use the output format with field tags on separate lines. So for this case the default writes XML-style fields, the form that [chapter 8](#form-against-accuracy) measured only on the 0.6B.

The run puts the hand-tuned program under both adapters, on the same 20 dev policy items. Each adapter runs with DSPy's JSON fallback turned off, so a reply the adapter cannot parse is counted as a parse failure and is not retried as a second call.

The expectation is printed before the number: a paired difference on 20 items was not expected to show. The parse counts come first. ChatAdapter parsed 20 of 20 replies, and XMLAdapter parsed 17 of 20. Each reply that did not parse counts as wrong.

Even so, both arms score the same. ChatAdapter scored 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 4B; dev), and XMLAdapter scored 0.550 (95% interval 0.300 to 0.750; n = 20; recorded 4B; dev). The run detects no difference between them. Its paired line reads: no difference this run can detect at n = 20: +0.000 (95% interval -0.200 to 0.200; n = 20 paired; recorded 4B; dev).

Prompt sizes differ too. ChatAdapter prompts had median 1,619, largest 1,760 (n = 20), and XMLAdapter prompts had median 1,597, largest 1,738 (n = 20). Per item, the XMLAdapter prompt was shorter on every item: fewer on 20, more on 0, equal on 0; n = 20. Its replies parsed less often, yet both arms scored the same on these 20 items. The parse count is the cost that the accuracy figure does not show.

Library updates need the same care. A release can change the default adapter, the engine that calls the model, or the tokens a prompt takes. At DSPy 3.5.1, supported providers are called through the `lm15` engine by default, and LiteLLM and OpenAI's Python library are optional; [the 3.5.0 release notes](https://github.com/stanfordnlp/dspy/releases/tag/3.5.0) say so. Each printed value in this chapter is bound to its example's output, so an update that moves a value also moves its mention in the text. The binding does not check that the sentence still holds. A reader has to check that.

**Working rule:** Set the adapter in the program rather than relying on the library's default, and print its parse count beside its accuracy. A change of adapter changes the prompt, so it needs the same check as a change of instruction.

## The final context spec {#the-final-context-spec}

In this book, a context spec is one versioned file that says which parts go into a language model's prompt, in what order and within what token limit. Ours is `examples/spec/context-spec.toml`, version `spec-1`. The examples read it through `lib.spec`, whose check runs before any example uses the spec. The check compares five of the spec's values with the code: the tool allowance, the passage count, the number of examples, the layout and the output's short budget. Four more rows, the instruction for policy calls and for tool requests, the directory header and the output form, are compared only with a name written in `lib.spec`. So the check confirms that the file names those texts, not that the text is the same. A change to a value is a new version, with a note of what moved.

The file holds every choice the book made, and each part names the chapter where its value was measured. The table lists the parts and what the spec says for each.

| Part | What the spec says | Chapter that chose it |
| --- | --- | --- |
| Instruction | Prose, decline line last | [3](#which-instruction-to-keep), [6](#which-tools-to-offer) |
| Examples | None; no shot set kept | [4](#which-shots-to-keep) |
| Station directory | Carried in every call | [6](#which-tools-to-offer) |
| Tools | The request's tool and a few others | [6](#which-tools-to-offer) |
| Passages | Top five clauses by BM25 | [5](#which-passages-to-send) |
| State | Trip-state fields code overwrites | [7](#which-history-to-keep) |
| Output | One line for a person; JSON for a program | [8](#format-decisions) |
| Layout | Stable parts first, question last | [9](#which-layout-to-use) |
| Models | 4B for accuracy; 0.6B for form and cache | [1](#what-the-assistant-answers), [8](#form-against-accuracy) |
| Optimiser | Fixed seed; 4B as reflection model | this chapter |

Three rows need more than their cell. The tool rule is offered only when tools are. Passages take the model's passage budget, on policy calls only. State is sent by chapter 7's recorded runs when a conversation has history, and `lib.spec` does not build that part.

The held-out read tests only the policy kind. So the spec's choices for tools, history and memory are tested on dev, where [chapter 6](#which-tools-to-offer) and [chapter 7](#which-history-to-keep) measured them. The spec records those choices as they stand. It does not show that they hold on held-out items of those kinds, and this chapter does not claim it.

The hand-tuned program and the final spec share the instruction words and differ in how the prompt is built, as [the held-out section](#dev-gain-and-held-out) shows. The held-out comparison is the one test of that difference, and it came out below the hand-tuned program. So the spec is a record of the book's choices and a candidate for the next measured change, and the book does not claim it beats v0 or the hand-tuned program on held-out.

## A gate for the spec {#a-gate-for-the-spec}

A gate is an automated check that a change must pass before it can merge or be released. If the check fails, the change is blocked until someone fixes it or approves an exception. For the spec, a gate should stop a change only when the evidence says the change is measurably worse. That means reading the interval of the paired difference, not the point estimate. A gap of a few tenths on 20 items can come from chance, and the interval shows which gaps chance can explain.

The gate works in five steps. When a change to `spec-1` is proposed, it runs the old spec and the changed spec on the same dev items, with the same recording or the same live model. It pairs the answers item by item, and it computes the mean difference with its interval, using the bootstrap over items that the book's intervals use. The gate rejects the change only when the whole interval lies below zero. When the interval includes zero, it passes the change and prints the line the examples print: no difference this run can detect at the stated n. It never reads held-out items, because held-out is read once, for one claim, and logged. A change that passes is still a dev result until a fresh held-out read.

The book's checks already work this way for output. `re-check examples` fails a run whose printed output no longer matches its recording, and it does not judge whether a change is good. The gate applies the same idea to measured accuracy, with the interval as the test of a change.

No example in this chapter runs the gate. This chapter sets out its design, and the held-out read above is the only check it makes on the spec.

## What to keep from the book {#what-to-keep-from-the-book}

The book's argument is that a context is built from measured choices, and that a measured null is a choice made on cost. The token side carries the most weight. Every part of every prompt is counted on the pinned tokenizer, and the token bill is the book's most solid result. The accuracy side is weaker: its claims are on the 4B only, on subsets of 20 items, and most differences at that size show no difference this run can detect. That is a limit of the measurement, which is why each choice carries its interval and its n.

Three results from the book are clear enough to build on. The decline line is worth keeping: without the decline rule, [chapter 3](#saying-when-the-tariff-is-silent) found the recorded 4B answering all ten unanswerable items falsely, and with it, none. The difference is one, on 5 distinct questions, and the rule cost 4 false declines in ten answerable items.

The gold clause's place matters too: [chapter 5](#where-the-right-clause-sits) found the gold clause in the middle of a 2,048-token prompt scoring below the same clause first. The middle-minus-first difference is -0.350 (95% interval -0.550 to -0.150; n = 20 paired; recorded 4B; dev, all 20).

The cost is clear too: [chapter 2](#pack-a-context-to-its-budget) shows that packing v0 to 4,096 tokens lowered the 4B's score on the 40 pilot items, -0.150 (95% interval -0.275 to -0.025; n = 40 paired; recorded 4B; dev), and that only 1 of the lost items had lost its gold clause, so a budget's price is paid in whatever it cuts.

This chapter changes what the book can claim. The final spec is a versioned set of choices with a measured token saving, and it is a candidate, not a proven winner. On its one held-out read, the book's build of its choices scored below DSPy's build of the same choices on 20 policy items, by -0.200 (95% interval -0.400 to -0.050; n = 20 paired; recorded 4B; held-out). On every item where the two disagreed, the final spec gave the gold value with a unit word, which the number check counts wrong ([the held-out section](#dev-gain-and-held-out)). So the spec's dev gains are claims on the items they were made on, and a logged held-out read is what shows whether they reach others. The held-out log is the only record of that read.

### What goes wrong in production {#what-goes-wrong-with-the-optimiser}

An optimiser tunes to the items it sees. A gain on dev is a gain on those items, and only a held-out read says whether it reaches others. A team that reads held-out items more than once to pick the better arm has no test left for its claim.

A library default can change the prompt without a line of prose changing. At the pinned version, 3.5.1, DSPy's default adapter is XML-style, so an upgrade can change the shape and the tokens of every prompt the program sends.

The optimiser's calls cost tokens. The GEPA run above answered its calls from a recording, but in production each of those calls is paid for. Count them with the spec's own prompts, not as an afterthought.

Determinism holds on one machine. The seed and the single thread fix the path here, in this environment and with these pins. A different thread count or a library update can change the path, and then the same seed gives a different result.

A held-out read can be wasted by accident. Replaying the same recording gives the same numbers on every run. The recording round's check in `lib.heldout` stops the same claim from being read twice on the same items; a new claim on those items is not stopped, and replays never run that check. The log is the only record of the read, and a team has to consult it.

### Decisions {#optimiser-decisions}

1. Keep the instruction the book measured. GEPA's run made no change, and a no-change result is not a reason to change the instruction.
2. Ship the final spec as one versioned file, with each choice recorded, and claim its held-out result only for the policy kind the read tested.
3. Do not claim that the final spec beats v0 or the hand-tuned program on held-out. On 20 items, the final spec scored below the hand-tuned program, as scored by the program's number check; each disagreement was a unit word.
4. Set the adapter in the program, and print its parse count beside its accuracy.
5. Read held-out once per claim, log the read, and draw fresh held-out items for any later claim.
6. Gate any change to the spec on the paired interval over dev, and never on held-out.

A search with a budget finds what the items it searched can show. The held-out read, made once and logged, is what tells a reader how far a claim reaches.
