---
title: "Small Open Models"
chapter: "When a small model is the wrong choice"
chapter_id: when-a-small-model-is-the-wrong-choice
book: small-open-models
edition: 2027.01.2
verified: 2027-01-01
edition_code: 02VM-GAXC
canonical: https://rollingedition.com/small-open-models/when-a-small-model-is-the-wrong-choice
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“When a small model is the wrong choice,” chapter 10 of Small Open Models, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/small-open-models/when-a-small-model-is-the-wrong-choice. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# When a small model is the wrong choice

By the end of this chapter, you can say where a small router still loses to the stand-in and where a hosted model is expected to do better, count each option's monthly cost from inputs you state with their dates, find the volume at which a machine of your own becomes the cheaper route, and name the requirements that decide the question before any cost does.

A small router can beat a larger model on most of a set of messages and still be the wrong choice for some messages, some teams or some volumes. The bank's support inbox ([chapter 1](route-a-message)) has 77 teams. Over nine chapters this book built a classifier head for it, served the head with a route that hands off the unsure messages and with the checks that version the router and send its hand-offs to a person, and tried a distilled student and an int8 copy, measuring both without shipping either. The chapters that measure the router score it against the stand-in ([chapter 1](route-a-message#ask-a-model-for-one-team)).

## Where the small model still loses {#where-the-small-model-still-loses}

