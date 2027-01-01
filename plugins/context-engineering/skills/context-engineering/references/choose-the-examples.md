---
title: "Context Engineering"
chapter: "Choose the examples in the prompt"
chapter_id: choose-the-examples
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/choose-the-examples
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Choose the examples in the prompt,” chapter 4 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/choose-the-examples. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Choose the examples in the prompt

Each example in a prompt costs tokens on every call and changes the replies, so this chapter says what each one costs in tokens on each model, and measures what the examples do to the replies. You'll count the small model's replies at none, one, three and eight examples, check whether the recorded 4B (Qwen3-4B-Instruct-2507)'s accuracy moves with none and with three, and decide which examples to keep.

In chapter 1, the small model copied a clause's header where a value was wanted. The usual remedy is to put solved questions in the prompt. A shot is one worked example, an input with the output it should get, placed in a prompt to show a model how to do a task. A few-shot prompt has several; a zero-shot prompt has none. Here each shot is a traveller's question about the tariff with the answer it should get, sent as an earlier turn of the conversation. A shot costs tokens on every call, so it has to fit the budget that [chapter 2](#a-budget-belongs-to-a-model) set. It can also change the replies in ways that accuracy doesn't show. This chapter measures what the shots buy and what they do to the replies.

## Shots and what they cost {#shots-and-what-they-cost}

In-context learning is a model doing a task from examples placed in its input, with no training on them. Its weights don't change, so it lasts only while the examples are in the input. Few-shot prompting, in the sense [Brown et al. (2020)](https://arxiv.org/abs/2005.14165) use, is in-context learning from several examples. In their GPT-3 experiments they typically used 10 to 100 examples, as many as fit the context window, and they note that more examples are usually but not always better. This chapter's shots are drawn at random from the train split, with a fixed seed. The draws nest: the one-shot set is inside the three-shot set, and the three-shot set inside the eight-shot set. Each shot is sent as an earlier turn of the conversation, so the model reads it as a past exchange, not as part of its instructions. None of the dev items that the arms are scored on is ever a shot.

Example `shots-and-tokens` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""What each shot adds to the prompt on both models, counted from the same prompts the shots queues hold. The 0-to-3 shot
figure is the like-for-like comparison: the same three shots on both models. The 0-to-8 figure is the 0.6B's alone, and
it is higher because shots 4 to 8 are longer. The 4B's largest prompt stays under 4,096. No model runs."""
from lib import shotsweep                                # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

index = shotsweep.build_index()
items25 = shotsweep.policy_items_25()
items4 = shotsweep.items_4b(items25)


def counts(tk, items, arms):
    """Prompt tokens for every item at every arm: {shots: [tokens per item]}."""
    return {k: [shotsweep.prompt_tokens(tk, item, index, shotsweep.demonstrations(k)) for item in items]
            for k in arms}


small = counts(Tokens("0.6b"), items25, shotsweep.ARMS_06)
for k in shotsweep.ARMS_06:
    row = small[k]
    print(f"0.6B, {k} shots, prompt tokens, all {len(row)} items, total: {sum(row):,}")
    print(f"0.6B, {k} shots, prompt tokens, mean per item: {sum(row) / len(row):,.0f}")
print(f"0.6B, tokens each shot adds (0 to 3 shots, mean per item): "
      f"{(sum(small[3]) - sum(small[0])) / (3 * len(items25)):,.0f}")
print(f"0.6B, tokens each shot adds (0 to 8 shots, mean per item): "
      f"{(sum(small[8]) - sum(small[0])) / (8 * len(items25)):,.0f}")

large = counts(Tokens("4b"), items4, shotsweep.ARMS_4B)
for k in shotsweep.ARMS_4B:
    row = large[k]
    print(f"4B, {k} shots, prompt tokens, {len(row)} items, total: {sum(row):,}")
print(f"4B, tokens each shot adds (0 to 3 shots, mean per item): "
      f"{(sum(large[3]) - sum(large[0])) / (3 * len(items4)):,.0f}")
largest = max(max(row) for row in large.values())
print(f"4B, largest prompt in either arm, tokens: {largest:,}")
assert largest <= 4096, "a 4B prompt over 4,096 tokens: the sweep is out of its budget"
```

Output:

```text
0.6B, 0 shots, prompt tokens, all 25 items, total: 24,072
0.6B, 0 shots, prompt tokens, mean per item: 963
0.6B, 1 shots, prompt tokens, all 25 items, total: 25,197
0.6B, 1 shots, prompt tokens, mean per item: 1,008
0.6B, 3 shots, prompt tokens, all 25 items, total: 27,197
0.6B, 3 shots, prompt tokens, mean per item: 1,088
0.6B, 8 shots, prompt tokens, all 25 items, total: 33,597
0.6B, 8 shots, prompt tokens, mean per item: 1,344
0.6B, tokens each shot adds (0 to 3 shots, mean per item): 42
0.6B, tokens each shot adds (0 to 8 shots, mean per item): 48
4B, 0 shots, prompt tokens, 20 items, total: 19,149
4B, 3 shots, prompt tokens, 20 items, total: 21,649
4B, tokens each shot adds (0 to 3 shots, mean per item): 42
4B, largest prompt in either arm, tokens: 1,170
```

Read the output as a price list. Over the same three shots, each shot adds 42 tokens on the 0.6B (Qwen3-0.6B) and 42 on the 4B, so the two models are compared like for like. Over all eight shots the 0.6B's figure is 48 tokens, higher because the later shots are longer. Each count uses its own model's tokenizer and chat template.

We did not compare random shots with the nearest ones, those most similar to the question. The recording budget went to the 25 items on the 0.6B and to 20 paired items for each 4B comparison, and the nearest-shot comparison did not fit in it.

## What shots do to the small model's replies {#what-shots-do-to-the-small-model}

The recorded 0.6B was run on the pilot's 25 dev policy items, the same items as its floor run, at none, one, three and eight shots. Each prompt has the chapter 3 instruction without tools, the five clauses that [BM25](#rank-the-clauses) ranks highest for each question, the shots, and the question. Its replies were counted in code. The 0.6B is below [the floor](#where-a-rule-goes) in every arm: 4 of 25 with none, 4 with one, 5 with three and 4 with eight. So this section claims no accuracy difference for the 0.6B. It counts the form of its replies instead, which the floor does not limit.

Example `shot-form-counts` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The 0.6B's replies to the 25 dev policy items at 0, 1, 3 and 8 shots, with each form error counted in code: a decline,
a false decline, a clause ID or header where a value is asked, a value copied from a shot, and tool-call JSON. The
replies are recorded (floor-0-6b for 0 and 3 shots, shots-0-6b for 1 and 8); the counts are not accuracy."""
from lib import shotsweep                                # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

index = shotsweep.build_index()
items = shotsweep.policy_items_25()
tk = Tokens("0.6b")
n = len(items)

for k in shotsweep.ARMS_06:
    shot_items = shotsweep.demonstrations(k)
    replies = [shotsweep.recorded_reply(shotsweep.RECORDING_06[k], tk, item, index, shot_items) for item in items]
    correct = sum(shotsweep.correct_flags(items, replies))
    counts = shotsweep.count_forms(items, replies, shot_items)
    forms = shotsweep.shot_forms(shot_items)
    print(f"0.6B, {k} shots, shot answers a value, of {k}: {forms['value']}")
    print(f"0.6B, {k} shots, shot answers NOT IN TARIFF, of {k}: {forms['declined']}")
    print(f"0.6B, {k} shots, shot answers a clause ID, of {k}: {forms['clause_id']}")
    print(f"0.6B, {k} shots, correct, of {n} (below the 0.3 floor; no accuracy claim): {correct}")
    print(f"0.6B, {k} shots, declined, of {n}: {counts['declined']}")
    print(f"0.6B, {k} shots, false declines, of {n}: {counts['false_decline']}")
    print(f"0.6B, {k} shots, clause ID or header where a value is asked, of {n}: {counts['clause_or_header']}")
    print(f"0.6B, {k} shots, value copied from a shot, of {n}: {counts['copied_value']}")
    print(f"0.6B, {k} shots, tool-call JSON, of {n}: {counts['tool_call_json']}")
```

Output:

```text
0.6B, 0 shots, shot answers a value, of 0: 0
0.6B, 0 shots, shot answers NOT IN TARIFF, of 0: 0
0.6B, 0 shots, shot answers a clause ID, of 0: 0
0.6B, 0 shots, correct, of 25 (below the 0.3 floor; no accuracy claim): 4
0.6B, 0 shots, declined, of 25: 0
0.6B, 0 shots, false declines, of 25: 0
0.6B, 0 shots, clause ID or header where a value is asked, of 25: 3
0.6B, 0 shots, value copied from a shot, of 25: 0
0.6B, 0 shots, tool-call JSON, of 25: 0
0.6B, 1 shots, shot answers a value, of 1: 1
0.6B, 1 shots, shot answers NOT IN TARIFF, of 1: 0
0.6B, 1 shots, shot answers a clause ID, of 1: 0
0.6B, 1 shots, correct, of 25 (below the 0.3 floor; no accuracy claim): 4
0.6B, 1 shots, declined, of 25: 1
0.6B, 1 shots, false declines, of 25: 0
0.6B, 1 shots, clause ID or header where a value is asked, of 25: 11
0.6B, 1 shots, value copied from a shot, of 25: 5
0.6B, 1 shots, tool-call JSON, of 25: 0
0.6B, 3 shots, shot answers a value, of 3: 2
0.6B, 3 shots, shot answers NOT IN TARIFF, of 3: 1
0.6B, 3 shots, shot answers a clause ID, of 3: 0
0.6B, 3 shots, correct, of 25 (below the 0.3 floor; no accuracy claim): 5
0.6B, 3 shots, declined, of 25: 15
0.6B, 3 shots, false declines, of 25: 12
0.6B, 3 shots, clause ID or header where a value is asked, of 25: 5
0.6B, 3 shots, value copied from a shot, of 25: 1
0.6B, 3 shots, tool-call JSON, of 25: 0
0.6B, 8 shots, shot answers a value, of 8: 2
0.6B, 8 shots, shot answers NOT IN TARIFF, of 8: 2
0.6B, 8 shots, shot answers a clause ID, of 8: 4
0.6B, 8 shots, correct, of 25 (below the 0.3 floor; no accuracy claim): 4
0.6B, 8 shots, declined, of 25: 15
0.6B, 8 shots, false declines, of 25: 12
0.6B, 8 shots, clause ID or header where a value is asked, of 25: 8
0.6B, 8 shots, value copied from a shot, of 25: 3
0.6B, 8 shots, tool-call JSON, of 25: 0
```

Each reply's form is checked in code. A decline is the reply `NOT IN TARIFF`. A [false decline](#score-the-answers) is a decline on an item the tariff does answer, so false declines are among the declines. A clause ID or header where a value is asked is a wrong reply to a value question that is only a clause ID or begins with a clause header. A reply that names a clause inside a sentence is not counted. A [copied value](#copied-values) is covered in its own section below. A reply can fall in more than one column. The table gives each arm's counts out of 25.

| Shots | Clause ID or header | Value copied from a shot | Declined | False declines |
| --- | --- | --- | --- | --- |
| 0 | 3 | 0 | 0 | 0 |
| 1 | 11 | 5 | 1 | 0 |
| 3 | 5 | 1 | 15 | 12 |
| 8 | 8 | 3 | 15 | 12 |

The replies depend on what the shots were, so here they are, from one random draw in one order.

| Shots | Value answers | NOT IN TARIFF answers | Clause-ID answers |
| --- | --- | --- | --- |
| 1 | 1 | 0 | 0 |
| 3 | 2 | 1 | 0 |
| 8 | 2 | 2 | 4 |

Shots did not fix the header copying that chapter 1 printed. One shot raised the clause-ID-or-header replies from 3 to 11 of 25, and its value was copied into 5 wrong replies.

At three shots, declines rose from 0 to 15, and 12 of those were false. Eight shots gave the same declines and false declines as three shots did, as the output shows; the clause-or-header and copied-value counts moved, as the next paragraph and the [copied values](#copied-values) section show.

The decline rise lines up with the decline shots: the three-shot and eight-shot sets each hold a decline answer, and the 0.6B declined at both. The clause replies line up less neatly. At eight shots, where the shots include clause IDs (see the table above), the clause-or-header replies rose from 5 at three shots to 8. At one shot, though, the set held only a value answer and the clause replies still rose, from 3 to 11. So this run shows that the small model's replies followed the form of its shots in part. It shows no more than that. It does not show that shots as such make the model decline.

These are counts from one draw in one order, and on 25 items most cannot show a difference from the arm beside them. One move is large: declines went from 0 to 15 once a decline shot entered the prompt, and 12 of those were false. The other moves are within what 25 items can throw up.

**Working rule:** Before you keep examples for a small model, count its declines and its clause-or-header replies on the same items with and without them. Keep the examples only if both counts hold or fall. On this run the declines rose, so the rule says to keep no shots for the 0.6B. On 25 items a smaller rise may not show, so treat any rise in false declines as a stop.

## Shots on the larger model {#shots-on-the-larger-model}

The small model's accuracy is below the floor, so the question of whether shots raise accuracy goes to the recorded 4B (Qwen3-4B-Instruct-2507). The 4B carries every accuracy result in this chapter. It was run on 20 of the 25 dev policy items, drawn at random with a fixed seed, so every run picks the same 20, and both arms answer the same 20. Its comparisons are 20 paired items; the 0.6B ran 25. Twenty items is a small set, so every 4B rate below carries its interval and names its subset.

Example `shots-accuracy-4b` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The 4B's replies to 20 of the 25 dev policy items with no shots and with three shots, the same three the 0.6B's floor
probe used: accuracy, declines and false declines, each arm, and three shots minus no shots as a paired difference.
The replies are recorded (shots-4b); the intervals are over items, and the differences are paired on the 20."""
from lib import instructions, shotsweep, stats                         # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

LABEL = "choose-the-examples/shots-accuracy-4b"          # one label per figure: each draws from its own generator
index = shotsweep.build_index()
items = shotsweep.items_4b(shotsweep.policy_items_25())
tk = Tokens("4b")
n = len(items)

replies, correct, declined, false_flags, answerable = {}, {}, {}, {}, {}
for k in shotsweep.ARMS_4B:
    shot_items = shotsweep.demonstrations(k)
    replies[k] = [shotsweep.recorded_reply(shotsweep.SHOTS_4B, tk, item, index, shot_items) for item in items]
    correct[k] = shotsweep.correct_flags(items, replies[k])
    declined[k], false_flags[k], answerable[k] = shotsweep.decline_flags(items, replies[k])
has_answer = [i for i, a in enumerate(answerable[0]) if a]   # the false-decline denominator: items with an answer
unanswerable = [i for i in range(n) if i not in has_answer]
print(f"unanswerable items, of {n}: {len(unanswerable)}")
print(f"unanswerable items, distinct underlying questions: {instructions.distinct_questions([items[i] for i in unanswerable])}")

for k in shotsweep.ARMS_4B:
    rate, lo, hi = stats.rate_interval(correct[k], f"{LABEL}/accuracy-{k}-shots")
    print(f"accuracy, {k} shots:", stats.fmt_rate(rate, lo, hi, n, "recorded 4B", "dev"))
diff, lo, hi = stats.paired_difference(correct[3], correct[0], f"{LABEL}/accuracy-difference")
print("accuracy, 3 shots minus 0 shots, paired:", stats.fmt_diff(diff, lo, hi, n, "recorded 4B", "dev"))

for k in shotsweep.ARMS_4B:
    print(f"declined, {k} shots, count of {n}: {sum(declined[k])}")
    print(f"declined on unanswerable items, {k} shots, count of {len(unanswerable)}: "
          f"{sum(declined[k][i] for i in unanswerable)}")
    answered = [false_flags[k][i] for i in has_answer]
    print(f"false declines, {k} shots, count of {len(has_answer)}: {sum(answered)}")
    rate, lo, hi = stats.rate_interval(answered, f"{LABEL}/false-decline-{k}-shots")
    print(f"false declines, {k} shots:", stats.fmt_rate(rate, lo, hi, len(has_answer), "recorded 4B", "dev"))
diff, lo, hi = stats.paired_difference([false_flags[3][i] for i in has_answer],
                                       [false_flags[0][i] for i in has_answer], f"{LABEL}/false-decline-difference")
print("false declines, 3 shots minus 0 shots, paired:",
      stats.fmt_diff(diff, lo, hi, len(has_answer), "recorded 4B", "dev"))

largest = max(len(tk.encode_chat(shotsweep.messages(item, index, shotsweep.demonstrations(k)))) for k in
              shotsweep.ARMS_4B for item in items)
print(f"4B, largest prompt in either arm, tokens: {largest:,}")
assert largest <= 4096, "a 4B prompt over 4,096 tokens: the sweep is out of its budget"
```

Output:

```text
unanswerable items, of 20: 3
unanswerable items, distinct underlying questions: 2
accuracy, 0 shots: 0.700 (95% interval 0.500 to 0.900; n = 20; recorded 4B; dev)
accuracy, 3 shots: 0.700 (95% interval 0.500 to 0.900; n = 20; recorded 4B; dev)
accuracy, 3 shots minus 0 shots, paired: no difference this run can detect at n = 20: +0.000 (95% interval -0.150 to 0.150; n = 20 paired; recorded 4B; dev)
declined, 0 shots, count of 20: 6
declined on unanswerable items, 0 shots, count of 3: 3
false declines, 0 shots, count of 17: 3
false declines, 0 shots: 0.176 (95% interval 0.000 to 0.354; n = 17; recorded 4B; dev)
declined, 3 shots, count of 20: 5
declined on unanswerable items, 3 shots, count of 3: 3
false declines, 3 shots, count of 17: 2
false declines, 3 shots: 0.118 (95% interval 0.000 to 0.294; n = 17; recorded 4B; dev)
false declines, 3 shots minus 0 shots, paired: no difference this run can detect at n = 17: -0.059 (95% interval -0.176 to 0.000; n = 17 paired; recorded 4B; dev)
4B, largest prompt in either arm, tokens: 1,170
```

Both arms answer the same 20 items, so each item's two replies can be compared directly. The example prints each arm's accuracy with its interval, the declines and false declines as counts, and the paired differences.

Three shots did not change the 4B's accuracy in any way this run can detect. With no shots it scores 0.700 (95% interval 0.500 to 0.900; n = 20; recorded 4B; dev), and with three shots it scores 0.700 (95% interval 0.500 to 0.900; n = 20; recorded 4B; dev). On the same 20 items, paired, the result is no difference this run can detect at n = 20: +0.000 (95% interval -0.150 to 0.150; n = 20 paired; recorded 4B; dev). The interval includes zero and is wide, so a gain or a loss of the size it allows is still possible ([chapter 2](#intervals-over-items) says how to read such a null).

The 4B did not start declining when it saw the same three shots, decline shot included. 3 of its 20 items have no answer in the tariff, asking 2 distinct questions between them, so a decline on them is right. The table counts each arm's declines. The rest are false declines, on the items with an answer. On the answerable items, paired, the false-decline result is no difference this run can detect at n = 17: -0.059 (95% interval -0.176 to 0.000; n = 17 paired; recorded 4B; dev). The table's last column gives the counts behind it.

| Shots | Declined, of 20 | Declined on the unanswerable items | False declines on the answerable items |
| --- | --- | --- | --- |
| 0 | 6 | 3 | 3 |
| 3 | 5 | 3 | 2 |

The three-shot arm adds 42 tokens per shot to each prompt. So each shot costs the 4B that much on every call, and this run shows nothing that the three shots bought. The largest prompt in either arm is 1,170 tokens. The 4,096 ceiling is the prompt limit this book sets for the 4B in [chapter 2](#a-budget-belongs-to-a-model).
## Copied values {#copied-values}

In this book, a copied value is a wrong reply that repeats the value from one of the worked examples in the prompt instead of answering the question asked. The scorer looks for one by checking each reply against the answers of the arm's shots: it counts a reply that is wrong, is not a decline, and gives the same value as one of them. The count covers the 0.6B's 25 dev items, from the same calls as the [form table above](#what-shots-do-to-the-small-model), so it reads the same replies. With no shots there is nothing to copy, and the count is zero by construction.

The 0.6B gave a shot's value as a wrong answer 5 times in 25 at one shot, 1 times at three shots and 3 times at eight. The count does not climb with the number of shots. The caveat on 25 items in the [section above](#what-shots-do-to-the-small-model) applies here too. The claim is only that copying happened, at these counts, on this model. A match on a common value, such as 2, may be a coincidence, so these counts are an upper bound on copying.

## Order sensitivity {#order-sensitivity}

The same three shots can go in six orders, and on larger models order alone has moved a score from near the best to chance. Order sensitivity is the change in score when the same examples appear in another order. The order sweep was not run in this edition, so this chapter makes no order claim for either model.

[Lu et al., ACL 2022](https://arxiv.org/abs/2104.08786) reported that changing only the order of the same few examples can move a model from near the best results to a random guess, and that a good order for one model did not transfer to another. They reported this across model sizes, including models smaller than the 0.6B: their GPT-2 models run from 0.1B parameters. Their tasks were text classification with label words. This case answers with values from a tariff, which they did not test.

The 0.6B is below the floor with three shots, so an order run on it could not show one. Order could still move its form counts, which the floor does not limit, but no order run was made to show that. The 4B has no order run either.

## Which shots to keep {#which-shots-to-keep}

These three recommendations are judgement from one draw of shots, in one order, and one run of 20 items on the 4B.

**On the 4B, start without shots for this task.** Three random shots bought nothing this run can detect at 20 items, and each shot cost 42 tokens on every call. Add shots only when a run shows a gain on enough items to see one.

**On a small model, pick shots by the form of their answers.** The 0.6B's replies followed the answer forms of its shots in part. Declines rose in the arms whose shots include a decline, and clause-or-header replies rose at eight shots, where 4 shots answer with clause IDs. So a value question gets value shots. Include a decline shot only if you want declines. The rise at one shot came from a set with no clause answer, so the shots' form does not explain all of it. Count the replies.

**Count before you keep shots for a small model.** Count its declines and its clause-or-header replies on the same items with and without the shots. Keep the shots only if neither count rises, and if a rise is close, count on more items than 25 before you decide.

### What goes wrong in production {#what-goes-wrong-in-production}

The failure to watch for is a model that starts declining questions it can answer once shots are in the prompt. A traveller's question the tariff answers gets `NOT IN TARIFF`. On the 0.6B the decline count moved at three shots, with 12 of the declines false, while accuracy stayed below the floor. So the decline count is what would have shown the change, and an accuracy figure on a small set may not show it. On the 4B the false-decline count did not rise on these 20 items, but 20 items could not have shown a small rise. In production, count declines and false declines against a no-shot baseline, and treat a rise as a reason to stop.

### Decisions {#decisions}

- Shots come from the train split, which holds the 50 policy items. Chapter 10's [optimiser](#optimise-the-prompt-with-dspy) draws on that same split.
- Shots are random draws with a fixed seed, and they nest: one, then three, then eight. They sit in item-ID order, not in the order they were drawn.
- Each shot is an earlier user turn and an assistant answer. No clauses go with it.
- A small model is read by the form of its replies, and its accuracy is claimed only above [the floor](#where-a-rule-goes).
- No shots for the 4B until a run shows a gain on enough items.
- For a small model, keep shots only if its declines and clause-or-header replies hold on the same items.
- Record the order of the shots with every prompt you report.
