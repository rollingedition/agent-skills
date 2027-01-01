---
title: "Glossary"
book: "Observability for LLM Applications"
edition: "2027.01.2"
canonical: "https://rollingedition.com/observability-for-llm-applications/glossary"
---

# Glossary of *Observability for LLM Applications*

The 78 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/observability-for-llm-applications/glossary

## agent-invocation span

In tracing, an agent-invocation span records one run of an AI agent, from the request it receives to its final answer. The spans for the model calls and tool calls it makes usually sit beneath it.

- A kind of: span
- Defined in: [Span types for each step](name-spans.md#span-types-for-each-step)
- Address: https://rollingedition.com/concepts/llm-observability/agent-invocation-span

## attribute

An attribute, in OpenTelemetry, is a key with a value, recorded on a span, a metric or another piece of telemetry to describe it. The key gen_ai.request.model, for example, holds the name of the model that was called. Queries filter and group by attributes.

- Part of: span
- Part of: resource
- Comes before: semantic convention
- Comes before: requirement level
- Comes before: cardinality
- Comes before: redaction
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/attribute

## automatic instrumentation

Automatic instrumentation collects telemetry from an application with no change to its source code, for example through a program that starts the app and patches the libraries it calls.

- Defined in: [A call through the client](client-library-instrumentation.md#a-call-through-the-client)
- Address: https://rollingedition.com/concepts/llm-observability/automatic-instrumentation

## backend

A backend, in observability, is the service that receives traces, metrics or logs from running applications, stores them and answers queries over them. Dashboards and alerts are built on it.

- Comes before: retention
- Defined in: [The exporter sends each span over OTLP](send-to-a-backend.md#otlp-over-http)
- Address: https://rollingedition.com/concepts/llm-observability/backend

## baggage

Baggage, in OpenTelemetry, is a set of key-value pairs, such as the version of the calling service, that is passed along with a request from service to service. Each service can read the pairs and add them to its own logs and traces.

- True for: opentelemetry-api 1.46.2
- Defined in: [What goes in baggage](across-processes.md#what-goes-in-baggage)
- Address: https://rollingedition.com/concepts/llm-observability/baggage

## burn rate

The burn rate is how fast a service is using up its error budget, the amount of failure its reliability target allows. A rate of 1 uses the whole budget exactly by the end of the target's period; a rate of 10 uses it ten times as fast.

- Computed from: error budget
- Computed from: failed message
- Defined in: [Service-level objectives](alerts-on-metrics.md#service-level-objectives)
- Address: https://rollingedition.com/concepts/llm-observability/burn-rate

## cached input tokens

Cached input tokens are the tokens of a prompt that the model's server had already processed for an earlier request and reused from its cache. They count as input tokens too, and get a count of their own because they're usually cheaper and faster than tokens processed anew.

- Part of: input tokens
- Defined in: [Three counts for each call](tokens-and-cost.md#three-token-counts)
- Address: https://rollingedition.com/concepts/llm-observability/cached-input-tokens

## cardinality

Cardinality, for a metric, is the number of distinct combinations of attribute values it is recorded with. Each combination is stored and queried as a series of its own, so a label such as a user ID can make a metric slow and costly.

- Measured from: metric
- Defined in: [Cardinality](alerts-on-metrics.md#cardinality)
- Address: https://rollingedition.com/concepts/llm-observability/cardinality

## collector

A collector, in OpenTelemetry, is a separate program that receives telemetry from applications, can filter or change it, and sends it on to one or more backends. It keeps those jobs out of the applications themselves.

- Also: OpenTelemetry Collector
- Contrasts with: backend
- Defined in: [The exporter sends each span over OTLP](send-to-a-backend.md#otlp-over-http)
- Address: https://rollingedition.com/concepts/llm-observability/collector

## content capture

Content capture is a setting in tools that monitor language model applications: when on, they record the full text of prompts and replies, not only timings and token counts. It is often off by default because that text can hold personal data.

- True for: opentelemetry-instrumentation-genai-openai 1.3b0
- Part of: instrumentation library
- Defined in: [The capture switch](client-library-instrumentation.md#the-capture-switch)
- Address: https://rollingedition.com/concepts/llm-observability/content-capture

## context propagation

Context propagation is passing the identity of the current trace and span along with a request, often in an HTTP header, from one process or service to the next. It lets the spans that each one records join up into a single trace.

- Comes before: baggage
- Defined in: [The MCP SDK writes traceparent into _meta](across-processes.md#traceparent-in-meta)
- Address: https://rollingedition.com/concepts/llm-observability/context-propagation

## cost

Cost, for a call to a language model, is the money it comes to: the number of tokens of each kind, such as uncached input, cached input and output, multiplied by that kind's price when the call was made.

- Contrasts with: https://rollingedition.com/concepts/ai-agents/cost
- Contrasts with: https://rollingedition.com/concepts/artificial-intelligence/machine-cost-per-message
- Computed from: token count
- Computed from: price table
- Defined in: [Cost by route and step](tokens-and-cost.md#cost-per-route)
- Address: https://rollingedition.com/concepts/llm-observability/cost

## cost attribution

Cost attribution is assigning what a system spends to the parts that caused it, such as a step, a feature or a user. It shows which of them the money goes to.

- Computed from: cost
- Defined in: [Cost by route and step](tokens-and-cost.md#cost-per-route)
- Address: https://rollingedition.com/concepts/llm-observability/cost-attribution

## counter

A counter is a metric that only goes up while a program runs, such as the number of requests served or tokens used. It starts again from zero when the program restarts, so it's usually read as the amount added over a period.

- A kind of: metric
- Defined in: [Summing spans double counts](tokens-and-cost.md#totals-from-metrics-not-spans)
- Address: https://rollingedition.com/concepts/llm-observability/counter

## critical path

The critical path is the chain of steps in a trace that determines when the whole request finishes. Making any step outside it faster doesn't make the request finish sooner, so it shows where speeding things up is worthwhile.

- Computed from: span
- Defined in: [The critical path sets the end time](latency-sources.md#the-critical-path)
- Address: https://rollingedition.com/concepts/llm-observability/critical-path

## detached root

In this book, a detached root is a span that started without its parent's context, so it began a new trace of its own instead of joining the trace of the request it belongs to.

- A kind of: span
- Defined in: [Context is lost at a thread boundary](across-processes.md#lost-context)
- Address: https://rollingedition.com/concepts/llm-observability/detached-root

## Development status

In OpenTelemetry, Development is the earliest maturity status of a specification or convention, before it is declared stable: its names and structure may change in any release.

- Also: Development
- Defined in: [The standard at a Development version](name-spans.md#the-standard-at-v0-1-0)
- Address: https://rollingedition.com/concepts/llm-observability/stability-status

## error

In tracing, an error is a failure that ends an operation, such as a timeout. It is recorded by setting the status of the operation's span, its record in the trace, to ERROR.

- Also: errors
- Computed from: span status
- Defined in: [How a span records failure](find-the-failure.md#how-a-span-records-failure)
- Address: https://rollingedition.com/concepts/llm-observability/error

## error budget

An error budget is the amount of failure that a service-level objective, a target for reliability, allows over its period: a target of 99.9% leaves 0.1% of requests that may fail.

- Computed from: objective
- Defined in: [Service-level objectives](alerts-on-metrics.md#service-level-objectives)
- Address: https://rollingedition.com/concepts/llm-observability/error-budget

## error.type

error.type is an OpenTelemetry attribute that records what kind of error ended an operation, by an exception's class name or a value such as timeout. It's meant to have few distinct values, so that failures can be grouped and counted by kind.

- Also: error type
- A kind of: attribute
- Defined in: [How a span records failure](find-the-failure.md#how-a-span-records-failure)
- Address: https://rollingedition.com/concepts/llm-observability/error-type

## estimate from a sample

An estimate from a sample, in tracing, is a figure for all requests worked out from only the traces that were kept. Each kept trace stands for one divided by its chance of being kept: with one in ten kept at random, each stands for ten.

- Computed from: sampling ratio
- Contrasts with: counter
- Defined in: [Estimate the day's totals from a sample](choose-what-to-keep.md#estimating-totals-from-a-sample)
- Address: https://rollingedition.com/concepts/llm-observability/estimate-from-a-sample

## exporter

An exporter is the part of a telemetry library that sends recorded traces, metrics or logs to a destination, such as a file, the console or a server that stores them. Changing the exporter changes where the data goes without touching the code that records it.

- True for: opentelemetry-sdk 1.46.2
- Implemented by: opentelemetry-exporter-otlp-proto-http 1.46.2
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/exporter

## external content reference

In this book, an external content reference is a pointer stored in a trace in place of private or bulky content, such as a prompt. The content itself is kept in a separate store, which needs access rules of its own.

- Also: content reference
- Contrasts with: redaction
- Implemented by: opentelemetry-instrumentation-genai-openai 1.3b0
- Defined in: [Keep content by reference](keep-private-data-out.md#keep-content-by-reference)
- Address: https://rollingedition.com/concepts/llm-observability/external-content-reference

## failed message

In this book, a failed message is a user's message that never got a reply, counted against the reliability target; one that got its reply after a retry doesn't count.

- Contrasts with: error
- Defined in: [Service-level objectives](alerts-on-metrics.md#service-level-objectives)
- Address: https://rollingedition.com/concepts/llm-observability/failed-message

## fallback reply

A fallback reply is fixed, prewritten text that an assistant sends when it can't or shouldn't use a model's answer, for example because the request is out of scope or a call failed. No model writes it.

- Also: fallback replies
- Defined in: [Where the time went in twenty messages](trace-a-request.md#where-the-time-went-in-twenty-messages)
- Address: https://rollingedition.com/concepts/llm-observability/fallback-reply

## finish reason

A finish reason is a field in a language model's response that says why the model stopped writing, such as because it was done or because it reached the token limit.

- Also: finish reasons
- Measured from: inference span
- Close to: https://rollingedition.com/concepts/large-language-models/finish-reason
- Defined in: [Replies cut at the cap](find-the-failure.md#replies-cut-at-the-cap)
- Address: https://rollingedition.com/concepts/llm-observability/finish-reason

## generation

Generation is a language model writing text one token, a word or piece of a word, at a time. It gives each possible next token a probability, picks one, adds it to the text and repeats until an end mark or a length limit.

- Contrasts with: prefill
- Close to: https://rollingedition.com/concepts/large-language-models/decoding
- Defined in: [Prefill against generation](latency-sources.md#prefill-against-generation)
- Address: https://rollingedition.com/concepts/llm-observability/generation

## head sampling

Head sampling is deciding whether to keep a trace at its start, usually at random at a set rate. It avoids the work of recording the traces it drops, but it can't favour failed or slow requests, because nothing has happened yet.

- True for: opentelemetry-sdk 1.46.2
- Contrasts with: tail sampling
- Comes before: parent-based sampling
- Implemented by: opentelemetry-sdk 1.46.2
- Defined in: [Head sampling decides before the trace runs](choose-what-to-keep.md#head-sampling)
- Address: https://rollingedition.com/concepts/llm-observability/head-sampling

## histogram

A histogram, as a metric, is a count of how many values fell into each of a set of ranges, called buckets, kept with their sum and total count. It shows how values such as response times are spread without storing each one.

- A kind of: metric
- Defined in: [Summing spans double counts](tokens-and-cost.md#totals-from-metrics-not-spans)
- Address: https://rollingedition.com/concepts/llm-observability/histogram

## histogram bucket

A histogram bucket is one of the ranges that a histogram sorts values into, such as 5 to 10 seconds, and it keeps only how many fell between its two edges. So a percentile read from buckets is known only to within one of them.

- Also: bucket
- Part of: histogram
- Defined in: [Histogram buckets and what they hide](latency-sources.md#histogram-buckets-and-what-they-hide)
- Address: https://rollingedition.com/concepts/llm-observability/histogram-bucket

## inference span

An inference span, in tracing, records one call that an application makes to a generative model, which answers the prompt or asks for a tool to be run. It usually carries the model's name, the token counts and the time taken.

- A kind of: span
- Defined in: [Span types for each step](name-spans.md#span-types-for-each-step)
- Address: https://rollingedition.com/concepts/llm-observability/inference-span

## input tokens

Input tokens, also called prompt tokens, are the tokens of everything a language model reads for one call, such as its instructions, the documents it was given and the request. OpenTelemetry's count includes any part reused from a cache.

- A kind of: token count
- Close to: https://rollingedition.com/concepts/large-language-models/prompt-count
- Defined in: [Three counts for each call](tokens-and-cost.md#three-token-counts)
- Address: https://rollingedition.com/concepts/llm-observability/input-tokens

## instrumentation library

An instrumentation library is a package that records telemetry for the calls made through another library, such as an HTTP client or a model provider's client. It saves you from writing a span around each call yourself.

- Implemented by: opentelemetry-instrumentation-genai-openai 1.3b0
- Defined in: [A call through the client](client-library-instrumentation.md#a-call-through-the-client)
- Address: https://rollingedition.com/concepts/llm-observability/instrumentation-library

## instrumentation scope

In OpenTelemetry, the instrumentation scope is the name, and often the version, of the unit of code that created a span or metric, usually an instrumentation library. It tells one library's telemetry from another's within an application.

- Defined in: [Who made the span](name-spans.md#who-made-the-span)
- Address: https://rollingedition.com/concepts/llm-observability/instrumentation-scope

## interval

An interval, short for confidence interval, is a range of plausible values for the true figure behind a measurement, such as a system's pass rate. It allows for chance in which cases were sampled, and a wider range means less certainty.

- Also: intervals
- Close to: https://rollingedition.com/concepts/artificial-intelligence/interval
- Close to: https://rollingedition.com/concepts/document-parsing/interval
- Close to: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval
- Computed from: message
- A kind of: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Defined in: [Tail percentiles with intervals](latency-sources.md#tail-percentiles-with-intervals)
- Address: https://rollingedition.com/concepts/llm-observability/interval

## keyed pseudonym

A keyed pseudonym is a code that replaces an identifier such as a name or a user ID, computed by hashing the identifier with a secret key. The same identifier always gets the same code, but without the key nobody can recompute it from a guess.

- Also: keyed pseudonyms
- Close to: https://rollingedition.com/concepts/data-governance/keyed-pseudonym
- Part of: redaction
- Computed from: https://rollingedition.com/concepts/data-engineering/hmac
- Defined in: [Keyed user pseudonyms](keep-private-data-out.md#keyed-user-pseudonyms)
- Address: https://rollingedition.com/concepts/llm-observability/keyed-pseudonym

## manual instrumentation

Manual instrumentation is code you write in your own application to record telemetry, such as the timed records called spans. It can cover steps particular to your app, which automatic instrumentation of libraries can't see.

- Contrasts with: automatic instrumentation
- Defined in: [A call through the client](client-library-instrumentation.md#a-call-through-the-client)
- Address: https://rollingedition.com/concepts/llm-observability/manual-instrumentation

## message

In this book, a message is one thing a user sends to the assistant, counted as one unit of its traffic.

- Also: messages
- Comes before: trace
- Defined in: [One message, one trace](trace-a-request.md#one-message-one-trace)
- Address: https://rollingedition.com/concepts/llm-observability/message

## metric

A metric, in observability, is a numeric measurement of a running system, such as a request count, the memory in use or the spread of response times. It is cheap to keep and to set alerts on, but unlike a trace it doesn't show each operation.

- Also: metrics
- True for: opentelemetry-sdk 1.46.2
- Contrasts with: trace
- Defined in: [Summing spans double counts](tokens-and-cost.md#totals-from-metrics-not-spans)
- Address: https://rollingedition.com/concepts/llm-observability/metric

## objective

An objective, or service-level objective (SLO), is a target for how reliable or fast a service must be over a stated period, such as 99% of a month's requests getting a reply. Alerts and error budgets are measured against it.

- Also: service-level objective, SLO
- Defined in: [Service-level objectives](alerts-on-metrics.md#service-level-objectives)
- Address: https://rollingedition.com/concepts/llm-observability/objective

## orphan

An orphan, in tracing, is a span whose parent was never stored, so the trace can't show what it was part of. The parent may have been lost in a crash or on its way to the store.

- Contrasts with: detached root
- A kind of: span
- Defined in: [Context is lost at a thread boundary](across-processes.md#lost-context)
- Address: https://rollingedition.com/concepts/llm-observability/orphan

## OTLP

OTLP, the OpenTelemetry Protocol, is the format and the rules for sending traces, metrics and logs from an application to a collector or a backend, over HTTP or gRPC. An application can switch between backends that accept it without changing its instrumentation.

- Implemented by: opentelemetry-exporter-otlp-proto-http 1.46.2
- Defined in: [The exporter sends each span over OTLP](send-to-a-backend.md#otlp-over-http)
- Address: https://rollingedition.com/concepts/llm-observability/otlp

## output tokens

Output tokens, also called completion tokens, are the tokens a language model writes in reply to a request. They are counted apart from the input tokens it reads, because the two usually have different prices.

- A kind of: token count
- Close to: https://rollingedition.com/concepts/large-language-models/completion-count
- Defined in: [Three counts for each call](tokens-and-cost.md#three-token-counts)
- Address: https://rollingedition.com/concepts/llm-observability/output-tokens

## paired comparison

A paired comparison scores two systems on the same items and works on the difference for each item, not on two separate averages. Both face the same items, the hard ones included, so a real difference between them is easier to see.

- Close to: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Close to: https://rollingedition.com/concepts/prompt-engineering/paired-comparison
- Close to: https://rollingedition.com/concepts/model-evaluation/paired-comparison
- Comes before: regression gate
- Contrasts with: https://rollingedition.com/concepts/artificial-intelligence/unpaired-comparison
- Defined in: [Paired comparison on messages](catch-a-regression.md#paired-comparison-on-messages)
- Address: https://rollingedition.com/concepts/llm-observability/paired-comparison

## parent span

A parent span is the step of a trace that another step is part of. A tool call, for example, is the parent of the database query it runs. Each span has at most one parent, and the one that starts the trace has none.

- A kind of: span
- Comes before: orphan
- Comes before: parent-based sampling
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/parent-span

## parent-based sampling

Parent-based sampling is a tracing rule in which each span is kept or dropped as its parent was. The decision made at the start of a request then holds in every service that follows the rule, so a trace is kept whole or not at all.

- True for: opentelemetry-sdk 1.46.2
- Implemented by: opentelemetry-sdk 1.46.2
- Defined in: [Children follow the root's decision](choose-what-to-keep.md#parent-based-sampling)
- Address: https://rollingedition.com/concepts/llm-observability/parent-based-sampling

## percentile

A percentile is the value that a given share of readings fall at or below: 95% of requests finish within the p95 latency. High percentiles of response time show the slow cases that an average hides.

- Also: p95, p99
- Defined in: [Tail percentiles with intervals](latency-sources.md#tail-percentiles-with-intervals)
- Address: https://rollingedition.com/concepts/llm-observability/percentile

## personal-looking value

In this book, a personal-looking value is a word or phrase in a sample request that names a person, a place or a relation, such as a parent or a friend. It was written for a public dataset, but it's treated as if it were real personal data.

- Also: personal-looking values
- Close to: https://rollingedition.com/concepts/data-governance/personal-data
- Part of: utterance
- Defined in: [What leaks when capture is on](keep-private-data-out.md#what-leaks-when-capture-is-on)
- Address: https://rollingedition.com/concepts/llm-observability/personal-looking-value

## prefill

Prefill is the first phase of generating a reply, in which a language model processes the whole prompt before it writes the first new token. A long prompt makes prefill, and so the wait for that token, longer.

- Part of: time to first chunk
- The same as: https://rollingedition.com/concepts/prompt-engineering/prefill
- Defined in: [Prefill against generation](latency-sources.md#prefill-against-generation)
- Address: https://rollingedition.com/concepts/llm-observability/prefill

## price table

A price table is a dated list of what each language model costs per token, with a price for each kind, such as input, cached input and output. A call is priced at the rates in force when it was made.

- Defined in: [The price table](tokens-and-cost.md#the-price-table)
- Address: https://rollingedition.com/concepts/llm-observability/price-table

## prompt version

A prompt version is an identifier for one wording of a prompt template, recorded with each model call that uses it. When quality or cost changes, it lets you tell which wording each result came from.

- Comes before: paired comparison
- Part of: release marker
- A kind of: attribute
- Defined in: [Release markers in the spans](catch-a-regression.md#release-markers-in-the-spans)
- Address: https://rollingedition.com/concepts/llm-observability/prompt-version

## redaction

Redaction is removing private values, such as names and email addresses, from text or data, or replacing them with a placeholder, before it's stored or shared. It reaches only what it's built to recognise.

- Also: redact, redacting
- Contrasts with: https://rollingedition.com/concepts/data-governance/redact
- Defined in: [Redaction is defence in depth](keep-private-data-out.md#redaction-as-defence-in-depth)
- Address: https://rollingedition.com/concepts/llm-observability/redaction

## regression

A regression is a case where a new version of a system does worse than the one before on something that used to be fine, such as accuracy, speed or cost. Release checks look for one before the change reaches users.

- Computed from: interval
- Comes before: regression gate
- Defined in: [The CI gate](catch-a-regression.md#the-ci-gate)
- Address: https://rollingedition.com/concepts/llm-observability/regression

## regression gate

A regression gate is an automated check, usually in CI, that compares a change with the current version on the same tests and blocks the merge when quality, cost or speed gets worse by more than an agreed amount.

- Close to: https://rollingedition.com/concepts/llm-evaluation/gate
- Contrasts with: https://rollingedition.com/concepts/llm-evaluation/regression-gate
- Contrasts with: https://rollingedition.com/concepts/llm-evaluation/naive-gate
- Contrasts with: https://rollingedition.com/concepts/llm-evaluation/code-check
- Defined in: [The CI gate](catch-a-regression.md#the-ci-gate)
- Address: https://rollingedition.com/concepts/llm-observability/regression-gate

## release marker

In this book, a release marker is a label recorded with telemetry that says which version of the application, prompt or model produced it. It lets you compare errors, cost or quality before and after a change.

- Comes before: paired comparison
- Defined in: [Release markers in the spans](catch-a-regression.md#release-markers-in-the-spans)
- Address: https://rollingedition.com/concepts/llm-observability/release-marker

## requirement level

A requirement level, in OpenTelemetry's semantic conventions, is the rule for when an attribute is to be recorded: always (required), when a condition holds (conditionally required), by default (recommended) or only when someone turns it on (opt-in).

- Also: requirement levels
- Part of: semantic convention
- Defined in: [Which attributes a span must carry](name-spans.md#requirement-levels)
- Address: https://rollingedition.com/concepts/llm-observability/requirement-level

## resource

A resource, in OpenTelemetry, is the description of what produced some telemetry: the service's name, its version and which running instance it was, for example. Every span that comes from that source carries the same one.

- True for: opentelemetry-sdk 1.46.2
- Comes before: release marker
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/resource

## retention

Retention is how long a kind of data is kept before it is deleted. Keeping less limits both the cost and what a leak can expose.

- Close to: https://rollingedition.com/concepts/data-governance/retention
- Defined in: [What a kept trace costs to hold](choose-what-to-keep.md#retention)
- Address: https://rollingedition.com/concepts/llm-observability/retention

## retrieval span

A retrieval span records one search that an AI application runs for the documents relevant to a query, such as articles in a knowledge base. It shows how long the search took, apart from the model call that uses the results.

- A kind of: span
- Defined in: [Span types for each step](name-spans.md#span-types-for-each-step)
- Address: https://rollingedition.com/concepts/llm-observability/retrieval-span

## retry

A retry is another attempt at an operation that failed, such as a call that timed out, often after a short wait. It can get past a brief fault, but it adds time and load.

- Also: retries
- Defined in: [Retries under a timeout](find-the-failure.md#retries-under-a-timeout)
- Address: https://rollingedition.com/concepts/llm-observability/retry

## sampling ratio

A sampling ratio is the share of traces that a sampler keeps, set in advance: at 0.1, about one in ten. A smaller one costs less to store, but it makes totals worked out from the kept traces less certain.

- Part of: head sampling
- Defined in: [Head sampling decides before the trace runs](choose-what-to-keep.md#head-sampling)
- Address: https://rollingedition.com/concepts/llm-observability/sampling-ratio

## schema URL

A schema URL, in OpenTelemetry, is a web address sent with telemetry that identifies the set of names it follows, such as one release of the semantic conventions. Tools can use it to translate telemetry when names change between releases.

- Defined in: [Who made the span](name-spans.md#who-made-the-span)
- Address: https://rollingedition.com/concepts/llm-observability/schema-url

## semantic convention

A semantic convention is a published name, type and meaning for a span, attribute or metric, so that any backend reads the same name the same way.

- Also: semantic conventions
- Comes before: Development status
- Comes before: schema URL
- Defined in: [The standard at a Development version](name-spans.md#the-standard-at-v0-1-0)
- Address: https://rollingedition.com/concepts/llm-observability/semantic-convention

## span

A span is the record of one timed operation, such as a database query or a model call, with its name, start, end and attributes. Each span except the one that starts the trace names its parent, the span whose work it is part of, and together the spans of one request make up its trace.

- True for: opentelemetry-sdk 1.46.2
- Part of: trace
- Close to: https://rollingedition.com/concepts/artificial-intelligence/span
- Comes before: span processor
- Comes before: instrumentation scope
- Comes before: manual instrumentation
- Comes before: backend
- Comes before: exporter
- Defined in: [One message, one trace](trace-a-request.md#one-message-one-trace)
- Address: https://rollingedition.com/concepts/llm-observability/span

## span context

A span context is the part of a span, one timed step in a trace, that identifies it and is passed on to other code and other services: chiefly the trace ID, the span ID and the trace flags. It lets work done elsewhere join the same trace.

- Part of: span
- Comes before: context propagation
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/span-context

## span ID

A span ID is the identifier of one span, the timed record of a single operation within a trace. Each child span records its parent's span ID, which is how a trace's spans are joined into a tree.

- Part of: span context
- Part of: traceparent
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/span-id

## span kind

A span kind, in OpenTelemetry, is a label for a span's part in calls between processes: CLIENT for a request sent out, SERVER for handling one received, PRODUCER and CONSUMER for work handed over to run later, and INTERNAL for work that stays inside.

- Also: span kinds
- Part of: span
- Defined in: [The span kind follows the process](name-spans.md#span-kind-follows-the-process)
- Address: https://rollingedition.com/concepts/llm-observability/span-kind

## span processor

A span processor is the part of a tracing library that is called as each span, or timed step, starts and ends. It can add attributes to a span when it starts. Once a span ends it's fixed, so the processor can only drop it, copy it or batch it for the exporter, which sends it on.

- True for: opentelemetry-sdk 1.46.2
- Implemented by: opentelemetry-sdk 1.46.2
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/span-processor

## span status

In OpenTelemetry, the span status is the field that says how one operation in a trace ended: error when it failed, ok when it was marked a success, and unset, the default, when neither was set. Tools use it to find and count failures.

- Part of: span
- Defined in: [How a span records failure](find-the-failure.md#how-a-span-records-failure)
- Address: https://rollingedition.com/concepts/llm-observability/span-status

## tail latency

Tail latency is the response time of the slowest few percent of requests, often given as the 95th or 99th percentile. It can be long even when the typical response is fast.

- Also: the tail
- Measured from: message
- Defined in: [Tail percentiles with intervals](latency-sources.md#tail-percentiles-with-intervals)
- Address: https://rollingedition.com/concepts/llm-observability/tail-latency

## tail sampling

Tail sampling is deciding whether to keep a trace once its spans have arrived, by what they hold, such as an error or a slow step. It can keep the traces of failed and slow requests, which a choice made at the start can't recognise.

- Computed from: trace
- Defined in: [Tail sampling reads the whole trace](choose-what-to-keep.md#tail-sampling)
- Address: https://rollingedition.com/concepts/llm-observability/tail-sampling

## time to first chunk

Time to first chunk is the time from sending a call to a language model to receiving the first streamed piece of its reply, which may hold several tokens. It is roughly how long a user waits before the answer starts to appear.

- Measured from: inference span
- Defined in: [Time to first chunk](latency-sources.md#time-to-first-chunk)
- Address: https://rollingedition.com/concepts/llm-observability/time-to-first-chunk

## token count

A token count is the number of tokens, the words and pieces of words a language model works in, that it reads or writes for one call. Models can have different vocabularies, so the same text can give different counts.

- Also: token counts
- Computed from: https://rollingedition.com/concepts/large-language-models/token
- Defined in: [Three counts for each call](tokens-and-cost.md#three-token-counts)
- Address: https://rollingedition.com/concepts/llm-observability/token-count

## tool-execution span

A tool-execution span records one run of a tool that a language model asked for, such as a calendar lookup, and is named for the tool. It shows how long the run took and whether it failed.

- Also: tool-execution spans
- A kind of: span
- Defined in: [Span types for each step](name-spans.md#span-types-for-each-step)
- Address: https://rollingedition.com/concepts/llm-observability/tool-execution-span

## trace

A trace, in OpenTelemetry, is the record of one request's work across every process it reached. It is made of spans, one for each timed step, that share one trace ID, and it shows where the time went and which step failed.

- True for: opentelemetry-sdk 1.46.2
- Close to: https://rollingedition.com/concepts/ai-agents/trace
- Close to: https://rollingedition.com/concepts/search-and-recommendation/trace
- Defined in: [One message, one trace](trace-a-request.md#one-message-one-trace)
- Address: https://rollingedition.com/concepts/llm-observability/trace

## trace ID

A trace ID is the identifier that every span, or timed step, of one trace carries, whichever process recorded it. Searching for it brings together all of one request's steps.

- Part of: span context
- Part of: traceparent
- Defined in: [Spans by hand](trace-a-request.md#spans-by-hand)
- Address: https://rollingedition.com/concepts/llm-observability/trace-id

## traceparent

traceparent is the W3C standard header that carries a trace's identity from one service to the next. It holds the trace ID, the calling span's ID and a flag saying whether the trace is sampled, so the next service's spans can join it.

- Part of: context propagation
- Defined in: [The MCP SDK writes traceparent into _meta](across-processes.md#traceparent-in-meta)
- Address: https://rollingedition.com/concepts/llm-observability/traceparent

## utterance

An utterance is one thing a person says or types in a conversation, such as "set an alarm for seven" to an assistant.

- Also: utterances
- Comes before: message
- Defined in: [One message, one trace](trace-a-request.md#one-message-one-trace)
- Address: https://rollingedition.com/concepts/llm-observability/utterance
