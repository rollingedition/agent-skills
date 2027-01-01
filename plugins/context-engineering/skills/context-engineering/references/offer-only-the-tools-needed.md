---
title: "Context Engineering"
chapter: "Offer only the tools a request needs"
chapter_id: offer-only-the-tools-needed
book: context-engineering
edition: 2027.01.2
verified: 2027-01-01
edition_code: NR0K-0FV7
canonical: https://rollingedition.com/context-engineering/offer-only-the-tools-needed
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Offer only the tools a request needs,” chapter 6 of Context Engineering, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/context-engineering/offer-only-the-tools-needed. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Offer only the tools a request needs

A tool list is priced like any other part of the prompt: you can measure how tool choice changes as that list grows, and choose the tools each request is offered, or mask or remove the rest. You'll see why a fixed short list can leave out the one tool a request needs, and where the wrong picks land when a near-miss tool sits beside the right one.

[Chapter 1](#where-the-first-version-breaks) ended with v0's tools failing outright. v0 offered all twelve tools on every call. The recorded 4B (Qwen3-4B-Instruct-2507) picked the right tool on 6 of the 10 tool items, and got 0 of 10 arguments right. Several tools take a station ID, and v0 listed no stations. Some of the IDs the model wrote are not real: chapter 1's per-item lines show which ones.

Without a station list, no argument that names a station can be right. 8 of 20 need one, so chapter 1's argument count says what the context left out as well as what the model can do. In this book, the station directory is a list given to the model with one row for each station: its ID, its name and the railway line it is on. From here on, every arm carries it, so that a station argument can be right. The tool rule, which tells the model when to call a tool and in what form, is in every arm too. No arm in this chapter runs without the directory, and this chapter doesn't measure what the directory adds, because no arm runs without it.

The problem, then, is the size of the list: what it costs on every call, and what the model does with it.

## What a tool definition costs {#what-a-tool-definition-costs}

A tool definition is the text that tells a language model about a tool it can call: its name, what it does and which arguments it takes. It's sent with the prompt, so it uses tokens on every call. The model reads every definition on the list whether the request needs that tool or not, so the whole list is billed each time. The price is a token count, taken with the pinned tokenizer and the chat template, as [chapter 2](#overhead-from-the-chat-template) sets up. The template's wrapper and the list are counted together, because the model reads them together.

Pricing needs no model run. The code prices the directory and the tool rule with no tools, one definition on its own, and the whole prompt at each list size. The prices here are for the case's fixed lists at each size. The arms at six and twelve tools use a list per item, so their prices come later, with the figure.

Example `tool-list-tokens` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""What a tool definition costs: the station directory and the tool rule with no tools, then each case list of 6, 12,
24 and 48 tools, in the prompts every arm of chapter 6 uses (20 dev items). Token counts only; no model runs. The
6- and 12-tool lines price the case's fixed lists; the arms' own per-item lists are priced in choice-against-count."""
from lib import tools                                  # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

CEILING = 4096                                         # the prompt ceiling this book sets for the 4B (chapter 2)
tk = Tokens("4b")
its = tools.items()
base = [tk.count_chat(tools.messages(i, [])) for i in its]
per_tool = [tk.count(tools.context.tool_line(t)) for t in tools.tool_list(48)]
print(f"station directory and tool rule, no tools: {sum(base) // len(base):,} tokens (mean on {len(its)} dev items)")
print(f"one tool definition, mean over the 48 tools: {sum(per_tool) / len(per_tool):.1f} tokens "
      f"(smallest {min(per_tool)}, largest {max(per_tool)})")
print(f"station directory alone: {tk.count(tools.directory()):,} tokens")
print(f"dev items whose needed tool takes a station ID: {sum(tools.takes_station(i) for i in its)} of {len(its)}")
for n in tools.LIST_SIZES:
    sizes = [tk.count_chat(tools.messages(i, tools.tool_list(n))) for i in its]
    print(f"{n} tools, mean prompt: {sum(sizes) // len(sizes):,} tokens (largest {max(sizes):,}; "
          f"{tools.N_ITEMS} dev items, 4B tokenizer)")
    if n in (6, 24):
        assert max(sizes) <= CEILING, f"a {n}-tool prompt is over the {CEILING:,}-token prompt ceiling"
print(f"prompt ceiling this book sets for the 4B: {CEILING:,} tokens (a book limit, not the model's)")
```

Output:

```text
station directory and tool rule, no tools: 752 tokens (mean on 20 dev items)
one tool definition, mean over the 48 tools: 109.7 tokens (smallest 73, largest 197)
station directory alone: 562 tokens
dev items whose needed tool takes a station ID: 8 of 20
6 tools, mean prompt: 1,672 tokens (largest 1,690; 20 dev items, 4B tokenizer)
12 tools, mean prompt: 2,581 tokens (largest 2,599; 20 dev items, 4B tokenizer)
24 tools, mean prompt: 3,794 tokens (largest 3,812; 20 dev items, 4B tokenizer)
48 tools, mean prompt: 6,018 tokens (largest 6,036; 20 dev items, 4B tokenizer)
prompt ceiling this book sets for the 4B: 4,096 tokens (a book limit, not the model's)
```

Read the output as a bill. With no tools offered, the prompt holds the directory and the rule, and comes to 752 tokens (mean on 20 dev items). The directory alone is 562 tokens, so most of the fixed part is the station list. A single definition, averaged over the 48 tools, costs 109.7 tokens (smallest 73, largest 197), and the definitions differ in size, so a list's price depends on which tools it holds.

The prompt grows with every count. On the 4B's tokenizer, over the case's fixed lists, the mean prompt at six tools is 1,672 tokens (largest 1,690; 20 dev items, 4B tokenizer), at twelve it is 2,581 tokens (largest 2,599; 20 dev items, 4B tokenizer), at 24 it is 3,794 tokens (largest 3,812; 20 dev items, 4B tokenizer), and at 48 it is 6,018 tokens (largest 6,036; 20 dev items, 4B tokenizer).

The 48-tool prompt is over the 4B ceiling this book sets, which is 4,096 tokens (a book limit, not the model's). So the example runs no 4B arm at 48 tools, and the 4B comparisons in this chapter stop at 24.

**Working rule:** Count each tool list you plan to offer, with the template and any directory it needs, before the list reaches a call. A list you haven't counted is a bill you haven't seen, and the bill is paid on every question.

## Tool choice as the list grows {#tool-choice-as-the-list-grows}

Price is one side of the trade. The other is whether the model still picks the right tool. Vendors warn that long tool lists cost accuracy, and none of the pages we read shows the test behind its figure. Anthropic's documentation for its tool search feature states that Claude's ability to pick the right tool degrades once a list exceeds 30 to 50 tools ([Anthropic, "Tool search tool"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)). OpenAI's function-calling guide advises keeping the number of initially available functions small for higher accuracy, and evaluating with different numbers of functions ([OpenAI, "Function calling"](https://developers.openai.com/api/docs/guides/function-calling)). The second advice is one this chapter can follow. The page cites no test for the 30 to 50 figure, and this chapter doesn't test it either.

Our first version of this comparison couldn't measure the count at all, because the short list usually left out the tool the request needed. It used the case's six-tool list, which is the first six of the twelve tools v0 offers, and that list held the needed tool for 4 of 20 of the dev tool items. v0's own twelve-tool list held it for 9 of 20. On chapter 1's pilot tool items, v0's list held it for 6 of 10. Chapter 1's right picks, 6 of 10, are those same items. On the rest, v0's list did not hold the needed tool at all, so those misses came from the list, not from a choice among the tools it offered.

The redesigned example therefore gives each item its own list. At six and twelve tools, an item's list is its needed tool plus fillers from the case's list, with the item's [near-miss partner](#near-miss-and-unrelated-tools) left out. At 24 and 48 tools, the case's fixed lists stay. The partner is listed for 0 of 20 items at six tools and for 19 of 20 at 24.

That is the redesign, and it leads to the chapter's first recommendation: a list for a request must contain the tool that the request needs.

The main comparison runs the recorded 4B at six and at 24 tools, on the same dev tool items, with the directory in both arms. The 4B picked the right tool on every item at both counts. So the near-miss partner, listed at 24 and absent at six, drew no wrong pick, and the break this design was built to show didn't appear. Read the numbers with the size in mind. On 20 items a rate's interval is wide, and a paired difference needs several net wins before its interval leaves zero. So the 4B may show no difference here even if one exists; 20 items can't show a small one.

Each arm gets two scores, one for the tool and one for what the model passes to it. Tool-selection accuracy is the share of test cases in which a model picks the right tool for the request. It doesn't say whether the arguments were right. The results call it tool selection for short. Argument accuracy is the share of test cases in which a model calls the right tool and passes it the right arguments. It's stricter than tool-selection accuracy, which checks only which tool was called. In this chapter the argument set must match the gold exactly, so an extra argument counts as wrong, where chapter 1's scorer let it pass.

On the 4B, tool selection is 1.000 (every item the same: 20 of 20; n = 20; recorded 4B; dev, all 20) at six tools and 1.000 (every item the same: 20 of 20; n = 20; recorded 4B; dev, all 20) at 24. Argument accuracy is 0.850 (95% interval 0.650 to 1.000; n = 20; recorded 4B; dev, all 20) at six and 0.850 (95% interval 0.700 to 1.000; n = 20; recorded 4B; dev, all 20) at 24. Where every item agrees, the line says so, rather than printing an interval of 1.000 to 1.000, which would read as certainty.

Against the six-tool arm, the 24-tool arm's paired differences are no difference this run can detect at n = 20: +0.000 (every item the same: 20 of 20 pairs agree; n = 20 paired; recorded 4B; dev, all 20), and no difference this run can detect at n = 20: +0.000 (every item the same: 20 of 20 pairs agree; n = 20 paired; recorded 4B; dev, all 20).

At 24 tools the 4B's wrong picks were 0 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list. So it made no near-miss pick there.

The recorded 0.6B (Qwen3-0.6B) is the arm to read for a count effect, since it has all four counts. Its six-tool baseline clears [the 0.3 floor](#where-a-rule-goes) on both measures, so its accuracy can be reported. Tool selection is 0.950 (95% interval 0.850 to 1.000; n = 20; recorded 0.6B; dev, all 20) at six tools, 0.850 (95% interval 0.650 to 1.000; n = 20; recorded 0.6B; dev, all 20) at twelve, 0.850 (95% interval 0.700 to 1.000; n = 20; recorded 0.6B; dev, all 20) at 24 and 0.750 (95% interval 0.550 to 0.900; n = 20; recorded 0.6B; dev, all 20) at 48.

Against six tools, the paired differences on tool selection print as follows. At twelve tools: no difference this run can detect at n = 20: -0.100 (95% interval -0.250 to 0.000; n = 20 paired; recorded 0.6B; dev, all 20). At 24: no difference this run can detect at n = 20: -0.100 (95% interval -0.300 to 0.100; n = 20 paired; recorded 0.6B; dev, all 20). At 48: no difference this run can detect at n = 20: -0.200 (95% interval -0.450 to 0.000; n = 20 paired; recorded 0.6B; dev, all 20).

Argument accuracy is 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 0.6B; dev, all 20) at six tools and 0.500 (95% interval 0.250 to 0.700; n = 20; recorded 0.6B; dev, all 20) at 48. Where the wrong picks land follows the partners. At 24 tools the 0.6B's wrong picks are 3 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list. At 48 tools they are 4 near-miss, 1 unrelated, 0 with no tool call, 0 naming a tool not in the list. At six and twelve tools the partner is absent, so no near-miss pick is possible there.

Example `choice-against-count` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · matplotlib 3.11.2 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Tool-selection and argument accuracy against the tool count: the 0.6B at 6, 12, 24 and 48 tools, and the 4B at 6 and
24, on the same 20 dev items. At 6 and 12 tools each item's list holds its needed tool and no near-miss partner
(lib.tools.item_tool_list); at 24 and 48 it is the case's fixed list. Wrong picks are counted by kind. The 0.6B's
accuracy is claimed only if its 6-tool baseline clears the floor on that measure; otherwise its form counts print."""
from lib import tools                                   # lib first: threads and seeds are fixed before any library loads
from lib.figures import ACCENT, MUTED, new_figure, save
from lib.stats import rate_interval
from lib.tokens import Tokens

EX, its = "choice-against-count", tools.items()
tools.coverage_lines(its)
tk6, tk4 = Tokens("0.6b"), Tokens("4b")
cases = {n: tools.item_cases(its, n) for n in tools.LIST_SIZES}
arm6 = {n: tools.run_arm("tools-0-6b", tk6, cases[n]) for n in tools.LIST_SIZES}
means = {n: tools.mean_prompt(tk6, cases[n]) for n in tools.LIST_SIZES}
base = arm6[6]
tool_ok = not tools.below_floor(tools.tool_correct(base))
args_ok = not tools.below_floor(tools.args_correct(base))
print(f"0.6B 6-tool baseline (floor {tools.ACCURACY_FLOOR:.3f}): tool selection {'clears' if tool_ok else 'is below'} "
      f"the floor; argument accuracy {'clears' if args_ok else 'is below'} the floor")
for n in tools.LIST_SIZES:
    tools.print_arm(EX, f"0.6B, {n} tools", "recorded 0.6B", arm6[n], tool_ok, args_ok)
    if n != 6 and tool_ok and args_ok:
        tools.print_diff(EX, f"0.6B, {n} tools", arm6[n], base, "recorded 0.6B")
arm4 = {n: tools.run_arm("tools-4b", tk4, tools.item_cases(its, n)) for n in (6, 24)}
for n in (6, 24):
    tools.print_arm(EX, f"4B, {n} tools", "recorded 4B", arm4[n])
tools.print_diff(EX, "4B, 24 tools", arm4[24], arm4[6], "recorded 4B")
tools.print_panel_means(means)
if tool_ok:
    fig, (top, low) = new_figure(rows=2, height=4.8)   # taller than the default: 12 px labels need the room
    accs = []
    for n in tools.LIST_SIZES:
        v, lo, hi = rate_interval(tools.tool_correct(arm6[n]), f"{tools.CHAPTER}/{EX}/accuracy-and-tokens-by-tool-count/{n}")
        accs.append((n, v, lo, hi))
    top.errorbar([a[0] for a in accs], [a[1] for a in accs],
                 yerr=[[a[1] - a[2] for a in accs], [a[3] - a[1] for a in accs]], marker="o", color=ACCENT)
    top.set_ylabel("tool selection, 0.6B", fontsize=12)
    low.plot(tools.LIST_SIZES, [means[n][0] for n in tools.LIST_SIZES], marker="o", color=MUTED)
    low.set_ylabel("mean prompt tokens", fontsize=12)
    low.set_xlabel("tools offered", fontsize=12)
    low.set_xticks([6, 12, 24, 48]); top.tick_params(labelsize=12); low.tick_params(labelsize=12)  # ticks: 6, 12, 24, 48
    save(fig, "accuracy-and-tokens-by-tool-count")
else:
    print("figure: accuracy-and-tokens-by-tool-count dropped: the 0.6B's tool-selection baseline is below the floor")
```

Output:

```text
needed tool in the case's six-tool list: 4 of 20
needed tool in v0's twelve-tool list: 9 of 20
chapter 1's pilot tool items, needed tool in v0's twelve-tool list: 6 of 10
items with a near-miss partner in the list, 6 tools: 0 of 20
items with a near-miss partner in the list, 12 tools: 0 of 20
items with a near-miss partner in the list, 24 tools: 19 of 20
items with a near-miss partner in the list, 48 tools: 19 of 20
0.6B 6-tool baseline (floor 0.300): tool selection clears the floor; argument accuracy clears the floor
0.6B, 6 tools, tool selection: 0.950 (95% interval 0.850 to 1.000; n = 20; recorded 0.6B; dev, all 20)
0.6B, 6 tools, argument accuracy: 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 0.6B; dev, all 20)
0.6B, 6 tools, wrong picks: 0 near-miss, 0 unrelated, 1 with no tool call, 0 naming a tool not in the list.
0.6B, 12 tools, tool selection: 0.850 (95% interval 0.650 to 1.000; n = 20; recorded 0.6B; dev, all 20)
0.6B, 12 tools, argument accuracy: 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 0.6B; dev, all 20)
0.6B, 12 tools, wrong picks: 0 near-miss, 2 unrelated, 1 with no tool call, 0 naming a tool not in the list.
0.6B, 12 tools minus baseline, tool selection: no difference this run can detect at n = 20: -0.100 (95% interval -0.250 to 0.000; n = 20 paired; recorded 0.6B; dev, all 20)
0.6B, 12 tools minus baseline, argument accuracy: no difference this run can detect at n = 20: +0.000 (95% interval -0.100 to 0.150; n = 20 paired; recorded 0.6B; dev, all 20)
0.6B, 24 tools, tool selection: 0.850 (95% interval 0.700 to 1.000; n = 20; recorded 0.6B; dev, all 20)
0.6B, 24 tools, argument accuracy: 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 0.6B; dev, all 20)
0.6B, 24 tools, wrong picks: 3 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
0.6B, 24 tools minus baseline, tool selection: no difference this run can detect at n = 20: -0.100 (95% interval -0.300 to 0.100; n = 20 paired; recorded 0.6B; dev, all 20)
0.6B, 24 tools minus baseline, argument accuracy: no difference this run can detect at n = 20: +0.000 (95% interval -0.150 to 0.150; n = 20 paired; recorded 0.6B; dev, all 20)
0.6B, 48 tools, tool selection: 0.750 (95% interval 0.550 to 0.900; n = 20; recorded 0.6B; dev, all 20)
0.6B, 48 tools, argument accuracy: 0.500 (95% interval 0.250 to 0.700; n = 20; recorded 0.6B; dev, all 20)
0.6B, 48 tools, wrong picks: 4 near-miss, 1 unrelated, 0 with no tool call, 0 naming a tool not in the list.
0.6B, 48 tools minus baseline, tool selection: no difference this run can detect at n = 20: -0.200 (95% interval -0.450 to 0.000; n = 20 paired; recorded 0.6B; dev, all 20)
0.6B, 48 tools minus baseline, argument accuracy: no difference this run can detect at n = 20: -0.050 (95% interval -0.200 to 0.100; n = 20 paired; recorded 0.6B; dev, all 20)
4B, 6 tools, tool selection: 1.000 (every item the same: 20 of 20; n = 20; recorded 4B; dev, all 20)
4B, 6 tools, argument accuracy: 0.850 (95% interval 0.650 to 1.000; n = 20; recorded 4B; dev, all 20)
4B, 6 tools, wrong picks: 0 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
4B, 24 tools, tool selection: 1.000 (every item the same: 20 of 20; n = 20; recorded 4B; dev, all 20)
4B, 24 tools, argument accuracy: 0.850 (95% interval 0.700 to 1.000; n = 20; recorded 4B; dev, all 20)
4B, 24 tools, wrong picks: 0 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
4B, 24 tools minus baseline, tool selection: no difference this run can detect at n = 20: +0.000 (every item the same: 20 of 20 pairs agree; n = 20 paired; recorded 4B; dev, all 20)
4B, 24 tools minus baseline, argument accuracy: no difference this run can detect at n = 20: +0.000 (every item the same: 20 of 20 pairs agree; n = 20 paired; recorded 4B; dev, all 20)
figure, lower panel, 0.6B, 6 tools, mean prompt: 1,650 tokens (largest 1,690)
figure, lower panel, 0.6B, 12 tools, mean prompt: 2,553 tokens (largest 2,597)
figure, lower panel, 0.6B, 24 tools, mean prompt: 3,798 tokens (largest 3,816)
figure, lower panel, 0.6B, 48 tools, mean prompt: 6,022 tokens (largest 6,040)
figure: figures/accuracy-and-tokens-by-tool-count.svg
```

No count effect was detected. Four points from one model make no trend, and the 4B's two points make none either. Nothing here shows that fewer tools helped either model, because no difference cleared zero.

Figure 6.1 draws the 0.6B's tool selection with its intervals in the upper panel, and the mean prompt in the lower. The lower panel uses each arm's own lists and the 0.6B's tokenizer, and its values are printed: at six tools 1,650 tokens (largest 1,690), at twelve 2,553 tokens (largest 2,597), at 24 3,798 tokens (largest 3,816), and at 48 6,022 tokens (largest 6,040).

*Figure 6.1. The 0.6B's tool selection with its intervals, and the mean prompt tokens, by tool count, where the intervals overlap at every count.*

![The 0.6B's tool selection with its intervals at six, twelve, 24 and 48 tools, where the intervals overlap, and the mean prompt at each count](https://rollingedition.ai/books/context-engineering/2027.01.2/figures/accuracy-and-tokens-by-tool-count.svg)

## Near-miss and unrelated tools {#near-miss-and-unrelated-tools}

The wrong picks in the last section were of two kinds: near-miss and unrelated. A near-miss tool is one so like the right tool, in its name or description, that a model may pick it by mistake. A test set can include such pairs to see whether a model can tell similar tools apart. We judged which of our tools read alike and wrote them down by hand, as eleven pairs. The other tool of a pair is the right tool's partner, and a near-miss pick is a pick of that partner. Every other listed tool counts as unrelated, whatever its name. At 24 and 48 tools, the 0.6B's wrong picks were mostly near-miss partners. The split tells you what to fix. When the errors are partners, we would look first at the two descriptions, because the model is choosing between two tools that read alike.

We wrote the descriptions by hand and didn't tune them on any split. So this chapter makes no claim that better descriptions would close the gap. It claims only where the errors land. No source we checked measures near-miss confusion this way, and the counts are this chapter's own measurement.

Does the wording of a request move the pick when a partner is listed? A two-tool list answers that. Each dev item that has a partner is offered with its right tool and one partner, once for the request as drawn and once with the same arguments in another frame.

Example `near-miss-wordings` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Two wordings of the same request, each offered with one near-miss partner of the right tool (a two-tool list). The
partner is the first of the item's near-miss partners in sorted order. Items with no partner are left out and counted."""
from lib import context, tools                          # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

EX = "near-miss-wordings"
tk = Tokens("0.6b")
its = [i for i in tools.items() if tools.near_misses(i["tool"])]
print(f"items with a near-miss partner: {len(its)} of {len(tools.items())} (the other items are left out)")
cat = {t["name"]: t for t in tools.tool_list(48)}


def pair(i: dict) -> list[dict]:
    partner = sorted(tools.near_misses(i["tool"]))[0]
    return [cat[n] for n in sorted({i["tool"], partner}, key=lambda n: tools.tool_names(48).index(n))]


def cases(second: bool) -> list[tuple]:
    out = []
    for i in its:
        text = tools.second_wording(i) if second else None
        out.append((i, tools.messages(i, pair(i), text), [t["name"] for t in pair(i)], None))
    return out


same = sum(tools.second_wording(i) == context.question_of(i) for i in its)
print(f"wording 2 identical to wording 1: {same} of {len(its)} items")
first = tools.run_arm("tools-0-6b", tk, cases(False))
second = tools.run_arm("tools-0-6b", tk, cases(True))
tool_ok = not tools.below_floor(tools.tool_correct(first))
args_ok = not tools.below_floor(tools.args_correct(first))
tools.print_arm(EX, "wording 1 (the request as drawn)", "recorded 0.6B", first, tool_ok, args_ok)
tools.print_arm(EX, "wording 2 (same arguments, another frame)", "recorded 0.6B", second, tool_ok, args_ok)
if tool_ok and args_ok:
    tools.print_diff(EX, "wording 2", second, first, "recorded 0.6B")
```

