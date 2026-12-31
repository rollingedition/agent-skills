---
title: "Glossary"
book: "Context Engineering"
edition: "2026.12.4"
canonical: "https://rollingedition.com/context-engineering/glossary"
---

# Glossary of *Context Engineering*

The 47 terms this book defines, as Edition 2026.12.4 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/context-engineering/glossary

## adapter

An adapter sits between a DSPy signature and the model.

- Part of: DSPy program
- Implemented by: dspy 3.5.1
- Defined in: [Adapters and library updates](optimise-the-prompt-with-dspy.md#adapters-and-library-updates)
- Address: https://rollingedition.com/concepts/prompt-engineering/adapter

## argument accuracy

Argument accuracy counts an item only when the right tool is named and its argument set matches the gold exactly, a stricter test than chapter 1's scorer.

- Contrasts with: tool-selection accuracy
- Defined in: [Tool choice as the list grows](offer-only-the-tools-needed.md#tool-choice-as-the-list-grows)
- Address: https://rollingedition.com/concepts/prompt-engineering/argument-accuracy

## arm

An arm is one version of the prompt in a comparison, run on the same items as the others.

- Close to: https://rollingedition.com/concepts/experimentation/arm
- Defined in: [Where a rule goes](write-instructions-the-model-follows.md#where-a-rule-goes)
- Address: https://rollingedition.com/concepts/prompt-engineering/arm

## BM25

BM25 scores each clause by the words it shares with the question, giving rarer words more weight and long clauses less.

- The same as: https://rollingedition.com/concepts/retrieval-augmented-generation/bm25
- The same as: https://rollingedition.com/concepts/search-and-recommendation/bm25
- Comes before: recall at k
- Implemented by: bm25s 0.3.17
- Defined in: [Rank the clauses with BM25](place-retrieved-passages.md#rank-the-clauses)
- Address: https://rollingedition.com/concepts/prompt-engineering/bm25

## bootstrap interval

A bootstrap interval estimates the margin of a rate from the items you have.

- Close to: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval
- Close to: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Comes before: paired comparison
- Defined in: [Intervals over items](count-tokens-and-set-a-budget.md#intervals-over-items)
- Address: https://rollingedition.com/concepts/prompt-engineering/bootstrap-interval

## cache breaker

A cache breaker is an edit that changes a prompt at a point before the parts that should be reused, so the reuse stops at that point.

- Contrasts with: reusable prefix
- Defined in: [What breaks a prefix](order-context-for-the-cache.md#what-breaks-a-prefix)
- Address: https://rollingedition.com/concepts/prompt-engineering/cache-breaker

## chat template

The chat template is the layout that a tuned model learned, with special tokens around each message, and its tokens count against the budget like any word of the text.

- The same as: https://rollingedition.com/concepts/large-language-models/chat-template
- Comes before: context
- Comes before: token budget
- Defined in: [Overhead from the chat template](count-tokens-and-set-a-budget.md#overhead-from-the-chat-template)
- Address: https://rollingedition.com/concepts/prompt-engineering/chat-template

## compaction

A summary is a form of compaction, which replaces older turns with a shorter record of them.

- Close to: https://rollingedition.com/concepts/ai-agents/local-compaction
- A kind of: history policy
- Defined in: [How the policies compare](keep-conversations-and-memory-useful.md#how-the-policies-compare)
- Address: https://rollingedition.com/concepts/prompt-engineering/compaction

## context

A context is everything that the model reads on one call, from the system message to the question, rendered through its chat template.

- Close to: https://rollingedition.com/concepts/natural-language-processing/context
- Contrasts with: https://rollingedition.com/concepts/retrieval-augmented-generation/context
- Comes before: context rot
- Comes before: context spec
- Defined in: [Build the first context by concatenation](build-a-context.md#build-the-first-context)
- Address: https://rollingedition.com/concepts/prompt-engineering/context

## context rot

Context rot is the fall in a model's accuracy as its input grows, on a task it otherwise does.

- Defined in: [Recall at two history lengths](keep-conversations-and-memory-useful.md#recall-against-history-length)
- Address: https://rollingedition.com/concepts/prompt-engineering/context-rot

## context spec

A context spec is one versioned file that says which parts go into a prompt, at what budget and in what order.

- Defined in: [The final context spec](optimise-the-prompt-with-dspy.md#the-final-context-spec)
- Address: https://rollingedition.com/concepts/prompt-engineering/context-spec

## context window

the context window is the most tokens a model can hold at once, prompt and answer together.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/context-window
- Defined in: [A budget belongs to a model](count-tokens-and-set-a-budget.md#a-budget-belongs-to-a-model)
- Address: https://rollingedition.com/concepts/prompt-engineering/context-window

## copied value

A copied value is a reply that is wrong, is not a decline, and gives the same value as one of the arm's shots.

- Measured from: shot
- Defined in: [Copied values](choose-the-examples.md#copied-values)
- Address: https://rollingedition.com/concepts/prompt-engineering/copied-value

## decline

A decline is the fixed reply NOT IN TARIFF, and it is an answer like any other.

- Close to: https://rollingedition.com/concepts/ai-agents/decline
- Close to: https://rollingedition.com/concepts/llm-evaluation/decline-phrase
- Comes before: false answer
- Comes before: copied value
- Defined in: [Score the answers in code](build-a-context.md#score-the-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/decline

## dev split

Dev items are the ones a builder may read while choosing a context.

- Contrasts with: held-out
- Close to: https://rollingedition.com/concepts/model-evaluation/dev-split
- Close to: https://rollingedition.com/concepts/artificial-intelligence/validation-split
- Close to: https://rollingedition.com/concepts/llm-evaluation/dev
- Defined in: [What the travel assistant must answer](build-a-context.md#what-the-assistant-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/dev-split

## DSPy program

DSPy describes a language model pipeline as a program whose calls to a model go through declared modules, and whose parameters a compiler can change to raise a metric

- Implemented by: dspy 3.5.1
- Defined in: [The task as a DSPy program](optimise-the-prompt-with-dspy.md#the-task-as-a-dspy-program)
- Address: https://rollingedition.com/concepts/prompt-engineering/dspy-program

## false answer

A false answer is any reply but the decline on an item the tariff doesn't answer.

- The same as: https://rollingedition.com/concepts/llm-evaluation/false-answer
- Contrasts with: false decline
- Defined in: [Score the answers in code](build-a-context.md#score-the-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/false-answer

## false decline

A false decline is NOT IN TARIFF on an item the tariff does answer.

- A kind of: decline
- The same as: https://rollingedition.com/concepts/llm-evaluation/false-refusal
- Defined in: [Score the answers in code](build-a-context.md#score-the-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/false-decline

## gate

A gate is a rule that stops a change from merging.

- The same as: https://rollingedition.com/concepts/llm-evaluation/gate
- The same as: https://rollingedition.com/concepts/document-parsing/gate
- Close to: https://rollingedition.com/concepts/data-governance/gate
- Measured from: paired comparison
- Kinds: https://rollingedition.com/concepts/llm-observability/regression-gate
- Defined in: [A gate for the spec](optimise-the-prompt-with-dspy.md#a-gate-for-the-spec)
- Address: https://rollingedition.com/concepts/prompt-engineering/gate

## gold clause

An item's gold clauses are the clauses that its answer rests on.

- Comes before: recall at k
- Defined in: [What the travel assistant must answer](build-a-context.md#what-the-assistant-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/gold-clause

## grammar

A grammar is a set of rules that the decoder follows, and it allows only the tokens that keep the reply inside the rules.

- The same as: https://rollingedition.com/concepts/document-parsing/grammar
- Comes before: masking
- Comes before: https://rollingedition.com/concepts/document-parsing/constrained-decoding
- Defined in: [Masking or removing a tool](offer-only-the-tools-needed.md#masking-or-removing-a-tool)
- Address: https://rollingedition.com/concepts/prompt-engineering/grammar

## held-out

Held-out items are kept out of every choice and read once, to report a result.

- The same as: https://rollingedition.com/concepts/llm-evaluation/held-out
- The same as: https://rollingedition.com/concepts/model-evaluation/held-out-set
- The same as: https://rollingedition.com/concepts/document-parsing/held-out-set
- Defined in: [What the travel assistant must answer](build-a-context.md#what-the-assistant-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/held-out

## history policy

history policies, which are rules for what each prompt sends of the conversation so far

- Part of: context spec
- Defined in: [Keep long conversations and memories useful](keep-conversations-and-memory-useful.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/history-policy

## in-context learning

the model using examples in its prompt, with no training on them and no change to its weights.

- Close to: https://rollingedition.com/concepts/supervised-learning/in-context-learning
- Defined in: [Shots and what they cost](choose-the-examples.md#shots-and-what-they-cost)
- Address: https://rollingedition.com/concepts/prompt-engineering/in-context-learning

## masking

Masking leaves the tools in the prompt and restricts what the reply may name.

- Also: mask
- A kind of: https://rollingedition.com/concepts/document-parsing/constrained-decoding
- Defined in: [Masking or removing a tool](offer-only-the-tools-needed.md#masking-or-removing-a-tool)
- Address: https://rollingedition.com/concepts/prompt-engineering/mask

## memory

Memory is what outlives a conversation: facts that a traveller stated in one session and that the assistant should read in the next.

- Contrasts with: https://rollingedition.com/concepts/ai-agents/notes
- Defined in: [What memory keeps across sessions](keep-conversations-and-memory-useful.md#what-memory-keeps)
- Address: https://rollingedition.com/concepts/prompt-engineering/memory

## near-miss tool

A near-miss tool is the partner of the right tool: one of eleven pairs we wrote down by hand because the two tools read alike, and a near-miss pick is a pick of that partner.

- Also: near-miss, near-miss partner
- A kind of: https://rollingedition.com/concepts/ai-agents/tool
- Defined in: [Near-miss and unrelated tools](offer-only-the-tools-needed.md#near-miss-and-unrelated-tools)
- Address: https://rollingedition.com/concepts/prompt-engineering/near-miss

## optimiser

An optimiser needs a metric and some items. It searches for a better instruction or better examples, and it reports a gain on the items it searched.

- Implemented by: dspy 3.5.1
- Defined in: [Optimise the prompt with DSPy, and check it on held-out items](optimise-the-prompt-with-dspy.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/optimiser

## packing

Packing fills a budget by priority. The most important parts go in first, a part that would take the prompt over the budget is dropped whole, and no part is cut in half.

- Defined in: [Pack a context to its budget](count-tokens-and-set-a-budget.md#pack-a-context-to-its-budget)
- Address: https://rollingedition.com/concepts/prompt-engineering/packing

## paired comparison

A paired comparison subtracts, item by item, the baseline's verdict from the variant's.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Close to: https://rollingedition.com/concepts/model-evaluation/paired-comparison
- Close to: https://rollingedition.com/concepts/llm-observability/paired-comparison
- Defined in: [Intervals over items](count-tokens-and-set-a-budget.md#intervals-over-items)
- Address: https://rollingedition.com/concepts/prompt-engineering/paired-comparison

## passage header

Each passage carries a passage header, the line [ID, version, in force from date], which chapter 1 showed.

- Part of: context
- Defined in: [Stale and current versions](place-retrieved-passages.md#stale-and-current-versions)
- Address: https://rollingedition.com/concepts/prompt-engineering/passage-header

## prefill

The work skipped is prefill, the processing of a prompt before the first new token.

- The same as: https://rollingedition.com/concepts/llm-observability/prefill
- Comes before: prefix cache
- Defined in: [What a prefix cache reuses](order-context-for-the-cache.md#what-a-prefix-cache-reuses)
- Address: https://rollingedition.com/concepts/prompt-engineering/prefill

## prefix cache

A prefix cache keeps the work that a model did on a prompt's start, so a later call whose prompt begins the same way can skip that work.

- Defined in: [What a prefix cache reuses](order-context-for-the-cache.md#what-a-prefix-cache-reuses)
- Address: https://rollingedition.com/concepts/prompt-engineering/prefix-cache

## recall at k

Recall at k is the share of an item's gold clauses that are in the top k, averaged over items

- The same as: https://rollingedition.com/concepts/search-and-recommendation/recall-at-k
- Defined in: [Rank the clauses with BM25](place-retrieved-passages.md#rank-the-clauses)
- Address: https://rollingedition.com/concepts/prompt-engineering/recall-at-k

## reusable prefix

Two prompts share a reusable prefix up to their first differing token

- Comes before: prefix cache
- Defined in: [Order the context so the cache can reuse it](order-context-for-the-cache.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/reusable-prefix

## reused share

The book calls the reused tokens, summed over the calls it counts, divided by all the prompt tokens of those calls, the reused share.

- Measured from: prefix cache
- Defined in: [What a prefix cache reuses](order-context-for-the-cache.md#what-a-prefix-cache-reuses)
- Address: https://rollingedition.com/concepts/prompt-engineering/reused-share

## shot

one solved question, a traveller's question about the tariff with the answer it should get, sent as an earlier turn of the conversation.

- Part of: context
- Comes before: in-context learning
- Defined in: [Choose the examples in the prompt](choose-the-examples.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/shot

## signature

A signature declares a module's inputs and outputs by name, and it carries the instruction as text.

- Part of: DSPy program
- Comes before: adapter
- Defined in: [The task as a DSPy program](optimise-the-prompt-with-dspy.md#the-task-as-a-dspy-program)
- Address: https://rollingedition.com/concepts/prompt-engineering/signature

## station directory

The station directory is one line per station with its ID, name and line.

- Part of: context
- Defined in: [Offer only the tools a request needs](offer-only-the-tools-needed.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/station-directory

## structured trip state

The trip state policy sends a short record of the trip's fields and the question, with no transcript.

- A kind of: history policy
- Contrasts with: compaction
- Defined in: [How the policies compare](keep-conversations-and-memory-useful.md#how-the-policies-compare)
- Address: https://rollingedition.com/concepts/prompt-engineering/structured-trip-state

## token

A token is the unit a model reads and writes: whatever its tokenizer cuts the text into.

- The same as: https://rollingedition.com/concepts/natural-language-processing/token
- The same as: https://rollingedition.com/concepts/large-language-models/token
- Close to: https://rollingedition.com/concepts/semantic-search/token
- Comes before: token budget
- Comes before: token bill
- Comes before: tokenizer
- Comes before: reusable prefix
- Defined in: [What a token is, by hand](count-tokens-and-set-a-budget.md#what-a-token-is)
- Address: https://rollingedition.com/concepts/prompt-engineering/token

## token bill

We call the count of each part of one prompt its token bill, and the bill for the whole prompt is the sum of its parts.

- Measured from: context
- Defined in: [Count what each part costs](build-a-context.md#count-what-each-part-costs)
- Address: https://rollingedition.com/concepts/prompt-engineering/token-bill

## token budget

A token budget is the most tokens one call's prompt may use for a given model, after a reserve is kept for the reply.

- Close to: https://rollingedition.com/concepts/large-language-models/token-budget
- Close to: https://rollingedition.com/concepts/large-language-models/prompt-budget
- Computed from: context window
- Comes before: packing
- Part of: context spec
- Defined in: [A budget belongs to a model](count-tokens-and-set-a-budget.md#a-budget-belongs-to-a-model)
- Address: https://rollingedition.com/concepts/prompt-engineering/token-budget

## tokenizer

A tokenizer is the fixed procedure that cuts text into a model's tokens, and another model's tokenizer cuts the same text differently.

- The same as: https://rollingedition.com/concepts/large-language-models/tokenizer
- Close to: https://rollingedition.com/concepts/natural-language-processing/tokenizer
- Comes before: token budget
- Defined in: [Count with the pinned tokenizer](count-tokens-and-set-a-budget.md#count-with-the-pinned-tokenizer)
- Address: https://rollingedition.com/concepts/prompt-engineering/tokenizer

## tool definition

A tool definition is text in the prompt. The model reads its name, its description and its argument schema on every call, whether the request needs the tool or not, so the whole list is billed on every call.

- Close to: https://rollingedition.com/concepts/ai-agents/tool-definition
- Part of: context
- Comes before: masking
- Comes before: near-miss tool
- Defined in: [What a tool definition costs](offer-only-the-tools-needed.md#what-a-tool-definition-costs)
- Address: https://rollingedition.com/concepts/prompt-engineering/tool-definition

## tool-selection accuracy

Tool-selection accuracy, tool selection for short, is the share of items where the model names the right tool.

- Also: tool selection
- The same as: https://rollingedition.com/concepts/ai-agents/tool-selection-accuracy
- Defined in: [Tool choice as the list grows](offer-only-the-tools-needed.md#tool-choice-as-the-list-grows)
- Address: https://rollingedition.com/concepts/prompt-engineering/tool-selection-accuracy

## validity

Each form has a validity rate, which is how often a reply parses and has the form that was asked for

- Contrasts with: https://rollingedition.com/concepts/model-evaluation/accuracy
- Defined in: [Ask for structured output and count what it costs](ask-for-structured-output.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/validity
