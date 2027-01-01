---
title: "Context Engineering"
chapter: "Count every token and set a budget"
chapter_id: count-tokens-and-set-a-budget
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/count-tokens-and-set-a-budget
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Count every token and set a budget,” chapter 2 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/count-tokens-and-set-a-budget. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Count every token and set a budget

Every budget starts from a count, taken with the tokenizer and chat template of the model that will read the prompt: this chapter counts a prompt's tokens that way, checks those counts against the runtime's own, and packs a context to a token budget by priority. You'll also measure what a budget costs. The first context gets an interval around its score, and the packed version is scored on the same items, so the two scores can be compared item by item.

Chapter 1 left two faults for this chapter. Its score has no range around it, and its first context, [v0](#build-the-first-context), has no budget. Without a budget, the size of a prompt depends on the question: over the [dev pilot items](#count-what-each-part-costs) the smallest prompt is 2,019 for policy-0119, and the largest is 14,514 for history-0072, both counted in tokens, and nothing caps the largest. The token bill in [chapter 1](#count-what-each-part-costs) was also counted with one model's tokenizer, which leaves open what the same prompt costs under another.

The travel assistant answers from Ostrell Rail's tariff, and every token of the tariff, the tools and the conversation it sends is paid for on each call. A budget is the limit on that payment. This chapter sets one for the recorded 4B (Qwen3-4B-Instruct-2507), the model whose replies the examples replay. A budget is a count of tokens, so the count has to be exact, and the first section starts with what a token is.

## What a token is, by hand {#what-a-token-is}

A token is the unit of text a language model reads and writes: a word, part of a word or a punctuation mark, as cut by the model's [tokenizer](#count-with-the-pinned-tokenizer). Model limits and prices are counted in tokens. A reader's first guess is that a token is a word. The guess holds for short, common words and fails for almost everything else. Each tokenizer cuts text into pieces, most of them learned from a large body of text, so a common word stays whole, while a rare word, a name or an ID comes apart into several pieces. Many tokenizers are built with byte-pair encoding, which Sennrich, Haddow and Birch introduced in 2016 for machine translation ([the paper](https://arxiv.org/abs/1508.07909)), and which encodes a rare or unknown word as a sequence of the units it learned.

To see the cut on something from the case, take one sentence that a traveller might send, with a traveller ID in it. Count its words the way a person would, by spaces, and then look at the pinned tokenizer's own pieces for the same sentence:

Example `tokens-by-hand` (Python 3.13.16 · jinja2 3.1.6 · numpy 2.6.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""A token is not a word. This splits one sentence by the rule a reader would use by hand (a space ends a word), then
shows the pinned tokenizer's own pieces for it. The traveller's ID alone takes one token per character here, because
this tokenizer splits digits one at a time. The printed counts are the ones the budget uses."""
from lib import tokens                          # lib first: threads and seeds are fixed before any library loads

TEXT = "Traveller t-00042 asks about a child under five."
tk = tokens.Tokens("4b")                        # Qwen3's tokenizer; the 0.6B uses the same one (chapter 2 checks it)

# The rule by hand: split on spaces. A word here is whatever sits between two spaces, punctuation included.
words = TEXT.split(" ")
print("words by the space rule:", len(words))
print("words:", words)

# The pinned tokenizer's pieces, each decoded back to its text. A leading space is part of the piece it belongs to.
ids = tk.encode(TEXT)
print("pinned tokens:", f"{len(ids):,}")
print("pieces:", [tk.tokenizer.decode([i]) for i in ids])
print("tokens for the ID alone:", f"{tk.count('t-00042'):,}", "for", len("t-00042"), "characters")
print("tokens per word on average:", f"{len(ids) / len(words):.2f}")
```

Output:

```text
words by the space rule: 8
words: ['Traveller', 't-00042', 'asks', 'about', 'a', 'child', 'under', 'five.']
pinned tokens: 17
pieces: ['Tr', 'av', 'eller', ' t', '-', '0', '0', '0', '4', '2', ' asks', ' about', ' a', ' child', ' under', ' five', '.']
tokens for the ID alone: 7 for 7 characters
tokens per word on average: 2.12
```

The space rule gives 8 words, and the pinned tokenizer gives 17 tokens. The pieces don't follow the words. `Traveller` becomes `Tr`, `av` and `eller`, while the ID is cut into single digits. Its ID, `t-00042`, takes one token for each of its characters: this tokenizer splits every digit into a token of its own. Across the whole sentence the average is 2.12 tokens per word.

A token count belongs to a tokenizer and a text, never to a word count. Every count in this book is made on the pieces, so a word count says nothing about a budget.

## Count with the pinned tokenizer {#count-with-the-pinned-tokenizer}

A tokenizer is the fixed procedure that cuts text into tokens, the units a language model reads, and turns the model's output back into text. Models use different ones, so the same text can give different token counts. A count of a prompt is therefore the count of the whole prompt under the tokenizer of the model that reads it, with the [chat template](#overhead-from-the-chat-template) around the text. Each model family has its own, so the two recorded Qwen3 models, the 4B and the 0.6B (Qwen3-0.6B, [chapter 1](#score-the-answers)), share one tokenizer and differ in template. The pinned tokenizer files are the original models' own files, so the count can be reproduced.

A count made in code is still a claim about what the runtime will charge, and the recorded replies let you test it. Each recorded reply carries the runtime's own count of its prompt, as `prompt_tokens`. To test the count, the next script rebuilds the prompts of the recorded runs it lists, counts each one with the model's tokenizer and template, and compares the count with the runtime's figure for the same call:

Example `counts-match-recordings` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""The book's token count equals the recorded runtime's prompt_tokens for every recorded call. Each call's prompt is
rebuilt from the case's data (lib.rebuild), counted with the model's own tokenizer and template, and checked against the
call's key (the SHA-256 of the prompt's token IDs) as well as its prompt_tokens. The budget recording's prompts are packed
to 4,096 tokens, as recordings/budget.py packed them. The mismatch count must be zero."""
from lib import rebuild, replay  # lib first: threads and seeds are fixed before any library loads

calls_total = mismatches = keys_unmatched = 0
for name, ids_of in rebuild.recordings().items():
    calls, count_mismatch, key_unmatched = replay.check_recording(name, ids_of)
    calls_total += calls
    mismatches += count_mismatch
    keys_unmatched += key_unmatched
    print(f"{name}: calls {calls}, count mismatches {count_mismatch}, prompts not rebuilt {key_unmatched}")

print("recorded calls checked:", f"{calls_total:,}")
print("mismatches against prompt_tokens (must be zero):", mismatches)
assert mismatches == 0 and keys_unmatched == 0, "the book's count differs from the runtime's for a recorded call"
```

Output:

```text
pilot-v0-4b: calls 40, count mismatches 0, prompts not rebuilt 0
pilot-v0-0-6b: calls 40, count mismatches 0, prompts not rebuilt 0
pilot-topk-4b: calls 25, count mismatches 0, prompts not rebuilt 0
pilot-topk-0-6b: calls 25, count mismatches 0, prompts not rebuilt 0
pilot-notools-0-6b: calls 25, count mismatches 0, prompts not rebuilt 0
pilot-notoolrule-0-6b: calls 25, count mismatches 0, prompts not rebuilt 0
budget-v0-4b: calls 40, count mismatches 0, prompts not rebuilt 0
recorded calls checked: 220
mismatches against prompt_tokens (must be zero): 0
```

The check covers 220 recorded calls. The result is 0 mismatches. It also checks each prompt's key, the SHA-256 of its token IDs, so a prompt that differs from the recorded one by a single token is found, not counted as a match. The printed lines give the same result for each recorded run: the pilot runs, and the budget run whose prompts this chapter packs.

The check covers the recorded prompts of those runs only. A prompt that no checked recording sent is counted by the same code, but no runtime figure confirms its count. That limit is part of the check: it tests the code where a runtime's answer exists, and leaves the rest untested.

## Overhead from the chat template {#overhead-from-the-chat-template}

A chat model reads more than the text of its messages. A chat template is the text layout that a chat model was trained on: special tokens that mark where each system, user and assistant message begins and ends. Prompts that don't follow it tend to get worse replies. With the wrong special tokens the loss can be drastic, as Hugging Face's [guide to chat templates](https://huggingface.co/docs/transformers/main/en/chat_templating) warns. The template also opens the reply with a marker of its own, and it can render the tools a prompt offers as a separate block. Your code never writes these markers: the template adds them, and their tokens count against the budget like any word of the text, which is why chapter 1's token bill kept a template row apart.

The script counts an empty system and user pair first, then adds one part at a time, so most figures are what that part adds to the count before it. The empty pair's count already includes the reply opening, which is listed for reference and is not added again:

Example `template-overhead` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""What the Qwen3 chat template adds around the content: a fixed amount for the chat, a few tokens for each message, a
few for the reply's opening, and a block for each tool offered. Each figure is a difference between two counts of the
same template, so the template's own tokens are what it prints."""
import json

from lib import budget, context, tokens         # lib first: threads and seeds are fixed before any library loads

tk = tokens.Tokens("4b")                        # the 4B's template has no thinking mode, so nothing is added for it

# A system and a user message with no content: the fixed cost of the chat. Each further message adds the same again.
pair = [{"role": "system", "content": ""}, {"role": "user", "content": ""}]
print("empty system and user pair, tokens:", tk.count_chat(pair))
print("one more message, tokens:", tk.count_chat(pair + [{"role": "assistant", "content": ""}]) - tk.count_chat(pair))
print("reply opening, tokens:", tk.count("<|im_start|>assistant\n"))
assert tk.render(pair).endswith("<|im_start|>assistant\n")   # a yes or no is asserted, not printed (W-61)

# The twelve tools v0 offers. Through the template's tool argument they cost a block, split into a fixed part and a
# marginal cost per tool; v0 instead writes each tool into its system message as one JSON line, which is what every call
# pays (the tokens chapter 1 counted). Compact JSON would be cheaper, and v0 does not use it.
tools = context.load_tools()
block, fixed, marginal = budget.template_tools_cost(tk, tools)
print("tools offered:", len(tools))
print("tools block through the template's tool argument, tokens:", f"{block:,}")
print("  fixed part of the block, tokens:", f"{fixed:,.0f}")
print("  marginal per tool, tools 2 to 12, tokens:", f"{marginal:,.1f}")
v0_total = tk.count("\n".join(context.tool_line(t) for t in tools))
print("tools as v0 writes them, tokens:", f"{v0_total:,}")
print("  per tool on average, tokens:", f"{v0_total // len(tools):,}")
compact = [tk.count(json.dumps(f["function"], separators=(",", ":"), sort_keys=True)) for f in budget.tool_functions(tools)]
print("compact JSON per tool on average, tokens:", f"{sum(compact) // len(compact):,}")

# The 0.6B renders with thinking off, which adds an empty thinking block to every prompt: said here once.
hello = [{"role": "user", "content": "hi"}]
small = tokens.Tokens("0.6b")
print("0.6B thinking off, extra tokens per prompt:", small.count_chat(hello) - small.count_chat(hello, enable_thinking=None))
```

Output:

```text
empty system and user pair, tokens: 13
one more message, tokens: 5
reply opening, tokens: 3
tools offered: 12
tools block through the template's tool argument, tokens: 2,031
  fixed part of the block, tokens: 84
  marginal per tool, tools 2 to 12, tokens: 162.3
tools as v0 writes them, tokens: 1,829
  per tool on average, tokens: 152
compact JSON per tool on average, tokens: 119
0.6B thinking off, extra tokens per prompt: 4
```

The table gathers what it prints. The first rows are what the template adds to a prompt. The last rows cost the case's tools two ways, and the next paragraph says which one v0 uses:

| Part | Tokens |
| --- | --- |
| Empty pair, reply opening included | 13 |
| Each further message | 5 |
| Reply opening, already in the empty pair | 3 |
| Tools block, template's tool argument | 2,031 |
| Marginal tool, template, tools 2 to 12 | 162.3 |
| Tools as v0 writes them, all of them | 1,829 |
| Per tool as v0 writes it, on average | 152 |
| Per tool, compact JSON, v0 does not use | 119 |

The tools rows are the ones to read first. Passed through the template's tool argument, the tools cost the most, with a fixed part and a cost per tool, and a prompt that offers its tools that way pays that cost on every call, whether or not a tool is needed. The case doesn't offer them that way. v0 writes each tool as a line of JSON in its system message, which costs less than the template's block for the same tools, and that is the figure the token bill in [chapter 1](#count-what-each-part-costs) gives the tools. Compact JSON would cost less again, but v0 does not write its tools that way, so that row shows what another layout would cost, not what v0 pays. How a tool is offered changes what it costs, so the same tools cost different amounts in different prompts.

One template difference depends on a setting and not on a message. With the recorded 0.6B's thinking turned off, each prompt carries 4 more tokens. A prompt pays those tokens on every call, whatever the message says.

## A budget belongs to a model {#a-budget-belongs-to-a-model}

Two models can read the same words and cut them differently, so the number of tokens a text costs depends on the model that reads it. The limit on those tokens belongs to the model too. A context window is the most text that a language model can work with at once, counted in tokens, with the prompt and the answer together. Anything that doesn't fit has to be shortened or left out.

A budget is a limit that you set inside that one. A token budget is the most tokens that one model call's prompt may use, after leaving room for the reply. It keeps a prompt within the model's context window and its cost in check, and forces a choice about what to include. Both the count and the window belong to one model, so a budget set as a token count is a budget for one tokenizer.

Here one text, the travel assistant's instructions, is counted under three tokenizers: Qwen3's, which both recorded Qwen3 models use, SmolLM2's and Phi-4-mini's.

Example `three-tokenizers` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""One text, three tokenizers: the same instructions give three different counts under Qwen3, SmolLM2 and Phi-4-mini. A
budget therefore belongs to one model. The tokenizers are the pinned files, read from the cache and not downloaded."""
from lib import context, tokens                 # lib first: threads and seeds are fixed before any library loads
from tokenizers import Tokenizer

# The pinned tokenizer.json of each model (examples/models.toml holds the same commits and hashes).
PINNED = {
    "Qwen3": ("Qwen/Qwen3-4B-Instruct-2507", "cdbee75f17c01a7cc42f958dc650907174af0554"),
    "SmolLM2": ("HuggingFaceTB/SmolLM2-360M-Instruct", "a10cc1512eabd3dde888204e902eca88bddb4951"),
    "Phi-4-mini": ("microsoft/Phi-4-mini-instruct", "cfbefacb99257ffa30c83adab238a50856ac3083"),
}

text = context.INSTRUCTIONS                    # v0's system instructions: plain ASCII, the same text for all three
print("characters:", f"{len(text):,}")
for name, (repo, revision) in PINNED.items():
    # Each tokenizer counts the text with no added special tokens, as lib.tokens does for Qwen3.
    tokenizer = Tokenizer.from_file(str(tokens.hf_file(repo, revision, "tokenizer.json")))
    print(f"tokens under {name}:", f"{len(tokenizer.encode(text, add_special_tokens=False).ids):,}")
```

Output:

```text
characters: 607
tokens under Qwen3: 140
tokens under SmolLM2: 154
tokens under Phi-4-mini: 141
```

The instructions are 607 characters long. Under Qwen3 they take 140 tokens, under SmolLM2 154, and under Phi-4-mini 141. On this English text two of the tokenizers nearly agree, and the third is further off. Phi-4-mini's count is close to Qwen3's, and SmolLM2's is further from it. That is all one text can show. A count in one tokenizer is right for another only by luck, so each budget has to be counted again under the tokenizer of the model that reads it.

This chapter's budget counts the prompt alone and keeps no reserve for the reply. A budget for production keeps that reserve as well, and the reserve is part of what the budget means. This chapter's budget is counted with the recorded 4B's tokenizer and template, and the check above covers its packed prompts too, so each one is measured the way that model's runtime measures it.

**Working rule:** Count each prompt with the tokenizer and template of the model that will read it, and keep a separate budget for each model you call. A budget counted in one model's tokens is not a budget for another model, even when the text is the same.

## Pack a context to its budget {#pack-a-context-to-its-budget}

In building a prompt, packing is choosing what goes in when not everything fits the token limit. The most important parts are added first, and a part that would go over the limit is left out whole. This chapter's limit is the budget, and a part is a whole clause, turn or tool line. None is cut in half, because a half-clause is not a clause the model can use. To choose what goes in is also to choose what to leave out, and the same rule makes that choice for every item.

The packer used here ranks the parts in a fixed order. The instructions and the question always go in. Then come the clauses, in the order that chapter 1's keyword filter gives them. The clauses come first because the answer is taken from them. The conversation comes next, from its newest turn backwards, because the turns nearest the question are the ones it refers to. The tools come last, in the order of the list, because a tool is used only when the question calls for one.

A tier stops at the first unit that doesn't fit, so the units after it in that tier are dropped even when they are shorter. The alternative is to skip the unit that doesn't fit and keep going with the shorter ones. This packer doesn't, because a tier then stays a prefix of its order: a unit is kept only when every unit above it is kept, so no dropped unit is outranked by one that was kept. Each dev pilot item is packed to a budget of 4,096 tokens, and the counts show what each tier kept:

Example `pack-to-budget` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""What a 4,096-token budget keeps of chapter 1's v0 prompts, and what it drops, by priority: the instructions and the
question always, then the clauses in order, then the conversation from its newest turn, then the tools. Counts only; no
model runs. It packs the 40 dev pilot items with the 4B's own tokenizer and template, so each packed prompt is
counted the way the runtime counts it."""
from lib import budget, context, pilot          # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

BUDGET = 4096
tk = Tokens("4b")
items = pilot.pilot_items()
clauses, tools = context.load_clauses(), context.load_tools()

# v0 as chapter 1 builds it, unpacked: the spread the budget has to cope with.
built = {item["item_id"]: context.build(item, clauses=clauses, tools=tools) for item in items}
totals = {item_id: tk.count_chat(ctx.messages) for item_id, ctx in built.items()}
small_id, small = min(totals.items(), key=lambda pair: (pair[1], pair[0]))
large_id, large = max(totals.items(), key=lambda pair: (pair[1], pair[0]))
print("v0 prompts over the pilot, smallest:", f"{small:,}", "for", small_id)
print("v0 prompts over the pilot, largest:", f"{large:,}", "for", large_id)

packs = [budget.pack(item, tk, BUDGET, clauses=clauses, tools=tools) for item in items]
print("items packed to", f"{BUDGET:,}", "tokens:", len(packs))
print("largest packed prompt, tokens:", f"{max(p.total for p in packs):,}")
assert all(p.total <= BUDGET for p in packs), "a packed prompt is over the budget"

# What each priority kept and dropped, summed over the items. The instructions and the question are never dropped.
kept_both = sum(p.messages[0]["content"].startswith(context.INSTRUCTIONS)
                and p.messages[-1]["content"] == context.question_of(item)
                for item, p in zip(items, packs))
assert kept_both == len(packs), "the instructions or the question were dropped"
print("instructions and question kept, items:", f"{kept_both} of {len(packs)}")
for tier in budget.TIERS:
    kept = sum(p.kept[tier] for p in packs)
    dropped = sum(p.dropped[tier] for p in packs)
    print(f"{tier} kept: {kept:,} of {kept + dropped:,}")
    print(f"{tier} dropped: {dropped:,}")
print("items with no tool kept:", f"{sum(p.kept['tools'] == 0 for p in packs)} of {len(packs)}")

# Gold clauses, counted: items whose v0 prompt keeps every gold clause at its version (2 of 22 lack them); packing may drop them.
gold = [(item, built[item["item_id"]], p) for item, p in zip(items, packs)
        if context.gold_present(item, built[item["item_id"]]) is not None]
with_gold = [item for item, _, _ in gold]
v0_kept = [item for item, ctx, _ in gold if context.gold_present(item, ctx)]
packed_kept = [item for item, _, p in gold if context.gold_present(item, p)]
lost = [item["item_id"] for item, ctx, p in gold if context.gold_present(item, ctx) and not context.gold_present(item, p)]
print("items with a gold clause:", len(with_gold))
print("v0 kept the gold clause, items:", f"{len(v0_kept)} of {len(with_gold)}")
print("packed to 4,096, kept the gold clause, items:", f"{len(packed_kept)} of {len(with_gold)}")
print(f"items whose gold clause the packing dropped: {len(lost)} items ({', '.join(lost)})")
```

Output:

```text
v0 prompts over the pilot, smallest: 2,019 for policy-0119
v0 prompts over the pilot, largest: 14,514 for history-0072
items packed to 4,096 tokens: 40
largest packed prompt, tokens: 4,093
instructions and question kept, items: 40 of 40
clauses kept: 821 of 1,236
clauses dropped: 415
conversation kept: 20 of 247
conversation dropped: 227
tools kept: 94 of 480
tools dropped: 386
items with no tool kept: 25 of 40
items with a gold clause: 22
v0 kept the gold clause, items: 20 of 22
packed to 4,096, kept the gold clause, items: 17 of 22
items whose gold clause the packing dropped: 3 items (policy-0028, policy-0159, policy-0176)
```

The table gives what each tier kept, as printed:

| Part | Kept, as printed |
| --- | --- |
| Instructions and question, in items | 40 of 40 |
| Clauses | 821 of 1,236 |
| Conversation | 20 of 247 |
| Tools | 94 of 480 |

The instructions and the question went in for every item, and the largest packed prompt is 4,093 tokens, under the limit. Everything else is what the budget left out. In proportion, the conversation lost the most: it kept 20 of 247 turns and dropped 227. The tools lost most of their lines too; the output gives both counts. The packing kept no tool at all for 25 of 40 items, so for those items the model could call none of them.

The gold clause matters most for the answers. An item's gold clauses are the clauses, at the version in force, that its reference answer comes from, and an item keeps them only if all of them are kept. v0 keeps them for 20 of 22 items with a gold clause, and the packed prompts for 17 of 22. The packing drops the gold clause that v0 kept for 3 items (policy-0028, policy-0159, policy-0176). For the remaining items with a gold clause, v0 itself lacks one. The drops are counted here, and the next section measures what the packing as a whole costs in accuracy.

The budget is 4,096 tokens, a size chosen for this chapter. Each call's cost and time grow with its prompt, so a budget trades what a call costs against what the packing leaves out, and it must still sit under the context window, which is the hard limit. The packed prompts are held at or under the budget. The v0 baseline is the exception. Chapter 1 counted it at full length, and it stays at full length here, so the comparison is with the context that the travel assistant actually sends.

The failure this section answers is the one that the first version shows. Without a budget, the largest prompt is whatever the longest question brings with it; a budget caps it, and the price is what the packing leaves out.

**Working rule:** Before you set a budget, decide the order in which each part may be dropped, and keep the instructions and the question whole. Then count, on your evaluation items, the gold clauses that each budget you try drops. A budget that drops one answers fewer items from the text they depend on, and you should choose it knowing which items those are.

## Intervals over items {#intervals-over-items}

A score on a set of items is a rate with a margin. Rerun the same system on other items and the rate would move, so one rate tells you less than it seems to. You can estimate that margin from the items you have. A bootstrap interval is a confidence interval found by resampling: draw many samples from your own data with replacement, recompute the score on each, and keep the middle 95%. It shows how much a score could move by chance, without a formula. In this book the data is the items. Each draw takes as many as the set holds, so an item can appear twice and another can be left out, and the interval comes from the rates of 2,000 draws. The method is set out in [Evaluating LLM Applications, chapter 8](https://rollingedition.com/evaluating-llm-applications/s/bootstrap-over-items), and this chapter summarises it. This book seeds each figure from its label: each printed figure draws from its own generator, seeded by a fixed label that names the chapter, the example and the figure, so a rerun prints the same interval.

Two systems, each with its own interval, still leave open whether one is better. A paired comparison scores two systems on the same items and works on the difference for each item, not on two separate averages. Both face the same items, the hard ones included, so a real difference between them is easier to see. Each item's difference is the variant's verdict minus the baseline's, so the variation that both share through the items drops out. The interval on the mean difference resamples the items once and uses each resample for both systems, so every draw compares the two on the same items. The rates draw their own resamples.

From this chapter on, every score in the book carries its interval, and every difference is paired. Where a difference's interval covers zero, the book prints "no difference this run can detect at n = N", and says no more than that.

Next, the interval goes on v0's dev pilot items. The same items are then run with v0 packed to 4,096 tokens, as in [the previous section](#pack-a-context-to-its-budget), and measured against v0:

Example `v0-with-interval` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""v0's accuracy on the 40 dev pilot items, with its 95% interval, and the effect of packing v0 to 4,096 tokens on the same
items, as a paired difference. Both are the recorded 4B's replies, scored in code: v0's come from pilot-v0-4b, and the
packed prompts' from budget-v0-4b. No model runs. The interval is over items, and a difference is paired on them."""
from collections import Counter

from lib import budget, context, pilot, stats   # lib first: threads and seeds are fixed before any library loads
from lib.score import score_item

BUDGET = 4096
LABEL = "count-tokens-and-set-a-budget/v0-with-interval"   # one label per figure: each draws from its own generator
items = pilot.pilot_items()
clauses, tools = context.load_clauses(), context.load_tools()

# v0 as recorded, and the same items with v0 packed to the budget: the replay looks each packed prompt up by its token IDs.
v0 = [int(scores["correct"]) for scores in pilot.score_pilot(items, pilot.recorded_replies(items))]
packed, replies = pilot.packed_replies(items, BUDGET)
budgeted = [int(score_item(item, reply)["correct"]) for item, reply in zip(items, replies)]

rate, lo, hi = stats.rate_interval(v0, f"{LABEL}/v0")
print("v0, all kinds:", stats.fmt_rate(rate, lo, hi, len(v0), "recorded 4B", "dev"))
rate, lo, hi = stats.rate_interval(budgeted, f"{LABEL}/budget")
print("v0 packed to 4,096 tokens, all kinds:", stats.fmt_rate(rate, lo, hi, len(budgeted), "recorded 4B", "dev"))
diff, lo, hi = stats.paired_difference(budgeted, v0, f"{LABEL}/difference")   # variant minus baseline (v0), paired
print("packed minus v0, paired:", stats.fmt_diff(diff, lo, hi, len(v0), "recorded 4B", "dev"))

# The items the budget changed, each way: the wins and losses the interval is built from.
print("items right only with the budget:", sum(b and not v for b, v in zip(budgeted, v0)))
lost = [(item, p) for item, p, b, v in zip(items, packed, budgeted, v0) if v and not b]
print("items right only in v0:", len(lost))
print("items right only in v0, gold clause dropped by packing:",
      sum(budget.gold_dropped(item, p, clauses, tools) for item, p in lost))
by_kind = Counter(item["kind"] for item, _ in lost)
for kind in ("policy", "tools", "history"):
    print(f"items right only in v0, {kind}:", by_kind[kind])
```

Output:

```text
v0, all kinds: 0.450 (95% interval 0.300 to 0.600; n = 40; recorded 4B; dev)
v0 packed to 4,096 tokens, all kinds: 0.300 (95% interval 0.150 to 0.450; n = 40; recorded 4B; dev)
packed minus v0, paired: -0.150 (95% interval -0.275 to -0.025; n = 40 paired; recorded 4B; dev)
items right only with the budget: 1
items right only in v0: 7
items right only in v0, gold clause dropped by packing: 1
items right only in v0, policy: 3
items right only in v0, tools: 0
items right only in v0, history: 4
```

| Run | Result |
| --- | --- |
| v0, all kinds | 0.450 (95% interval 0.300 to 0.600; n = 40; recorded 4B; dev) |
| v0 packed to 4,096 tokens, all kinds | 0.300 (95% interval 0.150 to 0.450; n = 40; recorded 4B; dev) |
| Packed minus v0, paired | -0.150 (95% interval -0.275 to -0.025; n = 40 paired; recorded 4B; dev) |

Packing v0 to 4,096 tokens lowered the recorded 4B's score on the 40 dev pilot items, all kinds. The paired difference is the drop itself: -0.150 (95% interval -0.275 to -0.025; n = 40 paired; recorded 4B; dev). The interval stays below zero, but its upper end is close to zero, so this run shows a drop and measures its size loosely. The same run counts the items that moved. Of the items the two runs scored differently, 7 were right only in v0, and 1 was right only with the budget.

Only 1 of those losses had its gold clause dropped by the packing. By kind, the losses are policy 3, tools 0 and history 4. So the cost falls mostly on what the packing cut besides gold clauses, and the conversation above all, which the packing cut hardest in proportion. This run cannot say more, since its counts are per item and not per part that was cut.

The result has a scope, and the book states that scope with every figure. It is one model, the recorded 4B, on all 40 dev pilot items, a fixed sample of the dev split, with the interval those items allow. It does not cover the held-out items, other models, or budgets other than 4,096 tokens.

What the result means is that a budget is a cost, and the cost is paid in what it leaves out. Here the packing cost accuracy, and this run cannot separate which of the parts it cut did so. A budget sets a size and nothing more. Choosing what to keep within that size is the work of the later chapters, which test which parts earn their tokens.

A budget that is never counted goes unnoticed until a long prompt fails, and the failure then looks like a bad answer. A count taken from one model's tokenizer goes wrong silently when the model changes, because the number still looks like a token count. And a score reported without its interval gets compared with another score as if the gap were measured, when the two may differ only by the items that they drew.

The chapter made these decisions, and the later chapters inherit them:

- Keep the template as its own row in every token bill, because its markers cost tokens.
- Pack by priority, keep the instructions and the question whole, and never cut a unit in half.

A count belongs to a tokenizer, and a score belongs to the items it was drawn from. Each later budget in this book is a choice about what to leave out, and each number keeps the scope it was measured on.
