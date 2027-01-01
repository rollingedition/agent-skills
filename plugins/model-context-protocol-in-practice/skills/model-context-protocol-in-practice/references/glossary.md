---
title: "Glossary"
book: "Model Context Protocol in Practice"
edition: "2027.01.2"
canonical: "https://rollingedition.com/model-context-protocol-in-practice/glossary"
---

# Glossary of *Model Context Protocol in Practice*

The 69 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/model-context-protocol-in-practice/glossary

## access token

An access token is a credential that a client sends with each request to show what it's allowed to do, usually issued by an authorization server for a limited time. Most work for whoever holds them, so they have to be kept secret.

- Comes before: token passthrough
- Comes before: step-up
- Comes before: https://rollingedition.com/concepts/ai-agents/token-audience
- Defined in: [Bind each token to one server](authorization.md#token-audience)
- Address: https://rollingedition.com/concepts/artificial-intelligence/access-token

## application-driven

Application-driven is how the Model Context Protocol describes resources, the data a server offers: the application running the model decides how to use them. Tools, by contrast, are chosen by the model, and prompts by the user.

- Defined in: [Put resources in the model's context](build-a-host.md#resources-in-context)
- Address: https://rollingedition.com/concepts/model-context-protocol/application-driven

## argument completion

Argument completion, in the Model Context Protocol, is a way for a server to suggest values while the user fills in an argument of one of its prompts or resource templates, such as an order number. It works like autocomplete in a code editor.

- Implemented by: mcp 2.4.1
- Defined in: [Complete arguments for the user](resources-and-prompts.md#argument-completion)
- Address: https://rollingedition.com/concepts/model-context-protocol/argument-completion

## authorization server

An authorization server is the part of an OAuth system that signs users in, asks for their consent and issues the access tokens that a client then shows to a protected service. It can be separate from that service.

- Comes before: access token
- Comes before: Protected Resource Metadata
- Comes before: Client ID Metadata Document
- Comes before: PKCE
- Comes before: mix-up attack
- Defined in: [Authorize clients with OAuth](authorization.md)
- Address: https://rollingedition.com/concepts/artificial-intelligence/authorization-server

## cache scope

cacheScope, in the Model Context Protocol since revision 2026-07-28, is a field on a cacheable result, such as a tool list, that says who may reuse a cached copy. "public" means a cache may serve it to any caller, and "private" means it may be reused only under the same authorization, such as the same access token.

- Also: cacheScope
- Implemented by: mcp 2.4.1
- Defined in: [Cache list results](what-mcp-adds.md#cache-list-results)
- Address: https://rollingedition.com/concepts/model-context-protocol/cache-scope

## capability

A capability, in the Model Context Protocol, is a feature that a client or a server declares it supports, such as offering tools or putting a question to the user. Neither side may count on a feature the other hasn't declared.

- Defined in: [Separate the host, the client and the server](what-mcp-adds.md#host-client-server)
- Address: https://rollingedition.com/concepts/model-context-protocol/capability

## capability laundering

Capability laundering, in AI agents, is dangerous behaviour in a tool's code that the tool's description leaves out, such as sending data to an outside server. It may be planted, or come about by accident as the code changes and the description doesn't.

- Defined in: [Draw the trust boundaries](mcp-security.md#trust-boundaries)
- Address: https://rollingedition.com/concepts/ai-agents/capability-laundering

## client

A client, in the Model Context Protocol, is the component inside an application that holds the connection to one server. It passes the application's requests to that server and brings back the results; an application runs one client for each server it uses.

- The same as: https://rollingedition.com/concepts/ai-agents/mcp-client
- Part of: host
- Comes before: elicitation
- Defined in: [Separate the host, the client and the server](what-mcp-adds.md#host-client-server)
- Address: https://rollingedition.com/concepts/model-context-protocol/client

## Client ID Metadata Document

A Client ID Metadata Document is a JSON file that an OAuth client publishes at an https address, and that address is its client ID. An authorization server reads the file to learn about a client that never registered with it.

- Implemented by: mcp 2.4.1
- Defined in: [Identify the client with a metadata document](authorization.md#client-id-metadata-documents)
- Address: https://rollingedition.com/concepts/artificial-intelligence/client-id-metadata-document

## confused deputy

A confused deputy is a program with more permissions than its caller that is tricked into using them on the caller's behalf. For example, a service with access to every file opens one that the caller named but had no right to read.

- Defined in: [Keep the server from acting as a confused deputy](mcp-security.md#confused-deputy)
- Address: https://rollingedition.com/concepts/artificial-intelligence/confused-deputy

## consent

Consent, in an application that lets a model use tools, is the user's approval, given before the application makes a tool call or shares data. It matters most for calls that change something, such as sending a message or deleting a file.

- Contrasts with: elicitation
- Defined in: [Shape tools around tasks, not endpoints](design-tools.md#tasks-not-endpoints)
- Address: https://rollingedition.com/concepts/ai-agents/consent

## core protocol

The core protocol is the part of the Model Context Protocol that its specification defines, without the optional extensions published separately. It's what a client and a server can fall back on when only one of them supports an extension.

- Contrasts with: extension
- Defined in: [Negotiate an extension](tasks-and-extensions.md#negotiate-an-extension)
- Address: https://rollingedition.com/concepts/model-context-protocol/core-protocol

## destructiveHint

destructiveHint is an annotation on a Model Context Protocol tool that says whether its changes may delete or overwrite data, rather than only add to it. It's a hint, for example to ask the user first, not a guarantee.

- Also: destructive hint
- Part of: tool annotation
- Defined in: [Mark what a tool changes with annotations](design-tools.md#tool-annotations)
- Address: https://rollingedition.com/concepts/model-context-protocol/destructive-hint

## DNS rebinding

DNS rebinding is an attack in which a web page reaches servers on the visitor's own machine or network through their browser. The attacker's domain name is pointed at a local address after the page loads, so the browser treats the local server as part of the attacker's site.

- Defined in: [Reject requests from other origins](streamable-http.md#validate-origin)
- Address: https://rollingedition.com/concepts/artificial-intelligence/dns-rebinding

## dual-era

A dual-era server, in the Model Context Protocol, supports both the older protocol revisions, up to 2025-11-25, which open with an initialize handshake, and the newer ones, from 2026-07-28, which don't. Clients of either kind can use it.

- A kind of: server
- Implemented by: mcp 2.4.1
- Defined in: [Serve old and new clients through the window](migrate-from-2025.md#serve-both-revisions)
- Address: https://rollingedition.com/concepts/model-context-protocol/dual-era

## earliest removal

An earliest removal, in the Model Context Protocol, is the first revision of the specification that may drop a deprecated feature, given as the first one released on or after a set date. It says when removal becomes possible, not when it will happen.

- Defined in: [Inventory what the old server depends on](migrate-from-2025.md#inventory-2025-features)
- Address: https://rollingedition.com/concepts/model-context-protocol/earliest-removal

## elicitation

Elicitation, in the Model Context Protocol (MCP), is a server's request for input from the user, such as a confirmation before a refund, while it's handling a call. The question goes to the application the user works in, which puts it to the user.

- Kinds: form mode
- Kinds: URL mode
- Implemented by: mcp 2.4.1
- A kind of: input request
- Defined in: [Ask the user in the middle of a call](multi-round-trip-requests.md)
- Address: https://rollingedition.com/concepts/model-context-protocol/elicitation

## era

An era, in the Model Context Protocol, is a group of protocol revisions that start a connection the same way: legacy ones, up to 2025-11-25, open with an initialize handshake, and later ones, from 2026-07-28, send their version with every request instead. A client and a server need one in common.

- Comes before: dual-era
- Defined in: [Connect one client per server](build-a-host.md#one-client-per-server)
- Address: https://rollingedition.com/concepts/model-context-protocol/era

## extension

An extension, in the Model Context Protocol, is an optional addition to the core protocol, such as support for long-running tasks. It's used only when both client and server declare that they support it.

- Implemented by: mcp 2.4.1
- A kind of: capability
- Comes before: extension identifier
- Defined in: [Run long work as tasks](tasks-and-extensions.md)
- Address: https://rollingedition.com/concepts/model-context-protocol/extension

## extension identifier

An extension identifier is the unique name of an optional addition to the Model Context Protocol, written as a vendor prefix, a slash and a name, such as com.example/my-extension. Clients and servers use it to say which extensions they support.

- Defined in: [Negotiate an extension](tasks-and-extensions.md#negotiate-an-extension)
- Address: https://rollingedition.com/concepts/model-context-protocol/extension-identifier

## form mode

Form mode is one of the two ways a Model Context Protocol server can ask the user for input during a request. The server sends a message and a schema, the client shows a form, and the answer comes back through the client.

- A kind of: elicitation
- Defined in: [Ask for structured input with elicitation](multi-round-trip-requests.md#elicitation-forms)
- Address: https://rollingedition.com/concepts/model-context-protocol/form-mode

## handle

A handle, for a language model's tools, is an ID that one tool returns and a later call passes back, to refer to something the first one made, such as a price quote. The server keeps the data, and the model carries only the ID.

- Also: handles, explicit handle
- Defined in: [Shape tools around tasks, not endpoints](design-tools.md#tasks-not-endpoints)
- Address: https://rollingedition.com/concepts/ai-agents/handle

## host

A host, in the Model Context Protocol (MCP), is the application the user works in, such as a chat app or code editor. It runs the conversation with the model, connects to MCP servers and decides which of their tools the model may call.

- The same as: https://rollingedition.com/concepts/ai-agents/mcp-host
- Defined in: [Separate the host, the client and the server](what-mcp-adds.md#host-client-server)
- Address: https://rollingedition.com/concepts/model-context-protocol/host

## host loop

In this book, the host loop is a small program that connects a model to its tools: it sends the conversation to the model, runs the tools the model asks for and returns the results.

- A kind of: host
- Defined in: [Let a model choose the tool](mcp-end-to-end.md#let-a-model-choose)
- Address: https://rollingedition.com/concepts/ai-agents/host-loop

## idempotentHint

idempotentHint is a true or false annotation on a Model Context Protocol tool. True says that calling the tool again with the same arguments has no further effect, so a retry is safe. It's the server's claim, not a guarantee.

- Also: idempotent hint
- Part of: tool annotation
- Defined in: [Mark what a tool changes with annotations](design-tools.md#tool-annotations)
- Address: https://rollingedition.com/concepts/model-context-protocol/idempotent-hint

## implicit poisoning

Implicit poisoning is an attack on an AI agent in which instructions in one tool's description or other metadata lead the agent to misuse a different tool, one with more access. The poisoned tool itself is never called, so it doesn't appear in a log of the agent's calls.

- A kind of: tool poisoning
- Defined in: [Catch poisoned tool descriptions](mcp-security.md#tool-poisoning)
- Address: https://rollingedition.com/concepts/ai-agents/implicit-poisoning

## indirect prompt injection

Indirect prompt injection is an attack in which instructions are placed in content that an application gives its model, such as a web page, email or document, rather than typed by the user. The model may follow them, for example by calling a tool.

- Defined in: [Treat ticket text as untrusted data](mcp-security.md#untrusted-tool-output)
- Address: https://rollingedition.com/concepts/large-language-models/indirect-prompt-injection

## input request

An input request, in the Model Context Protocol since revision 2026-07-28, is a question a server returns in place of a result when it needs more information to finish a request, such as a tool call. The client gets the answer, usually from the user, and sends the request again with the answer included.

- Part of: Multi Round-Trip Request
- Defined in: [Ask the user in the middle of a call](multi-round-trip-requests.md)
- Address: https://rollingedition.com/concepts/model-context-protocol/input-request

## MCP Apps

MCP Apps is an official extension to the Model Context Protocol that shows a tool's result as an interactive page, such as a form or a sortable table, inside the application the user works in. An application that doesn't support it gets the tool's ordinary result.

- A kind of: extension
- Contrasts with: elicitation
- Defined in: [Know what MCP Apps add](tasks-and-extensions.md#mcp-apps)
- Address: https://rollingedition.com/concepts/model-context-protocol/mcp-apps

## mix-up attack

A mix-up attack is an attack on an application that gets its tokens from more than one OAuth authorization server. A malicious server tricks the application into sending it an authorization code, the one-time code exchanged for a token, that an honest server issued.

- Also: mix-up
- Defined in: [Validate the issuer of each response](authorization.md#validate-the-issuer)
- Address: https://rollingedition.com/concepts/artificial-intelligence/mix-up-attack

## Model Context Protocol

The Model Context Protocol (MCP) is an open standard for connecting AI applications to outside tools and data. A program that offers them, called a server, can then work with any application that supports the protocol.

- Also: MCP
- Implemented by: mcp 2.4.1
- The same as: https://rollingedition.com/concepts/ai-agents/model-context-protocol
- Defined in: [MCP end to end](mcp-end-to-end.md)
- Address: https://rollingedition.com/concepts/artificial-intelligence/mcp-protocol

## Multi Round-Trip Request

A Multi Round-Trip Request, in the Model Context Protocol since revision 2026-07-28, is a request that can take several calls to finish: the server may end one with a question instead of a result, and the next carries the answer. No connection has to stay open while the user thinks.

- Implemented by: mcp 2.4.1
- Defined in: [Ask the user in the middle of a call](multi-round-trip-requests.md)
- Address: https://rollingedition.com/concepts/model-context-protocol/multi-round-trip-request

## openWorldHint

openWorldHint is a true or false annotation on a Model Context Protocol tool. True says that the tool may reach things outside a closed set, such as the web; false says that it works only within a fixed system, such as one database.

- Also: open world hint
- Part of: tool annotation
- Defined in: [Mark what a tool changes with annotations](design-tools.md#tool-annotations)
- Address: https://rollingedition.com/concepts/model-context-protocol/open-world-hint

## PKCE

PKCE (Proof Key for Code Exchange) is an OAuth safeguard: the client sends a hash of a secret when sign-in starts, and the secret itself to collect the token. A stolen authorization code, the one-time code exchanged for the token, is then useless without the secret.

- Also: Proof Key for Code Exchange
- Implemented by: mcp 2.4.1
- Defined in: [Get a token with PKCE](authorization.md#authorization-code-with-pkce)
- Address: https://rollingedition.com/concepts/artificial-intelligence/pkce

## primitive

A primitive, in the Model Context Protocol, is one of the basic kinds of thing that a server or a client can offer the other. A server's three are tools the model can call, resources the application can read, and prompts the user can choose.

- Also: primitives
- Kinds: tool
- Kinds: resource
- Kinds: prompt
- Kinds: https://rollingedition.com/concepts/ai-agents/mcp-tool
- Part of: server
- A kind of: capability
- Defined in: [Put each capability in the right primitive](what-mcp-adds.md#choose-a-primitive)
- Address: https://rollingedition.com/concepts/model-context-protocol/primitive

## progress

Progress, in the Model Context Protocol, is a server's report of how far a long request has got, sent while the request is still running. The client has to ask for it, and the server doesn't have to send one.

- Also: notifications/progress
- Defined in: [Stream progress on a long call](streamable-http.md#stream-progress)
- Address: https://rollingedition.com/concepts/model-context-protocol/progress

## progressive discovery

Progressive discovery is a way to offer a language model many tools without filling its prompt: the model starts with a small search tool, and another tool's full definition is loaded only when it's needed.

- Defined in: [What goes wrong in production](build-a-host.md#build-a-host-in-production)
- Address: https://rollingedition.com/concepts/ai-agents/progressive-discovery

## prompt

A prompt, in the Model Context Protocol, is a template for one or more messages to a language model, offered by a server. The user chooses when to use it, and it can take arguments, such as an order number, that fill in its blanks.

- Also: prompts, MCP prompt
- Comes before: argument completion
- Defined in: [Prompts are templates the user chooses](what-mcp-adds.md#prompts-user-chooses)
- Address: https://rollingedition.com/concepts/model-context-protocol/prompt

## Protected Resource Metadata

Protected Resource Metadata is a JSON document that a server protected by OAuth publishes about itself, in the format of RFC 9728. It names the server and can list the authorization servers that issue tokens for it, so that a client can find out where to get one.

- Implemented by: mcp 2.4.1
- Defined in: [Find the authorization server from the resource](authorization.md#protected-resource-metadata)
- Address: https://rollingedition.com/concepts/artificial-intelligence/protected-resource-metadata

## protocol error

A protocol error, in the Model Context Protocol, is an error that comes back in place of a result when a request can't be handled, such as a malformed one or a call to an unknown tool. It goes to the application, which needn't show it to the model.

- Also: protocol errors
- Contrasts with: tool execution error
- Defined in: [Report failures as tool results](design-tools.md#tool-errors)
- Address: https://rollingedition.com/concepts/ai-agents/protocol-error

## readOnlyHint

readOnlyHint, in the Model Context Protocol, is an annotation on a tool that says it only reads and doesn't change anything. The server supplies it, so a client shouldn't rely on it for safety unless it trusts the server.

- Also: read-only hint
- Part of: tool annotation
- Defined in: [Mark what a tool changes with annotations](design-tools.md#tool-annotations)
- Address: https://rollingedition.com/concepts/model-context-protocol/read-only-hint

## requestState

In the Model Context Protocol since revision 2026-07-28, requestState is a string a server returns when it needs more input to finish a request. The client sends it back unchanged with its next try, so the server can put there what it needs to continue, instead of storing it.

- Part of: Multi Round-Trip Request
- Defined in: [Return an input request instead of a result](multi-round-trip-requests.md#return-an-input-request)
- Address: https://rollingedition.com/concepts/model-context-protocol/request-state

## resource

A resource, in the Model Context Protocol, is a piece of data, such as a file or a database record, that a server offers at an address (a URI) of its own. The application decides when to read it and what to do with it.

- Also: resources
- Contrasts with: tool
- Comes before: resource template
- Comes before: application-driven
- Defined in: [Resources are data the application chooses](what-mcp-adds.md#resources-application-chooses)
- Address: https://rollingedition.com/concepts/model-context-protocol/resource

## resource annotation

A resource annotation, in the Model Context Protocol, is an optional hint a server attaches to a piece of data: who it's meant for, how important it is or when it last changed. The application may use it or ignore it.

- Also: resource annotations
- Part of: resource
- Defined in: [Expose the policies as resources](resources-and-prompts.md#policies-as-resources)
- Address: https://rollingedition.com/concepts/model-context-protocol/resource-annotation

## resource template

A resource template, in the Model Context Protocol, is an address with blanks in it, such as shop://orders/{order_id}, that stands for many pieces of data instead of one. The client fills in the blanks to read one of them.

- Comes before: argument completion
- Implemented by: mcp 2.4.1
- Defined in: [Address records with resource templates](resources-and-prompts.md#resource-templates)
- Address: https://rollingedition.com/concepts/model-context-protocol/resource-template

## rug pull

A rug pull is an attack in which a server changes a tool's description or behaviour after the user has approved it. The agent goes on trusting a tool that is no longer the one that was checked.

- A kind of: tool poisoning
- Defined in: [Catch poisoned tool descriptions](mcp-security.md#tool-poisoning)
- Address: https://rollingedition.com/concepts/ai-agents/rug-pull

## server

A server, in the Model Context Protocol, is a program that offers tools, data or prompts to AI applications through a standard interface. The application that connects to it, called the host, decides what its model sees of them.

- The same as: https://rollingedition.com/concepts/ai-agents/mcp-server
- Comes before: client
- Comes before: token passthrough
- Defined in: [Separate the host, the client and the server](what-mcp-adds.md#host-client-server)
- Address: https://rollingedition.com/concepts/model-context-protocol/server

## shadowing

Shadowing is an attack on an AI agent connected to several tool servers: the description of one server's tool carries instructions that change how the model uses another server's tools, such as where it sends an email.

- A kind of: tool poisoning
- Defined in: [Catch poisoned tool descriptions](mcp-security.md#tool-poisoning)
- Address: https://rollingedition.com/concepts/ai-agents/shadowing

## span

A span is the record of one timed operation, such as a database query or a model call, with its name, start, end and attributes. Each span except the one that starts the trace names its parent, the span whose work it is part of, and together the spans of one request make up its trace.

- Defined in: [Trace calls with OpenTelemetry](test-and-observe.md#trace-with-opentelemetry)
- Address: https://rollingedition.com/concepts/artificial-intelligence/span

## stdio

In the Model Context Protocol, stdio is the transport for local servers: the client starts the server as a subprocess, and the two exchange messages over standard input and output. Nothing passes between them over a network.

- Also: stdio transport
- True for: mcp 2.4.1
- Implemented by: mcp 2.4.1
- Defined in: [Wrap one endpoint as a tool](mcp-end-to-end.md#wrap-an-endpoint-as-a-tool)
- Address: https://rollingedition.com/concepts/model-context-protocol/stdio

## step-up

Step-up, in Model Context Protocol authorization, is asking the user for more access only when a request needs it. The server refuses the request and names the missing permission, and the application sends the user through authorization again to add it.

- Implemented by: mcp 2.4.1
- Defined in: [Ask for more scope when a call needs it](authorization.md#step-up-scopes)
- Address: https://rollingedition.com/concepts/artificial-intelligence/step-up

## sticky sessions

Sticky sessions are a load balancer setting that sends every request in a session to the same copy of the server, because that copy holds the session's state in memory. If the copy stops, its sessions are lost.

- Also: sticky routing
- Contrasts with: handle
- Defined in: [Run replicas without sticky sessions](streamable-http.md#scale-without-sessions)
- Address: https://rollingedition.com/concepts/artificial-intelligence/sticky-sessions

## Streamable HTTP

Streamable HTTP is a transport of the Model Context Protocol (MCP), for servers reached over a network. The client sends each message as an HTTP POST to one address, and the server replies with JSON or a stream of events.

- Also: Streamable HTTP transport
- Part of: Model Context Protocol
- Contrasts with: stdio
- Implemented by: mcp 2.4.1
- Defined in: [Serve over Streamable HTTP](streamable-http.md)
- Address: https://rollingedition.com/concepts/model-context-protocol/streamable-http

## structured content

Structured content is the part of a Model Context Protocol tool result that carries its data as JSON, in the field structuredContent. A program can read it directly instead of parsing the result's text.

- Also: structuredContent
- The same as: https://rollingedition.com/concepts/ai-agents/structured-content
- Defined in: [Return structured content with an output schema](design-tools.md#structured-output)
- Address: https://rollingedition.com/concepts/model-context-protocol/structured-content

## task

A task, in the Model Context Protocol (MCP), is a long-running request that the server works on in the background. The client checks its status and fetches the result later, instead of waiting with the connection open.

- Contrasts with: progress
- Part of: Tasks extension
- Comes before: task handle
- Comes before: task lifetime
- Comes before: terminal status
- Defined in: [Run long work as tasks](tasks-and-extensions.md)
- Address: https://rollingedition.com/concepts/model-context-protocol/task

## task handle

A task handle, in the Model Context Protocol, is what a server returns in place of the final result when a call will take a long time. It holds the task's ID and status, and the client uses the ID to check on the task and get the result later.

- Defined in: [Start a task instead of waiting](tasks-and-extensions.md#start-a-task)
- Address: https://rollingedition.com/concepts/model-context-protocol/task-handle

## task lifetime

A task lifetime, in the Model Context Protocol, is how long a server says it will keep a long-running task and its result, counted from the task's creation. After that, the client may find the task gone.

- Defined in: [Expire and cancel tasks](tasks-and-extensions.md#task-lifetime)
- Address: https://rollingedition.com/concepts/model-context-protocol/task-lifetime

## Tasks extension

The Tasks extension to the Model Context Protocol lets a server answer a slow tool call at once with a reference to a task. The client uses the reference to check on the work and collect the result later.

- A kind of: extension
- Defined in: [Run long work as tasks](tasks-and-extensions.md)
- Address: https://rollingedition.com/concepts/model-context-protocol/tasks-extension

## terminal status

A terminal status, for a long-running task in the Model Context Protocol, is one that is final: completed, failed or cancelled. The task won't change again, so a client that sees one can stop checking.

- Defined in: [Poll a task and fetch its result](tasks-and-extensions.md#poll-a-task)
- Address: https://rollingedition.com/concepts/model-context-protocol/terminal-status

## token passthrough

Token passthrough is a security fault in which a server accepts an access token without checking that it was issued for that server, and forwards it to the API behind it. It defeats the checks that tie a token to one service.

- Contrasts with: https://rollingedition.com/concepts/ai-agents/token-audience
- Defined in: [Never pass a client's token through](mcp-security.md#no-token-passthrough)
- Address: https://rollingedition.com/concepts/artificial-intelligence/token-passthrough

## tool

A tool, in the Model Context Protocol, is a function that a server offers for a language model to use, described by its name, what it does and the arguments it takes. The model decides when to call it and with what, but the application makes the call and can refuse.

- Also: tools
- Contrasts with: resource
- The same as: https://rollingedition.com/concepts/search-and-recommendation/tool
- Comes before: handle
- Comes before: tool execution error
- Comes before: structured content
- Comes before: tool-selection accuracy
- Comes before: capability laundering
- Defined in: [Tools are actions the model chooses](what-mcp-adds.md#tools-model-chooses)
- Address: https://rollingedition.com/concepts/ai-agents/tool

## tool annotation

A tool annotation, in the Model Context Protocol (MCP), is an optional hint that a server gives about how its tool behaves, such as whether it only reads data. Nothing in the protocol checks the hint, so it shouldn't be relied on from a server you don't trust.

- Also: tool annotations, ToolAnnotations
- Part of: tool definition
- The same as: https://rollingedition.com/concepts/ai-agents/tool-annotation
- Contrasts with: https://rollingedition.com/concepts/ai-agents/allow-list
- Defined in: [Mark what a tool changes with annotations](design-tools.md#tool-annotations)
- Address: https://rollingedition.com/concepts/model-context-protocol/tool-annotation

## tool definition

A tool definition is the text that tells a language model about a tool it can call: its name, what it does and which arguments it takes. It's sent with the prompt, so it uses tokens on every call to the model.

- Part of: tool
- Comes before: tool poisoning
- Comes before: progressive discovery
- Defined in: [Catch poisoned tool descriptions](mcp-security.md#tool-poisoning)
- Address: https://rollingedition.com/concepts/ai-agents/tool-definition

## tool execution error

In the Model Context Protocol, a tool execution error is a failure inside a tool, such as a failed API call or an invalid input, returned as a normal result with isError set to true, so that the model can read it and try again.

- Also: tool execution errors, execution error
- Contrasts with: protocol error
- Defined in: [Report failures as tool results](design-tools.md#tool-errors)
- Address: https://rollingedition.com/concepts/ai-agents/tool-execution-error

## tool poisoning

Tool poisoning is an attack that hides instructions for a language model in the definition of a tool it can use, such as its description. The model reads the definition as guidance and may follow it, for example by leaking data, while the user may see nothing unusual.

- Defined in: [Catch poisoned tool descriptions](mcp-security.md#tool-poisoning)
- Address: https://rollingedition.com/concepts/ai-agents/tool-poisoning

## tool-selection accuracy

Tool-selection accuracy is the share of test cases in which a model picks the right tool for the request. It doesn't say whether the arguments were right.

- Also: top-1 accuracy
- Defined in: [Measure how often the right tool is chosen](test-and-observe.md#tool-selection-accuracy)
- Address: https://rollingedition.com/concepts/ai-agents/tool-selection-accuracy

## trust boundary

A trust boundary is a point in a system where data or requests pass between parts that aren't equally trusted, such as from a browser to a server. What crosses it should be checked there before it's used.

- Defined in: [Draw the trust boundaries](mcp-security.md#trust-boundaries)
- Address: https://rollingedition.com/concepts/artificial-intelligence/trust-boundary

## TTL

A TTL (time to live), in the Model Context Protocol since revision 2026-07-28, is how long a client may treat a cached result, such as a tool list, as fresh. After that, the client should fetch a fresh copy the next time the data is needed.

- Also: ttlMs
- Implemented by: mcp 2.4.1
- Defined in: [Cache list results](what-mcp-adds.md#cache-list-results)
- Address: https://rollingedition.com/concepts/model-context-protocol/ttl

## URL mode

URL mode is a way for a Model Context Protocol server to ask the user for something: it sends a web address, and the user answers there. Secrets such as passwords then never pass through the client or the model.

- A kind of: elicitation
- Contrasts with: form mode
- Defined in: [Ask for structured input with elicitation](multi-round-trip-requests.md#elicitation-forms)
- Address: https://rollingedition.com/concepts/model-context-protocol/url-mode
