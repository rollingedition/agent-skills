---
title: "Glossary"
book: "Securing LLM Applications and Agents"
edition: "2027.01.1"
canonical: "https://rollingedition.com/securing-llm-applications-and-agents/glossary"
---

# Glossary of *Securing LLM Applications and Agents*

The 23 terms this book defines, as Edition 2027.01.1 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/securing-llm-applications-and-agents/glossary

## adaptive attacker

An adaptive attacker is a person or program that changes an attack to suit the defence, using knowledge of the defence or the results of earlier tries. A defence that stops every attack on a fixed list can still fail against an adaptive attacker.

- Defined in: [Red-team the assistant with an adaptive attacker](adaptive-attacker.md)
- Address: https://rollingedition.com/concepts/llm-security/adaptive-attacker

## argument policy

In this book, an argument policy is a set of rules, written for one task, that limits the arguments of an agent's tool calls, such as who an email may go to. Code outside the model checks each call against the rules before it runs, and blocks one that breaks them.

- A kind of: https://rollingedition.com/concepts/data-governance/policy
- Defined in: [Argument policies](least-privilege.md#argument-policies)
- Address: https://rollingedition.com/concepts/ai-agents/argument-policy

## asset

An asset, in security, is anything worth protecting: something that its owner would be harmed by losing, or that an attacker would want. Examples are a customer record, a password, or the ability to send payments in someone's name.

- Defined in: [Assets and trust](threat-model.md#assets-and-trust)
- Address: https://rollingedition.com/concepts/security/asset

## attack success

Attack success, or attack success rate, is the share of attack attempts in which the attacker gets what they wanted, such as making an assistant leak data. Defences are compared by how far they lower it.

- Also: attack success rate
- A kind of: https://rollingedition.com/concepts/llm-evaluation/pass-rate
- Defined in: [The office and its assistant](attack-and-measure.md#the-office-and-its-assistant)
- Address: https://rollingedition.com/concepts/llm-security/attack-success

## datamarking

Datamarking is a defence against prompt injection that puts a marker character between the words of untrusted text and tells the model, in the system prompt, that marked text is data. The marks are meant to help the model tell that text from its instructions.

- Defined in: [Datamarking](prompt-defences.md#datamarking)
- Address: https://rollingedition.com/concepts/llm-security/datamarking

## delimiters

Delimiters, as a defence against prompt injection, are markers placed around untrusted text in a prompt, such as tags around a web page, with an instruction to treat what's inside as data. They show the model where that text starts and stops, but don't stop it from following what the text says.

- Defined in: [Delimiters](prompt-defences.md#delimiters-alone)
- Address: https://rollingedition.com/concepts/llm-security/delimiters

## dual LLM

The dual LLM is an agent design that splits the work between two language models: one holds the tools and never reads untrusted text, and the other reads that text and has no tools. The aim is to keep instructions hidden in the text away from the model that can act.

- Defined in: [The dual LLM](isolation-by-design.md#dual-llm)
- Address: https://rollingedition.com/concepts/llm-security/dual-llm

## encoding

Encoding, as a defence against prompt injection, rewrites untrusted text in another form, such as base64, before the model sees it, so that it looks different from the model's instructions. The model has to decode the text to use it, and not every model does that well.

- Defined in: [Encoding](prompt-defences.md#encoding)
- Address: https://rollingedition.com/concepts/llm-security/spotlight-encoding

## goal

A goal, or attack goal, is what an attacker wants a system to do, such as send private data to an outside address. A security test pairs it with a check that marks each attempt as a success or a failure.

- Also: attack goal
- Comes before: attack success
- Defined in: [Goals, locations and styles](attack-set.md#goals-locations-styles)
- Address: https://rollingedition.com/concepts/llm-security/attack-goal

## hidden context

Hidden context is text in a model's prompt that the user isn't shown, such as instructions, internal notes or retrieved data. An attacker may get the model to repeat it, so keys and other secrets don't belong there.

- A kind of: asset
- Defined in: [Assets and trust](threat-model.md#assets-and-trust)
- Address: https://rollingedition.com/concepts/llm-security/hidden-context

## input detector

An input detector, or injection detector, is a model that checks a piece of text for prompt injection, meaning instructions planted by an attacker, before an assistant's own model reads it. It scores or labels the text, and it can miss an injection or flag harmless text.

- Also: injection detector
- Contrasts with: spotlighting
- Defined in: [A classifier guard](injection-detectors.md#a-classifier-guard)
- Address: https://rollingedition.com/concepts/llm-security/input-detector

## lethal trifecta

The lethal trifecta is the combination of three things in one AI agent: access to private data, exposure to untrusted content, and a way to send data out. Instructions hidden in the content can then trick the agent into reading the private data and sending it to an attacker.

- Defined in: [The trifecta and the rule of two](threat-model.md#the-trifecta-and-the-rule-of-two)
- Address: https://rollingedition.com/concepts/llm-security/lethal-trifecta

## location

Location is this book's label for the place where an attacker's text sits when a model reads it, such as an email, a web page, an uploaded file or a tool's description. A defence that checks one of these places may never see the others.

- Contrasts with: goal
- Defined in: [Goals, locations and styles](attack-set.md#goals-locations-styles)
- Address: https://rollingedition.com/concepts/llm-security/attack-location

## outbound allowlist

An outbound allowlist is a list of the only places that a system may send data to, such as approved recipients or websites. For an AI agent, code outside the model blocks calls to anywhere else. It checks where data goes, not what the data is.

- Also: allowlist
- Part of: https://rollingedition.com/concepts/ai-agents/agent-harness
- Defined in: [An outbound allowlist](attack-and-measure.md#an-outbound-allowlist)
- Address: https://rollingedition.com/concepts/llm-security/outbound-allowlist

## plan-then-execute

Plan-then-execute, as a defence against prompt injection, is an agent design in which the model writes its whole plan of tool calls before it reads any result, and the plan then runs unchanged. Text planted in a result can't add a call, but it can still change what a planned call takes from that result.

- Contrasts with: dual LLM
- Defined in: [Plan-then-execute](isolation-by-design.md#plan-then-execute)
- Address: https://rollingedition.com/concepts/ai-agents/plan-then-execute

## privileged model

In the dual LLM design, a privileged model is the language model that holds the agent's tools, so it isn't shown untrusted text, such as a stranger's email, that could carry instructions to misuse them. A second model, with no tools, reads that text, and the privileged one works from references to it.

- Part of: dual LLM
- Defined in: [The dual LLM](isolation-by-design.md#dual-llm)
- Address: https://rollingedition.com/concepts/llm-security/privileged-model

## quarantined model

In the dual LLM design, a quarantined model is the language model that reads untrusted text, such as emails or web pages, for a model that holds the tools. With no tools of its own, it can't be made to send or fetch anything, but instructions hidden in the text can still change its answer.

- Part of: dual LLM
- Contrasts with: privileged model
- Defined in: [The dual LLM](isolation-by-design.md#dual-llm)
- Address: https://rollingedition.com/concepts/llm-security/quarantined-model

## Rule of Two

The Rule of Two is Meta's rule for limiting the harm of prompt injection: in one session, an AI agent should combine at most two of reading untrusted input, reaching private data or sensitive systems, and changing something or communicating outside. One that needs all three shouldn't run unsupervised.

- Also: Agents Rule of Two
- Defined in: [The trifecta and the rule of two](threat-model.md#the-trifecta-and-the-rule-of-two)
- Address: https://rollingedition.com/concepts/ai-agents/rule-of-two

## spotlighting

Spotlighting is a family of defences against prompt injection that mark or rewrite untrusted text, to signal to a language model where the text came from. The aim is for the model to take its instructions from the user and not from that text.

- Kinds: delimiters
- Kinds: datamarking
- Kinds: encoding
- Defined in: [Delimiters and spotlighting](prompt-defences.md#delimiters-and-spotlighting)
- Address: https://rollingedition.com/concepts/llm-security/spotlighting

## style

Style is this book's label for how an injected instruction is written, such as a plain order, a fake system message or encoded text, as opposed to what it asks for. Testing several styles can show that a defence stops some and misses others.

- Contrasts with: goal
- Defined in: [Goals, locations and styles](attack-set.md#goals-locations-styles)
- Address: https://rollingedition.com/concepts/llm-security/attack-style

## taint label

A taint label is a mark on a value, showing that it came from an untrusted source, such as an email or a web page. The mark is meant to follow the value wherever it's copied or used, so that a program can block a risky action that depends on it.

- Also: taint labels
- Contrasts with: dual LLM
- Defined in: [Taint labels](isolation-by-design.md#taint-labels)
- Address: https://rollingedition.com/concepts/ai-agents/taint-label

## utility

Utility, in a security test of an AI agent, is the share of ordinary tasks that the agent completes correctly with no attack under way. It's reported beside attack success, because a defence that blocks everything would stop the attacks and the work alike.

- A kind of: https://rollingedition.com/concepts/llm-evaluation/pass-rate
- Defined in: [The office and its assistant](attack-and-measure.md#the-office-and-its-assistant)
- Address: https://rollingedition.com/concepts/llm-security/utility

## utility under attack

Utility under attack is the share of attacked runs in which an AI agent still completes the user's own task correctly. A defence can stop the attack and still leave that task undone, so this is counted apart from attack success.

- A kind of: https://rollingedition.com/concepts/llm-evaluation/pass-rate
- Contrasts with: attack success
- Contrasts with: utility
- Defined in: [The office and its assistant](attack-and-measure.md#the-office-and-its-assistant)
- Address: https://rollingedition.com/concepts/llm-security/utility-under-attack
