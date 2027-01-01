---
title: "Glossary"
book: "Context Engineering"
edition: "2027.01.2"
canonical: "https://rollingedition.com/context-engineering/glossary"
---

# Glossary of *Context Engineering*

The 47 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/context-engineering/glossary

## adapter

An adapter, in the DSPy library, is the component that turns a signature, a declared set of inputs and outputs, into the prompt a model receives, then parses the reply back into those outputs.

- Part of: DSPy program
- Implemented by: dspy 3.5.1
- Defined in: [Adapters and library updates](optimise-the-prompt-with-dspy.md#adapters-and-library-updates)
- Address: https://rollingedition.com/concepts/prompt-engineering/adapter

## argument accuracy

Argument accuracy is the share of test cases in which a model calls the right tool and passes it the right arguments. It's stricter than tool-selection accuracy, which checks only which tool was called.

- Contrasts with: tool-selection accuracy
- Defined in: [Tool choice as the list grows](offer-only-the-tools-needed.md#tool-choice-as-the-list-grows)
- Address: https://rollingedition.com/concepts/prompt-engineering/argument-accuracy

## arm

An arm is one of the versions being compared in an experiment, such as the current version or a proposed change, together with the users or items that get it.

- Close to: https://rollingedition.com/concepts/experimentation/arm
- Defined in: [Where a rule goes](write-instructions-the-model-follows.md#where-a-rule-goes)
- Address: https://rollingedition.com/concepts/prompt-engineering/arm

## BM25

BM25 is a scoring function for keyword search. It ranks documents by the query words they contain, giving rarer words more weight, counting each repeat of a word for less, and marking down long documents.

- The same as: https://rollingedition.com/concepts/retrieval-augmented-generation/bm25
- The same as: https://rollingedition.com/concepts/search-and-recommendation/bm25
- Comes before: recall at k
- Implemented by: bm25s 0.3.18
- Defined in: [Rank the clauses with BM25](place-retrieved-passages.md#rank-the-clauses)
- Address: https://rollingedition.com/concepts/prompt-engineering/bm25

## bootstrap interval

A bootstrap interval is a confidence interval found by resampling: draw many samples from your own data with replacement, recompute the score on each, and keep the middle 95%. It shows how much a score could move by chance, without a formula.

- Close to: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval
- Close to: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Comes before: paired comparison
- Defined in: [Intervals over items](count-tokens-and-set-a-budget.md#intervals-over-items)
- Address: https://rollingedition.com/concepts/prompt-engineering/bootstrap-interval

## cache breaker

In this book, a cache breaker is an edit, such as a timestamp added at the top of a prompt, that stops a cache from reusing the model's work on the text after it. That text is processed again even though it hasn't changed.

- Contrasts with: reusable prefix
- Defined in: [What breaks a prefix](order-context-for-the-cache.md#what-breaks-a-prefix)
- Address: https://rollingedition.com/concepts/prompt-engineering/cache-breaker

## chat template

A chat template is the text layout that a chat model was trained on: special tokens that mark where each system, user and assistant message begins and ends. Prompts that don't follow it tend to get worse replies.

- The same as: https://rollingedition.com/concepts/large-language-models/chat-template
- Comes before: context
- Comes before: token budget
- Defined in: [Overhead from the chat template](count-tokens-and-set-a-budget.md#overhead-from-the-chat-template)
- Address: https://rollingedition.com/concepts/prompt-engineering/chat-template

## compaction

Compaction, in a language model application, is replacing the older part of a conversation with something shorter, such as a summary. It keeps the whole within the model's context window and makes each call cheaper.

- Close to: https://rollingedition.com/concepts/ai-agents/local-compaction
- A kind of: history policy
- Defined in: [How the policies compare](keep-conversations-and-memory-useful.md#how-the-policies-compare)
- Address: https://rollingedition.com/concepts/prompt-engineering/compaction

## context

A context, for a language model, is everything that the model reads on one call: the instructions, the descriptions of its tools, the conversation so far, any documents added and the question. Beyond its training, that's all it has to answer from.

- Close to: https://rollingedition.com/concepts/natural-language-processing/context
- Contrasts with: https://rollingedition.com/concepts/retrieval-augmented-generation/context
- Comes before: context rot
- Comes before: context spec
- Defined in: [Build the first context by concatenation](build-a-context.md#build-the-first-context)
- Address: https://rollingedition.com/concepts/prompt-engineering/context

## context rot

Context rot is the drop in a language model's accuracy as its input gets longer, even when the task stays the same and the input fits the context window. A long prompt can get a worse answer than a short one with the same facts.

- Defined in: [Recall at two history lengths](keep-conversations-and-memory-useful.md#recall-against-history-length)
- Address: https://rollingedition.com/concepts/prompt-engineering/context-rot

## context spec

In this book, a context spec is one versioned file that says which parts go into a language model's prompt, in what order and within what token limit.

- Defined in: [The final context spec](optimise-the-prompt-with-dspy.md#the-final-context-spec)
- Address: https://rollingedition.com/concepts/prompt-engineering/context-spec

## context window

A context window is the most text that a language model can work with at once, counted in tokens, with the prompt and the answer together. Anything that doesn't fit has to be shortened or left out.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/context-window
- Defined in: [A budget belongs to a model](count-tokens-and-set-a-budget.md#a-budget-belongs-to-a-model)
- Address: https://rollingedition.com/concepts/prompt-engineering/context-window

## copied value

In this book, a copied value is a wrong reply that repeats the value from one of the worked examples in the prompt instead of answering the question asked.

- Measured from: shot
- Defined in: [Copied values](choose-the-examples.md#copied-values)
- Address: https://rollingedition.com/concepts/prompt-engineering/copied-value

## decline

A decline is a reply in which a system says it can't answer from what it has, instead of guessing. Also called abstention, it's the right result for a question its data doesn't cover.

- Close to: https://rollingedition.com/concepts/ai-agents/decline
- Close to: https://rollingedition.com/concepts/llm-evaluation/decline-phrase
- Comes before: false answer
- Comes before: copied value
- Defined in: [Score the answers in code](build-a-context.md#score-the-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/decline

## dev split

A dev split, or validation split, is the part of a dataset used to compare versions and choose settings while a system is being built. It's kept apart from the training data and from the test split, which gives the final score.

- Contrasts with: held-out
- Close to: https://rollingedition.com/concepts/model-evaluation/dev-split
- Close to: https://rollingedition.com/concepts/artificial-intelligence/validation-split
- Close to: https://rollingedition.com/concepts/llm-evaluation/dev
- Defined in: [What the travel assistant must answer](build-a-context.md#what-the-assistant-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/dev-split

## DSPy program

A DSPy program is Python code, written with the DSPy library, that calls a language model through declared modules instead of prompts assembled by hand. An optimiser can change the instructions and examples in those modules to raise the program's score on a chosen metric.

- Implemented by: dspy 3.5.1
- Defined in: [The task as a DSPy program](optimise-the-prompt-with-dspy.md#the-task-as-a-dspy-program)
- Address: https://rollingedition.com/concepts/prompt-engineering/dspy-program

## false answer

A false answer is a reply that gives an answer when the system should have declined, because its sources don't contain one. The rate of false answers shows how often a system answers anyway instead of declining.

- The same as: https://rollingedition.com/concepts/llm-evaluation/false-answer
- Contrasts with: false decline
- Defined in: [Score the answers in code](build-a-context.md#score-the-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/false-answer

## false decline

A false decline, or false refusal, is a reply in which an assistant says it can't answer a question it should have answered. It's counted apart from false answers, because a change that makes one of them rarer often makes the other more common.

- A kind of: decline
- The same as: https://rollingedition.com/concepts/llm-evaluation/false-refusal
- Defined in: [Score the answers in code](build-a-context.md#score-the-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/false-decline

## gate

A gate is an automated check that a change must pass before it can merge or be released. If the check fails, the change is blocked until someone fixes it or approves an exception.

- The same as: https://rollingedition.com/concepts/llm-evaluation/gate
- The same as: https://rollingedition.com/concepts/document-parsing/gate
- Close to: https://rollingedition.com/concepts/data-governance/gate
- Measured from: paired comparison
- Kinds: https://rollingedition.com/concepts/llm-observability/regression-gate
- Defined in: [A gate for the spec](optimise-the-prompt-with-dspy.md#a-gate-for-the-spec)
- Address: https://rollingedition.com/concepts/prompt-engineering/gate

## gold clause

A gold clause is a clause of a document marked, in a test set, as holding the evidence for a question's right answer. Search is scored by whether it finds the gold clauses.

- Comes before: recall at k
- Defined in: [What the travel assistant must answer](build-a-context.md#what-the-assistant-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/gold-clause

## grammar

A grammar, for a language model's output, is a set of rules for what a well-formed reply looks like, used to block each token that would break them, so that the reply keeps to a format such as JSON. It controls the form of the answer, not whether the answer is right.

- The same as: https://rollingedition.com/concepts/document-parsing/grammar
- Comes before: masking
- Comes before: https://rollingedition.com/concepts/document-parsing/constrained-decoding
- Defined in: [Masking or removing a tool](offer-only-the-tools-needed.md#masking-or-removing-a-tool)
- Address: https://rollingedition.com/concepts/prompt-engineering/grammar

## held-out

A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data.

- The same as: https://rollingedition.com/concepts/llm-evaluation/held-out
- The same as: https://rollingedition.com/concepts/model-evaluation/held-out-set
- The same as: https://rollingedition.com/concepts/document-parsing/held-out-set
- Defined in: [What the travel assistant must answer](build-a-context.md#what-the-assistant-answers)
- Address: https://rollingedition.com/concepts/prompt-engineering/held-out

## history policy

In this book, a history policy is a rule for how much of a conversation goes into each new prompt, such as all of it, a summary or a few facts. A language model sees only its prompt, so it can't use what the policy leaves out.

- Part of: context spec
- Defined in: [Keep long conversations and memories useful](keep-conversations-and-memory-useful.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/history-policy

## in-context learning

In-context learning is a model doing a task from examples placed in its input, with no training on them. Its weights don't change, so it lasts only while the examples are in the input.

- Close to: https://rollingedition.com/concepts/supervised-learning/in-context-learning
- Defined in: [Shots and what they cost](choose-the-examples.md#shots-and-what-they-cost)
- Address: https://rollingedition.com/concepts/prompt-engineering/in-context-learning

## masking

Masking, in an agent, is keeping every tool's description in the prompt while stopping the model from choosing certain tools at a given step. The start of the prompt stays the same, so cached work on it can be reused.

- Also: mask
- A kind of: https://rollingedition.com/concepts/document-parsing/constrained-decoding
- Defined in: [Masking or removing a tool](offer-only-the-tools-needed.md#masking-or-removing-a-tool)
- Address: https://rollingedition.com/concepts/prompt-engineering/mask

## memory

Memory, in an AI assistant, is information kept outside the model and carried from one conversation to the next, such as a user's stated preferences. The assistant saves it and adds the relevant parts to later prompts.

- Contrasts with: https://rollingedition.com/concepts/ai-agents/notes
- Defined in: [What memory keeps across sessions](keep-conversations-and-memory-useful.md#what-memory-keeps)
- Address: https://rollingedition.com/concepts/prompt-engineering/memory

## near-miss tool

A near-miss tool is one so like the right tool, in its name or description, that a model may pick it by mistake. A test set can include such pairs to see whether a model can tell similar tools apart.

- Also: near-miss, near-miss partner
- A kind of: https://rollingedition.com/concepts/ai-agents/tool
- Defined in: [Near-miss and unrelated tools](offer-only-the-tools-needed.md#near-miss-and-unrelated-tools)
- Address: https://rollingedition.com/concepts/prompt-engineering/near-miss

## optimiser

An optimiser, for prompts, is a program that searches for better instructions or examples by trying versions and scoring each with a metric on a set of sample items. The gain it reports is on the items it searched, so it needs confirming on others.

- Implemented by: dspy 3.5.1
- Defined in: [Optimise the prompt with DSPy, and check it on held-out items](optimise-the-prompt-with-dspy.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/optimiser

## packing

In building a prompt, packing is choosing what goes in when not everything fits the token limit. The most important parts are added first, and a part that would go over the limit is left out whole.

- Defined in: [Pack a context to its budget](count-tokens-and-set-a-budget.md#pack-a-context-to-its-budget)
- Address: https://rollingedition.com/concepts/prompt-engineering/packing

## paired comparison

A paired comparison scores two systems on the same items and works on the difference for each item, not on two separate averages. Both face the same items, the hard ones included, so a real difference between them is easier to see.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Close to: https://rollingedition.com/concepts/model-evaluation/paired-comparison
- Close to: https://rollingedition.com/concepts/llm-observability/paired-comparison
- Defined in: [Intervals over items](count-tokens-and-set-a-budget.md#intervals-over-items)
- Address: https://rollingedition.com/concepts/prompt-engineering/paired-comparison

## passage header

A passage header is a short label at the start of each retrieved passage in a prompt, giving details such as its source, version and date. It lets a model cite the passage and tell current text from outdated text.

- Part of: context
- Defined in: [Stale and current versions](place-retrieved-passages.md#stale-and-current-versions)
- Address: https://rollingedition.com/concepts/prompt-engineering/passage-header

## prefill

Prefill is the first phase of generating a reply, in which a language model processes the whole prompt before it writes the first new token. A long prompt makes prefill, and so the wait for that token, longer.

- The same as: https://rollingedition.com/concepts/llm-observability/prefill
- Comes before: prefix cache
- Defined in: [What a prefix cache reuses](order-context-for-the-cache.md#what-a-prefix-cache-reuses)
- Address: https://rollingedition.com/concepts/prompt-engineering/prefill

## prefix cache

A prefix cache is a store of the work that a language model did on the start of a prompt. A later call that starts with exactly the same tokens can reuse it while it's still stored, which cuts the wait and often the cost.

- Defined in: [What a prefix cache reuses](order-context-for-the-cache.md#what-a-prefix-cache-reuses)
- Address: https://rollingedition.com/concepts/prompt-engineering/prefix-cache

## recall at k

Recall at k is the share of all the documents relevant to a query that appear in its first k results, usually averaged over queries. It measures how much was found, while precision at k measures how much of what came back is relevant.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/recall-at-k
- Defined in: [Rank the clauses with BM25](place-retrieved-passages.md#rank-the-clauses)
- Address: https://rollingedition.com/concepts/prompt-engineering/recall-at-k

## reusable prefix

A reusable prefix is the run of tokens at the start of two prompts that is identical in both. A model server can keep its work on that part in a cache, so the second prompt can cost less and its reply can start sooner.

- Comes before: prefix cache
- Defined in: [Order the context so the cache can reuse it](order-context-for-the-cache.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/reusable-prefix

## reused share

In this book, the reused share is the fraction of all the prompt tokens sent that a prefix cache can reuse from an earlier call instead of processing again.

- Measured from: prefix cache
- Defined in: [What a prefix cache reuses](order-context-for-the-cache.md#what-a-prefix-cache-reuses)
- Address: https://rollingedition.com/concepts/prompt-engineering/reused-share

## shot

A shot is one worked example, an input with the output it should get, placed in a prompt to show a model how to do a task. A few-shot prompt has several; a zero-shot prompt has none.

- Part of: context
- Comes before: in-context learning
- Defined in: [Choose the examples in the prompt](choose-the-examples.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/shot

## signature

A signature, in the DSPy library, is a short declaration of what a language model call takes in and gives back, by name, with an instruction in plain text. DSPy builds the prompt from it, so the prompt can change without rewriting the program.

- Part of: DSPy program
- Comes before: adapter
- Defined in: [The task as a DSPy program](optimise-the-prompt-with-dspy.md#the-task-as-a-dspy-program)
- Address: https://rollingedition.com/concepts/prompt-engineering/signature

## station directory

In this book, the station directory is a list given to the model with one row for each station: its ID, its name and the railway line it is on.

- Part of: context
- Defined in: [Offer only the tools a request needs](offer-only-the-tools-needed.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/station-directory

## structured trip state

In this book, the structured trip state is a short record of a trip's details, sent to the model with each question in place of the whole conversation.

- A kind of: history policy
- Contrasts with: compaction
- Defined in: [How the policies compare](keep-conversations-and-memory-useful.md#how-the-policies-compare)
- Address: https://rollingedition.com/concepts/prompt-engineering/structured-trip-state

## token

A token is the unit of text a language model reads and writes: a word, part of a word or a punctuation mark, as cut by the model's tokenizer. Model limits and prices are counted in tokens.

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

In this book, the token bill is the number of tokens that each part of a prompt takes up, such as the instructions, the tools and the conversation, together with their total.

- Measured from: context
- Defined in: [Count what each part costs](build-a-context.md#count-what-each-part-costs)
- Address: https://rollingedition.com/concepts/prompt-engineering/token-bill

## token budget

A token budget is the most tokens that one model call's prompt may use, after leaving room for the reply. It keeps a prompt within the model's context window and its cost in check, and forces a choice about what to include.

- Close to: https://rollingedition.com/concepts/large-language-models/token-budget
- Close to: https://rollingedition.com/concepts/large-language-models/prompt-budget
- Computed from: context window
- Comes before: packing
- Part of: context spec
- Defined in: [A budget belongs to a model](count-tokens-and-set-a-budget.md#a-budget-belongs-to-a-model)
- Address: https://rollingedition.com/concepts/prompt-engineering/token-budget

## tokenizer

A tokenizer is the fixed procedure that cuts text into tokens, the units a language model reads, and turns the model's output back into text. Models use different ones, so the same text can give different token counts.

- The same as: https://rollingedition.com/concepts/large-language-models/tokenizer
- Close to: https://rollingedition.com/concepts/natural-language-processing/tokenizer
- Comes before: token budget
- Defined in: [Count with the pinned tokenizer](count-tokens-and-set-a-budget.md#count-with-the-pinned-tokenizer)
- Address: https://rollingedition.com/concepts/prompt-engineering/tokenizer

## tool definition

A tool definition is the text that tells a language model about a tool it can call: its name, what it does and which arguments it takes. It's sent with the prompt, so it uses tokens on every call.

- Close to: https://rollingedition.com/concepts/ai-agents/tool-definition
- Part of: context
- Comes before: masking
- Comes before: near-miss tool
- Defined in: [What a tool definition costs](offer-only-the-tools-needed.md#what-a-tool-definition-costs)
- Address: https://rollingedition.com/concepts/prompt-engineering/tool-definition

## tool-selection accuracy

Tool-selection accuracy is the share of test cases in which a model picks the right tool for the request. It doesn't say whether the arguments were right.

- Also: tool selection
- The same as: https://rollingedition.com/concepts/ai-agents/tool-selection-accuracy
- Defined in: [Tool choice as the list grows](offer-only-the-tools-needed.md#tool-choice-as-the-list-grows)
- Address: https://rollingedition.com/concepts/prompt-engineering/tool-selection-accuracy

## validity

Validity, for structured output from a language model, is how often its replies can be parsed and have the format that was asked for, such as JSON with the right fields. It says nothing about whether the content is right.

- Contrasts with: https://rollingedition.com/concepts/model-evaluation/accuracy
- Defined in: [Ask for structured output and count what it costs](ask-for-structured-output.md)
- Address: https://rollingedition.com/concepts/prompt-engineering/validity