Output:

```text
items with a near-miss partner: 19 of 20 (the other items are left out)
wording 2 identical to wording 1: 1 of 19 items
wording 1 (the request as drawn), tool selection: 0.947 (95% interval 0.842 to 1.000; n = 19; recorded 0.6B; dev, all 19)
wording 1 (the request as drawn), argument accuracy: 0.526 (95% interval 0.316 to 0.737; n = 19; recorded 0.6B; dev, all 19)
wording 1 (the request as drawn), wrong picks: 1 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
wording 2 (same arguments, another frame), tool selection: 1.000 (every item the same: 19 of 19; n = 19; recorded 0.6B; dev, all 19)
wording 2 (same arguments, another frame), argument accuracy: 0.632 (95% interval 0.421 to 0.842; n = 19; recorded 0.6B; dev, all 19)
wording 2 (same arguments, another frame), wrong picks: 0 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
wording 2 minus baseline, tool selection: no difference this run can detect at n = 19: +0.053 (95% interval 0.000 to 0.158; n = 19 paired; recorded 0.6B; dev, all 19)
wording 2 minus baseline, argument accuracy: no difference this run can detect at n = 19: +0.105 (95% interval 0.000 to 0.263; n = 19 paired; recorded 0.6B; dev, all 19)
```

The wording made no difference that this run can detect, on either measure, and that is the result to keep. The check covers 19 of 20 (the other items are left out). On the request as drawn, tool selection is 0.947 (95% interval 0.842 to 1.000; n = 19; recorded 0.6B; dev, all 19), and argument accuracy is 0.526 (95% interval 0.316 to 0.737; n = 19; recorded 0.6B; dev, all 19). Its wrong picks were 1 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.

