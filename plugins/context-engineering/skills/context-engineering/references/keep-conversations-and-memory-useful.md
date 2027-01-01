---
title: "Context Engineering"
chapter: "Keep long conversations and memories useful"
chapter_id: keep-conversations-and-memory-useful
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/keep-conversations-and-memory-useful
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Keep long conversations and memories useful,” chapter 7 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/keep-conversations-and-memory-useful. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Keep long conversations and memories useful

A fact a traveller changes mid-conversation has to reach the model at its current value, and you can measure whether a model still gives it. You can compare three history policies, on recall and on prompt size: the whole transcript, a running summary and a structured trip state. And you can decide how a memory store should handle a value that changes.

In this book, a history policy is a rule for how much of a conversation goes into each new prompt, such as all of it, a summary or a few facts. A language model sees only its prompt, so it can't use what the policy leaves out. [Chapter 1](#where-the-first-version-breaks) left nothing out. It sent the whole conversation with every prompt, and that choice has two costs. A conversation grows, so every prompt grows with it. And a fact the traveller changed has to be the one the model reads, among everything said after the change. The assistant must answer with the value the traveller holds now, and a long conversation puts that value among its own history.

This chapter uses one model, the recorded 4B (Qwen3-4B-Instruct-2507). Every prompt in it is at or under 4,096 tokens, the ceiling this book sets for the 4B.

## Facts that change later {#facts-that-change-later}

A conversation holds two kinds of statement. Some stay true until someone revises them, such as a railcard or a preference for a window seat. Others change within a single conversation, such as a travel date that the traveller moves to another day. Nothing in a transcript marks which statement is current. The model reads the changed statement and the one it replaced as text, and it has to work out which one the question means.

