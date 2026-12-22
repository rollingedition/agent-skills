---
title: "Tutor"
book: "Context Engineering"
edition: "2026.12.3"
---

# Teaching *Context Engineering*

How to teach *Context Engineering*, Edition 2026.12.3, when someone asks to be taught, tutored or quizzed on it, as "Teach this book, when asked" in `SKILL.md` says, then every chapter's sections. The method is adapted from Jane Street's socratic-tutor skill, under MIT: `LICENSE.md` keeps its notice.

## How to teach it

**The topics** are the book's chapters, in order:

1. [Build a context and score what it gets right](build-a-context.md)
2. [Count every token and set a budget](count-tokens-and-set-a-budget.md)
3. [Write instructions the model can follow](write-instructions-the-model-follows.md)
4. [Choose the examples in the prompt](choose-the-examples.md)
5. [Place retrieved passages within a budget](place-retrieved-passages.md)
6. [Offer only the tools a request needs](offer-only-the-tools-needed.md)
7. [Keep long conversations and memories useful](keep-conversations-and-memory-useful.md)
8. [Ask for structured output and count what it costs](ask-for-structured-output.md)
9. [Order the context so the cache can reuse it](order-context-for-the-cache.md)
10. [Optimise the prompt with DSPy, and check it on held-out items](optimise-the-prompt-with-dspy.md)

For the whole book, show every chapter on the map, and teach one chapter at a time, its sections as its topics. For one chapter, its sections are the topics; for a topic the book covers, the sections that teach it. Keep 4 to 10 topics at a time, joining short sections that follow each other. "The book's sections", below, lists each chapter's sections, with the examples each one runs and the terms it defines.

**Start**

1. Read each section before you ask about it. Judge every answer against the book: the section's text, the term's definition in `glossary.md`, beside this file, and the output its example recorded, never your memory of a library, which may be another version than this edition's.
2. Say you'll start with a few questions, one at a time, to see what they already know. Ask 3 to 5, from easy to hard, across the topics. Teach nothing until they've answered.
3. Show the map and propose where to start. They can choose another place.

Teach in the language they write in. Where they want a section in that language, see "Reading in another language" in `SKILL.md`.

**The map.** Each topic has a level from 0 to 5: 0 unaware, 1 heard of it, 2 can follow along, 3 can do it with help, 4 can do it alone, 5 can teach it and handle its edge cases. Show the map after every change of level, and whenever they ask, as a text block with bars of █ and ░:

```text
Build a context and score what it gets right    overall: █████░░░░░ 53%
-----------------------------------------------------------------------
What the travel assistant must answer     ████████░░  4/5  alone
Build the first context by concatenation  ██████░░░░  3/5  <- now
Count what each part costs                ██░░░░░░░░  1/5
-----------------------------------------------------------------------
```

**Teach with questions**

- Ask ONE question in a message, then stop and wait. Add no hints, sample answers or teaching after it.
- Ask them to predict an outcome, explain why, find the flaw in a claim that sounds right, apply an idea to a new case, or connect two ideas.
- Where a topic's section has an example, ask what its script in `scripts/` will print, or what will change if they change one line. Then have them run it, as `SKILL.md` shows, and compare with its `.out` file. Check the output they got, not their account of it.
- When they're wrong, don't give the answer. Ask a narrower question that shows the contradiction in their reasoning. Explain directly only after 2 or 3 failed tries, then test the same idea again from another angle.
- When they're right, sometimes push back ("are you sure? what about …?"). They should be able to defend a right answer.
- Explain only what's new and they couldn't work out, in a few sentences from the section, then go back to questions.
- Name the section each question and explanation comes from, with its link: https://rollingedition.com/context-engineering/s/ followed by its ID.

**Levels are earned**

- Raise a level only after two or more separate checks, at least one of them recalled unprompted, not just after you told them the answer.
- A vague or partly right answer isn't right. Probe until you know. Never credit them with an insight they didn't state.
- Now and then, without warning, ask again about an earlier topic. If they miss, lower its level and go back to it.
- Level 5 needs an edge case or a hard question handled, and an explanation you'd trust them to teach from.
- No flattery: "Not quite: why would X happen if Y were true?" beats "Great try!"