In the other frame, tool selection is 1.000 (every item the same: 19 of 19; n = 19; recorded 0.6B; dev, all 19), and argument accuracy is 0.632 (95% interval 0.421 to 0.842; n = 19; recorded 0.6B; dev, all 19). Its wrong picks were 0 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.

The paired differences of the second frame from the first are no difference this run can detect at n = 19: +0.053 (95% interval 0.000 to 0.158; n = 19 paired; recorded 0.6B; dev, all 19) on tool selection and no difference this run can detect at n = 19: +0.105 (95% interval 0.000 to 0.263; n = 19 paired; recorded 0.6B; dev, all 19) on arguments. Both intervals include zero. The second wording came out identical to the first on 1 of 19 items, so that item adds no second frame to the comparison.

## Choosing tools per request {#choosing-tools-per-request}

A list of the needed tool plus fillers is what the last section measured, and building it takes the needed tool as known. A live system does not have that tool in hand. It has to choose the list from the request. A simple first step ranks each tool by BM25 over its name and description, and keeps the top k. BM25 is the standard keyword ranking. Anthropic's tool search has a BM25 variant that searches tool names, descriptions, argument names and argument descriptions. Ours ranks names and descriptions only. The same page offers embedding-based retrieval as the custom route ([Anthropic, "Tool search tool"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)). The measure that matters here is recall: how often the needed tool is among the top k. BM25 is the ranking [chapter 5](#rank-the-clauses) uses for passages.