No rule settles that for the model. What the book uses is a rule for the code: the most recent statement of a fact is the one that counts. Enforcing that rule is a job for the code that writes the history or the [memory](#what-memory-keeps), and the model only sees what that code gives it. So the narrower question this chapter answers is: when the transcript or the store holds both values, how often does the model answer with the newer one, and how much does each way of keeping history change that answer?

The rest of the chapter takes the question in order of cost. The first test looks at a short conversation where the change comes early. The policy comparison moves the change later and sets three history policies against one another. The memory sections then put the same question to facts stored across sessions.

## Recall at two history lengths {#recall-against-history-length}

The first test checks whether the 4B loses an early change as the conversation grows, and it keeps every prompt under the 4,096-token ceiling. The probe builds five dev conversations at two lengths, 2,048 and 4,096 tokens of full prompt. The traveller changes a fact in the second turn, so every later turn sits between the change and the question.

Example `history-probe` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Whether the recorded 4B still recalls a changed travel detail in five dev conversations, at 2,048 and at 4,096 tokens.
The change is the second turn, so every later turn sits between it and the question. The printed counts are the
probe's whole result: five items are not a rate, and the chapter says so. The probe's missed items are printed with the
fact each asks, and the new value's string counts after the change, by fact, so the chapter can say what they show."""
from lib import history as H, stats   # lib first: threads and seeds are fixed before any library loads

CH, REC = H.CHAPTER, "history-probe-4b"
FACTS = ("date", "railcard")
missed_ids = {}
for length in H.LENGTHS:
    items = H.probe_items(length)
    prompts = [H.full_messages(item) for item in items]
    sizes = H.checked_tokens(prompts)                  # every prompt at or under the 4,096-token ceiling
    replies = H.answers(prompts, REC)
    correct = [int(H.correct(item, reply)) for item, reply in zip(items, replies)]
    stale = [int(H.stale(item, reply)) for item, reply in zip(items, replies)]
    print(f"prompt tokens at {length:,}, largest: {max(sizes):,}")
    print(f"missed at {length:,}: {len(items) - sum(correct)} of {len(items)}")
    print(f"stale answers at {length:,}: {sum(stale)} of {len(items)}")
    value, lo, hi = stats.rate_interval(correct, f"{CH}/probe/{length}")
    print(f"recall of the current value at {length:,}:",
          stats.fmt_rate(value, lo, hi, len(items), "recorded 4B", "dev, probe conversations"))
    # Which item and which fact each miss is about; the change is turns 1 and 2, so after it is turns[3:-1].
    missed = [item for item, c in zip(items, correct) if not c]
    missed_ids[length] = {item["item_id"] for item in missed}
    print(f"missed at {length:,}, by item: " + (", ".join(f"{i['item_id']} ({i['fact']})" for i in missed) or "none"))
    for fact in FACTS:
        sub = [c for item, c in zip(items, correct) if item["fact"] == fact]
        print(f"missed at {length:,}, {fact} items: {len(sub) - sum(sub)} of {len(sub)}")
    for fact in FACTS:
        sub = [item for item in items if item["fact"] == fact]
        after = [H.transcript(item["turns"][3:-1]).count(str(item["answer"])) for item in sub]
        print(f"new value after the change, string count, {fact} items, mean at {length:,}: {sum(after) / len(sub):.2f}")
print("same items missed at both lengths: " + ("yes" if missed_ids[H.LENGTHS[0]] == missed_ids[H.LENGTHS[1]] else "no"))
```

Output:

```text
prompt tokens at 2,048, largest: 2,047
missed at 2,048: 1 of 5
stale answers at 2,048: 1 of 5
recall of the current value at 2,048: 0.800 (95% interval 0.400 to 1.000; n = 5; recorded 4B; dev, probe conversations)
missed at 2,048, by item: early-04 (railcard)
missed at 2,048, date items: 0 of 3
missed at 2,048, railcard items: 1 of 2
new value after the change, string count, date items, mean at 2,048: 4.00
new value after the change, string count, railcard items, mean at 2,048: 0.00
prompt tokens at 4,096, largest: 4,095
missed at 4,096: 1 of 5
stale answers at 4,096: 1 of 5
recall of the current value at 4,096: 0.800 (95% interval 0.400 to 1.000; n = 5; recorded 4B; dev, probe conversations)
missed at 4,096, by item: early-04 (railcard)
missed at 4,096, date items: 0 of 3
missed at 4,096, railcard items: 1 of 2
new value after the change, string count, date items, mean at 4,096: 8.00
new value after the change, string count, railcard items, mean at 4,096: 0.00
same items missed at both lengths: yes
```

The 4B missed conversations at both lengths, and every miss was a stale answer, as the table shows.

| Length | Missed | Date items missed | Railcard items missed | Stale answers |
| --- | --- | --- | --- | --- |
| 2,048 tokens | 1 of 5 | 0 of 3 | 1 of 2 | 1 of 5 |
| 4,096 tokens | 1 of 5 | 0 of 3 | 1 of 2 | 1 of 5 |

The same item was missed at both lengths: early-04 (railcard). The largest prompt was 4,095 tokens.

The first wording of the date question was ambiguous: the 4B read "now" as today's date and declined to give the travel date. The question was reworded once, before the measured run, and the chapter reports only that run.

Five conversations are a probe, not a measurement. The chapter reports the counts only, as n = 5, and it claims nothing about a rate.

The effect that the probe looked for has been measured elsewhere. Context rot is the drop in a language model's accuracy as its input gets longer, even when the task stays the same and the input fits the context window. A long prompt can get a worse answer than a short one with the same facts. Within the 4,096-token ceiling this book sets for the 4B, this case showed no context rot: no more items were missed at 4,096 than at 2,048. Longer histories were not tested on the 4B here. Chroma's *Context Rot* report, from Jul 2025, is a vendor study of 18 models that found performance varies with input length, even on simple tasks ([Chroma's Context Rot report](https://www.trychroma.com/research/context-rot)). That is what the report found. This book did not measure it.

## How the policies compare {#how-the-policies-compare}

[The probe](#recall-against-history-length) read a change that came early. This section moves the change late, after a summary has been written, and compares three history policies on the same conversations. In the probe, the new date appeared a mean of 8.00 times after the change in its date conversations, and the new railcard appeared a mean of 0.00 times after the change in its railcard conversations.

Each policy trades a cost against a loss. The full policy sends the whole transcript and the question. It keeps every value, the current one included, but the newest value has to stand out among older ones.

The running summary policy is a form of compaction. Compaction, in a language model application, is replacing the older part of a conversation with something shorter, such as a summary. It keeps the whole within the model's context window and makes each call cheaper. In this policy the prompt holds the summary and the question, with no transcript at all, and the 4B writes the summary once, at a checkpoint of 2,048 tokens. A summary is short, but lossy and dated: it holds what its writer kept when it was written, so a change after that moment is missing from it.

The trip state policy drops the transcript too, and keeps named fields instead of prose. In this book, the structured trip state is a short record of a trip's details, sent to the model with each question in place of the whole conversation. It is the shortest of the three, and it holds only the fields it names, so it holds a changed fact only when code has recorded that change.

The traveller changes the fact after the checkpoint, and one chat exchange follows the change, before the question. All three policies answer the same 20 late dev conversations, and each difference is paired with the full policy.

Example `history-policies` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Three history policies on the same 20 dev conversations, in which the traveller changes a fact late, after a
running summary has been written at a 2,048-token checkpoint. The full history keeps the change; the summary carries
the old value; the trip state is filled from the generator's record of each change, so it measures the 4B reading a correct
state. Recall and prompt tokens are paired with the full arm. The last lines split recall and the string counts by fact."""
from lib import history as H, stats   # lib first: threads and seeds are fixed before any library loads

CH, REC = H.CHAPTER, "history-policies-4b"
items = H.late_items()
summaries = H.answers([H.summary_messages(item) for item in items], "history-summaries-4b")  # written at the checkpoint
arms = {"full": [H.full_messages(item) for item in items],
        "summary": [H.running_summary_messages(item, s) for item, s in zip(items, summaries)],
        "state": [H.trip_state_messages(item) for item in items]}
correct, sizes = {}, {}
for arm, prompts in arms.items():
    sizes[arm] = H.checked_tokens(prompts)             # every prompt at or under 4,096 tokens
    replies = H.answers(prompts, REC)
    correct[arm] = [int(H.correct(item, reply)) for item, reply in zip(items, replies)]
    stale = [int(H.stale(item, reply)) for item, reply in zip(items, replies)]
    mean, lo, hi = H.mean_interval(sizes[arm], f"{CH}/policies/{arm}/tokens")
    print(f"mean prompt tokens, {arm} (95% interval {lo:,.0f} to {hi:,.0f}; n = {len(items)}; dev, late conversations): "
          f"{mean:,.0f}; largest {max(sizes[arm]):,}")
    print(f"stale answers, {arm}: {sum(stale)} of {len(items)}")
    value, lo, hi = stats.rate_interval(correct[arm], f"{CH}/policies/{arm}/recall")
    print(f"recall of the current value, {arm}:", stats.fmt_rate(value, lo, hi, len(items), "recorded 4B", "dev, late conversations"))
for arm in ("summary", "state"):
    value, lo, hi = stats.paired_difference(correct[arm], correct["full"], f"{CH}/policies/{arm}/recall-diff")
    print(f"recall, {arm} minus full:", stats.fmt_diff(value, lo, hi, len(items), "recorded 4B", "dev, late, paired"))
    value, lo, hi = stats.paired_difference(sizes[arm], sizes["full"], f"{CH}/policies/{arm}/tokens-diff")
    print(f"prompt tokens, {arm} minus full:", f"{value:+,.0f} (95% interval {lo:+,.0f} to {hi:+,.0f}; n = {len(items)} paired)")
# String counts in the full transcripts: how often each value's text appears, not whether a reply quoted it.
old_counts = [H.transcript(item["turns"]).count(str(item["stale"])) for item in items]
new_counts = [H.transcript(item["turns"]).count(str(item["answer"])) for item in items]
print(f"string count, old value, mean per full transcript: {sum(old_counts) / len(items):.2f}")
print(f"string count, new value, mean per full transcript: {sum(new_counts) / len(items):.2f}")
print(f"string count, old value more often than new value: {sum(o > n for o, n in zip(old_counts, new_counts))} of {len(items)}")
# Recall of the current value by fact, for each policy: date items and railcard items, ten conversations each.
for arm in arms:
    for fact in ("date", "railcard"):
        hit = [c for c, item in zip(correct[arm], items) if item["fact"] == fact]
        rate = stats.rate_interval(hit, f"{CH}/policies/{arm}/{fact}")
        print(f"recall of the current value, {arm}, {fact} items:", stats.fmt_rate(*rate, len(hit), "recorded 4B", f"dev, late conversations, {fact} items"))
# String counts by fact, in the conversation before the question (the question lists both railcard values).
for fact in ("date", "railcard"):
    old = [H.transcript(item["turns"][:-1]).count(str(item["stale"])) for item in items if item["fact"] == fact]
    new = [H.transcript(item["turns"][:-1]).count(str(item["answer"])) for item in items if item["fact"] == fact]
    print(f"string count, old value, {fact} items, mean before the question: {sum(old) / len(old):.2f}")
    print(f"string count, new value, {fact} items, mean before the question: {sum(new) / len(new):.2f}")
    print(f"string count, old value more often than new, {fact} items: {sum(o > n for o, n in zip(old, new))} of {len(old)}")
```

Output:

```text
mean prompt tokens, full (95% interval 4,078 to 4,086; n = 20; dev, late conversations): 4,082; largest 4,095
stale answers, full: 14 of 20
recall of the current value, full: 0.300 (95% interval 0.100 to 0.500; n = 20; recorded 4B; dev, late conversations)
mean prompt tokens, summary (95% interval 205 to 228; n = 20; dev, late conversations): 217; largest 261
stale answers, summary: 16 of 20
recall of the current value, summary: 0.100 (95% interval 0.000 to 0.250; n = 20; recorded 4B; dev, late conversations)
mean prompt tokens, state (95% interval 162 to 163; n = 20; dev, late conversations): 163; largest 165
stale answers, state: 0 of 20
recall of the current value, state: 1.000 (95% interval 1.000 to 1.000; n = 20; recorded 4B; dev, late conversations)
recall, summary minus full: -0.200 (95% interval -0.400 to -0.050; n = 20 paired; recorded 4B; dev, late, paired)
prompt tokens, summary minus full: -3,865 (95% interval -3,878 to -3,852; n = 20 paired)
recall, state minus full: +0.700 (95% interval 0.500 to 0.900; n = 20 paired; recorded 4B; dev, late, paired)
prompt tokens, state minus full: -3,919 (95% interval -3,923 to -3,915; n = 20 paired)
string count, old value, mean per full transcript: 3.05
string count, new value, mean per full transcript: 1.50
string count, old value more often than new value: 10 of 20
recall of the current value, full, date items: 0.200 (95% interval 0.000 to 0.500; n = 10; recorded 4B; dev, late conversations, date items)
recall of the current value, full, railcard items: 0.400 (95% interval 0.100 to 0.700; n = 10; recorded 4B; dev, late conversations, railcard items)
recall of the current value, summary, date items: 0.000 (95% interval 0.000 to 0.000; n = 10; recorded 4B; dev, late conversations, date items)
recall of the current value, summary, railcard items: 0.200 (95% interval 0.000 to 0.500; n = 10; recorded 4B; dev, late conversations, railcard items)
recall of the current value, state, date items: 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, late conversations, date items)
recall of the current value, state, railcard items: 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, late conversations, railcard items)
string count, old value, date items, mean before the question: 4.20
string count, new value, date items, mean before the question: 1.00
string count, old value more often than new, date items: 10 of 10
string count, old value, railcard items, mean before the question: 0.90
string count, new value, railcard items, mean before the question: 1.00
string count, old value more often than new, railcard items: 0 of 10
```

Full history recalled the current value on 0.300 (95% interval 0.100 to 0.500; n = 20; recorded 4B; dev, late conversations). The trip state recalled it on 1.000 (95% interval 1.000 to 1.000; n = 20; recorded 4B; dev, late conversations), and the difference from full is +0.700 (95% interval 0.500 to 0.900; n = 20 paired; recorded 4B; dev, late, paired), an interval that excludes zero.

The running summary recalled it on 0.100 (95% interval 0.000 to 0.250; n = 20; recorded 4B; dev, late conversations), and the difference from full is -0.200 (95% interval -0.400 to -0.050; n = 20 paired; recorded 4B; dev, late, paired).

The table shows how often each policy gave a stale answer and how many prompt tokens it sent.

| Policy | Stale answers | Prompt tokens, mean and largest |
| --- | --- | --- |
| Full history | 14 of 20 | 4,082; largest 4,095 |
| Running summary | 16 of 20 | 217; largest 261 |
| Structured trip state | 0 of 20 | 163; largest 165 |

Against the full policy, the prompt difference is -3,865 (95% interval -3,878 to -3,852; n = 20 paired) for the summary and -3,919 (95% interval -3,923 to -3,915; n = 20 paired) for the trip state. Every full-history prompt stayed under the ceiling, and the largest is in the table.

By fact, full history recalled the current date on 0.200 (95% interval 0.000 to 0.500; n = 10; recorded 4B; dev, late conversations, date items) and the current railcard on 0.400 (95% interval 0.100 to 0.700; n = 10; recorded 4B; dev, late conversations, railcard items). The trip state recalled the current date on 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, late conversations, date items) and the current railcard on 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, late conversations, railcard items).

