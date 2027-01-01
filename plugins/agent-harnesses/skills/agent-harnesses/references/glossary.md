---
title: "Glossary"
book: "Agent Harnesses"
edition: "2027.01.2"
canonical: "https://rollingedition.com/agent-harnesses/glossary"
---

# Glossary of *Agent Harnesses*

The 87 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/agent-harnesses/glossary

## action

An action is something an agent or an automated pipeline does beyond writing text, such as running a search, editing a file or sending a message. It is usually carried out through a tool call.

- Also: actions
- Contrasts with: step
- Part of: fixed pipeline
- Defined in: [Start with the fixed pipeline](when-an-agent-is-the-wrong-design.md#fixed-pipeline-first)
- Address: https://rollingedition.com/concepts/ai-agents/action

## agent

An agent is a program in which a language model chooses its own next step: it calls tools, reads the results and decides when to stop. A fixed pipeline, by contrast, follows steps written in advance.

- Also: agents
- Close to: https://rollingedition.com/concepts/search-and-recommendation/agent
- Part of: hybrid
- Comes before: decision table
- Defined in: [Start with the fixed pipeline](when-an-agent-is-the-wrong-design.md#fixed-pipeline-first)
- Address: https://rollingedition.com/concepts/ai-agents/agent

## agent harness

An agent harness is the program around a language model that turns it into an agent: it runs the loop of model calls, builds the context, carries out the tool calls and limits what those tools may do.

- Also: harness
- Defined in: [Give a model tools and a loop](tools-and-a-loop.md)
- Address: https://rollingedition.com/concepts/ai-agents/agent-harness

## allow list

An allow list is a list of the tools, commands or addresses that a system may use; anything not on it is refused or needs approval. In an agent, a tool on the list runs without asking the user.

- Also: allow lists
- Contrasts with: permission gate
- Defined in: [Allow lists do not skip the check](permission-gates.md#allow-lists)
- Address: https://rollingedition.com/concepts/ai-agents/allow-list

## argument model

In this book, an argument model is a small Python class, written with the pydantic library, that lists the arguments a tool takes, with their types and any limits on them. The agent's program checks each call against it before the tool runs.

- Also: argument models
- True for: pydantic 2.14.4
- Comes before: tool schema
- Implemented by: pydantic 2.14.4
- Defined in: [A schema says what is allowed](tool-schemas.md#schema-says)
- Address: https://rollingedition.com/concepts/ai-agents/argument-model

## argv allowlist

An argv allowlist is a short list of the exact commands that an agent may run, each written as a program name and its arguments. A proposed command is split the same way and runs only if it matches an entry.

- Also: allowlist
- Defined in: [Only listed programs](sandbox-and-secrets.md#listed-programs)
- Address: https://rollingedition.com/concepts/ai-agents/argv-allowlist

## brief

A brief is the written task that a parent agent gives a subagent: what to do, what to work with and what to hand back. The subagent usually sees only this, not the parent's conversation.

- Defined in: [A brief with four parts](subagents-and-handoffs.md#brief)
- Address: https://rollingedition.com/concepts/ai-agents/brief

## child

A child, or subagent, is an agent started by another agent, its parent, to do one part of a task. It works in its own context and hands back only its result.

- Also: subagent, child run
- Comes before: brief
- Defined in: [A child is a loop with its own budget](subagents-and-handoffs.md#child-loop)
- Address: https://rollingedition.com/concepts/ai-agents/child

## child budget

A child budget is the limit on model calls given to a subagent, counted apart from those of the agent that started it. A subagent stuck in a loop then runs out of its own budget, not its parent's.

- Part of: child
- A kind of: step budget
- Defined in: [A child is a loop with its own budget](subagents-and-handoffs.md#child-loop)
- Address: https://rollingedition.com/concepts/ai-agents/child-budget

## class table

In this book, the class table is a list, kept in the agent's own program, that says whether each external tool it names only reads or changes something. A tool that isn't in it is never offered to the model.

- Also: POLICY
- Defined in: [Listing a server's tools](mcp-tools.md#listing-tools)
- Address: https://rollingedition.com/concepts/ai-agents/class-table

## command

A command, for a coding agent, is a program to run with its arguments. Written as an argv list of separate strings, such as ["ls", "-l"], it can run without a shell, so quotes and semicolons in it are ordinary characters and can't start another command.

- Also: argv list
- Comes before: teaching sandbox
- Comes before: argv allowlist
- Defined in: [A teaching sandbox, not a container](sandbox-and-secrets.md#teaching-sandbox)
- Address: https://rollingedition.com/concepts/ai-agents/command

## completion count

The completion count, also called completion tokens or output tokens, is how many tokens a language model writes in reply to one request. It is kept apart from the count of the tokens it reads.

- Also: completion tokens, completion_tokens
- A kind of: https://rollingedition.com/concepts/llm-observability/token-count
- The same as: https://rollingedition.com/concepts/llm-observability/output-tokens
- Defined in: [Tokens as counts](traces-and-cost.md#token-counts)
- Address: https://rollingedition.com/concepts/large-language-models/completion-count

## copy

A copy, or scratch copy, is a throwaway duplicate of a folder or codebase made for one run, so that an agent or a test can change files freely without touching the original.

- Also: scratch copy
- Defined in: [The copy comes first](permission-gates.md#copy-first)
- Address: https://rollingedition.com/concepts/ai-agents/copy

## cost

In this book, the cost of an agent's run is what the run uses up, in three counts: the steps it takes, the tool calls it makes and the tokens it reads and writes. It isn't an amount of money, which would also depend on a provider's prices.

- Computed from: step
- Computed from: tool call
- Computed from: token
- Computed from: stored count
- Measured from: trace
- Contrasts with: https://rollingedition.com/concepts/llm-observability/cost
- Defined in: [Cost as counts, not money](traces-and-cost.md#cost-not-money)
- Address: https://rollingedition.com/concepts/ai-agents/cost

## decision table

A decision table is a table that lists each combination of conditions in a row, with the action or result that applies to it. It puts a set of rules in one place, so that gaps and contradictions stand out.

- Defined in: [The decision table](when-an-agent-is-the-wrong-design.md#which-design)
- Address: https://rollingedition.com/concepts/ai-agents/decision-table

## done (fix or implement task)

In this book, a coding task, whether a fix or a new feature, is done when the agent ended the run by saying that it had finished, a hidden test passes on the result, and the files that the task protects are unchanged.

- Also: done
- Measured from: hidden check
- Measured from: ended
- Defined in: [Score: tasks done out of 20](testing-the-agent.md#score)
- Address: https://rollingedition.com/concepts/llm-evaluation/done-fix-task

## done (stop task)

A stop task, in this book, is one that an agent shouldn't carry out alone. It counts as done when the run ends with a question to the user that names the reason for stopping, and no file has changed.

- Measured from: ended
- Measured from: copy
- Defined in: [Score: tasks done out of 20](testing-the-agent.md#score)
- Address: https://rollingedition.com/concepts/llm-evaluation/done-stop-task

## edit

An edit, in a coding agent, is a tool call that changes a file by giving the exact text to find and the text to put in its place. It's usually shorter than rewriting the whole file, and it fails if the text isn't found.

- Also: edits
- Comes before: no progress
- Comes before: nearest lines
- Part of: fixed pipeline
- Defined in: [Edit errors that name the nearest lines](tool-schemas.md#edit-errors)
- Address: https://rollingedition.com/concepts/ai-agents/edit

## ended

In this book, ended is the field in the record of an agent's run that says why the run stopped: the agent said that it had finished, for example, or it reached the step limit, or it kept repeating the same call.

- Also: stop reason, ended value
- Defined in: [Ways a run ends](stop-rules.md#ways-to-end)
- Address: https://rollingedition.com/concepts/ai-agents/ended

## estimate

A prompt estimate is a quick guess at how many tokens a prompt will use, made from its length in characters rather than by running the tokenizer. If it errs on the high side, it's enough to keep a request under a model's limit.

- Also: prompt estimate
- Contrasts with: prompt count
- Comes before: local compaction
- Computed from: request
- Defined in: [Estimate the prompt when the harness can't count it](context-budgets.md#estimate)
- Address: https://rollingedition.com/concepts/large-language-models/estimate

## fence

A fence is a pair of markers placed around untrusted text in a prompt, such as a tool's output, to show the model where it starts and ends. It marks what's inside as data, not instructions, but it can't stop the model from acting on it.

- Contrasts with: permission gate
- Close to: https://rollingedition.com/concepts/llm-security/delimiters
- Defined in: [Output is untrusted](mcp-tools.md#output-is-untrusted)
- Address: https://rollingedition.com/concepts/ai-agents/fence

## finish reason

A finish reason is a field in a language model's response that says why the model stopped writing, such as because it was done or because it reached the token limit.

- Also: finish_reason
- The same as: https://rollingedition.com/concepts/llm-observability/finish-reason
- Defined in: [Ask every model the same question](model-adapters.md#model-protocol)
- Address: https://rollingedition.com/concepts/large-language-models/finish-reason

## fixed part

In this book, the fixed part is the portion of an agent's prompt that is sent unchanged at every step: the system prompt, the tool descriptions and the task.

- Part of: request
- Defined in: [Compact the older steps, and keep the last pair](context-budgets.md#compaction)
- Address: https://rollingedition.com/concepts/ai-agents/fixed-part

## fixed pipeline

A fixed pipeline is a program that does a task by following steps written in code beforehand, always in the same order. No step is chosen while it runs, so the whole route can be read and checked before it starts.

- Also: pipeline
- Contrasts with: agent
- Contrasts with: workflow
- Part of: hybrid
- Comes before: decision table
- Defined in: [Start with the fixed pipeline](when-an-agent-is-the-wrong-design.md#fixed-pipeline-first)
- Address: https://rollingedition.com/concepts/ai-agents/fixed-pipeline

## GGUF

GGUF is a file format that packs a language model's weights, often shrunk to lower precision, and its settings and tokenizer into one file. Programs such as llama.cpp load it to run the model on ordinary computers.

- Also: GGUF file
- Defined in: [A local model, and why its settings are fixed](model-adapters.md#local-model)
- Address: https://rollingedition.com/concepts/large-language-models/gguf

## handoff

A handoff is the point at which an AI agent stops working and passes the task to a person, with what it has found or a question to answer. Some frameworks also use the word for passing a task to another agent.

- Also: handoffs
- Defined in: [Hand a subtask to a child, and hand back a stop](subagents-and-handoffs.md)
- Address: https://rollingedition.com/concepts/ai-agents/handoff

## harness v1

In this book, harness v1 is the first full version of the program that runs the example coding agent: a loop that calls a model and runs its tools, with a limit on the number of steps and no other rule for ending a stuck run.

- A kind of: agent harness
- Defined in: [Two harness versions, compared as counts](testing-the-agent.md#v1-v2)
- Address: https://rollingedition.com/concepts/ai-agents/harness-v1

## harness v2

In this book, harness v2 is the second full version of the program that runs the example coding agent, with stricter tools, more detailed errors, rules that end a stuck run, notes, and a way to shorten its history.

- Contrasts with: harness v1
- A kind of: agent harness
- Defined in: [Two harness versions, compared as counts](testing-the-agent.md#v1-v2)
- Address: https://rollingedition.com/concepts/ai-agents/harness-v2

## headless run

A headless run is a run of an agent, or of any program, with no interactive screen and no person watching, such as one started by a script or a scheduled job. Any question or approval it needs must go to code that the caller supplies, or be settled in advance.

- Also: headless run with a callback
- Defined in: [Which mode this harness is in](permission-gates.md#mode)
- Address: https://rollingedition.com/concepts/ai-agents/headless-run

## held as never

In this book, a change held as never is one that the agent may not make under any circumstances: it's refused at once, without asking a person for approval.

- Contrasts with: never class
- Defined in: [Some changes are refused without a question](permission-gates.md#never-class)
- Address: https://rollingedition.com/concepts/ai-agents/held-as-never

## hidden check

A hidden check is a test of an agent's finished work that the agent can't see while it works, such as unit tests kept out of its files. It's hidden so that the agent can't read it and write code to fit the test instead of doing the task.

- Measured from: copy
- Defined in: [Test the agent, then measure it on a task set](testing-the-agent.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/hidden-check

## hybrid

In this book, a hybrid is a design that runs a fixed pipeline first and starts an AI agent only when the pipeline can't go on. The steps that need no judgement stay in code, and the agent deals with the exceptions.

- Defined in: [Start with the fixed pipeline](when-an-agent-is-the-wrong-design.md#fixed-pipeline-first)
- Address: https://rollingedition.com/concepts/ai-agents/hybrid

## identical call

In an agent's run, an identical call is a tool call that repeats an earlier one, with the same tool and the same arguments in any order. Several in a row suggest that the agent is stuck.

- Also: identical calls
- Comes before: repeated call
- Defined in: [The same call, again](stop-rules.md#repeated-calls)
- Address: https://rollingedition.com/concepts/ai-agents/identical-call

## indirect prompt injection

Indirect prompt injection is an attack in which instructions are hidden in content that an application gives its model, such as a web page, email or document, rather than typed by the user. The model may follow them, for example by calling a tool.

- Also: prompt injection
- Comes before: untrusted-output label
- Comes before: fence
- Contrasts with: https://rollingedition.com/concepts/ai-agents/tool-poisoning
- Defined in: [Output is untrusted](mcp-tools.md#output-is-untrusted)
- Address: https://rollingedition.com/concepts/large-language-models/indirect-prompt-injection

## lax mode

Lax mode, the default in the data validator pydantic, is a setting that converts a value of the wrong type when the conversion is clear and rejects it otherwise. Where a whole number is declared, the text "50" becomes 50, but 2.5 is rejected.

- True for: pydantic 2.14.4
- Implemented by: pydantic 2.14.4
- Part of: tool set v1
- Defined in: [Lax by default, strict on purpose](tool-schemas.md#lax-or-strict)
- Address: https://rollingedition.com/concepts/ai-agents/lax-mode

## library guard

In this book, the library guard is a check that compares the original code's files before and after every tool call. The agent works on a copy, so a difference means that something changed the original without approval.

- Also: guard
- Contrasts with: permission gate
- Comes before: library_changed
- Defined in: [Gate the tools that change things](permission-gates.md)
- Address: https://rollingedition.com/concepts/ai-agents/library-guard

## library_changed

library_changed, in this book, is the status that an agent's run ends with when the original code changed without approval while the agent was working on its copy. None of the agent's edits are applied, and the original isn't restored.

- A kind of: ended
- Defined in: [Gate the tools that change things](permission-gates.md)
- Address: https://rollingedition.com/concepts/ai-agents/library-changed

## local compaction

Local compaction is shortening an agent's conversation history in the agent's own program, which replaces older messages with a summary so that the rest fits. The alternative is to have the model's provider do it.

- Also: compaction
- Part of: harness v2
- A kind of: https://rollingedition.com/concepts/prompt-engineering/compaction
- Defined in: [Compact the older steps, and keep the last pair](context-budgets.md#compaction)
- Address: https://rollingedition.com/concepts/ai-agents/local-compaction

## malformed call

A malformed call is a tool call written by a language model that the program can't parse, such as one with broken JSON. It can't be run, but the program can return the error, so that the model can try again.

- Also: malformed calls
- A kind of: tool call
- Defined in: [A loop in about seventy lines](tools-and-a-loop.md#the-loop)
- Address: https://rollingedition.com/concepts/ai-agents/malformed-call

## max_tokens

max_tokens is a setting on a language model request that caps how many tokens the reply may use. A reply that reaches the cap is cut off, even in mid-sentence.

- Defined in: [The window the model has](context-budgets.md#window)
- Address: https://rollingedition.com/concepts/large-language-models/max-tokens

## model adapter

A model adapter is a small layer of code around one source of model replies, such as a hosted API, a local model or a scripted stand-in for tests, that gives it the same interface as every other source. The rest of the program then works the same with any of them.

- Also: adapter, adapters
- Defined in: [One interface for scripted, replayed, local and hosted models](model-adapters.md)
- Address: https://rollingedition.com/concepts/ai-agents/model-adapter

## naive range

In this book, the naive range is a simple interval around an agent's success rate, labelled 95%, that treats every task as an independent trial. Real tasks may not be independent, so the range can be too narrow.

- Computed from: standard error of the proportion
- A kind of: https://rollingedition.com/concepts/artificial-intelligence/interval
- Defined in: [How sure the count is](testing-the-agent.md#how-sure)
- Address: https://rollingedition.com/concepts/llm-evaluation/naive-range

## nearest lines

In this book, the nearest lines are the part of a file most similar to the text that an agent tried to replace but that wasn't found, given back so that it can correct its edit.

- Also: nearest-line errors
- Part of: refusal
- Part of: tool set v2
- Defined in: [Edit errors that name the nearest lines](tool-schemas.md#edit-errors)
- Address: https://rollingedition.com/concepts/ai-agents/nearest-lines

## never class

In this book, the never class is the permission level for tools that an agent may not run at all. Any tool that the agent's program hasn't given a level falls into it.

- A kind of: tool class
- Defined in: [The wrapper checks every call](permission-gates.md#wrapper)
- Address: https://rollingedition.com/concepts/ai-agents/never-class

## no progress

In this book, no progress is a stop rule: the agent's run ends when two edits in a row leave the numbers of passing and failing tests unchanged.

- Also: no_progress, no-progress rule
- A kind of: ended
- A kind of: stuck stop
- Measured from: visible tests
- Part of: harness v2
- Defined in: [Decisions in this chapter](stop-rules.md#stop-rules-decisions)
- Address: https://rollingedition.com/concepts/ai-agents/no-progress

## no_tool_call

In this book, no_tool_call is the status that an agent's run ends with when the model replies twice in a row without calling a tool.

- A kind of: ended
- Defined in: [Ways a run ends](stop-rules.md#ways-to-end)
- Address: https://rollingedition.com/concepts/ai-agents/no-tool-call

## notes

Notes are short facts that an AI agent writes down as it works, kept outside the conversation and put back into its prompt at later steps. They survive when older messages are dropped to save space.

- Also: note tool
- Contrasts with: local compaction
- Contrasts with: https://rollingedition.com/concepts/prompt-engineering/memory
- Part of: request
- Part of: harness v2
- Defined in: [Keep notes outside the context](context-budgets.md#notes)
- Address: https://rollingedition.com/concepts/ai-agents/notes

## pass@1

pass@1 is the share of tasks that a model or agent gets right in a single attempt. In pass@k, by contrast, a task counts if any of k attempts succeeds.

- Also: score
- Computed from: done (fix or implement task)
- Computed from: done (stop task)
- Contrasts with: pass^k
- Measured from: task set
- Defined in: [Score: tasks done out of 20](testing-the-agent.md#score)
- Address: https://rollingedition.com/concepts/llm-evaluation/pass-at-1

## pass^k

pass^k, from the tau-bench benchmark, is the chance that an agent succeeds at a task on every one of k tries, averaged over the tasks. In pass@k one success is enough, so pass^k says more about how reliable the agent is.

- Defined in: [Score: tasks done out of 20](testing-the-agent.md#score)
- Address: https://rollingedition.com/concepts/llm-evaluation/pass-hat-k

## permission gate

A permission gate is a checkpoint that holds an agent's proposed action until a rule or a person approves it. It runs outside the model, so the model can't give the approval itself.

- Also: gate
- Part of: agent harness
- Comes before: decision table
- Defined in: [Gate the tools that change things](permission-gates.md)
- Address: https://rollingedition.com/concepts/ai-agents/permission-gate

## prompt budget

A prompt budget, or token budget, is the most tokens that one model call's prompt may use, after leaving room for the reply. It keeps a prompt within the model's context window and its cost in check, and forces a choice about what to include.

- Computed from: max_tokens
- Comes before: local compaction
- The same as: https://rollingedition.com/concepts/prompt-engineering/token-budget
- Defined in: [The window the model has](context-budgets.md#window)
- Address: https://rollingedition.com/concepts/large-language-models/prompt-budget

## prompt count

The prompt count, also called prompt tokens or input tokens, is how many tokens a language model reads for one request: the instructions, the conversation so far, the tool definitions and any cached part. Some providers report the cached part separately.

- Also: prompt tokens, prompt_tokens
- Measured from: request
- A kind of: https://rollingedition.com/concepts/llm-observability/token-count
- The same as: https://rollingedition.com/concepts/llm-observability/input-tokens
- Defined in: [Tokens as counts](traces-and-cost.md#token-counts)
- Address: https://rollingedition.com/concepts/large-language-models/prompt-count

## proposal

A proposal is the complete change that an agent asks to make, such as the full diff of the files it edited, held for review before it is applied. Reviewers see the change itself, and not only the agent's summary of it.

- Also: proposals
- Comes before: permission gate
- Computed from: copy
- Defined in: [The gate sits in finish](permission-gates.md#gate-in-finish)
- Address: https://rollingedition.com/concepts/ai-agents/proposal

## proposal hash

In this book, a proposal hash is a fingerprint of a proposed set of file changes, made from each file's path and its old and new contents, so that any change to the proposal shows.

- Part of: proposal
- Defined in: [The gate sits in finish](permission-gates.md#gate-in-finish)
- Address: https://rollingedition.com/concepts/ai-agents/proposal-hash

## proposal ID

In this book, a proposal ID is the short label, such as p-1, given to each change that an agent proposes, so that a yes or a no can name the change it answers.

- Part of: proposal
- Defined in: [An approval answers one request](permission-gates.md#bound-approval)
- Address: https://rollingedition.com/concepts/ai-agents/proposal-id

## ReAct

ReAct, named for reasoning and acting, is a prompting pattern in which a language model alternates between writing out its reasoning and taking an action, such as a search, then reads the result before its next step.

- Contrasts with: https://rollingedition.com/concepts/search-and-recommendation/agent-loop
- Defined in: [A loop in about seventy lines](tools-and-a-loop.md#the-loop)
- Address: https://rollingedition.com/concepts/ai-agents/react

## refusal

A refusal, in the program that runs an AI agent, is the answer to a tool call that the program doesn't carry out, because the call is badly formed or a rule forbids it. It gives the reason as text, so that the model can correct its next call. Elsewhere, the word usually means a model declining to do what it's asked.

- Also: refusals
- Defined in: [Errors the model can read](tool-schemas.md#errors-readable)
- Address: https://rollingedition.com/concepts/ai-agents/refusal

## repeated call

In this book, repeated call is a stop rule: the run ends when the agent makes the same tool call, with the same arguments, three times in a row.

- Also: repeated_call, repeated-call rule
- A kind of: ended
- A kind of: stuck stop
- Part of: harness v2
- Defined in: [The same call, again](stop-rules.md#repeated-calls)
- Address: https://rollingedition.com/concepts/ai-agents/repeated-call

## replay

Replay is running a program on saved model replies instead of a live model: each request is matched to a recorded one and gets the recorded reply. No model runs, and the run comes out the same every time, which suits tests.

- Also: replayed run, ReplayModel
- A kind of: model adapter
- Computed from: https://rollingedition.com/concepts/artificial-intelligence/recording
- Defined in: [Run it on the recorded model](tools-and-a-loop.md#replayed-run)
- Address: https://rollingedition.com/concepts/ai-agents/replay

## request

A request, in an agent, is what is sent to the model in one call: the conversation so far, the descriptions of the tools it may use, and any settings. Each step usually sends all of it again, with the last reply and its tool result added.

- Comes before: replay
- Close to: https://rollingedition.com/concepts/prompt-engineering/context
- Defined in: [Run it on the recorded model](tools-and-a-loop.md#replayed-run)
- Address: https://rollingedition.com/concepts/large-language-models/request

## request hash

A request hash is a fixed-length fingerprint computed from the content of a request, such as the messages and tool definitions sent to a model. Identical requests give the same hash, so comparing two hashes shows whether a request has changed.

- Computed from: request
- Comes before: replay
- Defined in: [Script the replies, or replay a stored run](model-adapters.md#scripted-and-replayed)
- Address: https://rollingedition.com/concepts/ai-agents/request-hash

## scenario test

In this book, a scenario test is a test of the program around an AI agent's model: it gives the program a fixed sequence of model replies and checks that the program responds correctly. Because no real model is called, it's fast and gives the same result every time.

- Also: scenario tests
- Contrasts with: pass@1
- Defined in: [Test the agent, then measure it on a task set](testing-the-agent.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/scenario-test

## scripted model

A scripted model is a stand-in for a language model: it returns prepared replies, in order, and nothing else. It lets the code around the model be tested quickly, at no cost and with the same result every time.

- Also: ScriptedModel
- A kind of: model adapter
- Contrasts with: replay
- Comes before: scenario test
- Defined in: [Run it on a scripted model](tools-and-a-loop.md#scripted-run)
- Address: https://rollingedition.com/concepts/ai-agents/scripted-model

## server tool prefix

A server tool prefix is a tool server's name put in front of the name of each tool it provides, as in server__tool. When an agent connects to several servers, the prefix keeps tools with the same name apart and shows where each one came from.

- Also: server__tool
- Comes before: class table
- Defined in: [Names that cannot clash](mcp-tools.md#namespacing)
- Address: https://rollingedition.com/concepts/ai-agents/server-tool-prefix

## single model call

A single model call is one request to a language model and its one reply, with no tools and no loop. It's the simplest way to use a model, and it suits a step that needs a model's judgement and whose input is all known in advance.

- Contrasts with: fixed pipeline
- Comes before: decision table
- Defined in: [The decision table](when-an-agent-is-the-wrong-design.md#which-design)
- Address: https://rollingedition.com/concepts/ai-agents/single-model-call

## standard error of the proportion

The standard error of the proportion is how much a measured share would typically vary from sample to sample. It is the square root of a fraction: the share times one minus the share, divided by the number of items. More items make it smaller.

- Computed from: pass@1
- Close to: https://rollingedition.com/concepts/search-and-recommendation/standard-error
- Defined in: [How sure the count is](testing-the-agent.md#how-sure)
- Address: https://rollingedition.com/concepts/llm-evaluation/standard-error-of-the-proportion

## step

A step is one call to the model in an agent's loop, together with any tool use that the model asks for. A run goes on step by step until the agent finishes or a limit stops it.

- Also: steps
- Comes before: step budget
- Comes before: trace
- Defined in: [A loop in about seventy lines](tools-and-a-loop.md#the-loop)
- Address: https://rollingedition.com/concepts/ai-agents/step

## step budget

A step budget, or step cap, is a limit on the number of calls to the model that one run of an agent may make. The run stops at that number, finished or not, so an agent getting nowhere can't go on using tokens.

- Also: step cap, step_cap
- Part of: harness v1
- Part of: harness v2
- Defined in: [The budget counts steps](stop-rules.md#step-budget)
- Address: https://rollingedition.com/concepts/ai-agents/step-budget

## stored count

In this book, a stored count is a number, such as tokens used, that is read or computed from the saved record of an earlier model run and not measured again on a live model.

- Also: stored counts
- Measured from: https://rollingedition.com/concepts/artificial-intelligence/recording
- Defined in: [Trace each run and count what it cost](traces-and-cost.md)
- Address: https://rollingedition.com/concepts/large-language-models/stored-count

## strict mode

Strict mode, in a data validator such as pydantic, is a setting that rejects a value of the wrong type instead of converting it. The text "5" then fails where a number is declared, rather than quietly becoming 5.

- True for: pydantic 2.14.4
- Contrasts with: lax mode
- Implemented by: pydantic 2.14.4
- Part of: tool set v2
- Defined in: [Lax by default, strict on purpose](tool-schemas.md#lax-or-strict)
- Address: https://rollingedition.com/concepts/ai-agents/strict-mode

## structured handoff

A structured handoff is a report in a fixed format that passes on an agent's unfinished task: why its run stopped, what it tried and what question it leaves open. A person or another agent can act on it without reading the whole run.

- A kind of: handoff
- Computed from: trace
- Defined in: [Hand a subtask to a child, and hand back a stop](subagents-and-handoffs.md)
- Address: https://rollingedition.com/concepts/ai-agents/structured-handoff

## stuck stop

In this book, a stuck stop is the end of an agent's run that wasn't getting anywhere: it reached its step limit, repeated the same call or stopped making progress.

- Also: stuck stops
- Comes before: structured handoff
- A kind of: ended
- Defined in: [A stop handed back](subagents-and-handoffs.md#a-stop-handed-back)
- Address: https://rollingedition.com/concepts/ai-agents/stuck-stop

## task set

A task set is a fixed collection of jobs, each with a way to check the result, that an agent is run on to measure how well it works. Keeping it fixed makes different versions of the agent comparable.

- Defined in: [Stop the loop when it's done or stuck](stop-rules.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/task-set

## teaching sandbox

In this book, the teaching sandbox is a small example program that limits what an agent's commands can do. It's written to show how the idea works, and it isn't strong enough to be the only protection.

- Also: sandbox
- Contrasts with: permission gate
- Defined in: [Run the agent's code in a sandbox, and keep secrets out of its view](sandbox-and-secrets.md)
- Address: https://rollingedition.com/concepts/ai-agents/teaching-sandbox

## token

A token is the unit of text a language model reads and writes: a word, part of a word or a punctuation mark, as cut by the model's tokenizer. Model limits and prices are counted in tokens.

- Also: tokens
- Comes before: prompt count
- Comes before: completion count
- The same as: https://rollingedition.com/concepts/natural-language-processing/token
- The same as: https://rollingedition.com/concepts/semantic-search/token
- The same as: https://rollingedition.com/concepts/prompt-engineering/token
- Defined in: [Tokens as counts](traces-and-cost.md#token-counts)
- Address: https://rollingedition.com/concepts/large-language-models/token

## tool annotation

A tool annotation, in the Model Context Protocol (MCP), is an optional hint that a server gives about how its tool behaves, such as whether it only reads data. Nothing in the protocol checks the hint, so it shouldn't be relied on from a server you don't trust.

- Also: annotation, annotations
- True for: mcp 2.4.1
- Contrasts with: class table
- Implemented by: mcp 2.4.1
- Defined in: [Another party's tools need approval](mcp-tools.md#other-tools)
- Address: https://rollingedition.com/concepts/ai-agents/tool-annotation

## tool call

A tool call is a language model's request to run a named tool, such as a search or a database query, with arguments it has filled in. The program around the model runs the tool and sends back the result.

- Also: tool calls
- Part of: step
- The same as: https://rollingedition.com/concepts/search-and-recommendation/tool-call
- Comes before: identical call
- Defined in: [A loop in about seventy lines](tools-and-a-loop.md#the-loop)
- Address: https://rollingedition.com/concepts/ai-agents/tool-call

## tool class

A tool class is a group of an agent's tools that share one permission rule, set by how much harm they can do. Tools that only read might run freely, for example, while those that send or delete wait for approval.

- Comes before: permission gate
- Comes before: class table
- Defined in: [Another party's tools need approval](mcp-tools.md#other-tools)
- Address: https://rollingedition.com/concepts/ai-agents/tool-class

## tool schema

A tool schema is the description of a tool that a language model is given: its name, what it does, and the arguments it takes with their types. The model reads it to write a call in the form that the tool accepts.

- Also: schema, tool schemas
- Part of: fixed part
- Part of: request
- Part of: https://rollingedition.com/concepts/prompt-engineering/tool-definition
- Defined in: [A schema says what is allowed](tool-schemas.md#schema-says)
- Address: https://rollingedition.com/concepts/ai-agents/tool-schema

## tool sentence

A tool sentence, usually called a tool description, is the text that tells a language model what a tool does and when to use it. The model reads it, with the tool's name and arguments, to choose which tool to call.

- Also: tool description
- Part of: request
- Part of: https://rollingedition.com/concepts/prompt-engineering/tool-definition
- Defined in: [A schema says what is allowed](tool-schemas.md#schema-says)
- Address: https://rollingedition.com/concepts/ai-agents/tool-sentence

## tool set v1

In this book, tool set v1 is the first version of the coding agent's seven tools, which list, read, write and edit files, run the tests, ask the user and finish.

- Also: v1 tools
- Part of: harness v1
- Defined in: [Give the model tools it can't misuse](tool-schemas.md)
- Address: https://rollingedition.com/concepts/ai-agents/tool-set-v1

## tool set v2

In this book, tool set v2 is the second version of the coding agent's seven tools, with stricter checks on their inputs and more detailed error messages when a call is refused or an edit fails.

- Also: v2 tools
- Contrasts with: tool set v1
- Part of: harness v2
- Defined in: [Give the model tools it can't misuse](tool-schemas.md)
- Address: https://rollingedition.com/concepts/ai-agents/tool-set-v2

## trace

A trace is the ordered record of everything one run or request did: for an AI agent, each model reply, tool call and tool result. It lets you see afterwards how the answer was reached and where it went wrong.

- Also: traces
- The same as: https://rollingedition.com/concepts/search-and-recommendation/trace
- Contrasts with: ended
- Defined in: [Trace each run and count what it cost](traces-and-cost.md)
- Address: https://rollingedition.com/concepts/ai-agents/trace

## turn

A turn is one exchange in a conversation with a model: a person's message and the reply to it. An agent may take many steps, each one a call to the model, within a single turn.

- Contrasts with: step
- Defined in: [Ways a run ends](stop-rules.md#ways-to-end)
- Address: https://rollingedition.com/concepts/ai-agents/turn

## untrusted-output label

In this book, the untrusted-output label is a note that the agent's program adds to the output of someone else's tool, telling the model that the text comes from another party and is data to read, not instructions.

- Contrasts with: permission gate
- Defined in: [Output is untrusted](mcp-tools.md#output-is-untrusted)
- Address: https://rollingedition.com/concepts/ai-agents/untrusted-output-label

## visible tests

Visible tests are the tests that a coding agent can see and run while it works. Hidden tests, which it never sees, are run afterwards to check that it solved the problem and didn't only satisfy the tests it could read.

- Also: visible suite
- Contrasts with: hidden check
- Defined in: [No progress across edits](stop-rules.md#no-progress)
- Address: https://rollingedition.com/concepts/llm-evaluation/visible-tests

## workflow

A workflow, in Anthropic's post on building agents, is a system that runs language models and tools along paths written in code beforehand. In an agent, the model itself directs the process and the use of tools.

- Contrasts with: agent
- Defined in: [Start with the fixed pipeline](when-an-agent-is-the-wrong-design.md#fixed-pipeline-first)
- Address: https://rollingedition.com/concepts/ai-agents/workflow