Each dev item's 48 tools are ranked by BM25, and the code reads the top k for k from one to eight, to show how recall rises. It then runs the 0.6B on the top five against all 48.

Example `retrieve-tools` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Retrieving tools: all 48 tools against the top k by BM25 over names and descriptions, on the same 20 dev items, for
the 0.6B. k is the smallest whose recall of the right tool reaches the bar, chosen on these items and printed."""
from lib import tools                                   # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

EX, its = "retrieve-tools", tools.items()
tk = Tokens("0.6b")
pool = tools.tool_list(48)
index = tools.bm25_index(pool)
table = tools.recall_table(its, pool)
k = tools.chosen_k(table)
for n, value in table.items():
    if n <= 8:
        print(f"recall of the right tool in the top {n}: {value:.3f} (n = {len(its)} dev items)")
print(f"k = {k}: the smallest with recall at least {tools.RETRIEVE_RECALL}, chosen on these items")
missed = len(its) - round(table[k] * len(its))
print(f"top {k} by BM25, items where the needed tool is missed: {missed} of {len(its)}")


def cases(top: bool) -> list[tuple]:
    out = []
    for i in its:
        picked = tools.top_k(index, pool, i["request"], k) if top else pool
        out.append((i, tools.messages(i, picked), [t["name"] for t in picked], None))
    return out


everything = tools.run_arm("tools-0-6b", tk, cases(False))
retrieved = tools.run_arm("tools-0-6b", tk, cases(True))
tool_ok = not tools.below_floor(tools.tool_correct(everything))
args_ok = not tools.below_floor(tools.args_correct(everything))
for label, arm in (("all 48 tools", everything), (f"top {k} by BM25", retrieved)):
    tools.print_arm(EX, label, "recorded 0.6B", arm, tool_ok, args_ok)
if tool_ok and args_ok:
    tools.print_diff(EX, f"top {k}", retrieved, everything, "recorded 0.6B")
for label, arm_cases in (("all 48 tools", cases(False)), (f"top {k} by BM25", cases(True))):
    mean, largest = tools.mean_prompt(tk, arm_cases)
    print(f"{label}, mean prompt: {mean:,} tokens (largest {largest:,})")
```

Output:

```text
recall of the right tool in the top 1: 0.550 (n = 20 dev items)
recall of the right tool in the top 2: 0.700 (n = 20 dev items)
recall of the right tool in the top 3: 0.850 (n = 20 dev items)
recall of the right tool in the top 4: 0.850 (n = 20 dev items)
recall of the right tool in the top 5: 0.950 (n = 20 dev items)
recall of the right tool in the top 6: 1.000 (n = 20 dev items)
recall of the right tool in the top 7: 1.000 (n = 20 dev items)
recall of the right tool in the top 8: 1.000 (n = 20 dev items)
k = 5: the smallest with recall at least 0.95, chosen on these items
top 5 by BM25, items where the needed tool is missed: 1 of 20
all 48 tools, tool selection: 0.750 (95% interval 0.550 to 0.900; n = 20; recorded 0.6B; dev, all 20)
all 48 tools, argument accuracy: 0.500 (95% interval 0.300 to 0.700; n = 20; recorded 0.6B; dev, all 20)
all 48 tools, wrong picks: 4 near-miss, 1 unrelated, 0 with no tool call, 0 naming a tool not in the list.
top 5 by BM25, tool selection: 0.950 (95% interval 0.850 to 1.000; n = 20; recorded 0.6B; dev, all 20)
top 5 by BM25, argument accuracy: 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 0.6B; dev, all 20)
top 5 by BM25, wrong picks: 0 near-miss, 1 unrelated, 0 with no tool call, 0 naming a tool not in the list.
top 5 minus baseline, tool selection: no difference this run can detect at n = 20: +0.200 (95% interval -0.050 to 0.450; n = 20 paired; recorded 0.6B; dev, all 20)
top 5 minus baseline, argument accuracy: no difference this run can detect at n = 20: +0.100 (95% interval -0.100 to 0.300; n = 20 paired; recorded 0.6B; dev, all 20)
all 48 tools, mean prompt: 6,022 tokens (largest 6,040)
top 5 by BM25, mean prompt: 1,444 tokens (largest 1,568)
```

Recall rises with k. The recall of the needed tool is 0.550 (n = 20 dev items) in the top one and 0.950 (n = 20 dev items) in the top five. The rule for k, as the example prints it, is the smallest with recall at least 0.95, chosen on these items.

That choice was made on the same 20 dev items that the arms are scored on. So k = 5 is tuned on dev, and the recall above, and the top-five accuracy below, are optimistic for any other set of items. Check them on a held-out split before anyone relies on them. The top five missed the needed tool on 1 of 20.

Against all 48 tools, the top five give the 0.6B a tool selection of 0.950 (95% interval 0.850 to 1.000; n = 20; recorded 0.6B; dev, all 20), and the full list gives 0.750 (95% interval 0.550 to 0.900; n = 20; recorded 0.6B; dev, all 20).

On arguments, the top five give 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 0.6B; dev, all 20) and the full list 0.500 (95% interval 0.300 to 0.700; n = 20; recorded 0.6B; dev, all 20). The top-five arm's paired differences from the 48-tool baseline are no difference this run can detect at n = 20: +0.200 (95% interval -0.050 to 0.450; n = 20 paired; recorded 0.6B; dev, all 20), and no difference this run can detect at n = 20: +0.100 (95% interval -0.100 to 0.300; n = 20 paired; recorded 0.6B; dev, all 20).

Ranking also cuts the prompt. The mean prompt is 1,444 tokens (largest 1,568) against 6,022 tokens (largest 6,040) for the full list.

The six- and twelve-tool lists in the last section put the needed tool in by construction, so they don't test whether a router finds it, which is this section's question. A live router has to find that tool first. This section measures that step, and only on these items.

**Working rule:** Rank each request's tools by BM25 over names and descriptions, and offer the top k. Set k on the items you tune with, then measure the recall of the needed tool on held-out items before relying on it. The list is the only place the model can find the tool, so measure how often the needed tool is in it.

## Masking or removing a tool {#masking-or-removing-a-tool}

A list can also shrink in the middle of a conversation, after earlier calls have named some of its tools. Masking, in an agent, is keeping every tool's description in the prompt while stopping the model from choosing certain tools at a given step. The start of the prompt stays the same, so cached work on it can be reused. The stopping is done here by a grammar. A grammar, for a language model's output, is a set of rules for what a well-formed reply looks like, used to block each token that would break them, so that the reply keeps to a format such as JSON. It controls the form of the answer, not whether the answer is right. The decoder follows the rules as it writes, and the rules in this section let the reply name only an allowed tool. [Chapter 8](#four-output-formats) covers grammars for output formats.

Removing takes the tool out of the prompt altogether. Masking and removal differ in what they do to the prompt, and that difference settles which one a saved prefix can live with.

Three ways to offer the same 24 tools to the 0.6B are compared on the dev items. The first offers the list free. The second offers it with the reply's tool name masked to the item's six allowed names: its tool and five others. The third offers only those six names, with the rest removed. Each item's allowed set always contains its needed tool. That is an assumption about the state, not something the run tests, and it favours the masked and removed arms over the free one, since a free arm is never told which tools are allowed.

Example `mask-or-remove` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""Masking or removing a tool, for the 0.6B on the same 20 dev items: the 24-tool list free; the same list masked by a
grammar that restricts the tool name to the item's allowed names (five others and the right tool); and the allowed
names alone (removed). A grammar also forces every reply to be a tool call, so the masked replies are counted as parsed.
Removing changes the prompt from the removed tool's place onward, so the first differing token is printed."""
from lib import tools                                   # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