The full history's failure differs by fact, and this chapter did not test which difference produces it. For dates, search results quote the old date before the change, and the new date is said once, near the end. Before the question, the old date appears a mean of 4.20 times and the new date 1.00 times. The old date appears more often in 10 of 10 date conversations, which is a likely cause for the date misses.

The railcards do not fit that account. The old and new railcards appear a mean of 0.90 and 1.00 times, and the old appears more often in 0 of 10 railcard conversations. Yet every wrong answer under full history was the old value, so this run does not explain the railcard misses. These are string counts: they show how often each value's text appears, not whether a reply quoted it. There is no 2,048-token arm among the late conversations, so nothing here is a length result.

The trip state's perfect score is a ceiling, not a tracker's result. Its fields come from the generator's own record of each change, not from parsing the assistant's tool calls. So this arm measures the 4B reading a correct state. It is an upper bound on any tracker, and it says nothing about how to keep such a state correct.

## A summary written before the change {#summaries-lose-facts}

This section takes apart the running summary's result, which the [policy comparison](#how-the-policies-compare) reports. The 4B wrote one summary per conversation, at the 2,048-token checkpoint, from an instruction to give the current value of the date, the passengers, the stations, the ticket class and the railcard in at most 120 words. The checkpoint comes before the change, so the summary carries the old value by design. A running summary that the assistant rewrote as the conversation grew would be a different arm, and this chapter did not build it. The break in this arm is constructed, not found in use.