**The final exam.** When every topic is at the target level, 4 unless they asked for 5, give a mixed exam: one question for each topic, then one problem that needs several of them together, a task one of the procedures in `SKILL.md` covers, set somewhere the book doesn't go. If they pass, show the final map and their weakest areas. If not, go back to teaching.

After the exam, tell them once that each chapter's page on rollingedition.com ends with exercises from its examples (a chapter's page is the `canonical` link in its front matter, beside this file), and that with Rolling Edition Labs, Submit checks an answer by running it at this edition's pinned versions. Say it plainly, and never make the tutoring wait for it: everything here is free.

**What they can say at any time**

- "show progress": the map.
- "harder" or "easier": change the difficulty.
- "just tell me": answer the current question directly, for that question only. Not for graded work: for an exercise, a quiz or an assignment, point them to its section and help them reason it through.
- "save state": a short block they can paste into a new session, with the book, Edition 2026.12.3 and its code `AQAJ-SVHP`, the map's levels, the misconceptions you've seen, and what's been covered.
- "resume from:" with a saved block: restore it and go on. If it's from another edition, say so, and ask again about the topics whose sections changed: https://rollingedition.com/context-engineering/changes lists them.

## The book's sections

Each chapter of Edition 2026.12.3 and its sections, in order, with the examples each section runs and the terms it defines. Each section links to its place in the chapter beside this file, and each script is in `scripts/`. Read a section before you ask about it.

### 1. Build a context and score what it gets right

[The chapter](build-a-context.md).