EX, its = "mask-or-remove", tools.items()
tk = Tokens("0.6b")
cat = {t["name"]: t for t in tools.tool_list(48)}
pool24 = tools.tool_names(24)
free, masked, removed, starts = [], [], [], []
for i in its:
    allowed = tools.allowed_names(i, pool24)
    full = tools.messages(i, tools.tool_list(24))
    gone = tools.messages(i, [cat[n] for n in allowed])
    free.append((i, full, pool24, None))
    masked.append((i, full, allowed, tools.name_grammar(allowed)))
    removed.append((i, gone, allowed, None))
    position, _ = tools.first_difference(tk.encode_chat(full), tk.encode_chat(gone))
    starts.append(position)
arms = {"free": tools.run_arm("tools-0-6b", tk, free), "masked": tools.run_arm("tools-0-6b", tk, masked),
        "removed": tools.run_arm("tools-0-6b", tk, removed)}
base = arms["free"]
tool_ok = not tools.below_floor(tools.tool_correct(base))
args_ok = not tools.below_floor(tools.args_correct(base))
for label, arm in arms.items():
    tools.print_arm(EX, label, "recorded 0.6B", arm, tool_ok, args_ok)
for label in ("masked", "removed"):
    if tool_ok and args_ok:
        tools.print_diff(EX, label, arms[label], base, "recorded 0.6B")