The design predicts stale answers, and the result matches it: the summary gave a stale answer on 16 of 20 conversations. The summary holds no new value, so a right answer from it cannot be recall; it can only be a pick from the question's listed options or a guess. Against full history, the difference is -0.200 (95% interval -0.400 to -0.050; n = 20 paired; recorded 4B; dev, late, paired).

This section measures one planted change per conversation. It does not count what else a summary drops, so it makes no claim about a summary's losses in general. Refreshing the summary at each change would take another 4B call at every change, which this chapter did not build or measure.

## What memory keeps across sessions {#what-memory-keeps}

Memory, in an AI assistant, is information kept outside the model and carried from one conversation to the next, such as a user's stated preferences. The assistant saves it and adds the relevant parts to later prompts. For the travel assistant, it is the facts that a traveller stated in one session and that the assistant should read in the next. It is not the notes a harness keeps within one run. The store here holds three keys: the seat, the railcard and whether the traveller travels with a bicycle. In the second session, ten of the twenty dev travellers change the key their question names.

The store keeps one value for each key, the value written last, and the prompt holds one line per key. Each traveller's question names one key.

Example `memory-across-sessions` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""A memory store written across sessions, read by key by the recorded 4B. The store keeps the value written last for
each key, so a changed value replaces the old one. Each traveller's question asks one key; the printed rates name the
subset they are over."""
from lib import history as H, stats   # lib first: threads and seeds are fixed before any library loads

CH, REC = H.CHAPTER, "memory-4b"
items = H.memory_items()
prompts = [H.memory_messages(item) for item in items]
H.checked_tokens(prompts)                              # every prompt at or under the 4,096-token ceiling
replies = H.answers(prompts, REC)
correct = [int(H.correct(item, reply)) for item, reply in zip(items, replies)]
changed = [c for c, item in zip(correct, items) if item["changed"]]
stale = [int(H.stale(item, reply)) for item, reply in zip(items, replies) if item["changed"]]  # unchanged keys have no old value
value, lo, hi = stats.rate_interval(correct, f"{CH}/memory/all")
print("recall of the current value, read by key:", stats.fmt_rate(value, lo, hi, len(items), "recorded 4B", "dev, all 20"))
value, lo, hi = stats.rate_interval(changed, f"{CH}/memory/changed")
print("recall, on the keys changed in session 2:", stats.fmt_rate(value, lo, hi, len(changed), "recorded 4B", "dev, changed"))
print(f"old value given, on the keys changed in session 2: {sum(stale)} of {len(stale)}")
```

Output:

```text
recall of the current value, read by key: 1.000 (95% interval 1.000 to 1.000; n = 20; recorded 4B; dev, all 20)
recall, on the keys changed in session 2: 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, changed)
old value given, on the keys changed in session 2: 0 of 10
```

Read by key, the 4B recalled the current value on 1.000 (95% interval 1.000 to 1.000; n = 20; recorded 4B; dev, all 20). On the ten keys changed in the second session it recalled the current value on 1.000 (95% interval 1.000 to 1.000; n = 10; recorded 4B; dev, changed), and it gave the old value on 0 of 10. The old value is not in the prompt at all, because the store holds only the last value written. The example shows that the model answers from what the store holds.

This is one arm and a rate on ten changed keys. Nothing here compares it with a second memory design, so the chapter claims the rate and no difference. An all-correct sample gives a bootstrap interval of zero width; that does not mean the rate is certain.

A store that keeps one value per key is not the only design. Some stores keep every statement a traveller made, and then the question is which statement to read. Ranking every statement against the question with BM25, and no model, shows where the statement that states the current value lands.

Example `retrieve-memories` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""BM25 over every statement a traveller made across sessions, with no model. The statement that states the current value
is the target; a stale statement can rank above it, because the store keeps every statement the traveller made. Ties keep
the earlier statement first. The stale count is for these templates: a question that names both answer options ("window or
aisle") and a session-one statement that shares its wording with the question can make the stale statement rank first.
The last two lines say how many of the stale-first rankings are exact score ties, and how many the stale statement outscores."""
import bm25s
from lib import history as H, stats   # lib first: threads and seeds are fixed before any library loads
from lib.retrieval import bm25_tokens

