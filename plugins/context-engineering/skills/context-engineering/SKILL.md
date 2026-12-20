---
name: context-engineering
description: "Use when building, auditing or measuring the context a model reads on each call: its instructions, examples, retrieved passages, tools, conversation history, output format and cache layout, under a token budget. Covers counting each part's tokens, scoring answers in code, deciding whether a change helped with paired items and an interval, and saying no difference when a run cannot detect one. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "Python 3.13.16 and the pinned packages in scripts/requirements.txt; the scripts run offline."
metadata:
  publisher: "Rolling Edition"
  book: "Context Engineering"
  edition: "2026.12.2"
  verified: "2026-12-20"
  examples: "57 of 57 examples pass"
  edition-code: "J8ZP-5G6B"
  source: "https://rollingedition.com/context-engineering"
---

# Context Engineering

This agent skill is *Context Engineering*, Edition 2026.12.2, from Rolling Edition. Examples passed Dec 20, 2026: 57 of 57 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, `references/` holds each chapter, and `references/glossary.md` the terms the book defines, and `scripts/` holds the examples as the edition ran them.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section in `references/` before you act on it, and adapt it to the project in front of you.
- **Check against the book.** Each example in `scripts/` has its expected output beside it (`.out`), at the versions in `scripts/requirements.txt`. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** `references/glossary.md` has each term this book defines, in the book's own sentence, with the section that defines it and the version it's true for: where the task uses one, it means that, and cite its section.
- **Is this copy current?** Call `check_code` with `J8ZP-5G6B` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/context-engineering
- **Credit the book** when you quote it or reuse its code: Context Engineering, Edition 2026.12.2, examples passed Dec 20, 2026. By Rolling Edition, https://rollingedition.com/context-engineering. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