parsed = sum(tools.parse_pick(r)[0] is not None for r in arms["masked"]["replies"])
print(f"masked replies that parse as a tool call: {parsed} of {len(its)}")
full_mean, full_largest = tools.mean_prompt(tk, free)
gone_sizes = [tk.count_chat(c[1]) for c in removed]
print(f"full prompt, 24 tools, free and masked: {full_mean:,} tokens on average (largest {full_largest:,})")
print(f"removed prompt, six allowed names: {min(gone_sizes):,} to {max(gone_sizes):,} tokens")
print(f"removed prompt, first differing token: {min(starts):,} to {max(starts):,}")
```

Output:

```text
free, tool selection: 0.850 (95% interval 0.700 to 1.000; n = 20; recorded 0.6B; dev, all 20)
free, argument accuracy: 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 0.6B; dev, all 20)
free, wrong picks: 3 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
masked, tool selection: 0.950 (95% interval 0.850 to 1.000; n = 20; recorded 0.6B; dev, all 20)
masked, argument accuracy: 0.600 (95% interval 0.399 to 0.800; n = 20; recorded 0.6B; dev, all 20)
masked, wrong picks: 1 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
removed, tool selection: 0.900 (95% interval 0.750 to 1.000; n = 20; recorded 0.6B; dev, all 20)
removed, argument accuracy: 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 0.6B; dev, all 20)
removed, wrong picks: 0 near-miss, 1 unrelated, 1 with no tool call, 0 naming a tool not in the list.
masked minus baseline, tool selection: no difference this run can detect at n = 20: +0.100 (95% interval 0.000 to 0.250; n = 20 paired; recorded 0.6B; dev, all 20)
masked minus baseline, argument accuracy: no difference this run can detect at n = 20: +0.050 (95% interval 0.000 to 0.150; n = 20 paired; recorded 0.6B; dev, all 20)
removed minus baseline, tool selection: no difference this run can detect at n = 20: +0.050 (95% interval -0.150 to 0.250; n = 20 paired; recorded 0.6B; dev, all 20)
removed minus baseline, argument accuracy: no difference this run can detect at n = 20: +0.050 (95% interval -0.200 to 0.250; n = 20 paired; recorded 0.6B; dev, all 20)
masked replies that parse as a tool call: 20 of 20
full prompt, 24 tools, free and masked: 3,798 tokens on average (largest 3,816)
removed prompt, six allowed names: 1,336 to 1,691 tokens
removed prompt, first differing token: 715 to 870
```

Neither mask nor removal changed the 0.6B's tool selection in a way this run can detect. The free arm gets 0.850 (95% interval 0.700 to 1.000; n = 20; recorded 0.6B; dev, all 20), the masked arm 0.950 (95% interval 0.850 to 1.000; n = 20; recorded 0.6B; dev, all 20), and the removed arm 0.900 (95% interval 0.750 to 1.000; n = 20; recorded 0.6B; dev, all 20).

Argument accuracy is 0.550 (95% interval 0.350 to 0.750; n = 20; recorded 0.6B; dev, all 20), 0.600 (95% interval 0.399 to 0.800; n = 20; recorded 0.6B; dev, all 20) and 0.600 (95% interval 0.400 to 0.800; n = 20; recorded 0.6B; dev, all 20).

Against the free arm, the masked arm's paired differences are no difference this run can detect at n = 20: +0.100 (95% interval 0.000 to 0.250; n = 20 paired; recorded 0.6B; dev, all 20) and no difference this run can detect at n = 20: +0.050 (95% interval 0.000 to 0.150; n = 20 paired; recorded 0.6B; dev, all 20). The removed arm's are no difference this run can detect at n = 20: +0.050 (95% interval -0.150 to 0.250; n = 20 paired; recorded 0.6B; dev, all 20) and no difference this run can detect at n = 20: +0.050 (95% interval -0.200 to 0.250; n = 20 paired; recorded 0.6B; dev, all 20).

Because the grammar also forces every reply to be a tool call, the masked arm can't answer in text. Of its replies, 20 of 20 parse as a tool call.

Masking and removal cost differently, and which one is cheaper depends on whether a later call reuses the prompt's prefix. A mask keeps every listed definition on every call, and it leaves the prefix intact. Here the full prompt is 3,798 tokens on average (largest 3,816). Removal shrinks the prompt to 1,336 to 1,691 tokens, but the prompt changes from the removed tool's place in the list onward. The removed prompt first differs at token 715 to 870, so a saved prefix ends there. [Chapter 9](#what-breaks-a-prefix) prices what that does to a saved prefix.

The team behind the Manus agent reports the same preference in a blog post from July 2025. Its author, Ji, advises against adding or removing tools in the middle of a task, and masks the token logits during decoding instead. The post gives two reasons: changing tool definitions near the front of the context invalidates the KV-cache, and earlier actions can refer to tools that are no longer defined ([Ji, "Context Engineering for AI Agents"](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)). That is one company's experience, with no benchmark behind it. This example doesn't test either reason, since every arm here is a single call, and no earlier call names a tool that the removal dropped.

**Working rule:** To keep a tool from being called now, mask it when earlier turns named it or later turns may need it; remove it only when no turn before or after refers to it. A removal changes every prompt from that tool's place in the list onward, so the saved prefix ends there.

## Tool results in the context {#tool-results-in-the-context}

The other part of a tool call that costs tokens is its result. A result goes into the prompt, and every later call in the conversation carries it. A search that returns full records pays for fields that the next step never reads. Each result goes in as a tool message, and the chat template ([chapter 2](#overhead-from-the-chat-template)) wraps it in `<tool_response>` and `</tool_response>`, the pair [chapter 3](#delimiters-and-untrusted-text) named, for every result in this book.

A journey search is the test case here. Each of the 20 journey searches is generated by the case's world from a label seeded with one dev item's ID, so they are generated journeys, not the dev items themselves. Each result's options carry times, changes and fare classes, and the full result also holds seats, step-free flags and ticket IDs. The 0.6B gets either the full result or a projection that keeps the options' option ID, departure, changes and fare classes, and the journey itself. Then comes a request to book one option. The booking's arguments are scored on the same 20 generated journeys.

Example `project-tool-results` (Python 3.13.16 · bm25s 0.3.18 · jinja2 3.1.6 · numpy 2.6.0 · pytest 9.2.0 · tokenizers 0.23.3), passing in Edition 2027.01.2:

```python
"""A journey search's result, in full or projected to the fields the next step needs (the options' times, changes and
fare classes), then a request to book one option: the 0.6B's book_ticket arguments, on the same 20 dev items."""
from lib import tools                                   # lib first: threads and seeds are fixed before any library loads
from lib.tokens import Tokens

