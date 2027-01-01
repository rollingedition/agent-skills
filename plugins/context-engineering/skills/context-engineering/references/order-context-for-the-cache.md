---
title: "Context Engineering"
chapter: "Order the context so the cache can reuse it"
chapter_id: order-context-for-the-cache
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/order-context-for-the-cache
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Order the context so the cache can reuse it,” chapter 9 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/order-context-for-the-cache. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Order the context so the cache can reuse it

For any two prompts, you can work out how many leading tokens a prefix cache can reuse. You'll compare two layouts of the same prompt over a day of traffic, find the edit that ends reuse early, and check whether turning the cache on changes any answer. Each of these is a count you run in code on the book's own prompts and recordings.

Ostrell Rail's travel assistant sends each call with the same material: an instruction, the station directory, a tool list, the clauses that answer the question, and the question. The railway pays for every token of that prompt, and what it can save depends on how each prompt starts. A reusable prefix is the run of tokens at the start of two prompts that is identical in both. A model server can keep its work on that part in a cache, so the second prompt can cost less and its reply can start sooner. The match runs from the first token and stops at the first token that differs, so the order of the parts sets how much of a prompt can ever be reused. One part that changes on every call, placed near the top, ends the reuse for everything after it.

This chapter lays out the hand-tuned spec, the choices that chapters 3 to 8 made. The instruction is the one that [chapter 3](#which-instruction-to-keep) kept. The station directory is the one that chapter 6 carries in every call. The passages are the top five clauses that [chapter 5](#rank-the-clauses) ranks with BM25. There are no shots, because [chapter 4](#which-shots-to-keep) started without shots on the recorded 4B (Qwen3-4B-Instruct-2507). The tools are offered per request, so the tool block differs between requests. These replies are for a person, so the spec has no output schema. Counts use the 4B's tokenizer unless a line says otherwise.

## What a prefix cache reuses {#what-a-prefix-cache-reuses}

A prefix cache is a store of the work that a language model did on the start of a prompt. A later call that starts with exactly the same tokens can reuse it while it's still stored, which cuts the wait and often the cost. What the later call skips is part of its prefill. Prefill is the first phase of generating a reply, in which a language model processes the whole prompt before it writes the first new token. A long prompt makes prefill, and so the wait for that token, longer. With a cache, only the tokens after the reused part go through it.

The reused part is the longest common prefix of two prompts, counted in tokens: every token from the start up to the first place where the two differ. Tokens after that point are processed again, however alike the rest looks. On the book's runtime the reused part is exactly that prefix. A vendor's cache reuses at most that much, because it caches only up to a marked block or from a minimum length, as the vendor rules below set out.

The layouts are compared by one figure. In this book, the reused share is the fraction of all the prompt tokens sent that a prefix cache can reuse from an earlier call instead of processing again. It is the reused tokens, summed over the calls counted, divided by all the prompt tokens of those calls. This chapter counts it on its own calls, as the local counterpart of the cached input tokens that a vendor bills. [Chapter 5](#the-whole-tariff) showed a prefix reused in a run of its own; this chapter's counts are different ones.

Start with the first two calls of the day and the prefix they share. [Example: common-prefix-by-hand](https://github.com/rollingedition/book-context-engineering/blob/b127af8e4170373b4c8989d677e369bc506123e3/examples/common-prefix-by-hand.py) prints both prompts' lengths, the shared prefix and the token where the two part.

Example `common-prefix-by-hand` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Two consecutive calls of the day, and the longest token prefix they share: the part a prefix cache can reuse when the
second call follows the first. The point rests on the reuse line, which counts tokens, not characters."""
from lib import cache, tokens  # lib first: threads and seeds are fixed before any library loads

tk = tokens.Tokens("4b")  # the 4B's tokenizer and chat template: the spec's model (plan 8.9)
calls = cache.day()
# Two policy calls in a row: both carry chapter 3's instruction and the directory, so the prefix is long.
a, b = [(x, y) for x, y in zip(calls, calls[1:]) if x["kind"] == y["kind"] == "policy"][0]
ids_a = cache.layout_ids(tk, cache.policy_parts(a["item"]), "stable-first")
ids_b = cache.layout_ids(tk, cache.policy_parts(b["item"]), "stable-first")
n = cache.lcp(ids_a, ids_b)  # the longest run of identical token IDs from the start, not a text match
assert ids_a[:n] == ids_b[:n] and (n == min(len(ids_a), len(ids_b)) or ids_a[n] != ids_b[n])
print(f"call A at {cache.clock(a['at'])}: {len(ids_a):,} tokens")
print(f"call B at {cache.clock(b['at'])}: {len(ids_b):,} tokens")
print(f"longest common prefix: {n:,} tokens")
print(f"share of call B reusable: {n / len(ids_b):.3f}")
print(f"first differing token: position {n:,}, call A {tk.tokenizer.decode([ids_a[n]])!r}, call B {tk.tokenizer.decode([ids_b[n]])!r}")
print(f"tokens after the prefix: call A {len(ids_a) - n:,}, call B {len(ids_b) - n:,}")
```

Output:

```text
call A at 00:06:56: 1,530 tokens
call B at 00:09:22: 1,365 tokens
longest common prefix: 662 tokens
share of call B reusable: 0.485
first differing token: position 662, call A '1', call B '2'
tokens after the prefix: call A 868, call B 703
```

A cache reuses the start of a prompt and nothing after the first difference, however much of the rest matches. The two calls share 662 tokens of the second call's prompt, which is a reused share of 0.485. Reuse stops at position 662, call A '1', call B '2'. The shared run covers the instruction, the directory and the start of the passages, up to the first clause's number.

Counts here are in tokens, not characters, because the cache works on tokens. A reader who copies the code should count with the tokenizer of the model that does the caching.

Before the book's counts go into any table, they are checked against the runtime's own. The pinned runtime's `usage` field does not show reuse: its `prompt_tokens` counts every prompt token, reused or not, as the recordings show. Reuse appears in the runtime's verbose log, in lines that say how many tokens a call matched and how many are left to evaluate. [Example: counters-agree](https://github.com/rollingedition/book-context-engineering/blob/b127af8e4170373b4c8989d677e369bc506123e3/examples/counters-agree.py) reads the recorded 0.6B calls with the cache on, and makes two checks.

Example `counters-agree` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Chapter 9's counters on the 0.6B's recorded calls, cache-0-6b (40 calls: 20 cold, 20 warm). Two checks. On every
recorded call, reused plus evaluated tokens equal the prompt's tokens (asserted: the recorder checks the same sum before
it writes a call). On each warm call, the book's reuse is the common prefix with the call before, in the 0.6B's tokens, and the runtime's
reuse is its reused count. They agree on every warm call that has a call before it in the arm. No model runs."""
import json

from lib import cache, formats, replay, tokens  # lib first: threads and seeds are fixed before any library loads

folder = replay.RECORDED / "cache-0-6b"
calls = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("calls/*.json"))]
assert all({"reused_tokens", "evaluated_tokens"} <= c.keys() for c in calls), "cache-0-6b must log both counters"
assert all(c["reused_tokens"] + c["evaluated_tokens"] == c["prompt_tokens"] for c in calls), \
    "a call's reused and evaluated tokens do not add up to its prompt"
print(f"0.6B cache record, recorded calls: {len(calls)} (20 cold, 20 warm), prompt tokens {sum(c['prompt_tokens'] for c in calls):,}, "
      f"reused {sum(c['reused_tokens'] for c in calls):,}, evaluated {sum(c['evaluated_tokens'] for c in calls):,}")

tk = tokens.Tokens("0.6b")  # the same tokenizer and template the queue used
items = formats.items()
prompts = [cache.layout_ids(tk, cache.policy_parts(item), "stable-first") for item in items]
warm = [cache.recorded_call(folder, ids, "on") for ids in prompts]
book = cache.reuse_series(prompts)  # each warm call's common prefix with the call before, in tokens
# The first warm call has no call before it in the arm: the runtime's count there is reuse from the job before the arm.
chained = range(1, len(items))
agree = sum(book[i] == warm[i]["reused_tokens"] for i in chained)
print(f"warm calls with a call before them in the arm, where the book's count equals the runtime's: {agree} of {len(chained)}")
print(f"first warm call, no call before it in the arm: book {book[0]} tokens, runtime {warm[0]['reused_tokens']} tokens")
print(f"book's common-prefix total over the warm calls: {sum(book):,} tokens")
print(f"runtime's reused total over the warm calls: {sum(w['reused_tokens'] for w in warm):,} tokens")
assert agree == len(chained), "the book's count and the runtime's disagree on a warm call with a call before it"
```

Output:

```text
0.6B cache record, recorded calls: 40 (20 cold, 20 warm), prompt tokens 59,952, reused 13,190, evaluated 46,762
warm calls with a call before them in the arm, where the book's count equals the runtime's: 19 of 19
first warm call, no call before it in the arm: book 0 tokens, runtime 659 tokens
book's common-prefix total over the warm calls: 12,531 tokens
runtime's reused total over the warm calls: 13,190 tokens
```

The recorded calls of `cache-0-6b` are 40 (20 cold, 20 warm), prompt tokens 59,952, reused 13,190, evaluated 46,762. On each one, reused plus evaluated tokens equal the prompt's tokens. The assertion stops the run if a call breaks that sum. The recorder checks the same sum before it writes a call, so this assertion holds by construction: it checks the files, and it does not test the arithmetic.

The second check is the one that ties the count to the runtime. On each warm call, the book's reuse is the common prefix with the call before, in the 0.6B's tokens, and the runtime's reuse is its reused count. Warm calls that have a call before them in their arm agree: 19 of 19. The first warm call has no call before it in its arm, so it is left out of that comparison: book 0 tokens, runtime 659 tokens. The totals are 12,531 tokens for the book and 13,190 tokens for the runtime, and the difference between them is that first call. The rest of the chapter counts reuse from tokens, the way the book's count does, and on the warm chain that count matches what the runtime's log reports.

## How layouts differ {#how-layouts-differ}

A prompt is reused only as far as its parts come in the same order, so the place to start is which parts change. The spec has seven parts: the instruction, the shots, the station directory, the tool list, the passages, the trip state and the question. They fall in three tiers. Stable on every call: the chat template's opening tokens. Stable within a kind of request: the instruction and the directory. Per request: the tool list, the passages and the question. The instruction differs by kind: a policy call carries chapter 3's instruction without the tool rule, and a tool request carries it with the tool rule. Each tool request carries its own six tools from the allowed set, and a policy call carries none. So the tool block changes between requests, not only between kinds. The passages change with every policy call, because BM25 picks different clauses for each question. The shots part is empty in these arms, as chapter 4 recommends on the 4B, and the trip state is empty, since the day holds no conversation.

Two layouts put these parts in two orders. The first, `stable-first`, puts the instruction, the shots (`examples` in the code), the directory, the tool list, the passages and the trip state in the system message, and the question in the user message. The second, `changing-first`, puts the question, the tool list, the passages and the trip state first, then the instruction, the shots and the directory, and ends with a fixed closing line so that the question sits near the top. The two layouts hold the same parts, plus that one closing line in `changing-first`, which adds a few tokens to each call. Only the order differs.

The order matters for the reason that this section opens with: a prompt is reused only as far as its parts come in the same order. In `stable-first`, the first tokens of a call match the first tokens of the call before it, when both are of the same kind, so the cache can match them. In `changing-first`, the first tokens are the question, which differs on every call, so the match ends almost at once. Across kinds the match is shorter still, because the instruction differs between a policy call and a tool request. The two layouts differ by construction, which makes this the designed break: it shows the effect of order with the words held fixed.

[Example: layouts-compared](https://github.com/rollingedition/book-context-engineering/blob/b127af8e4170373b4c8989d677e369bc506123e3/examples/layouts-compared.py) prints the reused tokens of the first ten calls of the day, in both layouts, and two labelled lines for the two kinds of break.

Example `layouts-compared` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The first ten calls of the day in both layouts, with the tokens each call reuses from the call before. Stable-first
reuses more, because the parts that stay the same come before the per-request parts; the counts are exact token counts.
The two labelled lines at the end are the two kinds of break the chapter names: a policy call followed by a tool request
(the instruction changes), and a tool request followed by a tool request (the tool list changes)."""
from lib import cache, tokens  # lib first: threads and seeds are fixed before any library loads

tk = tokens.Tokens("4b")
calls = cache.day()[:10]  # the first ten calls of the day, in time order: a short run of consecutive calls
prompts = {layout: [cache.layout_ids(tk, cache.call_parts(c), layout) for c in calls] for layout in cache.LAYOUTS}
reused = {layout: cache.reuse_series(prompts[layout]) for layout in cache.LAYOUTS}
for i, c in enumerate(calls):
    print(f"call {i + 1} at {cache.clock(c['at'])} ({c['kind']}): reused changing-first {reused['changing-first'][i]:,}, "
          f"stable-first {reused['stable-first'][i]:,} tokens")
# Indices count from zero: index i is call i + 1, and the switch is found by its later call.
switch = next(i for i in range(1, len(calls)) if calls[i - 1]["kind"] == "policy" and calls[i]["kind"] == "tool")  # i - 1 is the call before, counted from zero
tool_pair = next(i for i in range(1, len(calls)) if calls[i - 1]["kind"] == calls[i]["kind"] == "tool")  # i - 1 is the call before
print(f"stable-first, policy call then tool request: {reused['stable-first'][switch]:,} tokens")
print(f"stable-first, tool request then tool request: {reused['stable-first'][tool_pair]:,} tokens")
for layout in cache.LAYOUTS:
    print(f"{layout}, ten calls: reused {sum(reused[layout]):,} of {sum(len(p) for p in prompts[layout]):,} prompt tokens")
assert sum(reused["stable-first"]) > sum(reused["changing-first"]), "stable-first should reuse more on this run"
```

Output:

```text
call 1 at 00:06:56 (policy): reused changing-first 0, stable-first 0 tokens
call 2 at 00:09:22 (policy): reused changing-first 13, stable-first 662 tokens
call 3 at 00:12:26 (policy): reused changing-first 13, stable-first 659 tokens
call 4 at 00:16:05 (policy): reused changing-first 16, stable-first 659 tokens
call 5 at 00:17:10 (policy): reused changing-first 13, stable-first 659 tokens
call 6 at 00:23:20 (tool): reused changing-first 5, stable-first 23 tokens
call 7 at 00:25:04 (tool): reused changing-first 7, stable-first 715 tokens
call 8 at 00:26:01 (tool): reused changing-first 5, stable-first 716 tokens
call 9 at 00:26:34 (policy): reused changing-first 5, stable-first 23 tokens
call 10 at 00:27:49 (policy): reused changing-first 13, stable-first 659 tokens
stable-first, policy call then tool request: 23 tokens
stable-first, tool request then tool request: 715 tokens
changing-first, ten calls: reused 90 of 15,035 prompt tokens
stable-first, ten calls: reused 4,775 of 14,962 prompt tokens
```

Read the output call by call. Each line gives the tokens a call reuses from the call before it, in each layout. The first call reuses nothing in either layout, and in each of the nine calls after it, `stable-first` reuses more. Across the ten calls, the totals are reused 90 of 15,035 prompt tokens, and reused 4,775 of 14,962 prompt tokens. Those two labelled lines hold the breaks. A policy call that follows a tool request, or a tool request that follows a policy call, changes the instruction, and the stable-first layout reuses only 23 tokens at that switch. Two tool requests in a row share more, 715 tokens, and their tool lists part partway through the tool block. These are counts over ten calls, not a sample, so they carry no interval. The day in the next section is the larger test.

## What breaks a prefix {#what-breaks-a-prefix}

A cache hit needs the prefix to match, so any edit near the start of a prompt ends the reuse there. In this book, a cache breaker is an edit, such as a timestamp added at the top of a prompt, that stops a cache from reusing the model's work on the text after it. That text is processed again even though it hasn't changed. This case has four edits to watch: a timestamp near the top, a traveller ID near the top, a reordered tool list and a removed tool. [Example: cache-breakers](https://github.com/rollingedition/book-context-engineering/blob/b127af8e4170373b4c8989d677e369bc506123e3/examples/cache-breakers.py) makes each edit to one tool request, in the `stable-first` layout, and prints how much of the prefix survives.

Example `cache-breakers` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Four edits to one tool request in the stable-first layout: a timestamp near the top, a traveller ID near the top, the
tool list reordered, and one tool removed. Each prints the prefix it still reuses; the removal's first differing token
is where the tool sat in the list, the rule chapter 6 stated (P6-1), measured here on this request."""
import json

from lib import cache, context, tokens, tools  # lib first: threads and seeds are fixed before any library loads

tk = tokens.Tokens("4b")
item = tools.dev_items()[0]
names = tools.allowed_names(item, tools.tool_names(24))  # the request's six tools, in list order
listed = [tools.catalogue()[n] for n in names]
parts = cache.tool_parts(item)
base = cache.layout_ids(tk, parts, "stable-first")
# The tool block begins where the prompt stops matching a prompt with no tools: the position a removal can first change.
tool_start = cache.lcp(base, cache.layout_ids(tk, {**parts, "tools": ""}, "stable-first"))
traveller = json.loads((context.DATA / "conversations" / "history.jsonl").read_text(encoding="utf-8").splitlines()[0])
variants = {
    "timestamp at the top": {**parts, "instruction": "Current time: 2026-12-18 09:14\n" + parts["instruction"]},
    "traveller identifier at the top": {**parts, "instruction": f"Traveller: {traveller['traveller_id']}\n" + parts["instruction"]},
    "tools reordered": {**parts, "tools": cache.tools_text(listed[::-1])},
    "one tool removed": {**parts, "tools": cache.tools_text(listed[:3] + listed[4:])},
}
print(f"unedited call, prompt tokens: {len(base):,}")
print(f"tool block starts at token: {tool_start:,}")
reused_by_label = {}
for label, variant in variants.items():
    ids = cache.layout_ids(tk, variant, "stable-first")
    reused_by_label[label] = cache.lcp(base, ids)  # the prefix the edited call still shares with the unedited one
    print(f"{label}, tokens reused: {reused_by_label[label]:,}")
removed = reused_by_label["one tool removed"]
print(f"tool removed: {listed[3]['name']} (fourth of {len(listed)})")
print(f"tokens into the tool list where the removal's change starts: {removed - tool_start:,}")
print(f"tokens evaluated again after the removal: {len(base) - removed:,}")
assert reused_by_label["timestamp at the top"] < 16 and reused_by_label["traveller identifier at the top"] < 16
```

Output:

```text
unedited call, prompt tokens: 1,461
tool block starts at token: 707
timestamp at the top, tokens reused: 3
traveller identifier at the top, tokens reused: 3
tools reordered, tokens reused: 715
one tool removed, tokens reused: 1,126
tool removed: refund_status (fourth of 6)
tokens into the tool list where the removal's change starts: 419
tokens evaluated again after the removal: 335
```

The unedited request is 1,461 prompt tokens, and its tool block starts at token 707. A timestamp near the top leaves 3 tokens reused, and a traveller ID near the top does the same damage, leaving 3. The reuse ends after the third token, the chat template's opening, and the rest of the prompt is evaluated again on every call.

The second edit reorders the tool list. It keeps every tool and changes only their order, and the reuse runs through the instruction, the directory and the start of the tool block, up to 715 tokens, where the first reordered tool begins. The third edit removes one tool. The tool removed was refund_status (fourth of 6). The reuse then runs to 1,126 tokens, so the change starts partway through the tool list.

The change starts 419 tokens into the tool list. Everything after that point is evaluated again on every call that carries the removal: 335 tokens of this request.

Removing a tool changes the prompt from that tool's place onward, not from the start, so everything before it is still reused. Chapter 6 tests removing a tool in its own prompts; the figures here belong to this request and this layout, and they stand on their own.

Working rule: Keep the tool list in one fixed order, and keep per-call values such as a timestamp or a traveller ID out of the first tokens of the prompt. Put them in the question, which comes after everything that stays the same. Count the reuse again after any change to the tool list, because a change there moves the point where reuse stops.

## Reuse across a day {#reuse-across-a-day}

The book has no log of a railway's day, so the example generates one. [Example: day-of-traffic](https://github.com/rollingedition/book-context-engineering/blob/b127af8e4170373b4c8989d677e369bc506123e3/examples/day-of-traffic.py) draws the day in code from the case's own policy questions and tool requests. The draw is uniform over the 24 hours, one call in five is a tool request, which is the example's own choice, and items are drawn with replacement, so a repeated question reuses its whole prompt. Each draw is a single policy question or a single tool request, not a conversation. The day comes out as 500 calls, 407 policy questions and 93 tool requests, sorted into time order. Each call is built in both layouts, and a call's reuse is the tokens it shares with the call before it in the same layout. The first call of the day reuses nothing. A conversation's later turns would share their own earlier turns and change their trip state from turn to turn, and a day of single calls leaves that reuse out.

The count on the book's runtime ignores the cache's lifetime. [The fifth failure below](#layout-production-failures) is that case. It treats the call before as still cached, however long the gap. Anthropic's default lifetime is five minutes, refreshed each time the cached content is used, and the one-hour option costs more to write. Of the day's gaps between consecutive calls, 86 of 499 gaps are longer than five minutes, so the runtime's shares overstate what a cache with that lifetime would reuse. The vendor rules in the next section apply the lifetime and the minimum; the runtime's count does not. The day is the whole set the example generates, not a sample, so the shares are arithmetic over it and carry no interval.

Example `day-of-traffic` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · matplotlib 3.11.2 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""A day of about 500 generated calls, in time order. The day is drawn from the case's own items: single policy questions
and tool requests, one call in five a tool request, items drawn with replacement, times uniform over 24 hours. It is the
whole generated set, not a sample, so it carries no interval. Three figures per layout: the reused share on the book's
runtime (the common prefix with the call before); each vendor's rule on the same prompts (at most that much, after its
minimum and lifetime); and the Anthropic input cost at its multipliers, where 1.000 is no cache."""
from lib import cache, tokens  # lib first: threads and seeds are fixed before any library loads
from lib.figures import ACCENT, MUTED, new_figure, save

import numpy as np  # noqa: E402  (after lib, which fixes threads first)

tk = tokens.Tokens("4b")
calls = cache.day()
kinds = [c["kind"] for c in calls]
print(f"calls in the day: {len(calls)}")
print(f"policy questions in the day: {kinds.count('policy')}")
print(f"tool requests in the day: {kinds.count('tool')}")
prompts = {layout: [cache.layout_ids(tk, cache.call_parts(c), layout) for c in calls] for layout in cache.LAYOUTS}
reused = {layout: np.array(cache.reuse_series(prompts[layout])) for layout in cache.LAYOUTS}
size = {layout: np.array([len(p) for p in prompts[layout]]) for layout in cache.LAYOUTS}
for layout in cache.LAYOUTS:
    for label, value in (("prompt tokens", size[layout].sum()), ("reused tokens", reused[layout].sum()),
                         ("reused share", reused[layout].sum() / size[layout].sum())):
        print(f"{layout}, {label}: {value:.3f}" if label == "reused share" else f"{layout}, {label}: {value:,}")
print(f"largest prompt in the day, either layout: {max(max(s) for s in size.values()):,} tokens")
assert reused["stable-first"].sum() > reused["changing-first"].sum(), "stable-first should reuse more across the day"

gap_s = cache.gaps(calls)
print(f"gaps longer than five minutes: {sum(g > 300 for g in gap_s)} of {len(gap_s) - 1} gaps")
for name, minimum, lifetime, read, write, source in cache.REUSE_RULES:
    for layout in cache.LAYOUTS:
        r = np.array(cache.vendor_reuse(prompts[layout], gap_s, minimum, lifetime))
        if read is not None:  # Anthropic only: the book prices no OpenAI or Google cost
            cost = sum(cache.token_equivalent(int(x), int(n), read, write) * n for x, n in zip(r, size[layout])) \
                / size[layout].sum()
            print(f"{name}, {layout} input cost (no cache is one): {cost:.3f}")
        print(f"{name}, {layout} reused share at most: {r.sum() / size[layout].sum():.3f}")

# The reused share so far at three call numbers (k calls, so index k - 1 is the k-th call), read off the figure.
for k, word in ((100, "one hundred"), (250, "two hundred and fifty"), (500, "five hundred")):
    for layout in cache.LAYOUTS:
        share = np.cumsum(reused[layout])[k - 1] / np.cumsum(size[layout])[k - 1]  # index k - 1 is call k, counted from zero
        print(f"{layout} share so far after {word} calls: {share:.3f}")

# The figure: the reused share so far, call by call. Solid line: stable-first; dashed: changing-first.
fig, ax = new_figure()
n = np.arange(1, len(calls) + 1)
for layout, colour, style in (("changing-first", MUTED, "--"), ("stable-first", ACCENT, "-")):
    ax.plot(n, np.cumsum(reused[layout]) / np.cumsum(size[layout]), color=colour, linestyle=style, label=layout)
ax.set_xlabel("call number in the day")
ax.set_ylabel("reused share so far")
ax.legend(frameon=False)
save(fig, "reused-share-by-layout")
```

Output:

```text
calls in the day: 500
policy questions in the day: 407
tool requests in the day: 93
changing-first, prompt tokens: 750,440
changing-first, reused tokens: 11,091
changing-first, reused share: 0.015
stable-first, prompt tokens: 746,868
stable-first, reused tokens: 241,687
stable-first, reused share: 0.324
largest prompt in the day, either layout: 1,754 tokens
gaps longer than five minutes: 86 of 499 gaps
Anthropic, five-minute cache, changing-first input cost (no cache is one): 1.241
Anthropic, five-minute cache, changing-first reused share at most: 0.008
Anthropic, five-minute cache, stable-first input cost (no cache is one): 0.946
Anthropic, five-minute cache, stable-first reused share at most: 0.265
Anthropic, one-hour cache, changing-first input cost (no cache is one): 1.985
Anthropic, one-hour cache, changing-first reused share at most: 0.008
Anthropic, one-hour cache, stable-first input cost (no cache is one): 1.394
Anthropic, one-hour cache, stable-first reused share at most: 0.319
OpenAI, automatic cache, changing-first reused share at most: 0.008
OpenAI, automatic cache, stable-first reused share at most: 0.015
Google, implicit cache, changing-first reused share at most: 0.000
Google, implicit cache, stable-first reused share at most: 0.000
changing-first share so far after one hundred calls: 0.017
stable-first share so far after one hundred calls: 0.327
changing-first share so far after two hundred and fifty calls: 0.023
stable-first share so far after two hundred and fifty calls: 0.332
changing-first share so far after five hundred calls: 0.015
stable-first share so far after five hundred calls: 0.324
figure: figures/reused-share-by-layout.svg
```

The result to read first is the gap between the two layouts. Over the day, the reused share in the changing-first layout is 0.015, and in the stable-first layout it is 0.324. That is the designed break from [the ten-call run](#how-layouts-differ), measured across a whole day rather than ten calls.

The tokens behind those shares are 241,687 reused of 746,868 for stable-first, and 11,091 of 750,440 for changing-first.

Figure 9.1 draws the reused share so far at each call of the day. The solid line is `stable-first` and the dashed line is `changing-first`. The printed shares at three points are these. After one hundred calls, stable-first is 0.327 and changing-first is 0.017. After two hundred and fifty calls, stable-first is 0.332 and changing-first is 0.023. After five hundred calls, the whole day, they are the two shares printed above. The solid line stays above the dashed line from the second call on.

*Figure 9.1. The reused share so far, call by call.*

![The reused share so far at each call of the day, under two layouts: the solid stable-first line lies above the dashed changing-first line from the second call to the 500th](https://rollingedition.ai/books/context-engineering/2027.01.2/figures/reused-share-by-layout.svg)

## Vendors' rules, dated {#vendors-rules-dated}

The shares above count the book's runtime. The vendors' rules are narrower: a vendor reuses a call's common prefix with the call before only if that prefix is at least its minimum and the gap since the call before is within its lifetime, and even then it reuses at most that much. The research file read three vendors' pages on 2026-12-17. None of the pages carries a date of its own, so the read date is the one this book can state. The book quotes multipliers only. Each multiplies the base input price of a token. It gives no price in dollars and no price per call, because a per-call figure would be out of date as soon as prices changed.

Anthropic's [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) page covers the prefix in the order tools, then system, then messages, up to the block marked for caching. A hit needs identical content. The minimum is 512 tokens for Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5. A shorter prompt is not cached, and no error is returned. A write costs 1.25 times the base input rate for the five-minute lifetime and 2 times for the one-hour lifetime. A read costs 0.1 times, and 0.05 times on Opus 5.5 and Sonnet 5.5. The cost lines charge 0.1 for every read, so on those two models they are high. The default lifetime is five minutes, refreshed at no cost each time the content is used. The vendor orders tools before the system message whatever layout a caller uses, and the day's prompts are not in that order. Its Anthropic lines are therefore an estimate, and for tool requests an overestimate, because each tool request's tool list differs from the next one's.

OpenAI's [prompt caching guide](https://developers.openai.com/api/docs/guides/prompt-caching) turns caching on by default for supported models, with no code change. Its minimum cacheable prompt is 1,024 tokens for GPT-5.6 and later. A hit needs the whole rendered prefix to match, and entries last about five to ten minutes of inactivity, up to one hour. The rule here takes the five-minute end. The quoted passages give no charge for writing, so the book prints no OpenAI cost line: a cost needs a write multiplier that the source does not quote. Its reuse share is printed, and it is small, because most of the day's shared prefixes are below the minimum.

Google's implicit caching is on by default for Gemini 2.5 and newer models. For Gemini 3 and 4 its minimum is 4,096 input tokens. The largest prompt in the day is 1,754 tokens, so no prompt reaches the minimum and the Google share is zero. Google's write charge of 1.25 times on Gemini 4 models starts on 12 January 2027. It is not in force on the book's date, so the book prints no Google cost line.

The day's cost lines apply these multipliers to Anthropic's rules only. Read each with its source and its date:

- Anthropic, five-minute cache, read 2026-12-17 (S1): stable-first 0.946, changing-first 1.241.
- Anthropic, one-hour cache, read 2026-12-17 (S1): stable-first 1.394, changing-first 1.985.

Read as a cost, one means a call with no cache at all, and a value above one costs more than no cache. At the five-minute rate, the stable-first day costs less than no cache, and the changing-first day costs more. At the one-hour rate, the stable-first day costs more than no cache too. The reason is the write charge. It is paid on every token the cache does not reuse, and a one-hour write costs 2 times, so a reused share must repay it on the rest of the prompt. Under the one-hour rule, stable-first reuses at most 0.319 of its prompt tokens, and that does not repay the charge on the rest. The cost lines are an estimate that errs both ways: the write charge is high, because every token not reused is charged at the write rate, and the reuse is high, because the runtime's count ignores the lifetime and the rules above are only what a vendor may reuse. The cost also applies the vendor multipliers to the 4B's token counts. A vendor's own tokenizer would count the same prompts differently, so the shares are this book's, and the lines are estimates on that ground too.

## Does the cache change answers {#does-the-cache-change-answers}

A reused prefix is meant to leave the answer alone, but the runtime's documentation does not guarantee it. llama.cpp's server README, read at its `master` branch on Dec 17, 2026, says that enabling its prompt cache can cause nondeterministic results, and that logits are not guaranteed to be bit-for-bit identical across batch sizes. This book's runtime is a release whose commit the book has not confirmed, so the README describes the project and not that release. The test here is the book's own measurement at its own pins.

The test uses the recorded 0.6B (Qwen3-0.6B), run with llama.cpp's prompt cache off and on. Its prompts are counted on its own tokenizer, as the example's counts show. [Example: cache-on-off-answers](https://github.com/rollingedition/book-context-engineering/blob/b127af8e4170373b4c8989d677e369bc506123e3/examples/cache-on-off-answers.py) takes 20 dev policy items. With the cache off, each call starts cold. With it on, each call reuses the call before it, in the stable-first layout. A reply counts as changed when its text differs after trimming whitespace. That is a strict test: any change of wording counts, even one that means the same thing.

Example `cache-on-off-answers` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The 0.6B's answers on 20 dev policy items, each prompt in the stable-first layout, with the cache off and on: each cache-off
call starts cold, and each cache-on call reuses the call before it. The count is of changed answers at these pins, not a
claim that a cache never changes an answer. It reads the recording cache-0-6b; no model runs."""
from lib import cache, formats, replay, tokens  # lib first: threads and seeds are fixed before any library loads

tk = tokens.Tokens("0.6b")  # the same tokenizer and template the queue used
items = formats.items()
folder = replay.RECORDED / "cache-0-6b"
prompts = [cache.layout_ids(tk, cache.policy_parts(item), "stable-first") for item in items]
off = [cache.recorded_call(folder, ids, "off") for ids in prompts]
on = [cache.recorded_call(folder, ids, "on") for ids in prompts]
assert all(c["reused_tokens"] == 0 for c in off), "a cold call reuses no prefix"
changed = sum(a["reply"].strip() != b["reply"].strip() for a, b in zip(off, on))
print(f"changed answers at the pins: {changed} of {len(items)} (0.6B, dev policy items, stable-first; cache off against on)")
print(f"reused tokens reported by the cache-on calls: {sum(c['reused_tokens'] for c in on):,}")
print(f"prompt tokens of the 20 cache-on calls: {sum(c['prompt_tokens'] for c in on):,}")
print(f"largest prompt: {max(c['prompt_tokens'] for c in on):,} tokens (window 16,384)")
```

Output:

```text
changed answers at the pins: 0 of 20 (0.6B, dev policy items, stable-first; cache off against on)
reused tokens reported by the cache-on calls: 13,190
prompt tokens of the 20 cache-on calls: 29,976
largest prompt: 1,610 tokens (window 16,384)
```

The count of changed replies is 0 of 20 (0.6B, dev policy items, stable-first; cache off against on). The cache-on calls reported 13,190 reused tokens, in prompts that totalled 29,976 tokens. The largest prompt was 1,610 tokens (window 16,384).

That is a count at these pins, on these items. It is not a claim that a cache never changes an answer. The 0.6B's results in this book measure form, not accuracy. It is below the accuracy floor that [chapter 3](#where-a-rule-goes) sets for a small model on dev items, so the chapter makes no accuracy claim for it. The 4B has no row here, so nothing in this chapter says what its cache does to its answers.

Working rule: Before you rely on the cache, run the same items with it off and on at your own runtime pins, and count the changed answers. A count of zero at one pin, on 20 items, says only that the pin changed nothing on those items.

## Which layout to use {#which-layout-to-use}

We recommend `stable-first`. Its prompts start with the parts that stay the same within a kind of request, the instruction, the shots, the directory and the tool list, and end with the passages, the trip state and the question. It reuses the larger share of the day's prompt tokens, and it reuses more on each of the first ten calls after the first.

The recommendation holds for the case this chapter built. A different mix of per-call parts, or a runtime whose cache lives for less time, changes the reused share. A layout whose reuse does not repay the write charge costs more than no cache, and on this day, at Anthropic's one-hour rate, the recommended layout does exactly that: 1.394.

Working rule: Put every part that stays the same before every part that changes, and measure the reused share on your own day of traffic before you commit to a cost. With the book's runtime, count the reuse from tokens and check the count against the runtime's log, as [counters-agree](https://github.com/rollingedition/book-context-engineering/blob/b127af8e4170373b4c8989d677e369bc506123e3/examples/counters-agree.py) does for the 0.6B.

### What goes wrong in production {#layout-production-failures}

The first failure is a per-call value near the top. A timestamp, a traveller ID or a request number at the start of the prompt ends the reuse there, and nothing after it is matched. No error appears. The bill rises, and only the reused share shows why.

The second is a tool list that changes order or loses a tool. The change starts at its place in the list, and every call after it pays for the rest of the prompt again. Keep the list in one fixed order, and treat any change to it as a change to the cache.

The third is a dashboard that reads the usage field and reports no saving. In the pinned runtime, `prompt_tokens` counts every prompt token, reused or not, so the field cannot show reuse. The saving is in the runtime's log, and the counters check above reads it there.

The fourth is a write charge on a prompt that is not reused. On Anthropic's rates, a layout whose reuse does not repay the write charge costs more than no cache. A cache is worth its write charge only where the reused share pays for it.

The fifth is a gap longer than the cache's lifetime. A call after a long gap reuses nothing, however similar its prompt is to the call before. The runtime's count does not model this, and the vendor lines do. A live count should record the gaps as well as the shares.

### Decisions {#layout-decisions}

- The layout is `stable-first`: the parts that stay the same within a kind of request come first, and the per-request parts and the question come after. Chapter 10's spec uses it.
- The 4B runs with an empty shots part, as chapter 4 recommends. Any shots kept for another model go in the same stable block, before the passages.
- A timestamp, a traveller ID or any other per-call value goes in the question, never at the top of the prompt.
- The tool list keeps one fixed order for each request, and a change to it is counted as a change to the cache.
- Reuse is counted in tokens on the book's runtime and checked against its log. A vendor line applies that vendor's minimum and lifetime. Shares and costs are reported with the date of their multipliers.
- The lifetime chosen matters as much as the layout. At the one-hour rate, the recommended layout costs more than no cache on this day.
- The 0.6B's cache is turned on only after a count of changed answers at the pins. The book makes no 4B cache claim.

A cache rewards a prompt that says the same things first, in the same order, on every call. The layout changes how much of a prompt the cache can skip. It does not change the question, and a reused part is no more correct than the same part evaluated again.