To run an example as the book does, with [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.13.16
uv pip install -r scripts/requirements.txt --index-strategy unsafe-best-match
cd scripts && uv run --no-project python load-the-railway.py
```

These procedures build a model's context part by part, count it, and measure each change. Each step cites the chapter section that teaches it. Where a section found no difference, the step says to measure your own case, not that the choice helps.

## Set the budget before you add parts

Use this before any part goes into a prompt.

1. Take the token count on the tokenizer of the model you will call, not another model's. Count the chat template and its markers as a row of their own, because they cost tokens ([what a token is](references/count-tokens-and-set-a-budget.md#what-a-token-is), [count with the pinned tokenizer](references/count-tokens-and-set-a-budget.md#count-with-the-pinned-tokenizer), [overhead from the chat template](references/count-tokens-and-set-a-budget.md#overhead-from-the-chat-template)).
2. Set the budget for that model, with a reply reserve, and recount when the model changes ([a budget belongs to a model](references/count-tokens-and-set-a-budget.md#a-budget-belongs-to-a-model)).
3. Pack by priority. Keep the instructions and the question whole, and never cut a unit in half ([pack a context to its budget](references/count-tokens-and-set-a-budget.md#pack-a-context-to-its-budget)). Count the gold clauses each budget drops on your items, and measure the packed context against the unpacked one with a paired interval. Packing can cost answers through what it cuts besides the gold clause.

Check: the counted prompt stays under the budget on your longest item, and the budget plus the reply reserve stays under the context window. A budget that was never counted fails as a bad answer, not as an error.

## Build the context from its parts

Use this to lay out a context for a case.

1. Write the case's job in one line: what the assistant must answer, from which sources ([what the assistant must answer](references/build-a-context.md#what-the-assistant-answers)).
2. Assemble the first context by concatenation, with each part labelled, and count what each part costs ([build the first context](references/build-a-context.md#build-the-first-context), [count what each part costs](references/build-a-context.md#count-what-each-part-costs)).
3. Score the answers in code before you count them. Mark each reply as right, a decline, or wrong, and keep a false decline and a false answer apart ([score the answers in code](references/build-a-context.md#score-the-answers), [the two errors measured](references/write-instructions-the-model-follows.md#saying-when-the-tariff-is-silent)).
4. List where your first version breaks, one row per part, with the number that shows it. Fix one break at a time, and measure it before the next ([where the first version breaks](references/build-a-context.md#where-the-first-version-breaks)).

Pitfall: a score without its interval looks like a measured gap when it may be two draws of the same items. Add the interval before you compare two scores ([intervals over items](references/count-tokens-and-set-a-budget.md#intervals-over-items)).

## Write the instructions and measure both errors

1. Write the rules in the form your team maintains. The chapter found no accuracy difference between prose and JSON on its model. Put the decline line where you measured it (the chapter measured it last). Write a tool rule only when the request offers tools ([where a rule goes](references/write-instructions-the-model-follows.md#where-a-rule-goes), [which instruction to keep](references/write-instructions-the-model-follows.md#which-instruction-to-keep)).
2. Test the decline rule on your own unanswerable items and answerable items, with and without the line. Count both errors, each over its own items: declines on answerable items (false declines) and answers on unanswerable items (false answers) ([the decline rule measured](references/write-instructions-the-model-follows.md#saying-when-the-tariff-is-silent)).
3. Count each by form on your model, and measure accuracy where your model clears your floor. A chapter result on one model's replies does not carry to another, so run each on your model before you keep it ([short against long](references/write-instructions-the-model-follows.md#short-against-long), [structure and format sensitivity](references/write-instructions-the-model-follows.md#structure-and-format-sensitivity)).
4. A delimiter shows where retrieved text or a tool result ends, not that it is safe. The chapter tests no defence against instructions planted in that text; read the injection chapter the section links before you rely on one ([delimiters and untrusted text](references/write-instructions-the-model-follows.md#delimiters-and-untrusted-text)).

Pitfall: judging an instruction change by accuracy alone. A change can move one error down and the other up. Read both.

## Choose the examples

1. Start with no examples for a model that answers the task without them. Add shots only when a run on enough items shows a gain ([shots and what they cost](references/choose-the-examples.md#shots-and-what-they-cost), [shots on the larger model](references/choose-the-examples.md#shots-on-the-larger-model), [which shots to keep](references/choose-the-examples.md#which-shots-to-keep)).
2. A value question gets value shots. Include a decline shot only if you want declines ([which shots to keep](references/choose-the-examples.md#which-shots-to-keep)). For a small model, count its replies by form with and without the shots: declines, clause-or-header replies, and the answer's form. Keep the shots only if neither count rises ([what shots do to the small model's replies](references/choose-the-examples.md#what-shots-do-to-the-small-model)).
3. Record the order of the shots with every prompt you report; the chapter ran no order sweep on either model ([order sensitivity](references/choose-the-examples.md#order-sensitivity)). Count wrong replies that repeat a shot's value: the 0.6B did that at one, three and eight shots ([copied values](references/choose-the-examples.md#copied-values)).

Check: the decline count and the form count on the same items, with a no-shot baseline. A rise is a reason to stop, even if accuracy holds.

## Pass the passages

1. Rank the clauses with a lexical score on fixed settings, and sort ties by ID ([rank the clauses with BM25](references/place-retrieved-passages.md#rank-the-clauses)).
2. Take the top k whole passages, each with its header, highest rank first, within the model's passage budget. Five is the book's case, chosen on recall and tokens. Before you change k, measure accuracy on your own items as well as recall: in the chapter the two did not move together ([how many passages fit](references/place-retrieved-passages.md#how-many-passages-fit)).
3. Check where the right passage sits in the prompt, not only whether it was retrieved ([where the right clause sits](references/place-retrieved-passages.md#where-the-right-clause-sits)).
4. For a case with versions, send the current version and check it on items that depend on the amendment. One recorded case shows the risk but gives no rate ([stale and current versions](references/place-retrieved-passages.md#stale-and-current-versions)).

Pitfall: a whole tariff showed no accuracy difference from the top five on this case, so the top five rests on recall and tokens. Trimming saves tokens and no run here shows what it does to answers ([trimming clauses](references/place-retrieved-passages.md#trimming-clauses), [the whole tariff](references/place-retrieved-passages.md#the-whole-tariff), [which passages to send](references/place-retrieved-passages.md#which-passages-to-send)).

## Offer only the tools the request needs

1. Price each tool definition with the template and the directory. Carry the station or identifier directory on every call, or an argument can only be right by guess ([what a tool definition costs](references/offer-only-the-tools-needed.md#what-a-tool-definition-costs)).
2. Choose the tools for each request before the call, from a ranking you can measure. Check that the list holds the needed tool on items you have not tuned on. When the wrong picks are a near-miss partner, look first at the two descriptions ([choosing tools per request](references/offer-only-the-tools-needed.md#choosing-tools-per-request), [near-miss and unrelated tools](references/offer-only-the-tools-needed.md#near-miss-and-unrelated-tools)).
3. Mask a tool a later call might name. Remove one only when nothing earlier can name it, because removing it changes every later prompt ([masking or removing a tool](references/offer-only-the-tools-needed.md#masking-or-removing-a-tool)).
4. Project each tool result to the fields the next step reads ([tool results in the context](references/offer-only-the-tools-needed.md#tool-results-in-the-context)).

Check: the right tool's rate, and the list's count, on your own items. The chapter did not find a count effect across six to 48 tools for its small model, so measure the count you plan to use ([tool choice as the list grows](references/offer-only-the-tools-needed.md#tool-choice-as-the-list-grows), [which tools to offer](references/offer-only-the-tools-needed.md#which-tools-to-offer)).

## Keep the history and memory

1. Keep each fact that can change in a field that code overwrites at each change, and send those fields with the question. Do not rely on a running summary for a fact that can change after the summary is written ([facts that change later](references/keep-conversations-and-memory-useful.md#facts-that-change-later), [which history to keep](references/keep-conversations-and-memory-useful.md#which-history-to-keep)).
2. Compare each answer with the last change in the transcript. A full transcript can bury a late change ([how the policies compare](references/keep-conversations-and-memory-useful.md#how-the-policies-compare), [summaries lose facts](references/keep-conversations-and-memory-useful.md#summaries-lose-facts)).
3. Measure recall of early facts at each history length you run, not only the length in the chapter ([recall against history length](references/keep-conversations-and-memory-useful.md#recall-against-history-length)).
4. For memory, store one value per key where you can. A store that keeps history needs a rule that picks the current statement. Break ranking ties toward the more recent statement ([what memory keeps](references/keep-conversations-and-memory-useful.md#what-memory-keeps)).
5. Check consent when a personal field is written and again when it is read ([consent for stored personal data](references/keep-conversations-and-memory-useful.md#consent-for-stored-personal-data)). Stored text can carry instructions back into a later prompt, and this chapter measured no defence against that.

Pitfall: the chapter measured the model reading a correct state, not a tracker keeping one. Measure your tracker on your own conversations before you rely on the field ([the policy comparison's caveat](references/keep-conversations-and-memory-useful.md#how-the-policies-compare)).

## Ask for the output format

1. For a reply a program reads, use grammar-constrained JSON with the schema in the prompt. Count invalid replies and cut-off replies as separate lines ([four output formats](references/ask-for-structured-output.md#four-output-formats), [form against accuracy](references/ask-for-structured-output.md#form-against-accuracy)).
2. For a reply a person reads, use one line of free text ([which format to ask for](references/ask-for-structured-output.md#which-format-to-ask-for)).
3. When the model reasons in unconstrained JSON, put the reasoning field first, and check every reply's form before you use its answer ([reasoning before the answer](references/ask-for-structured-output.md#reasoning-before-the-answer)).
4. Count the schema's tokens. Retry a reply once, and only for a form error the check names; record a still-invalid reply as invalid, and keep the first failure in the log. Count a retry as a repair of form, not of accuracy ([what the schema costs](references/ask-for-structured-output.md#what-the-schema-costs), [retry and what it adds](references/ask-for-structured-output.md#retry-and-what-it-adds)).

Check: a reply that parses can still hold a wrong value. Score the parsed value after the same normalising the gold answer gets; exact match can mark a right value wrong. Measure accuracy on your own items before you choose a format for it.

## Lay out the cache

1. Put every part that stays the same before every part that changes: the instruction, the examples, the directory first, then the tool list (if it changes per request, everything after it is evaluated again), the passages, the state and the question ([what a prefix cache reuses](references/order-context-for-the-cache.md#what-a-prefix-cache-reuses), [which layout to use](references/order-context-for-the-cache.md#which-layout-to-use), [how layouts differ](references/order-context-for-the-cache.md#how-layouts-differ)).
2. Keep a per-call value, such as a timestamp or an identifier, out of the prefix. Keep the tool list in one fixed order, and count any change to it as a change to the cache ([what breaks a prefix](references/order-context-for-the-cache.md#what-breaks-a-prefix)).
3. Count the reused share in tokens on your runtime, and check the count against its log, because a usage field may count every prompt token as read ([how layouts differ](references/order-context-for-the-cache.md#how-layouts-differ)).
4. Price the write charge against the reused share, with your vendor's minimum and lifetime on the date you measure. A layout whose reuse does not repay the write costs more than no cache ([vendors' rules, dated](references/order-context-for-the-cache.md#vendors-rules-dated), [reuse across a day](references/order-context-for-the-cache.md#reuse-across-a-day)).
5. Count the changed answers with the cache off and on at your runtime pins. Zero on a few items rules out nothing beyond them ([does the cache change answers](references/order-context-for-the-cache.md#does-the-cache-change-answers)).

Pitfall: a long gap between calls ends the reuse, however similar the prompts are, so record the gaps with the shares ([reuse across a day](references/order-context-for-the-cache.md#reuse-across-a-day)).

## Measure a change

Use this for every change to a part, whichever part it is.

1. Run the old and the changed context on the same items. Pair the answers item by item ([intervals over items](references/count-tokens-and-set-a-budget.md#intervals-over-items)).
2. Compute the mean of the paired difference, with a bootstrap interval over the items: 2,000 draws, the middle 95 of the rates. Use the same draws for both systems ([intervals over items](references/count-tokens-and-set-a-budget.md#intervals-over-items)).
3. If the interval covers zero, print "no difference this run can detect at n = N", and say no more. Do not write that the change helps ([intervals over items](references/count-tokens-and-set-a-budget.md#intervals-over-items)).
4. Name a measured null as a choice made on cost, where accuracy showed no difference at your n, and name it in the decision ([what to keep from the book](references/optimise-the-prompt-with-dspy.md#what-to-keep-from-the-book)).

Pitfall: a run of 20 items cannot show a small rise. A small-model form count needs more items before you decide on a close result.

## Hold the spec and its gate

1. Write the metric before the optimiser, and check it on answers you have judged by hand. An optimiser raises the metric wherever the metric is wrong ([the task as a DSPy program](references/optimise-the-prompt-with-dspy.md#the-task-as-a-dspy-program)).
2. Keep the context as one versioned spec file, with each choice and the chapter that measured it. Change a value only as a new version, with a note of what moved ([the final context spec](references/optimise-the-prompt-with-dspy.md#the-final-context-spec)).
3. Before you accept a change, run the old and the new spec on the same dev items and apply the gate: reject a change only when the whole paired interval lies below zero ([a gate for the spec](references/optimise-the-prompt-with-dspy.md#a-gate-for-the-spec)).
4. Read held-out items once for one claim, and log the read. Draw fresh held-out items for any later claim. A search over dev finds what dev can show. If a dev lead reverses on held-out, report the held-out result as the result ([dev gain and held-out](references/optimise-the-prompt-with-dspy.md#dev-gain-and-held-out)).
5. For a DSPy program, set the adapter in the program and print its parse count with its accuracy. An upgrade can change the adapter's form and tokens, so recount after any upgrade ([the task as a DSPy program](references/optimise-the-prompt-with-dspy.md#the-task-as-a-dspy-program), [adapters and library updates](references/optimise-the-prompt-with-dspy.md#adapters-and-library-updates)).

Check: the gate reads dev only. A dev gain is a claim on the items it was made on. On its one held-out read the book's spec scored below the hand-tuned program, and dev showed no gap: dev cannot stand in for held-out ([dev gain and held-out](references/optimise-the-prompt-with-dspy.md#dev-gain-and-held-out), [the final context spec](references/optimise-the-prompt-with-dspy.md#the-final-context-spec)).

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

When they do, read `references/tutor.md` first and follow it: how to teach the book a question at a time, then every chapter's sections with their examples and terms.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from the chapter in `references/`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Context Engineering*, Edition 2026.12.2, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, `canonical` in its front matter, and keep each section's link, https://rollingedition.com/context-engineering/s/ followed by the ID in its heading's `{#…}`. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