EX, its = "project-tool-results", tools.items()
tk = Tokens("0.6b")
six = tools.tool_list(6)
names = tools.tool_names(6)
gold = [{"item_id": i["item_id"], "tool": "book_ticket", "arguments": tools.journey_scenario(i)["arguments"]}
        for i in its]


def cases(form: str) -> list[tuple]:
    return [(g, tools.journey_messages(tools.journey_scenario(i), six, form), names, None)
            for i, g in zip(its, gold)]


full = tools.run_arm("tools-0-6b", tk, cases("full"))
projected = tools.run_arm("tools-0-6b", tk, cases("projected"))
tool_ok = not tools.below_floor(tools.tool_correct(full))
args_ok = not tools.below_floor(tools.args_correct(full))
tools.print_arm(EX, "full result", "recorded 0.6B", full, tool_ok, args_ok)
tools.print_arm(EX, "projected result", "recorded 0.6B", projected, tool_ok, args_ok)
if tool_ok and args_ok:
    tools.print_diff(EX, "projected", projected, full, "recorded 0.6B")
for form in ("full", "projected"):
    mean, largest = tools.mean_prompt(tk, cases(form))
    print(f"{form} result, mean prompt: {mean:,} tokens (largest {largest:,})")
```

Output:

```text
full result, tool selection: 1.000 (every item the same: 20 of 20; n = 20; recorded 0.6B; dev, all 20)
full result, argument accuracy: 0.400 (95% interval 0.200 to 0.600; n = 20; recorded 0.6B; dev, all 20)
full result, wrong picks: 0 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
projected result, tool selection: 1.000 (every item the same: 20 of 20; n = 20; recorded 0.6B; dev, all 20)
projected result, argument accuracy: 0.400 (95% interval 0.200 to 0.600; n = 20; recorded 0.6B; dev, all 20)
projected result, wrong picks: 0 near-miss, 0 unrelated, 0 with no tool call, 0 naming a tool not in the list.
projected minus baseline, tool selection: no difference this run can detect at n = 20: +0.000 (every item the same: 20 of 20 pairs agree; n = 20 paired; recorded 0.6B; dev, all 20)
projected minus baseline, argument accuracy: no difference this run can detect at n = 20: +0.000 (every item the same: 20 of 20 pairs agree; n = 20 paired; recorded 0.6B; dev, all 20)
full result, mean prompt: 2,695 tokens (largest 2,834)
projected result, mean prompt: 2,210 tokens (largest 2,223)
```

Projection changed the token count and left accuracy where it was. The full form's mean prompt is 2,695 tokens (largest 2,834), and the projected form's is 2,210 tokens (largest 2,223).

Argument accuracy is 0.400 (95% interval 0.200 to 0.600; n = 20; recorded 0.6B; dev, all 20) in the full form and 0.400 (95% interval 0.200 to 0.600; n = 20; recorded 0.6B; dev, all 20) in the projected one. Its paired difference is no difference this run can detect at n = 20: +0.000 (every item the same: 20 of 20 pairs agree; n = 20 paired; recorded 0.6B; dev, all 20).

This is a token result, not an accuracy one. The 0.6B gets the booking's arguments right on a low share of items in either form, and only that model is run. So the run shows what the projection saves, and cannot show whether a larger model would book better from the projected result.

**Working rule:** Project each tool result to the fields the next call reads, and keep the full result only where a later step reads a field the projection drops. Count the projection's tokens on every call that carries the result, since each of them is billed.

## Which tools to offer {#which-tools-to-offer}

We recommend offering each request the tools it needs, chosen before the call from a ranking you can measure, and checking that the list holds the needed tool. The first design failed on exactly that point. The case's six-tool list held the needed tool for 4 of 20 of the items, and v0's own twelve-tool list held it for 9 of 20. The other recommendations follow from the measurements above. Price every list with its template and its directory. Mask a tool that a later call may name, and remove one only when nothing earlier can name it. Project each result to the fields the next step reads.

On the count itself, we don't recommend a number. No count effect was detected between six and 48 tools for the 0.6B, and the 4B was measured at six and 24 only. Before you fix a count, measure your own list at the counts you're considering, on items you haven't tuned on. The right count is a fact about your model and your items, and this chapter's data can't supply it.

### What goes wrong in production {#what-goes-wrong-with-tools}

- A fixed short list leaves out the tool that the request needs. The model then answers with another tool, or with none, and the cause is the list, not the model.
- A list that holds a near-miss partner draws the wrong picks onto it. At 24 and 48 tools most of the 0.6B's few wrong picks were partners, so the partner's description needs as much care as the right tool's.
- Without the IDs in the context, an argument can be right only by a guess. Every arm here carries the directory, and none measures what it adds.
- Removing a tool in the middle of a conversation changes every later prompt from that tool's place onward. Each call after it pays for the change, and [chapter 9](#what-breaks-a-prefix) measures what that does to a saved prefix.
- A full tool result rides along on every later call in the conversation, whether a later step reads it or not.

### Decisions {#tool-decisions}

- Every arm carries the station directory and the tool rule, so argument accuracy is measured on the same prompt.
- At six and twelve tools, each item's list holds its needed tool and leaves out its near-miss partner. At 24 and 48 tools, the case's fixed lists stay.
- The 0.6B's accuracy is reported only where its baseline clears [the 0.3 floor](#where-a-rule-goes) on that measure, which it does on both measures at six tools.
- Retrieval keeps the top five tools by BM25, the smallest k whose recall reaches 0.95 on the dev items, and that k is a dev choice.
- A tool is masked, not removed, when a later call in the conversation might name it.
- Tool results are projected to the fields the next step reads.

What these measurements add up to is one habit. A tool list is part of the prompt, it can leave out the one tool a request needs, and each change to it is paid on every call that follows. Count the list, check that the needed tool is in it, and change it only in ways that the calls after it can carry.