CH = H.CHAPTER
items = H.memory_items()
hits = {1: [], 3: []}
stale_top = []
ties = outscores = 0
for item in items:
    texts = [s["text"] for s in item["statements"]]
    ranked = H.rank_statements(item["question"], texts)
    for k in hits:
        hits[k].append(int(item["gold"] in ranked[:k]))  # the current value's statement is in the top k
    top = item["statements"][ranked[0]] if ranked else None
    is_stale = int(top is not None and top["key"] == item["key"] and top["value"] != item["answer"])
    stale_top.append(is_stale)
    if is_stale:                                          # the same scores rank_statements ranks by
        index = bm25s.BM25()
        index.index([bm25_tokens(t) for t in texts], show_progress=False)
        scores = index.get_scores(bm25_tokens(item["question"]))
        top_score, gold_score = round(float(scores[ranked[0]]), 9), round(float(scores[item["gold"]]), 9)
        ties += int(top_score == gold_score)
        outscores += int(top_score > gold_score)
for k in hits:
    value, lo, hi = stats.rate_interval(hits[k], f"{CH}/retrieve/recall-{k}")
    print(f"recall at {k}, the statement that states the current value:",
          stats.fmt_rate(value, lo, hi, len(items), "BM25, no model", "dev, all 20 travellers"))