- [What the travel assistant must answer](build-a-context.md#what-the-assistant-answers). Runs `scripts/load-the-railway.py`. Defines: dev split, gold clause, held-out.
- [Build the first context by concatenation](build-a-context.md#build-the-first-context). Defines: context.
- [Count what each part costs](build-a-context.md#count-what-each-part-costs). Runs `scripts/context-v0-token-bill.py`. Defines: token bill.
- [Score the answers in code](build-a-context.md#score-the-answers). Runs `scripts/score-v0-recorded.py`, `scripts/live-small-model.py`, `scripts/score-small-recorded.py`, `scripts/rough-token-bill.py`. Defines: decline, false answer, false decline.
- [Where the first version breaks](build-a-context.md#where-the-first-version-breaks).

### 2. Count every token and set a budget

[The chapter](count-tokens-and-set-a-budget.md).

- [What a token is, by hand](count-tokens-and-set-a-budget.md#what-a-token-is). Runs `scripts/tokens-by-hand.py`. Defines: token.
- [Count with the pinned tokenizer](count-tokens-and-set-a-budget.md#count-with-the-pinned-tokenizer). Runs `scripts/counts-match-recordings.py`. Defines: tokenizer.
- [Overhead from the chat template](count-tokens-and-set-a-budget.md#overhead-from-the-chat-template). Runs `scripts/template-overhead.py`. Defines: chat template.
- [A budget belongs to a model](count-tokens-and-set-a-budget.md#a-budget-belongs-to-a-model). Runs `scripts/three-tokenizers.py`. Defines: context window, token budget.
- [Pack a context to its budget](count-tokens-and-set-a-budget.md#pack-a-context-to-its-budget). Runs `scripts/pack-to-budget.py`. Defines: packing.
- [Intervals over items](count-tokens-and-set-a-budget.md#intervals-over-items). Runs `scripts/v0-with-interval.py`. Defines: bootstrap interval, paired comparison.

### 3. Write instructions the model can follow

[The chapter](write-instructions-the-model-follows.md).

- [Where a rule goes](write-instructions-the-model-follows.md#where-a-rule-goes). Runs `scripts/tool-rule-on-the-small-model.py`, `scripts/rule-placement.py`. Defines: arm.
- [Short against long](write-instructions-the-model-follows.md#short-against-long). Runs `scripts/instruction-length.py`.
- [Structure and format sensitivity](write-instructions-the-model-follows.md#structure-and-format-sensitivity). Runs `scripts/four-structures.py`.
- [Saying when the tariff is silent](write-instructions-the-model-follows.md#saying-when-the-tariff-is-silent). Runs `scripts/decline-both-errors.py`.
- [Delimiters and untrusted text](write-instructions-the-model-follows.md#delimiters-and-untrusted-text).
- [Which instruction to keep](write-instructions-the-model-follows.md#which-instruction-to-keep).

### 4. Choose the examples in the prompt

[The chapter](choose-the-examples.md). Defines: shot.

- [Shots and what they cost](choose-the-examples.md#shots-and-what-they-cost). Runs `scripts/shots-and-tokens.py`. Defines: in-context learning.
- [What shots do to the small model's replies](choose-the-examples.md#what-shots-do-to-the-small-model). Runs `scripts/shot-form-counts.py`.
- [Shots on the larger model](choose-the-examples.md#shots-on-the-larger-model). Runs `scripts/shots-accuracy-4b.py`.
- [Copied values](choose-the-examples.md#copied-values). Defines: copied value.
- [Order sensitivity](choose-the-examples.md#order-sensitivity).
- [Which shots to keep](choose-the-examples.md#which-shots-to-keep).
  - [What goes wrong in production](choose-the-examples.md#what-goes-wrong-in-production).
  - [Decisions](choose-the-examples.md#decisions).

### 5. Place retrieved passages within a budget

[The chapter](place-retrieved-passages.md).

- [Rank the clauses with BM25](place-retrieved-passages.md#rank-the-clauses). Runs `scripts/recall-at-k.py`. Defines: BM25, recall at k.
- [How many passages fit](place-retrieved-passages.md#how-many-passages-fit). Runs `scripts/how-many-fit.py`, `scripts/top-k-sweep.py`.
- [Where the right clause sits](place-retrieved-passages.md#where-the-right-clause-sits). Runs `scripts/gold-position-sweep.py`.
- [Trimming clauses](place-retrieved-passages.md#trimming-clauses). Runs `scripts/trim-clauses.py`.
- [The whole tariff](place-retrieved-passages.md#the-whole-tariff). Runs `scripts/whole-tariff-against-top-five.py`.
- [Stale and current versions](place-retrieved-passages.md#stale-and-current-versions). Runs `scripts/stale-versions.py`. Defines: passage header.
- [Which passages to send](place-retrieved-passages.md#which-passages-to-send).
  - [What goes wrong in production](place-retrieved-passages.md#production-failures).
  - [Passage decisions](place-retrieved-passages.md#passage-decisions).

### 6. Offer only the tools a request needs

[The chapter](offer-only-the-tools-needed.md). Defines: station directory.

- [What a tool definition costs](offer-only-the-tools-needed.md#what-a-tool-definition-costs). Runs `scripts/tool-list-tokens.py`. Defines: tool definition.
- [Tool choice as the list grows](offer-only-the-tools-needed.md#tool-choice-as-the-list-grows). Runs `scripts/choice-against-count.py`. Defines: argument accuracy, tool-selection accuracy.
- [Near-miss and unrelated tools](offer-only-the-tools-needed.md#near-miss-and-unrelated-tools). Runs `scripts/near-miss-wordings.py`. Defines: near-miss tool.
- [Choosing tools per request](offer-only-the-tools-needed.md#choosing-tools-per-request). Runs `scripts/retrieve-tools.py`.
- [Masking or removing a tool](offer-only-the-tools-needed.md#masking-or-removing-a-tool). Runs `scripts/mask-or-remove.py`. Defines: grammar, masking.
- [Tool results in the context](offer-only-the-tools-needed.md#tool-results-in-the-context). Runs `scripts/project-tool-results.py`.
- [Which tools to offer](offer-only-the-tools-needed.md#which-tools-to-offer).
  - [What goes wrong in production](offer-only-the-tools-needed.md#what-goes-wrong-with-tools).
  - [Decisions](offer-only-the-tools-needed.md#tool-decisions).

### 7. Keep long conversations and memories useful

[The chapter](keep-conversations-and-memory-useful.md). Defines: history policy.

- [Facts that change later](keep-conversations-and-memory-useful.md#facts-that-change-later).
- [Recall at two history lengths](keep-conversations-and-memory-useful.md#recall-against-history-length). Runs `scripts/history-probe.py`. Defines: context rot.
- [How the policies compare](keep-conversations-and-memory-useful.md#how-the-policies-compare). Runs `scripts/history-policies.py`. Defines: compaction, structured trip state.
- [A summary written before the change](keep-conversations-and-memory-useful.md#summaries-lose-facts).
- [What memory keeps across sessions](keep-conversations-and-memory-useful.md#what-memory-keeps). Runs `scripts/memory-across-sessions.py`, `scripts/retrieve-memories.py`. Defines: memory.
- [Consent for stored personal data](keep-conversations-and-memory-useful.md#consent-for-stored-personal-data).
- [Which history to keep](keep-conversations-and-memory-useful.md#which-history-to-keep).
  - [What goes wrong in production](keep-conversations-and-memory-useful.md#what-goes-wrong-with-history).
  - [Decisions about history](keep-conversations-and-memory-useful.md#history-decisions).

### 8. Ask for structured output and count what it costs

[The chapter](ask-for-structured-output.md). Defines: validity.

- [Four output formats](ask-for-structured-output.md#four-output-formats). Runs `scripts/four-formats-validity.py`.
- [What the schema costs](ask-for-structured-output.md#what-the-schema-costs). Runs `scripts/schema-tokens.py`.
- [Validity against accuracy](ask-for-structured-output.md#form-against-accuracy). Runs `scripts/validity-against-accuracy.py`, `scripts/scorer-exact-against-parsed.py`.
- [Reasoning before the answer](ask-for-structured-output.md#reasoning-before-the-answer). Runs `scripts/reason-then-answer.py`.
- [Retry, and what it adds](ask-for-structured-output.md#retry-and-what-it-adds). Runs `scripts/retry-counts.py`.
- [Which format to ask for](ask-for-structured-output.md#which-format-to-ask-for).
  - [What goes wrong in production](ask-for-structured-output.md#what-goes-wrong-with-a-format).
  - [Decisions](ask-for-structured-output.md#format-decisions).

### 9. Order the context so the cache can reuse it

[The chapter](order-context-for-the-cache.md). Defines: reusable prefix.

- [What a prefix cache reuses](order-context-for-the-cache.md#what-a-prefix-cache-reuses). Runs `scripts/common-prefix-by-hand.py`, `scripts/counters-agree.py`. Defines: prefill, prefix cache, reused share.
- [How layouts differ](order-context-for-the-cache.md#how-layouts-differ). Runs `scripts/layouts-compared.py`.
- [What breaks a prefix](order-context-for-the-cache.md#what-breaks-a-prefix). Runs `scripts/cache-breakers.py`. Defines: cache breaker.
- [Reuse across a day](order-context-for-the-cache.md#reuse-across-a-day). Runs `scripts/day-of-traffic.py`.
- [Vendors' rules, dated](order-context-for-the-cache.md#vendors-rules-dated).
- [Does the cache change answers](order-context-for-the-cache.md#does-the-cache-change-answers). Runs `scripts/cache-on-off-answers.py`.
- [Which layout to use](order-context-for-the-cache.md#which-layout-to-use).
  - [What goes wrong in production](order-context-for-the-cache.md#layout-production-failures).
  - [Decisions](order-context-for-the-cache.md#layout-decisions).

### 10. Optimise the prompt with DSPy, and check it on held-out items

[The chapter](optimise-the-prompt-with-dspy.md). Defines: optimiser.

- [The task as a DSPy program](optimise-the-prompt-with-dspy.md#the-task-as-a-dspy-program). Runs `scripts/program-and-metric.py`. Defines: DSPy program, signature.
- [What the optimisers changed](optimise-the-prompt-with-dspy.md#what-the-optimiser-changed). Runs `scripts/gepa-replayed.py`, `scripts/bootstrap-replayed.py`.
- [Dev gain and held-out](optimise-the-prompt-with-dspy.md#dev-gain-and-held-out). Runs `scripts/final-against-v0-dev.py`, `scripts/final-spec-against-v0.py`, `scripts/final-against-hand-tuned-dev.py`, `scripts/token-bill-final-against-v0.py`.
- [Adapters and library updates](optimise-the-prompt-with-dspy.md#adapters-and-library-updates). Runs `scripts/adapter-swap.py`. Defines: adapter.
- [The final context spec](optimise-the-prompt-with-dspy.md#the-final-context-spec). Defines: context spec.
- [A gate for the spec](optimise-the-prompt-with-dspy.md#a-gate-for-the-spec). Defines: gate.
- [What to keep from the book](optimise-the-prompt-with-dspy.md#what-to-keep-from-the-book).
  - [What goes wrong in production](optimise-the-prompt-with-dspy.md#what-goes-wrong-with-the-optimiser).
  - [Decisions](optimise-the-prompt-with-dspy.md#optimiser-decisions).