[Chapter 2](measure-the-routing-task#the-baseline-from-recorded-answers) set the stand-in's score as the baseline. This section puts the router beside it on the same messages: all 1001 messages of `test_1001`, the fixed sample that every chapter's samples come from ([chapter 2](measure-the-routing-task#dev-test-and-fixed-samples)). The router is the classifier `banking77-lora-v1`, run live.

Example `router-on-test-1001` (Python 3.12.15 · peft 0.22.0 · torch 2.16.0+cpu · torchao 0.18.0+cpu · transformers 5.27.1), passing in Edition 2027.01.2:

```python
"""The router and the stand-in on all 1,001 messages of test_1001, the committed test order. The prose rests on the
lines for the router's wrong answers sent as answers and for the messages the stand-in gets right and the router wrong.
The stand-in's answers are recorded; the router runs live on 2 threads, and its first 200 messages are the test_200 sample."""

import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch  # noqa: E402

torch.set_num_threads(2)

import router_lib  # noqa: E402

router_lib.setup_runtime()
# Runs the router live on the sample and reads the stand-in's answers from its recording, then scores both.
c = router_lib.compare_router_and_standin("test_1001")
n = c["messages"]
print(f"messages on test_1001: {n}")
print(f"router banking77-lora-v1 correct: {c['router_correct']}/{n} ({c['router_correct'] / n:.1%})")
print(f"stand-in correct: {c['standin_correct']}/{n} ({c['standin_correct'] / n:.1%})")
print(f"router handed off: {c['handed_off']}/{n} ({c['handed_off'] / n:.1%})")
print(f"right for the stand-in, wrong for the router: {c['standin_right_router_wrong']}/{n}")
print(f"of those, handed off by the router: {c['of_those_handed_off']}/{c['standin_right_router_wrong']}")
print(f"wrong for the router and sent as an answer: {c['router_wrong_sent']}/{n} ({c['router_wrong_sent'] / n:.1%})")
print(f"right for the router, wrong for the stand-in: {c['router_right_standin_wrong']}/{n}")
```

Output:

```text
messages on test_1001: 1001
router banking77-lora-v1 correct: 847/1001 (84.6%)
stand-in correct: 560/1001 (55.9%)
router handed off: 146/1001 (14.6%)
right for the stand-in, wrong for the router: 48/1001
of those, handed off by the router: 22/48
wrong for the router and sent as an answer: 76/1001 (7.6%)
right for the router, wrong for the stand-in: 335/1001
```

On the whole set the router is ahead, right on 847/1001 (84.6%) against the stand-in's 560/1001 (55.9%), which is the baseline from chapter 2. Yet the stand-in is right and the router wrong on 48/1001 messages. The router hands off some of those, so a person sees them, and the rest reach the caller as wrong answers. The reverse disagreement, where the router is right and the stand-in wrong, has its own count in the output.

The count that matters most for the inbox is the wrong answers the router sends to a caller: 76/1001 (7.6%). Those are messages it kept, because their confidence cleared the threshold. [Chapter 5](fine-tune-with-lora#choose-the-threshold-on-dev) chose that threshold on the dev split, and [chapter 9](version-watch-and-fall-back#fall-back-to-a-person) says where what the router hands off goes, which is a person.

Example `where-the-router-still-loses` (Python 3.12.15 · peft 0.22.0 · torch 2.16.0+cpu · torchao 0.18.0+cpu · transformers 5.27.1), passing in Edition 2027.01.2:

```python
"""Where the router still loses: test_200 scored for the router and the stand-in. The prose rests on the count of
messages the stand-in gets right and the router wrong, and on the wrong answers the router sends as answers.
The stand-in's answers are recorded; the router runs live on 2 threads."""

import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import json  # noqa: E402

import torch  # noqa: E402
torch.set_num_threads(2)

import router_lib  # noqa: E402

router_lib.setup_runtime()
ADAPTER = router_lib.HERE / "data" / "recorded" / "lora-full"
# The threshold chapter 5 chose on dev, as the adapter's manifest records it.
threshold = json.loads((ADAPTER / "manifest.json").read_text())["handoff_threshold"]
# Keyed by test row index, not by position in the sample, so each lookup uses the sample's row numbers.
answers = router_lib.standin_rows()
test = router_lib.read_rows("test")  # (text, label index) per row
sample = router_lib.read_sample("test_200")
golds = [test[i][1] for i in sample]  # index 1 is the gold team, as an index
standin_preds = [answers[i]["label"] for i in sample]  # the label is the team's index, the same form as the gold label
tokenizer, model = router_lib.load_classifier(ADAPTER / "adapter")
preds, confs = router_lib.classify(model, tokenizer, [test[i][0] for i in sample])
n = len(sample)
router_right = [p == g for p, g in zip(preds, golds)]
standin_right = [p == g for p, g in zip(standin_preds, golds)]
handed_off = [router_lib.handoff(c, threshold) for c in confs]  # true below the threshold; a NaN confidence is handed off too
lost = [i for i in range(n) if standin_right[i] and not router_right[i]]
sent_wrong = sum(not r and not h for r, h in zip(router_right, handed_off))  # wrong and not handed off: what a caller receives
print(f"messages on test_200: {n}")
print(f"router banking77-lora-v1 correct: {sum(router_right)}/{n} ({sum(router_right) / n:.1%})")
print(f"stand-in correct: {sum(standin_right)}/{n} ({sum(standin_right) / n:.1%})")
print(f"router threshold from manifest: {threshold:.2f}")
print(f"router handed off: {sum(handed_off)}/{n} ({sum(handed_off) / n:.1%})")
print(f"right for the stand-in, wrong for the router: {len(lost)}/{n} ({len(lost) / n:.1%})")
print(f"of those, handed off by the router: {sum(handed_off[i] for i in lost)}/{len(lost)}")
print(f"wrong for the router and sent as an answer: {sent_wrong}/{n} ({sent_wrong / n:.1%})")
print(f"right for the router, wrong for the stand-in: {sum(r and not s for r, s in zip(router_right, standin_right))}/{n}")
```

Output:

```text
messages on test_200: 200
router banking77-lora-v1 correct: 172/200 (86.0%)
stand-in correct: 109/200 (54.5%)
router threshold from manifest: 0.63
router handed off: 33/200 (16.5%)
right for the stand-in, wrong for the router: 6/200 (3.0%)
of those, handed off by the router: 3/6
wrong for the router and sent as an answer: 11/200 (5.5%)
right for the router, wrong for the stand-in: 69/200
```

`test_200` is the first 200 messages of `test_1001`, a prefix the count script checks, so these counts are part of the full run and not a second sample. On it, the stand-in is right and the router wrong on 6/200 (3.0%) messages, and the router hands off 3/6 of them.

The hand-off holds back the wrong answers. The router sends 11/200 (5.5%) wrong answers on these 200 messages. On the messages it keeps, its accuracy is 156/167 (93.4%), and 33/200 (16.5%) of all 200 go to a person.

Forcing a small model onto the team list keeps every answer a team, and does not make the answer right. [Chapter 4](prompt-and-constrain#measure-the-constrained-answers) asked the two smaller models for a team that way. The table gives each prompted variant's count on the 200 messages of `test_200`:

| Prompted variant | Right on `test_200` |
| --- | --- |
| SmolLM2-135M-Instruct, raw prompt | 9/200 (4.5%) |
| SmolLM2-135M-Instruct, chat template | 11/200 (5.5%) |
| SmolLM2-360M-Instruct, raw prompt | 12/200 (6.0%) |

The raw 135M model gave one answer more often than any other (card_arrival, 165/200), and that team is the gold team for 0/200 of the messages. A model that leans on one answer is a prior, not a router. [Chapter 4](prompt-and-constrain#why-the-prior-wins) shows why a prompt cannot make up for a model this size.

The stand-in fails in patterns too. Across all 1001 messages, its answers never name 4 of the 77 teams, so every message whose gold team is one of them goes to another team. Two confusions tie for its most common error. The clearest is the team `Refund_not_showing_up`, which is answered as `request_refund` on 13/13 of its messages. A pair like that is where a labelled set has to be read before any model is trusted on it, and [chapter 2](measure-the-routing-task#where-the-labels-collide) lists the pairs for every candidate.

A student copies its teacher, including the teacher's mistakes. [Chapter 6](distill-a-larger-model#when-the-teacher-is-wrong) distilled the stand-in's answers into a student. The teacher agreed with the gold label on 549/1000 (54.9%) of the training rows it labelled, so the student learned from labels that were wrong almost half the time. The student reached 69/200 (34.5%) on `test_200`, and the same recipe trained on the gold labels of the same rows reached 77/200 (38.5%).

The student also falls below its teacher, which reached 109/200 (54.5%) on `test_200`, and below the gold-label control, by a gap this sample cannot settle ([chapter 6](distill-a-larger-model#measure-agreement-not-only-accuracy)). The student is right where the control is wrong on 24/200 messages, and the control where the student is wrong on 32/200.

A new team is another place the small model loses. A classifier head has one output for each team it was trained on, so a team without an output cannot be routed by it. Adding one means labelled messages for that team, a training run with the recipe from [chapter 5](fine-tune-with-lora), and the checks from [chapter 9](version-watch-and-fall-back#retrain-on-a-trigger) before the router sends a message to it. Whether a prompt change could add a new team is a question for the reader to test. This book did not measure a hosted model, and the table later in this chapter lists the question as open.

Put together, the small models here did three things: a prompted model leaned on one answer, a student copied its teacher's mistakes, and a team with no output could not be routed. None of these is a fault in the router's arithmetic. The stand-in did one thing more: it never named 4 teams and confused a pair. That is the stand-in's, not either option's. A larger threshold trades the router's 11/200 (5.5%) wrong answers on `test_200` for hand-offs ([chapter 5](fine-tune-with-lora#choose-the-threshold-on-dev)), but it gives no team an output and fixes neither the teacher's errors nor the stand-in's. Each changes what a caller sees: a wrong team, a handed-off message, or no team at all.

**Working rule:** Before you route with a small model, run it and the hosted model on the same fixed sample. Count the messages each gets right that the other gets wrong, and the wrong answers that would reach a caller. Count a prompted model's answers against the team list, and count how often its most common answer is the gold team. Do not route a team that has no labelled messages of its own, and do not train a student on a teacher's labels before you have counted how often the teacher agrees with the gold labels.

## Count the bill and the machine {#count-the-bill-and-the-machine}

In this book, the hosted bill is what it costs to use a model on a provider's machines for a month. It's the number of messages times the cost of one: its input tokens at the input price plus its output tokens at the output price. A price list written per million tokens gives the price per token when divided by one million. A routing message is long on the input side, because the prompt and the message are both counted, and short on the output side, because the answer is one team name.

In this book, the machine bill is what it costs to keep a machine for a month to run your own model: its hours times its hourly rate. It's the same whether the machine is busy or idle. What those hours yield depends on two things. Utilisation is the share of its paid time that a machine, such as a rented server, spends doing work. The lower it is, the more each unit of work costs.

The other is throughput, and together they give the machine's capacity. Machine capacity is the amount of work one machine can be expected to do in a period: its throughput, such as requests per second, times the seconds in the period, times the share of time it's kept busy. It shows how many machines a workload needs. Here the work is routing messages and the period is a month. The bill is fixed, so the machine's cost per message depends on how many messages it routes, and the comparison needs a volume before it gives an answer.

The three formulas below hold for any pair of options.

```
hosted cost per month = messages × (input tokens × input price + output tokens × output price)
machine cost per month = hours × machine cost per hour
machine capacity per month = messages per second × seconds per month × utilisation
```

Each input needs a value, and each price needs a date and a source. The book quotes no hosted price, because it has none with both a source and a date that a reader could check. Read your provider's price page on the day you run the comparison, and write the price, its date and its address beside the number.

Input tokens also need a tokenizer. A hosted provider's count may differ from an open model's count of the same text, and this book did not measure one. The routing prompt is what a hosted model would receive for each message: the list of 77 team names and the message, as `router_prompt` builds it. The monthly example counts it with the tokenizer of SmolLM2-135M-Instruct, which gives 587 tokens per message, and the example labels that count as a stand-in for the provider's.

Throughput is the input that a recording has to supply, because it depends on the machine. The recording names its machine and saves the rates it measured. On a cloud machine with 4 vCPUs and 15 GiB of memory, at 4 threads, the stand-in routed 0.32 messages a second at one message per call. The router's classifier, `banking77-lora-v1`, in float32, routed 19.0 messages a second at the same call size. Its rate in batches of 16 is in the output as well.

Only the one-per-call pair is like for like. The classifier in batches of 16 takes 16 messages in one forward pass, and the stand-in takes one message per call with its whole router prompt. So the batched ratio of 104.0 mixes model size with batching, and this chapter does not use it for the comparison. The comparison uses the one-per-call ratio of 60.8. Each copy got one timed pass over the 200 messages of `test_200`, after a warm-up of one message, with tokenization inside the timed span. The ratios come from unrounded rates, so they are not exactly the quotient of the printed rates.

Example `cost-ratio-from-recording` (Python 3.12.15 · torch 2.16.0+cpu · transformers 5.27.1), passing in Edition 2027.01.2:

```python
"""The throughput rates and ratios as recorded, and the machine they were measured on. The prose rests on the
one-per-call ratio line, the like-for-like comparison; the batched lines differ in call size. Reads the recording only; no model runs."""

import json

import router_lib

folder = router_lib.HERE / "data" / "recorded" / "throughput"
ratios = json.loads((folder / "ratios.json").read_text())
rates = router_lib.recorded_rates()
manifest = json.loads((folder / "manifest.json").read_text())

print(f"machine: {manifest['machine'].split(', ')[0]}")  # the machine's description is cut at its first comma, which keeps the name and drops the rest
print(f"threads: {manifest['settings']['n_threads']}")
print(f"messages on test_200: {ratios['messages']}")
print(f"stand-in rate, one per call (messages a second): {rates['standin_one_message_per_call']}")
print(f"classifier fp32 rate, one per call (messages a second): {rates['classifier_fp32_one_message_per_call']}")
print(f"classifier fp32 rate, batches of 16 (messages a second): {rates['classifier_fp32_batches_of_16']}")
print(f"classifier int8 rate, batches of 16 (messages a second): {rates['classifier_int8_batches_of_16']}")
# Each ratio is computed from unrounded rates, so it is not the quotient of the printed rates.
print(f"fp32 over stand-in, one per call, throughput ratio: {ratios['classifier_fp32_one_at_a_time_over_standin']}")
print(f"fp32 over stand-in, batches of 16, throughput ratio: {ratios['classifier_fp32_over_standin']}")
print(f"int8 over stand-in, batches of 16, throughput ratio: {ratios['classifier_int8_over_standin']}")
print(f"int8 over fp32, batches of 16, throughput ratio: {ratios['classifier_int8_over_fp32']}")
print(f"predictions agreeing, fp32 and int8: {ratios['agreement_fp32_int8']}/{ratios['messages']}")
```

Output:

```text
machine: a cloud machine with 4 vCPUs and 15 GiB of memory
threads: 4
messages on test_200: 200
stand-in rate, one per call (messages a second): 0.32
classifier fp32 rate, one per call (messages a second): 19.0
classifier fp32 rate, batches of 16 (messages a second): 33.0
classifier int8 rate, batches of 16 (messages a second): 29.0
fp32 over stand-in, one per call, throughput ratio: 60.8
fp32 over stand-in, batches of 16, throughput ratio: 104.0
int8 over stand-in, batches of 16, throughput ratio: 91.8
int8 over fp32, batches of 16, throughput ratio: 0.9
predictions agreeing, fp32 and int8: 200/200
```

On this machine, at this thread count, the int8 copy was no faster than float32. Its ratio over float32 in batches of 16 is 0.9. [Chapter 7](quantize-and-measure#measure-speed-in-a-recording) said that fewer bytes do not settle speed, and this recording measures the speed. The two copies agreed on 200/200 predictions. The recording ran at that thread count, and this book's serving budget is two vCPUs, so a reader's rates should come from a recording on their own machine at their own thread count.

The bill needs a rate for the router, and the recording gives one: the classifier at one message per call, timed as the stand-in was. The route handles one message per request, so the bill uses that rate. A reader replaces it with one taken on their own machine.

Example `monthly-bill-from-labelled-inputs` (Python 3.12.15 · torch 2.16.0+cpu · transformers 5.27.1), passing in Edition 2027.01.2:

```python
"""The monthly bill for a hosted model and for the router on one machine, from inputs the reader sets. The hosted bill,
the machine's bill and the cheaper-route line are the point the prose rests on. The prices, volume, machine cost
and utilisation are example values, not published prices; the token counts are live and the router's rate is recorded."""

import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch  # noqa: E402

torch.set_num_threads(2)

import router_lib  # noqa: E402

router_lib.setup_runtime()
inputs = router_lib.bill_inputs_recorded()
test = router_lib.read_rows("test")
messages = [test[i][0] for i in router_lib.read_sample("test_200")]  # index 0 is the text; the label is index 1

# The hosted prompt, counted with the 135M model's tokenizer as a stand-in for the provider's.
input_tokens = router_lib.router_prompt_tokens(messages)
# Prices are per million tokens, hence the division at the end.
per_message = (input_tokens * inputs["price_per_million_input_tokens"]
               + inputs["output_tokens_per_message"] * inputs["price_per_million_output_tokens"]) / 1_000_000
hosted_month = inputs["messages_per_month"] * per_message

machine_month = inputs["machine_cost_per_hour"] * inputs["hours_per_month"]
capacity = inputs["router_messages_per_second"] * 3600 * inputs["hours_per_month"] * inputs["utilisation"]

print(f"example input, messages per month: {inputs['messages_per_month']}")
print(f"example input, price per million input tokens, USD: {inputs['price_per_million_input_tokens']}")
print(f"example input, price per million output tokens, USD: {inputs['price_per_million_output_tokens']}")
print(f"example input, output tokens per message: {inputs['output_tokens_per_message']}")
print(f"example input, machine cost per hour, USD: {inputs['machine_cost_per_hour']}")
print(f"example input, hours per month: {inputs['hours_per_month']}")
print(f"example input, utilisation: {inputs['utilisation']}")
print(f"recorded input, router messages per second, one per call: {inputs['router_messages_per_second']}")
print(f"input tokens per message, hosted prompt (counted with SmolLM2-135M-Instruct, a stand-in tokenizer): {input_tokens}")
print(f"example hosted price per message (example prices), USD: {per_message:.6f}")
print(f"example hosted bill per month (example prices), USD: {hosted_month:.2f}")
print(f"example machine bill per month (example cost per hour), USD: {machine_month:.2f}")
print(f"machine capacity per month (recorded rate, example utilisation): {capacity:.0f}")
print(f"example machine cost per message at capacity (example cost per hour), USD: {machine_month / capacity:.6f}")
print(f"example volume within machine capacity: {'yes' if inputs['messages_per_month'] <= capacity else 'no'}")  # above capacity, one machine cannot carry the volume and this bill does not hold
print(f"example values, cheaper route at the input volume: {'hosted' if hosted_month < machine_month else 'machine'}")
```

Output:

```text
example input, messages per month: 100000
example input, price per million input tokens, USD: 1.0
example input, price per million output tokens, USD: 4.0
example input, output tokens per message: 6
example input, machine cost per hour, USD: 0.4
example input, hours per month: 730
example input, utilisation: 0.5
recorded input, router messages per second, one per call: 19.0
input tokens per message, hosted prompt (counted with SmolLM2-135M-Instruct, a stand-in tokenizer): 587
example hosted price per message (example prices), USD: 0.000611
example hosted bill per month (example prices), USD: 61.10
example machine bill per month (example cost per hour), USD: 292.00
machine capacity per month (recorded rate, example utilisation): 24966000
example machine cost per message at capacity (example cost per hour), USD: 0.000012
example volume within machine capacity: yes
example values, cheaper route at the input volume: hosted
```

At these example inputs, the hosted route is the cheaper one. The hosted bill is 61.10 USD a month for the example volume, and a machine of your own costs 292.00 USD a month whatever the volume.

At the recorded rate and the example utilisation, the machine can route 24966000 messages a month, and at full capacity its cost per message is 0.000012 USD. The example volume of 100000 messages a month sits far below that capacity, and the break-even section finds where the two bills cross. The cost per hour in these inputs suits the recorded machine; a two-vCPU machine needs its own recorded rate.

Every input in this bill can stop being true. Prices change, so a price read in one month is a fact about that month. The utilisation here is an assumption about traffic that has not happened yet, and an inbox's volume moves with the products the bank sells and with the events that fill its queue. A machine that was idle half the month in one quarter can be busy all of the next. So count again each month, with the actual volume, the price on its date and the utilisation the machine measured. A comparison made once is a record of the month it was made in.

**Working rule:** Compare the two bills with inputs you have checked and a machine you have priced. Write each price with its source and the date you read it. Count the input tokens with the tokenizer of the hosted model you compare with, and take the throughput from a recording on the machine you would buy. Where a value is an example, say so beside it, and replace it before you decide.

## Keep the data inside the building {#keep-the-data-inside-the-building}

This section is not a cost comparison, and none of the numbers in this book decide it. Each message the inbox receives is a customer's text. When a hosted model answers it, the text leaves the bank's machines and goes to the provider's. For each message, a hosted call sends the message text and the list of 77 team names. The bank may not want that, for reasons of its own: its customers' data, its contracts, its rules for who may read what. Those reasons hold even when the hosted bill is lower.

The messages in this book are BANKING77's public messages, so the book's own runs show nothing about privacy. The requirement belongs to the bank, and only the bank can say whether it applies.

A small model that stays on the bank's machines meets the requirement by where it runs. The router, its weights and its logs stay under the bank's controls, and the versioning and file checks from [chapter 9](version-watch-and-fall-back#check-the-adapters-files-against-its-manifest) apply to every adapter the route loads. A derived copy, such as the int8 copy, has no manifest or pin of its own, so it needs both before it serves. Staying inside has a cost of its own, which is not a bill. The bank runs the machine, keeps it patched, and keeps the route's checks running, including the hand-off that stays in the route whatever else changes ([chapter 8](serve-the-router-on-a-cpu#one-route-that-returns-the-hand-off)).

A bill is a number that moves with the volume, the price and the date. A requirement does not move. So settle the requirement first, and then compare only the options that meet it. A small model that runs on the bank's machines is one such option. A larger open model that runs there is another. The stand-in is one, and on this machine it routed 0.32 messages a second one per call, against 19.0 for the classifier. That gap is its measured cost in throughput, 60.8 times over, and it is not a cost in money. If no option meets the requirement at the volume the inbox expects, the cost comparison has nothing to decide. A small model that meets the requirement still has to pass the accuracy and hand-off counts in the first section, and meeting the requirement does not excuse it from them.

**Working rule:** Settle the data requirement before the cost. Write it down as a requirement, with the people who own it, and do not count it as a saving or as a cost. When the messages must stay on the bank's machines, choose a model that runs there, and then count its accuracy and its hand-offs as in the first section of this chapter.

## Choose with a table {#choose-with-a-table}

The questions above are not all about cost, and most of them can be answered before anyone runs a recording. The table below sets the questions side by side. For each, it gives what a small router looks like, what a hosted model looks like, and what to count on your inbox.

| Question | Small router | Hosted model | What to measure |
| --- | --- | --- | --- |
| Must the messages stay on the bank's machines? | Meets it: runs on the bank's machines | Doesn't: the text goes to the provider | Requirement, not a count: decide it first |
| Must every answer be a team? | Yes, by a head or by constrained decoding ([chapter 4](prompt-and-constrain)) | Only if a prompt and a check keep it to the list | Answers outside the team list, on a fixed sample |
| How often does the team list change? | A new team needs labelled messages and a training run ([chapter 9](version-watch-and-fall-back)) | Whether a prompt change is enough: a question to test | The labelled messages and steps a new team takes to route |
| How many messages a month? | A fixed monthly bill, up to its capacity | A bill per message, growing with volume | The break-even count in the last section |
| How many labelled messages does each team have? | Enough to train on and to test each team ([chapter 2](measure-the-routing-task)) | Few or none, for a prompt | Labelled messages per team, counted on the training split |
| Does the task need open text or broad knowledge? | Limited to the team list, and its open-text answers failed in this book's first trial | A question to test | Accuracy on the same fixed sample, with its count |

The table is a list of what to count, not a score. Read its rows in order: the requirement in the first row, then the team list, then the volume, because each one can end the question before the next is asked. In the last column, a cell that begins "Requirement" names a decision that comes before the counts. Every other cell names a count, taken on your sample, with its denominator printed. The open-text row rests on the first trial in [chapter 4](prompt-and-constrain#why-free-text-fails): the 135M model's unconstrained answers were team names on 0/20 messages.

**Working rule:** Answer every row from your inbox before you choose. Where a row asks for a count, take it on a fixed sample and print its denominator. Where a row names a requirement, let the requirement decide before the counts do, and write it into the decision as a requirement.

## Know the break-even {#know-the-break-even}

The break-even is the volume at which two options cost the same, such as a hosted model paid per request and a machine rented at a fixed price. Below it, paying per request is cheaper, and above it the fixed price is. Here the costs are the two monthly bills, at the inputs you set, and the machine is the cheaper one only while the volume is inside its capacity. The machine's bill is paid whether it is busy or idle, so the break-even divides that bill by the hosted price per message:

break-even messages per month = machine bill per month ÷ hosted price per message

The formula does not subtract the machine's cost per message from the hosted price. The machine cost per message is what each message costs on a machine with a fixed price: the price for a period divided by the messages handled in it. It's lowest when the machine is as busy as it can be. At capacity it is the fixed bill divided by the capacity, and that bill is already counted once in the numerator. Subtracting the same cost again would count the machine twice. The formula also holds only within capacity. Above it, one machine cannot carry the volume, and the count is made again for a second machine, with its own bill and its own capacity.

Example `break-even-from-recorded-ratio` (Python 3.12.15 · torch 2.16.0+cpu · transformers 5.27.1), passing in Edition 2027.01.2:

```python
"""The monthly volume at which one machine's bill equals the hosted bill for the router's prompts. The break-even line
is the point the prose rests on, and it holds only inside the capacity line, which the last line checks. The prices and
the machine's cost are example values, as in the bill; the router's rate is recorded on the machine."""

import math
import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch  # noqa: E402

torch.set_num_threads(2)

import router_lib  # noqa: E402

router_lib.setup_runtime()
inputs = router_lib.bill_inputs_recorded()  # example prices and cost per hour, with the router's rate from the recording
test = router_lib.read_rows("test")  # (text, label index) for every test row, in file order
messages = [test[i][0] for i in router_lib.read_sample("test_200")]  # index 0 is the text; the label is index 1

# Mean count of the whole router prompt, team list included, with SmolLM2-135M's tokenizer.
input_tokens = router_lib.router_prompt_tokens(messages)
# Prices are per million tokens, hence the division at the end.
per_message = (input_tokens * inputs["price_per_million_input_tokens"]
               + inputs["output_tokens_per_message"] * inputs["price_per_million_output_tokens"]) / 1_000_000
machine_month = inputs["machine_cost_per_hour"] * inputs["hours_per_month"]
capacity = inputs["router_messages_per_second"] * 3600 * inputs["hours_per_month"] * inputs["utilisation"]

# The machine's bill is the same each month up to its capacity, so the hosted bill
# equals it at messages = machine bill / hosted price per message.
# Rounded up: the first whole message count at which the machine is no dearer.
breakeven = math.ceil(machine_month / per_message)

print(f"input tokens per message, hosted prompt (counted with SmolLM2-135M-Instruct, a stand-in tokenizer): {input_tokens}")
print(f"example hosted price per message (example prices), USD: {per_message:.6f}")
print(f"example machine bill per month (example cost per hour), USD: {machine_month:.2f}")
print(f"machine capacity per month (recorded rate, example utilisation): {capacity:.0f}")
print(f"example break-even messages per month (example prices and cost per hour): {breakeven}")
print(f"break-even within machine capacity: {'yes' if breakeven <= capacity else 'no'}")
```

Output:

```text
input tokens per message, hosted prompt (counted with SmolLM2-135M-Instruct, a stand-in tokenizer): 587
example hosted price per message (example prices), USD: 0.000611
example machine bill per month (example cost per hour), USD: 292.00
machine capacity per month (recorded rate, example utilisation): 24966000
example break-even messages per month (example prices and cost per hour): 477906
break-even within machine capacity: yes
```

With the example values, the machine's bill of 292.00 USD breaks even at 477906 messages a month. That count sits inside the machine's capacity of 24966000 messages a month (the check prints yes). That capacity uses the recorded one-per-call rate with the example utilisation.

The break-even does not depend on the rate, only on the bill and the hosted price. The volume of 100000 messages a month sits well below it, so the hosted bill is the lower one.

*Figure 10.1. The two monthly bills against messages a month, from zero to three times the break-even, at the example prices.*

![The hosted bill rises in a straight line with volume, and the machine's flat dashed bill crosses it at the break-even.](https://rollingedition.ai/books/small-open-models/2027.01.2/figures/break-even-bills.svg)

Example `figure-break-even-bills` (Python 3.12.15 · matplotlib 3.11.2 · torch 2.16.0+cpu · transformers 5.27.1), passing in Edition 2027.01.2:

```python
"""The two monthly bills against messages a month, from zero to three times the break-even: the hosted bill grows with volume and the machine's stays flat, so they cross at the break-even. The prose rests on the span-end lines and the capacity line; the break-even is asserted equal to break-even-from-recorded-ratio's line, and no model runs."""

import math
import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch  # noqa: E402

torch.set_num_threads(2)

import router_lib  # noqa: E402

router_lib.setup_runtime()
inputs = router_lib.bill_inputs_recorded()
messages = [router_lib.read_rows("test")[i][0] for i in router_lib.read_sample("test_200")]  # index 0 is the text

# The same computation as break-even-from-recorded-ratio.
input_tokens = router_lib.router_prompt_tokens(messages)
# Prices are per million tokens, hence the division at the end.
per_message = (input_tokens * inputs["price_per_million_input_tokens"]
               + inputs["output_tokens_per_message"] * inputs["price_per_million_output_tokens"]) / 1_000_000
machine_month = inputs["machine_cost_per_hour"] * inputs["hours_per_month"]
capacity = inputs["router_messages_per_second"] * 3600 * inputs["hours_per_month"] * inputs["utilisation"]
# Rounded up: the first whole message count at which the machine is no dearer.
breakeven = math.ceil(machine_month / per_message)
# break-even-from-recorded-ratio prints this count; update both if an input changes.
assert breakeven == 477906, "not break-even-from-recorded-ratio"

# The span runs from zero to three times the break-even.
span_end = 3 * breakeven
assert span_end <= capacity, "span past one machine's capacity"

print(f"example machine bill per month (example cost per hour), USD: {machine_month:.2f}")
print(f"example break-even messages per month (example prices and cost per hour): {breakeven}")
print(f"example hosted bill at the break-even (example prices), USD: {breakeven * per_message:.2f}")
print(f"span end, messages a month: {span_end}")
print(f"example hosted bill at the span end (example prices), USD: {span_end * per_message:.2f}")
print(f"span within machine capacity: {'yes' if span_end <= capacity else 'no'}")

from lib.figures import ACCENT, INK, MUTED, new_figure, save  # noqa: E402

fig, ax = new_figure()
ax.plot([0, span_end / 1000], [0, span_end * per_message], color=ACCENT, label="hosted model bill (example prices), USD")  # a straight line through zero
ax.plot([0, span_end / 1000], [machine_month, machine_month], color=INK, linestyle="--", label="machine bill (example cost per hour), USD")
ax.plot([breakeven / 1000], [machine_month], "o", color=MUTED)
ax.annotate(f"break-even: {breakeven:,} messages a month", (breakeven / 1000, machine_month),
            xytext=(12, -36), textcoords="offset points", color=INK,
            arrowprops=dict(arrowstyle="-", color=MUTED, linewidth=0.8))
ax.set_xlabel("messages a month, thousands")
ax.set_ylabel("monthly bill, USD")
ax.set_xlim(0, span_end / 1000)
ax.set_ylim(0, span_end * per_message * 1.1)
ax.legend(loc="upper left")
save(fig, "break-even-bills")
```

Output:

```text
example machine bill per month (example cost per hour), USD: 292.00
example break-even messages per month (example prices and cost per hour): 477906
example hosted bill at the break-even (example prices), USD: 292.00
span end, messages a month: 1433718
example hosted bill at the span end (example prices), USD: 876.00
span within machine capacity: yes
figure: figures/break-even-bills.svg
```

In Figure 10.1, the hosted bill is the solid line that starts at zero and rises with the volume, and the machine's bill is the dashed line that stays flat across the span, from zero to 1433718 messages a month. The two lines cross at the break-even, and past it the gap widens with every message: at the end of the span, at the example prices, the hosted bill is 876.00 USD against the machine's 292.00 USD. The whole span sits inside one machine's capacity, so the flat line holds across all of it.

A cost point is not a decision, and the inbox still decides the rest. It answers the cost question only after the requirement in [keep the data inside the building](#keep-the-data-inside-the-building) is settled. If the messages must stay inside, the question is which small model meets the accuracy and hand-off counts, and the break-even says what that machine costs against a hosted model at each volume. If the requirement lets a hosted model in, and the volume is below the break-even, the hosted model is the lower-cost route at the example prices. Above the break-even, the machine is the lower-cost route, provided the volume is inside its capacity and the router's wrong answers reaching a caller are numbers the support staff can accept. Hand-offs go to a person whatever the bill says: on the first 200 messages, the router hands off 33/200 (16.5%) of them.

**Working rule:** Compute the break-even with your machine's bill and the hosted price you read, with that price's date and source written beside it. Check that the volume you expect sits inside the capacity you measured on your machine before you read the break-even as a saving. Above that capacity, count a second machine and compute again. Read the break-even as a cost point, not a decision. The requirements and the accuracy counts from the earlier sections still decide whether the router goes live.

## The decisions this book made for the inbox {#the-decisions-this-book-made-for-the-inbox}

On the samples and machines the book names, these are the numbers that bear on the inbox. Each one carries the chapter that counts it.

- **Accuracy.** On all of `test_1001`, the router is right on 847/1001 (84.6%), and the stand-in on 560/1001 (55.9%) ([chapter 2](measure-the-routing-task#the-baseline-from-recorded-answers)). The router hands off the rest to a person, and 76/1001 (7.6%) wrong answers still reach a caller. Those are the count the support staff must accept before the router goes live.
- **Speed.** On the recorded machine, at one message per call, the classifier ran at 19.0 messages a second against the stand-in's 0.32, a ratio of 60.8 ([chapter 7](quantize-and-measure#measure-speed-in-a-recording) says how speed is measured). The int8 copy gave no speed reason to serve: its ratio over float32 in batches of 16 was 0.9. So the float32 adapter stays the one the route serves ([chapter 8](serve-the-router-on-a-cpu#one-route-that-returns-the-hand-off)).
- **Cost.** At the example inputs, 100000 messages a month cost 61.10 USD on the hosted side and 292.00 USD on a machine of your own. The break-even is 477906 messages a month, inside a capacity of 24966000. These are example prices and an example cost per hour, so replace them with your own, each with its date and source, before you read the break-even as a decision.
- **The data requirement.** If the messages must stay on the bank's machines, the hosted model is out, and the choice is among options that run there. Settle that first, as the section on keeping the data inside the building says.
- **Where the small model is not the choice.** A team with no labelled messages has no output in the head, and a new team needs the steps in [chapter 9](version-watch-and-fall-back#retrain-on-a-trigger). Open-text answers failed in this book's first trial ([chapter 4](prompt-and-constrain#why-free-text-fails)). A hosted model is expected to do better on open text and broad knowledge, which is a question to test. And at a volume below the break-even, where a hosted model is allowed, the hosted model is the cheaper route at the example prices.
- **What was learned.** The data requirement and the team list decide which options are left. Only after that does the bill choose among them.

**The verdict for the inbox.** If the messages must stay on the bank's machines, and every team has labelled messages, a small router on the bank's own machine is the choice, provided the volume is above the break-even at the bank's own prices and inside the machine's capacity. The hand-off to a person stays in the route whatever the bill says. Count the wrong answers that reach a caller on the bank's own sample before it goes live.

**Working rule:** Write this list again from your inbox, with your numbers, before you choose. A verdict that does not come from your counts, dates and requirements is not the book's verdict for your inbox.