print(f"top statement is a stale one: {sum(stale_top)} of {len(items)}")
print(f"stale-first rankings that are exact score ties with the current statement: {ties} of {sum(stale_top)}")
print(f"stale-first rankings where the stale statement outscores the current one: {outscores} of {sum(stale_top)}")
```

Output:

```text
recall at 1, the statement that states the current value: 0.550 (95% interval 0.350 to 0.750; n = 20; BM25, no model; dev, all 20 travellers)
recall at 3, the statement that states the current value: 1.000 (95% interval 1.000 to 1.000; n = 20; BM25, no model; dev, all 20 travellers)
top statement is a stale one: 9 of 20
stale-first rankings that are exact score ties with the current statement: 4 of 9
stale-first rankings where the stale statement outscores the current one: 5 of 9
```

The statement that states the current value ranked first for 0.550 (95% interval 0.350 to 0.750; n = 20; BM25, no model; dev, all 20 travellers), and within the top three for 1.000 (95% interval 1.000 to 1.000; n = 20; BM25, no model; dev, all 20 travellers). The top statement is a stale one for 9 of 20 travellers, all of them among the ten whose key changed. A top statement counts as stale when it is the highest-ranked statement and it holds the same key with the old value.

Two things put the stale statement first, and neither is a model's doing. Of the stale-first rankings, 4 of 9 are exact score ties: the stale and current statements score the same, and the example keeps the earlier statement first on a tie, so the old one comes first. A store that broke ties by recency would have put the current statement first on those. The stale statement scores higher on wording in 5 of 9 stale-first rankings, because the session-one statement shares its wording with a question that names both answer options. These counts are a property of these question templates, not a rate, and a different wording could change them.

The 4B's recall by key and BM25's recall at 1 are not a comparison of memories. The first reads a store by key with a model. The second ranks statements with no model. Neither number says which memory design is better.

**Working rule:** Store one value per key for any fact that can change, and keep older statements only as history that the assistant reads when the traveller requests it. A store that keeps every statement needs a rule for which statement wins, and a tie rule is part of it: on these templates the earliest-first rule put the stale statement on top, so ties should go to the more recent statement.

## Consent for stored personal data {#consent-for-stored-personal-data}

A memory store holds personal data, in the GDPR's sense. A traveller's seat, railcard and bicycle are the kind of statement the store keeps, and a store that keeps a fact can return it in a later session. So consent has to be checked where the fact is written, and again where it is read. Consent can also be withdrawn or limited after a fact is stored, so it has to be checked at use, not only at write. Data Governance as Code's [chapter 7](https://rollingedition.com/data-governance-as-code/s/consent-at-query-time) treats consent at query time for that reason.

This chapter's code does one thing about consent that can be checked. The one sensitive field in the case, a traveller's step-free access, never enters a memory store or a prompt, and a test checks that. The search results carry a flag for each journey, which describes the journey and not the traveller. The chapter measures nothing about consent itself and gives no legal advice: which consent a service must obtain depends on where it runs.

A statement saved from one conversation comes back as text in a later prompt, so a store can carry an instruction in the same way it carries a railcard. The store has to treat that text as data. The claim here is only that stored text can carry instructions, and no defence against that is measured, so none is claimed.

Vendor memory and compaction features exist, and this chapter measured none of them.

## Which history to keep {#which-history-to-keep}

The [policy comparison](#how-the-policies-compare) supports one policy for facts that change, for this case and this model only. For a fact the traveller can change, a structured trip state, which code updates at each change, gave the current value on 1.000 (95% interval 1.000 to 1.000; n = 20; recorded 4B; dev, late conversations). The full transcript gave it on 0.300 (95% interval 0.100 to 0.500; n = 20; recorded 4B; dev, late conversations). The running summary gave it on 0.100 (95% interval 0.000 to 0.250; n = 20; recorded 4B; dev, late conversations), because its summary predates the change.

**Working rule:** Keep each fact that can change in a field that code sets at each change, and send those fields with the question. Do not rely on a running summary for a fact that can change after the summary is written. Before you rely on a trip-state field, measure the tracker that fills it on your own conversations, because this chapter measured the model reading a correct state, not the keeping of one.

### What goes wrong in production {#what-goes-wrong-with-history}

The failure this chapter saw most is a full transcript that buries a change. A change said once, near the end, sits among older values that search results and earlier turns repeat, and the 4B gave a stale answer in 14 of 20 late conversations. To catch it, compare each answer with the last change in the transcript.

A summary written before a change carries the old value, and a summary that is never refreshed keeps it. To catch that, date-stamp each summary and compare its date with the most recent change. The summary policy here is built that way by design, so its result is a warning about the design, not a measure of how often a running summary fails in use.

A trip state fails when the code that updates it misses a change. The state then holds the old value, and the 4B answers from it. Log the state with each answer, and compare it with the changes in the transcript. This chapter's trip state was filled from the generator's own record of each change, so a missed change is a risk it did not measure.

A memory store that keeps every statement ranks old statements first when a question shares their wording, as it did on these templates. Watch for answers that match a superseded value. Writing one value per key removes the question, but a store that must keep history still needs the rule that picks the current statement.

Personal fields in a store outlive the conversation that wrote them. Check consent when a field is written, and again when it is read.

### Decisions about history {#history-decisions}

- For a fact that can change in a conversation, the history policy chosen is the structured trip state: a field that code overwrites at each change, sent with the question. The [policy comparison](#how-the-policies-compare) names it and gives its caveat. The running summary is not used for those facts.
- The full transcript stays as the baseline. It does not recommend itself for a late change.
- Memory stores one value per key. The chapter makes no accuracy claim for ranking every statement with no model.
- Consent is checked at write and at read for any personal field.
- No vendor memory or compaction feature is measured or recommended.

A fact that can change belongs in a field that code overwrites. A summary is only as current as the moment it was written.
