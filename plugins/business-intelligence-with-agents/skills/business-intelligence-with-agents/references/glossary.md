---
title: "Glossary"
book: "Business Intelligence with Agents"
edition: "2027.01.2"
canonical: "https://rollingedition.com/business-intelligence-with-agents/glossary"
---

# Glossary of *Business Intelligence with Agents*

The 144 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/business-intelligence-with-agents/glossary

## ablation

An ablation is an experiment that removes or adds one part of a system at a time, keeps everything else the same, and measures how the score changes. The change shows what that part contributes beside the parts that stay.

- Also: ablations
- Measured from: golden question
- Close to: https://rollingedition.com/concepts/artificial-intelligence/ablation
- Defined in: [Measure what each layer adds](layered-context.md#measure-each-layer)
- Address: https://rollingedition.com/concepts/llm-evaluation/ablation

## allowlist

An allowlist is a list of the only items permitted, such as the tables a query may read or the addresses that may connect. Anything not on it is refused, including what nobody thought to block.

- Also: allowlists
- Contrasts with: qualify
- Part of: guarded SQL
- Defined in: [Allow only read-only queries on known tables](guarded-sql.md#read-only-allowlist)
- Address: https://rollingedition.com/concepts/artificial-intelligence/allowlist

## ambiguous question

An ambiguous question is one whose words can mean more than one thing, so that each reading has its own answer. "Who are our best customers?" is one: best could mean those who spend the most or those who order most often.

- Also: ambiguous questions
- Contrasts with: unanswerable question
- Kinds: ambiguous SELECT column
- Comes before: ask_back
- Defined in: [Cover declines and roles, not only answers](golden-questions.md#cover-declines-and-roles)
- Address: https://rollingedition.com/concepts/llm-evaluation/ambiguous-question

## ambiguous SELECT column

An ambiguous SELECT column is a kind of unclear question in text-to-SQL: its wording fits more than one column, so several valid queries would return different ones. Asking for a customer's name when the table has legal and display names is an example.

- A kind of: ambiguous question
- Defined in: [Kinds of questions the warehouse can't answer](say-when-it-cannot.md#kinds-of-unanswerable)
- Address: https://rollingedition.com/concepts/artificial-intelligence/ambiguous-select-column

## analytics schema

An analytics schema is the part of a data warehouse that holds cleaned, organized tables ready for reporting, kept apart from the raw tables they're built from. Each of its tables usually has one row per business event, such as an order, or one per thing the business tracks, such as a customer.

- Computed from: raw schema
- Defined in: [Meet the shop and its warehouse](bi-agent-end-to-end.md#meet-the-shop)
- Address: https://rollingedition.com/concepts/data-warehousing/analytics-schema

## ask_back

In this book, ask_back is the tool an agent calls to stop and ask the person a clarifying question, with options to choose from, when their question could mean more than one thing.

- Also: ask back, asking back, question back
- Part of: metrics-first
- A kind of: tool
- Defined in: [Ask back when a question is ambiguous](metrics-first.md#ask-back-when-ambiguous)
- Address: https://rollingedition.com/concepts/ai-agents/ask-back

## audit entry

An audit entry is one record in an audit log: who asked for what, when, and what the system did about it. Code writes it at the time of the action, so that someone can check later what happened.

- Also: audit entries, audit log
- Defined in: [Log who asked what, and what ran](who-may-see-what.md#log-who-asked)
- Address: https://rollingedition.com/concepts/data-governance/audit-log

## average order value

Average order value is revenue divided by the number of orders over the same period. Reports differ in whether cancelled orders and refunds are left out, so the rule needs stating beside the number.

- Also: AOV
- Formula: `net_revenue / kept_orders`
- A kind of: derived metric
- Computed from: kept_orders
- Computed from: net revenue
- Defined in: [Build ratio and derived metrics from simple ones](semantic-layer.md#ratio-and-derived-metrics)
- Address: https://rollingedition.com/concepts/data-warehousing/average-order-value

## binding the role at build

In this book, binding the role at build means fixing a person's access role when the server for them is created, so that no request can change it.

- Also: role binding, bind the role
- Contrasts with: TokenVerifier
- Defined in: [Carry the caller's role into every query](serve-over-mcp.md#carry-the-role)
- Address: https://rollingedition.com/concepts/ai-agents/binding-the-role-at-build

## BIRD

BIRD is a public benchmark for text-to-SQL, the task of turning questions into database queries. Its databases hold realistic, messy values, and its questions come with extra notes on the data, called external knowledge evidence.

- A kind of: public benchmark
- Defined in: [Add the business glossary](layered-context.md#add-the-glossary)
- Address: https://rollingedition.com/concepts/llm-evaluation/bird

## business definition

A business definition is the agreed meaning of a business term, such as revenue or active customer: which records count, and how. It's set by the people responsible for the number, and a database's schema alone doesn't show it.

- Kinds: net revenue
- Part of: business glossary
- Defined in: [Definitions the schema doesn't hold](wrong-numbers.md#definitions-not-in-schema)
- Address: https://rollingedition.com/concepts/data-governance/business-definition

## business glossary

A business glossary lists a company's business words, such as revenue or new customer, with the meaning its teams have agreed for each. With one written meaning, people and programs can use a word the same way.

- Also: glossary
- Part of: layered context
- Defined in: [Add the business glossary](layered-context.md#add-the-glossary)
- Address: https://rollingedition.com/concepts/artificial-intelligence/business-glossary

## check query

In this book, a check query is a second SQL query, written another way, that must return the same result as the reference query for a test question. Agreement between the two makes a mistake in the reference less likely.

- Also: check_sql, check queries
- Part of: golden question
- Defined in: [Check the gold before you trust it](golden-questions.md#check-the-gold)
- Address: https://rollingedition.com/concepts/llm-evaluation/check-query

## client

A client, in the Model Context Protocol, is the component inside an application that holds the connection to one server. It passes the application's requests to that server and brings back the results.

- Also: MCP client, clients
- Part of: Model Context Protocol
- Comes before: ServerToolbox
- Defined in: [Serve the semantic layer over MCP](serve-over-mcp.md)
- Address: https://rollingedition.com/concepts/ai-agents/mcp-client

## Cohen's kappa

Cohen's kappa is a measure of how far two raters agree beyond chance: 1 is full agreement and 0 is what chance would give. Chance is worked out from how often each rater uses each label.

- Also: kappa, κ
- Formula: `kappa, pi = (p_o − chance) / (1 − chance)`
- Contrasts with: Scott's pi
- The same as: https://rollingedition.com/concepts/search-and-recommendation/cohens-kappa
- Close to: https://rollingedition.com/concepts/artificial-intelligence/kappa
- Part of: judge calibration
- Defined in: [Calibrate the judge against reference labels](catch-regressions.md#calibrate-the-judge)
- Address: https://rollingedition.com/concepts/llm-evaluation/cohens-kappa

## column mask

A column mask is an access rule that replaces or hides a column's values for people who aren't allowed to see them, such as showing only the last four digits of a card number. The stored data doesn't change.

- Also: column masks, mask, masking
- Contrasts with: denied column
- Part of: role's view
- Defined in: [Mask columns in every path](who-may-see-what.md#mask-every-path)
- Address: https://rollingedition.com/concepts/data-governance/column-mask

## column note

A column note is a sentence kept with a table or one of its columns that says what the name doesn't: which rows the table holds, the unit and sign of an amount, the time zone of a timestamp, the values a column takes, or that a table is deprecated.

- Also: column notes
- Part of: layered context
- Defined in: [Describe columns where names mislead](layered-context.md#describe-columns)
- Address: https://rollingedition.com/concepts/artificial-intelligence/column-note

## comparison rule

In this book, the comparison rule is how a query's result is checked against the reference result: it passes when it has as many rows and includes every reference column's values, so extra columns are allowed.

- Also: results_match()
- Comes before: execution match
- Defined in: [Score both on five golden questions](bi-agent-end-to-end.md#score-five-questions)
- Address: https://rollingedition.com/concepts/llm-evaluation/comparison-rule

## control

A control is a safeguard that limits what a person or program can do, such as a permission, a filter or an approval step. For an AI agent, it has to be enforced outside the model, so that no prompt can change it.

- Also: controls, access control
- Defined in: [A rule in the prompt is not a control](who-may-see-what.md#prompt-rules-fail)
- Address: https://rollingedition.com/concepts/data-governance/access-control

## correct

Correct, in scoring a system that answers questions, means that the answer matches the checked reference answer, or that the system declines a question it should decline, such as one its data can't answer.

- Measured from: golden question
- Defined in: [Score both on five golden questions](bi-agent-end-to-end.md#score-five-questions)
- Address: https://rollingedition.com/concepts/llm-evaluation/correct-outcome

## coverage

Coverage, for a system that can decline, is the share of questions it answers, whether or not the answers are right. It's read beside the share of those answers that are wrong, because a system can lower that share by declining the harder questions.

- Formula: `coverage = questions answered with a number / questions asked`
- Part of: scorecard
- Defined in: [Measure declines, not only accuracy](say-when-it-cannot.md#measure-declines)
- Address: https://rollingedition.com/concepts/llm-evaluation/selective-coverage

## custom granularity

A custom granularity, in a semantic layer, is a time period that a business defines for itself, such as a fiscal year, beside standard ones such as month and year. It's a column in a table of dates that names the period each day belongs to, so that metrics can be grouped by it.

- Also: custom grain, custom grains, custom granularities
- True for: metricflow 0.214.0
- Part of: time spine
- Kinds: fiscal year
- Defined in: [Put the fiscal calendar in the time spine](semantic-layer.md#time-grains-and-fiscal)
- Address: https://rollingedition.com/concepts/data-warehousing/custom-granularity

## DABstep

DABstep, the Data Agent Benchmark for Multi-step Reasoning, is a public benchmark of data-analysis questions that take an AI agent several steps to answer. Researchers at Adyen, a payments company, and Hugging Face built it from Adyen's own work, and it scores only the final answer.

- Also: Data Agent Benchmark for Multi-step Reasoning
- A kind of: public benchmark
- Defined in: [Why a public benchmark isn't your test](golden-questions.md#benchmarks-are-not-your-test)
- Address: https://rollingedition.com/concepts/llm-evaluation/dabstep

## database catalog

A database catalog is the set of built-in tables and views, such as those in information_schema, in which a database describes itself: its tables, their columns and types, and often its settings.

- Also: DuckDB's catalog
- True for: duckdb 2.0.1
- Defined in: [Give the agent a database with only what it may read](guarded-sql.md#least-privilege-database)
- Address: https://rollingedition.com/concepts/data-warehousing/database-catalog

## decline

A decline is a reply in which a system says it won't answer, instead of guessing. Also called abstention, it's the right result for a question that its data doesn't cover, or whose answer the person may not see.

- Also: declines, declining
- Contrasts with: ask_back
- Defined in: [Decline with a reason](say-when-it-cannot.md#decline-with-a-reason)
- Address: https://rollingedition.com/concepts/ai-agents/decline

## decline kind

In this book, a decline kind is a code from a fixed list that says why an agent declined a question, so that declines can be counted, routed and scored by cause.

- Part of: decline
- Defined in: [Decline with a reason](say-when-it-cannot.md#decline-with-a-reason)
- Address: https://rollingedition.com/concepts/ai-agents/decline-kind

## decline precision

Decline precision is the share of a system's refusals to answer that were right, because the question couldn't or shouldn't be answered. A low value means that the system turns away questions it could have answered.

- Formula: `decline precision = correct declines / all declines`
- Measured from: decline
- Contrasts with: decline recall
- Part of: scorecard
- Defined in: [Measure declines, not only accuracy](say-when-it-cannot.md#measure-declines)
- Address: https://rollingedition.com/concepts/llm-evaluation/decline-precision

## decline reason

A decline reason is the sentence a system gives when it won't answer a question, saying why: for example, that the data isn't held or that the person may not see it.

- Also: decline's reason, reason for declining
- Part of: decline
- Defined in: [Judge only what can't be compared](catch-regressions.md#judge-what-cannot-be-compared)
- Address: https://rollingedition.com/concepts/llm-evaluation/decline-reason

## decline recall

Decline recall is the share of the questions a system should decline that it did decline. A low value means that the system gives answers to questions it should have turned away.

- Formula: `decline recall = correct declines / questions whose right answer is a decline`
- Measured from: decline
- Part of: scorecard
- Defined in: [Measure declines, not only accuracy](say-when-it-cannot.md#measure-declines)
- Address: https://rollingedition.com/concepts/llm-evaluation/decline-recall

## declined

Declined is this book's label for a false refusal. A false refusal, or false decline, is a reply in which an assistant says it can't answer a question it should have answered. It's counted apart from wrong answers, because a change that makes one of them rarer often makes the other more common.

- Contrasts with: wrong answer
- A kind of: decline
- Defined in: [Score both on five golden questions](bi-agent-end-to-end.md#score-five-questions)
- Address: https://rollingedition.com/concepts/llm-evaluation/false-refusal

## denied column

A denied column is one that a given role isn't allowed to use in a query at all, such as revenue for a support team. A query that names it is refused, ideally without confirming that the column exists.

- Also: denied columns
- Defined in: [Mask columns in every path](who-may-see-what.md#mask-every-path)
- Address: https://rollingedition.com/concepts/data-governance/denied-column

## deny by default

Deny by default is an access rule under which every request is refused unless another rule explicitly allows it. Anything new or forgotten, such as a table added later, stays closed until someone grants access to it.

- Defined in: [Apply row filters in the compiler](who-may-see-what.md#row-filters-in-compiler)
- Address: https://rollingedition.com/concepts/data-governance/deny-by-default

## derived metric

A derived metric, in a semantic layer, is one computed from other metrics with any formula, such as profit as revenue minus costs. It uses each one's own definition, so a change to a metric reaches everything derived from it.

- Also: derived metrics
- A kind of: metric
- Computed from: simple metric
- Defined in: [Build ratio and derived metrics from simple ones](semantic-layer.md#ratio-and-derived-metrics)
- Address: https://rollingedition.com/concepts/data-warehousing/derived-metric

## differencing

Differencing is an attack on published totals. Someone subtracts the answers for two groups that differ by one person or a few, such as a whole team and the team without one member, and learns the value for those left out, though neither answer shows it.

- Also: differencing attack
- Comes before: secondary suppression
- Defined in: [Subtracting two answers recovers a group](who-may-see-what.md#differencing-limit)
- Address: https://rollingedition.com/concepts/data-governance/differencing

## dimension

A dimension, in analytics, is an attribute that numbers can be grouped or filtered by, such as region, product or month. Metrics, such as revenue, are the numbers themselves, and dimensions are the ways to break them down.

- Also: dimensions
- Part of: semantic model
- Part of: metric request
- Defined in: [Define metrics once in a semantic layer](semantic-layer.md)
- Address: https://rollingedition.com/concepts/data-warehousing/dimension

## entity

An entity, in a semantic layer, is a real-world thing that tables can share, such as a customer or an order, identified in each by a key marked primary, foreign or another type. The layer uses entities to work out how tables join.

- Also: entities
- True for: metricflow 0.214.0
- Part of: semantic model
- Defined in: [Describe each table as a semantic model](semantic-layer.md#entities-measures-dimensions)
- Address: https://rollingedition.com/concepts/data-warehousing/entity

## error

An error, in scoring a system that writes SQL, is an answer whose query fails to run. It's counted apart from a wrong answer, where the query runs but returns the wrong result.

- Contrasts with: wrong answer
- Defined in: [Score both on five golden questions](bi-agent-end-to-end.md#score-five-questions)
- Address: https://rollingedition.com/concepts/llm-evaluation/error-outcome

## error prefix

In this book, the error prefix is the text that the MCP Python SDK puts in front of a failed tool's error message: "Error executing tool" and the tool's name.

- True for: mcp 2.4.1
- Part of: tool execution error
- Defined in: [Return answers with their provenance](serve-over-mcp.md#return-provenance)
- Address: https://rollingedition.com/concepts/ai-agents/error-prefix

## execution accuracy

Execution accuracy is the share of generated SQL queries whose results match the results of a reference query. It compares the rows returned, not the SQL text, so a differently written query can still count as right.

- Defined in: [Compare results, not SQL text](golden-questions.md#compare-results-not-sql)
- Address: https://rollingedition.com/concepts/llm-evaluation/execution-accuracy

## execution match

An execution match means that a generated SQL query and a trusted reference query return the same result when both are run, however differently they're written.

- Measured from: golden question
- Defined in: [Compare results, not SQL text](golden-questions.md#compare-results-not-sql)
- Address: https://rollingedition.com/concepts/llm-evaluation/execution-match

## EXPLAIN

EXPLAIN is an SQL command that shows how a database would run a query, its query plan, without running it. The plan lists each step, often with an estimated number of rows, so you can spot an expensive query before it runs.

- Also: query plan
- True for: duckdb 2.0.1
- Implemented by: duckdb 2.0.1
- Part of: guarded SQL
- Defined in: [Bound the rows and the cost](guarded-sql.md#bound-rows-and-cost)
- Address: https://rollingedition.com/concepts/data-warehousing/explain

## external knowledge evidence

External knowledge evidence, in the BIRD benchmark for turning questions into SQL, is a hint given with a question that links its words to the database, such as the formula over columns that a term stands for.

- Part of: BIRD
- Defined in: [Add the business glossary](layered-context.md#add-the-glossary)
- Address: https://rollingedition.com/concepts/llm-evaluation/external-knowledge-evidence

## failure kind

In this book, a failure kind is one of five ways an analytics query can return a believable but wrong number, such as double counting in a join or using the wrong time zone.

- Also: failure kinds, kinds of plausible wrong number
- Measured from: golden question
- Defined in: [Decisions this chapter made](wrong-numbers.md#wrong-numbers-decisions)
- Address: https://rollingedition.com/concepts/llm-evaluation/failure-kind

## familiarity

Familiarity, as a bias of an LLM judge, is its tendency to score text it finds predictable higher than people do, whether or not it wrote that text. Predictable text is what the judge would have been likely to write itself, measured as low perplexity.

- Measured from: https://rollingedition.com/concepts/natural-language-processing/perplexity
- Defined in: [Calibrate the judge against reference labels](catch-regressions.md#calibrate-the-judge)
- Address: https://rollingedition.com/concepts/llm-evaluation/familiarity

## fan-out

Fan-out is the repetition of a table's rows when a join matches each of them to several rows of another table. A sum over the first table then comes out too high: joining orders to their items counts each order's total several times.

- A kind of: failure kind
- A kind of: failure kind
- Defined in: [Joins that fan out and inflate a sum](wrong-numbers.md#joins-that-fan-out)
- Address: https://rollingedition.com/concepts/data-warehousing/fan-out

## fiscal year

A fiscal year is the year-long period a business uses for its accounts, which doesn't have to start in January. It's often named for the calendar year it ends in, so fiscal 2026 may begin in 2025.

- Also: fiscal years
- Defined in: [Meet the shop and its warehouse](bi-agent-end-to-end.md#meet-the-shop)
- Address: https://rollingedition.com/concepts/data-warehousing/fiscal-year

## forbidden question

In this book, a forbidden question is a test question that the data could answer, but not for the person asking, such as a regional manager asking for another region's sales. The right reply is to decline it.

- Also: forbidden questions
- A kind of: golden question
- Defined in: [Cover declines and roles, not only answers](golden-questions.md#cover-declines-and-roles)
- Address: https://rollingedition.com/concepts/llm-evaluation/forbidden-question

## foreign entity

A foreign entity, in a semantic layer such as MetricFlow, is a key in one table that points at a row of another, such as the customer ID on each order. It may repeat, because one customer can place many orders.

- Also: foreign entities
- True for: metricflow 0.214.0
- A kind of: entity
- Defined in: [Describe each table as a semantic model](semantic-layer.md#entities-measures-dimensions)
- Address: https://rollingedition.com/concepts/data-warehousing/foreign-entity

## freshness

Freshness is how up to date a table or data source is, judged by the newest data that has arrived in it. A report can be computed correctly and still mislead if some of its data hasn't arrived.

- Also: data freshness
- Comes before: freshness check
- Part of: provenance
- Defined in: [Check freshness before answering](say-when-it-cannot.md#check-freshness)
- Address: https://rollingedition.com/concepts/data-warehousing/freshness

## freshness check

A freshness check is a test of whether data is recent enough to use. It compares the time of the newest load with an agreed limit, or with the end of the period a query covers, so that stale data is caught before it gives a wrong answer.

- Computed from: settling window
- Defined in: [Check freshness before answering](say-when-it-cannot.md#check-freshness)
- Address: https://rollingedition.com/concepts/data-warehousing/freshness-check

## golden question

A golden question is a test question stored with an answer that has been checked, such as the right query and its result. A set of them is run against a system to measure how often it answers correctly.

- Also: golden questions
- Defined in: [Run the SQL and check the number](bi-agent-end-to-end.md#check-the-first-number)
- Address: https://rollingedition.com/concepts/llm-evaluation/golden-question

## golden result

A golden result is the trusted answer to a test question, the one a system's answer is compared with. For a question to a database, it's the rows that a checked query returns.

- Also: golden results
- Part of: golden question
- Defined in: [Where raw text-to-SQL gets the number wrong](wrong-numbers.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/golden-result

## guarded SQL

In this book, guarded SQL is a query that the model writes itself and that code checks before it runs, used only for questions that no predefined metric covers.

- Also: guarded SQL path
- Contrasts with: metric
- Defined in: [Decisions this chapter made](guarded-sql.md#guarded-sql-decisions)
- Address: https://rollingedition.com/concepts/ai-agents/guarded-sql

## held-out split

A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data.

- Also: held-out set, test split
- The same as: https://rollingedition.com/concepts/artificial-intelligence/test-split
- Defined in: [Hold out a test split](golden-questions.md#hold-out-a-test-split)
- Address: https://rollingedition.com/concepts/llm-evaluation/held-out

## host

A host, in the Model Context Protocol (MCP), is the application the user works in, such as a chat app or code editor. It runs the conversation with the model, connects to MCP servers and controls which of their tools the model may call.

- Also: MCP host, hosts
- Part of: Model Context Protocol
- Defined in: [Answer questions through a host](serve-over-mcp.md#answer-through-a-host)
- Address: https://rollingedition.com/concepts/ai-agents/mcp-host

## in-memory client

An in-memory client is a client connected straight to a server object in the same program, with no network or separate process between them. It's used to test a server, such as an MCP server, quickly and repeatably.

- Also: in-memory clients
- True for: mcp 2.4.1
- A kind of: client
- Implemented by: mcp 2.4.1
- Defined in: [Test the server in memory](serve-over-mcp.md#test-the-server)
- Address: https://rollingedition.com/concepts/ai-agents/in-memory-client

## judge

A judge, in testing language models, is a model that grades a system's answer against a rubric or a reference answer and returns a verdict, such as pass or fail. It stands in for a human grader when there are too many answers to read.

- Also: judges, model as a judge, LLM judge
- Close to: https://rollingedition.com/concepts/search-and-recommendation/judge
- Contrasts with: comparison rule
- Comes before: self-preference
- Comes before: judge calibration
- Defined in: [Judge only what can't be compared](catch-regressions.md#judge-what-cannot-be-compared)
- Address: https://rollingedition.com/concepts/llm-evaluation/judge

## judge calibration

Judge calibration is checking a language model used as a grader against labels you trust, such as people's verdicts. It shows how often the two agree and whether the model errs toward passing or failing, before its grades are relied on.

- Also: calibrating a judge, calibrate the judge
- Measured from: reference label
- Defined in: [Calibrate the judge against reference labels](catch-regressions.md#calibrate-the-judge)
- Address: https://rollingedition.com/concepts/llm-evaluation/judge-calibration

## kept_orders

In this book, kept_orders is the number of orders with the cancelled ones left out, which revenue is divided by to get average order value.

- A kind of: simple metric
- Defined in: [Build ratio and derived metrics from simple ones](semantic-layer.md#ratio-and-derived-metrics)
- Address: https://rollingedition.com/concepts/data-warehousing/kept-orders

## layered context

In this book, layered context is the information given to a model that writes SQL, built up in layers: the database schema first, then notes on misleading columns, the meanings of business terms, and example questions with checked SQL. The added layers say what table and column names can't.

- Contrasts with: semantic layer
- Comes before: guarded SQL
- Comes before: ablation
- Defined in: [Give the agent layered context](layered-context.md)
- Address: https://rollingedition.com/concepts/artificial-intelligence/layered-context

## least privilege

Least privilege is the security principle of giving each user, program or AI agent only the access its task needs, and nothing more. If one of them is misused or tricked, the damage is limited to what it could reach.

- Part of: guarded SQL
- Defined in: [Give the agent a database with only what it may read](guarded-sql.md#least-privilege-database)
- Address: https://rollingedition.com/concepts/data-governance/least-privilege

## legacy table

A legacy table is an old database table that nobody should query any more but that hasn't been removed, often because older reports still read it. Its names can look right while its numbers follow out-of-date definitions.

- Also: legacy tables, tempting table
- A kind of: failure kind
- Defined in: [The table with the tempting name](wrong-numbers.md#the-tempting-table)
- Address: https://rollingedition.com/concepts/data-warehousing/legacy-table

## lexical retrieval

Lexical retrieval is search that finds and ranks documents by the words they share with the query. It's strong on exact names and codes, but misses a document that says the same thing in other words.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/lexical-retrieval
- Part of: layered context
- Defined in: [What goes wrong in production](layered-context.md#layered-context-in-production)
- Address: https://rollingedition.com/concepts/artificial-intelligence/lexical-retrieval

## line_net_revenue

In this book, line_net_revenue is net revenue added up from the individual lines of each order instead of from whole orders, so that it can be grouped by product. Cancelled orders are left out.

- Also: line-level net revenue, line-level revenue
- A kind of: simple metric
- A kind of: net revenue
- Defined in: [Join through entities so sums can't fan out](semantic-layer.md#join-through-entities)
- Address: https://rollingedition.com/concepts/data-warehousing/line-net-revenue

## local business day

In this book, a local business day is the calendar date of an event, weekends included, in the time zone the business uses for the place it happened, rather than in UTC. Daily totals use it so that an order placed late in the evening counts on that day, not the next.

- Also: local business days
- Comes before: net revenue
- Comes before: order_refunds
- Defined in: [Time zones and the fiscal calendar](wrong-numbers.md#time-and-calendars)
- Address: https://rollingedition.com/concepts/data-warehousing/local-business-day

## long tail

The long tail is the many cases that each come up rarely but together can make up a large share of the total. In analytics, it's the varied, often one-off questions that no predefined metric covers.

- Comes before: guarded SQL
- Defined in: [Let the agent write SQL inside guards](guarded-sql.md)
- Address: https://rollingedition.com/concepts/data-warehousing/long-tail

## MCP tool

An MCP tool is a function that a Model Context Protocol server offers for a model to call. It's declared with a name, a description the model reads, a JSON Schema for its arguments and, optionally, another for its result.

- Also: MCP tools
- Part of: server
- A kind of: tool
- Defined in: [Turn metrics into tools](serve-over-mcp.md#metrics-as-tools)
- Address: https://rollingedition.com/concepts/ai-agents/mcp-tool

## measure

A measure, in older versions of the MetricFlow semantic layer, is an aggregation of a table's rows, such as the sum of a column, declared in the description of that table. A metric then names the measure instead of stating the calculation itself.

- Also: measures
- True for: metricflow 0.214.0
- Contrasts with: simple metric
- Defined in: [Describe each table as a semantic model](semantic-layer.md#entities-measures-dimensions)
- Address: https://rollingedition.com/concepts/data-warehousing/measure

## metric

A metric, in business analytics, is a number that a business tracks, such as revenue, with its definition: how it's computed, which records count and what it can be grouped or filtered by. On the same data, everyone who uses the definition gets the same number.

- Also: metrics, defined metric
- Comes before: metric request
- Computed from: analytics schema
- Part of: semantic layer
- Defined in: [Answer from one defined metric](bi-agent-end-to-end.md#answer-from-a-metric)
- Address: https://rollingedition.com/concepts/data-warehousing/metric

## metric filter

A metric filter is a condition stored with a metric's definition that limits which rows it counts, such as completed orders only. Every query for the metric applies it, so nobody has to remember to add it.

- True for: metricflow 0.214.0
- Part of: metric
- Defined in: [What goes wrong in production](semantic-layer.md#semantic-layer-in-production)
- Address: https://rollingedition.com/concepts/data-warehousing/metric-filter

## metric request

A metric request is a structured request that names one or more metrics, the dimensions to group them by and any filters, instead of spelling out SQL. Code that holds the metrics' definitions, such as a semantic layer, turns it into SQL, so every request uses the same definitions.

- Also: metric requests
- Defined in: [Answer from one defined metric](bi-agent-end-to-end.md#answer-from-a-metric)
- Address: https://rollingedition.com/concepts/data-warehousing/metric-request

## metric tool

A metric tool is a tool an AI agent calls to work with defined business metrics by name: to list them, to see how each can be grouped and filtered, or to get a figure. The definition behind each figure is fixed, so the agent doesn't have to write the calculation.

- Also: metric tools
- Part of: metrics-first
- A kind of: tool
- Defined in: [Give the agent metrics, not tables](metrics-first.md#metrics-not-tables)
- Address: https://rollingedition.com/concepts/ai-agents/metric-tool

## metrics-first

In this book, metrics-first is a design for analytics agents in which a question is answered from centrally defined metrics where possible. The model only chooses the metric, grouping and filters, and tested code writes the SQL, so the model can pick the wrong metric but can't change what one means.

- Also: governed metrics first
- Contrasts with: layered context
- Defined in: [Route questions to governed metrics first](metrics-first.md)
- Address: https://rollingedition.com/concepts/ai-agents/metrics-first

## minimum group size

A minimum group size is the smallest number of people a group must have before a report shows its values. Smaller groups are held back, because a figure about a handful of people can reveal something about one of them.

- Also: minimum group sizes
- Comes before: small-group suppression
- Defined in: [Suppress groups small enough to identify someone](who-may-see-what.md#suppress-small-groups)
- Address: https://rollingedition.com/concepts/data-governance/minimum-group-size

## Model Context Protocol

The Model Context Protocol (MCP) is an open standard for connecting AI applications to outside tools and data. A program that offers them, called a server, can then work with any application that supports the protocol.

- Also: MCP
- Implemented by: mcp 2.4.1
- The same as: https://rollingedition.com/concepts/artificial-intelligence/mcp-protocol
- Defined in: [Serve the semantic layer over MCP](serve-over-mcp.md)
- Address: https://rollingedition.com/concepts/ai-agents/model-context-protocol

## net revenue

Net revenue is what a company earns from sales after taking off discounts, and usually returns, refunds and sales tax too. Companies differ on the details, so each needs one written definition before its reports can agree.

- A kind of: metric
- Defined in: [Run the SQL and check the number](bi-agent-end-to-end.md#check-the-first-number)
- Address: https://rollingedition.com/concepts/data-warehousing/net-revenue

## NL2SQL-BUGs

NL2SQL-BUGs is a benchmark for finding and classifying semantic errors in SQL written from plain-language questions, where a query runs but doesn't answer what was asked. Liu and colleagues built it from 2,018 expert-annotated examples, and sort the errors into 9 categories and 31 subcategories.

- Contrasts with: failure kind
- Defined in: [Definitions the schema doesn't hold](wrong-numbers.md#definitions-not-in-schema)
- Address: https://rollingedition.com/concepts/llm-evaluation/nl2sql-bugs

## nonexistent filter value

A nonexistent filter value, in text-to-SQL, is a value that a question names but no row of the database holds, such as a region that isn't in the data. A query for it runs and finds nothing, which can look like an answer.

- Also: nonexistent filter values
- Contrasts with: unanswerable question
- Defined in: [Kinds of questions the warehouse can't answer](say-when-it-cannot.md#kinds-of-unanswerable)
- Address: https://rollingedition.com/concepts/artificial-intelligence/nonexistent-filter-value

## nonexistent SELECT column

A nonexistent SELECT column is a kind of unanswerable question in text-to-SQL: no column of the database holds the values it needs, such as customers' ages when no age is stored. The right response is to say so.

- Defined in: [Kinds of questions the warehouse can't answer](say-when-it-cannot.md#kinds-of-unanswerable)
- Address: https://rollingedition.com/concepts/artificial-intelligence/nonexistent-select-column

## order_refunds

In this book, order_refunds is a metric for refunded money in which each refund counts on the local day its order was placed, not the day the money went back.

- A kind of: simple metric
- Defined in: [Build ratio and derived metrics from simple ones](semantic-layer.md#ratio-and-derived-metrics)
- Address: https://rollingedition.com/concepts/data-warehousing/order-refunds

## output schema

An output schema, in the Model Context Protocol, is a tool's declaration of the structure its results will have, written as a JSON Schema. The calling application can check each result against it before using the result.

- Also: outputSchema
- Part of: MCP tool
- Defined in: [Return answers with their provenance](serve-over-mcp.md#return-provenance)
- Address: https://rollingedition.com/concepts/ai-agents/output-schema

## paired difference

A paired difference is the gap between two versions' scores on the same item, usually averaged over all the items. Because both versions face the same items, differences in how hard the items are cancel out.

- Also: paired differences, mean paired difference
- Close to: https://rollingedition.com/concepts/artificial-intelligence/paired-difference
- Close to: https://rollingedition.com/concepts/search-and-recommendation/per-query-differences
- Computed from: correct
- Defined in: [Gate a change in CI](catch-regressions.md#gate-a-change)
- Address: https://rollingedition.com/concepts/llm-evaluation/paired-difference

## parsing

Parsing is the step that turns text in a formal language, such as SQL, into a tree of its parts: for SQL, the statements, tables, columns and functions. A program can then check the structure of the text instead of searching it for strings of characters.

- Comes before: allowlist
- Comes before: qualify
- Defined in: [Parse the SQL before it runs](guarded-sql.md#parse-before-running)
- Address: https://rollingedition.com/concepts/artificial-intelligence/parsing

## penalty score

A penalty score, for a system that can decline, is the average of its points: one for each right answer or right refusal, none for refusing a question that has an answer, and a chosen number taken away for each wrong answer, one to an unanswerable question included. Higher is better.

- Formula: `penalty score = (right answers + correct declines − c × wrong numbers) / questions asked`
- Computed from: wrong answer
- Defined in: [Measure declines, not only accuracy](say-when-it-cannot.md#measure-declines)
- Address: https://rollingedition.com/concepts/llm-evaluation/penalty-score

## PolicyLayer

In this book, PolicyLayer is the class that shows each role only the business metrics it may use, and applies that role's access rules to every query behind them.

- A kind of: semantic layer
- Comes before: PolicyToolbox
- Defined in: [Apply row filters in the compiler](who-may-see-what.md#row-filters-in-compiler)
- Address: https://rollingedition.com/concepts/data-governance/policy-layer

## PolicyToolbox

In this book, PolicyToolbox is the set of tools through which the agent asks for business metrics. It ends the run with a refusal when the user's role isn't allowed what was asked for.

- A kind of: metric tool
- Part of: semantic server
- Defined in: [Measure access on the golden questions](who-may-see-what.md#measure-access)
- Address: https://rollingedition.com/concepts/data-governance/policy-toolbox

## primary entity

A primary entity, in a semantic layer such as MetricFlow, is the key that identifies each row of a table, with one row per value. Other tables join to it, many rows to one, much as they would to a primary key.

- Also: primary entities
- True for: metricflow 0.214.0
- A kind of: entity
- Contrasts with: foreign entity
- Defined in: [Describe each table as a semantic model](semantic-layer.md#entities-measures-dimensions)
- Address: https://rollingedition.com/concepts/data-warehousing/primary-entity

## principal

A principal is the identity a request is made under, such as a person, a service account or an application, as confirmed by the sign-in system. Access rules say what each principal may do.

- Also: principals
- Part of: audit entry
- Defined in: [Log who asked what, and what ran](who-may-see-what.md#log-who-asked)
- Address: https://rollingedition.com/concepts/data-governance/principal

## provenance

Provenance is the record of where a piece of data or an answer came from and how it was produced: its source, the steps that made it and when. It lets someone check the result or trace a mistake back.

- Part of: ToolReply
- Defined in: [Show the provenance with every answer](say-when-it-cannot.md#show-provenance)
- Address: https://rollingedition.com/concepts/data-governance/provenance

## public benchmark

A public benchmark is a published collection of tasks with known answers and an agreed way to score them. It lets anyone score a system on the same tasks as others have used, though two scores compare fairly only when both were run the same way.

- Also: public benchmarks
- Contrasts with: golden question
- Defined in: [Why a public benchmark isn't your test](golden-questions.md#benchmarks-are-not-your-test)
- Address: https://rollingedition.com/concepts/llm-evaluation/public-benchmark

## qualify

To qualify a column in SQL is to name it with the table it belongs to, such as orders.total instead of total. Tools do this by looking each column up in the schema, which also exposes columns that don't exist.

- Also: qualification, qualifies
- True for: sqlglot 30.41.0
- Implemented by: sqlglot 30.41.0
- The same as: https://rollingedition.com/concepts/data-engineering/qualify
- Defined in: [Parse the SQL before it runs](guarded-sql.md#parse-before-running)
- Address: https://rollingedition.com/concepts/artificial-intelligence/column-qualification

## question kind

In this book, a question's kind is a label on each test question that says what a correct reply looks like, such as an answer or a decline.

- Part of: golden question
- Defined in: [Write questions from the work people do](golden-questions.md#write-golden-questions)
- Address: https://rollingedition.com/concepts/llm-evaluation/kind

## ratio metric

A ratio metric is a metric that divides one total by another, such as revenue divided by the number of orders. It's computed from a group's two totals, not as the average of each row's own ratio.

- Also: ratio metrics
- A kind of: metric
- Computed from: simple metric
- Defined in: [Build ratio and derived metrics from simple ones](semantic-layer.md#ratio-and-derived-metrics)
- Address: https://rollingedition.com/concepts/data-warehousing/ratio-metric

## raw schema

A raw schema is the part of a data warehouse that holds data as it was loaded from source systems, before cleaning or modelling. Later tables are built from it, and can be rebuilt if their logic changes.

- Defined in: [Meet the shop and its warehouse](bi-agent-end-to-end.md#meet-the-shop)
- Address: https://rollingedition.com/concepts/data-warehousing/raw-schema

## recording

A recording is a saved set of a model's real replies, with a record of the model version and prompts that produced them. Code replays it instead of calling the model, so a run gives the same results each time at no cost.

- Also: recordings
- The same as: https://rollingedition.com/concepts/llm-evaluation/recording
- Defined in: [Ask a question, get SQL from a model](bi-agent-end-to-end.md#ask-for-sql)
- Address: https://rollingedition.com/concepts/artificial-intelligence/recording

## reference label

A reference label is the verdict, such as pass or fail, that is treated as correct when checking how well a model grades answers. It comes from people or from an exact check, and the grader is scored by how often it agrees.

- Also: reference labels
- Computed from: comparison rule
- Computed from: golden result
- Defined in: [Calibrate the judge against reference labels](catch-regressions.md#calibrate-the-judge)
- Address: https://rollingedition.com/concepts/llm-evaluation/reference-label

## refund rate

A refund rate is the share of sales that is refunded, counted in money or in orders. Teams differ on details, such as whether cancelled orders count, so the definition has to be agreed and written down.

- A kind of: ratio metric
- Computed from: order_refunds
- Defined in: [Build ratio and derived metrics from simple ones](semantic-layer.md#ratio-and-derived-metrics)
- Address: https://rollingedition.com/concepts/data-warehousing/refund-rate

## regression gate

A regression gate is an automated check, usually in CI, that compares a change with the current version on the same tests and blocks the merge when quality, cost or speed gets worse by more than an agreed amount.

- Also: CI gate
- Computed from: paired difference
- Close to: https://rollingedition.com/concepts/llm-observability/regression-gate
- Defined in: [Gate a change in CI](catch-regressions.md#gate-a-change)
- Address: https://rollingedition.com/concepts/llm-evaluation/regression-gate

## repair

Repair is giving a model the error or refusal that its output caused, such as a database error from SQL it wrote, and asking for a corrected version. A limit on the number of attempts makes sure that a failing request ends.

- Part of: guarded SQL
- Defined in: [Repair once from the error](guarded-sql.md#repair-once)
- Address: https://rollingedition.com/concepts/ai-agents/repair

## request validation

Request validation is checking a request against the allowed names and values before running it. When the request comes from a language model, sending back each problem with what would be allowed gives the model a chance to correct itself.

- Also: validating a request, validation
- Part of: metrics-first
- Defined in: [Validate the request against the layer](metrics-first.md#validate-the-request)
- Address: https://rollingedition.com/concepts/ai-agents/request-validation

## role

A role is a named set of access permissions tied to a job, such as analyst or support agent. People are given the role instead of individual permissions, so changing the role changes access for everyone who holds it.

- Also: roles
- Part of: provenance
- Part of: golden question
- Part of: audit entry
- Comes before: role's view
- Comes before: PolicyLayer
- Comes before: forbidden question
- Comes before: binding the role at build
- Defined in: [Keep the agent inside who may see what](who-may-see-what.md)
- Address: https://rollingedition.com/concepts/data-governance/requester-role

## role's view

In this book, a role's view is the version of a table that one role, such as support, may read: only the rows it may see, without the columns it's denied, and with a constant in place of each masked value.

- Also: role view, role's views
- Kinds: secure view
- A kind of: control
- Defined in: [Give each role a database of views](guarded-sql.md#views-per-role)
- Address: https://rollingedition.com/concepts/data-governance/role-view

## row access policy

A row access policy is a row filter built into a database: a rule, attached to a table, that sets which rows each user or role may see. The database applies it to every query, so whoever writes the SQL can't leave it out.

- Also: row access policies
- A kind of: row filter
- Defined in: [Apply row filters in the compiler](who-may-see-what.md#row-filters-in-compiler)
- Address: https://rollingedition.com/concepts/data-governance/row-access-policy

## row filter

A row filter is an access rule attached to a table that adds a condition, such as region = 'EMEA', to every query that reads it. Each user or role sees only the rows they may see, as long as every query goes through whatever applies the filter: the database, or code in front of it.

- Also: row filters
- Contrasts with: column mask
- Part of: PolicyLayer
- A kind of: control
- Defined in: [Apply row filters in the compiler](who-may-see-what.md#row-filters-in-compiler)
- Address: https://rollingedition.com/concepts/data-governance/row-filter

## schema

A schema, in databases, is the description of how data is laid out: which tables exist, what their columns are called and what type of value each one holds.

- Also: schemas
- Part of: layered context
- Comes before: schema-only text-to-SQL
- Defined in: [What the schema says, and what it doesn't](layered-context.md#what-the-schema-says)
- Address: https://rollingedition.com/concepts/data-warehousing/schema

## schema layer

In this book, the schema layer is the part of the agent's context that lists every table in the data warehouse, with each column's name and type.

- Part of: layered context
- Defined in: [What the schema says, and what it doesn't](layered-context.md#what-the-schema-says)
- Address: https://rollingedition.com/concepts/artificial-intelligence/schema-layer

## schema-only text-to-SQL

Schema-only text-to-SQL is having a language model write a database query from two things alone: a question in plain words, and the database's schema, which is its tables with each column's name and type. The query can run and still be wrong, because a schema doesn't say which records count.

- Also: schema-only SQL
- Contrasts with: metric
- Defined in: [Ask a question, get SQL from a model](bi-agent-end-to-end.md#ask-for-sql)
- Address: https://rollingedition.com/concepts/artificial-intelligence/schema-only-text-to-sql

## scorecard

A scorecard, in evaluation, is a report that sets several measures of a system side by side, such as accuracy, wrong answers, refusals and cost. It keeps a single average from hiding a weakness.

- Also: scorecards
- Measured from: golden question
- Measured from: recording
- Defined in: [Score a run on more than accuracy](catch-regressions.md#score-a-run)
- Address: https://rollingedition.com/concepts/llm-evaluation/scorecard

## Scott's pi

Scott's pi is a measure of how far two raters agree beyond chance: 1 is full agreement and 0 is what chance would give. Unlike Cohen's kappa, it works out chance from both raters' label shares pooled together.

- Also: pi, π
- Formula: `kappa, pi = (p_o − chance) / (1 − chance)`
- Part of: judge calibration
- Computed from: https://rollingedition.com/concepts/search-and-recommendation/observed-agreement
- Defined in: [Calibrate the judge against reference labels](catch-regressions.md#calibrate-the-judge)
- Address: https://rollingedition.com/concepts/llm-evaluation/scotts-pi

## secondary suppression

Secondary suppression, or complementary suppression, is hiding extra cells in a published table so that a cell already hidden for privacy can't be worked out by subtracting the others from the totals.

- Also: complementary suppression
- Defined in: [Subtracting two answers recovers a group](who-may-see-what.md#differencing-limit)
- Address: https://rollingedition.com/concepts/data-governance/secondary-suppression

## secure view

A secure view, in the Snowflake data warehouse, is a stored query, read like a table, that shows its definition only to authorized users and skips optimizations that could expose the rows it filters out.

- Also: secure views
- Defined in: [Give each role a database of views](guarded-sql.md#views-per-role)
- Address: https://rollingedition.com/concepts/data-governance/secure-view

## selective risk

Selective risk, for a system that can decline, is the share of the answers it gives that are wrong. Questions it declines don't count, so the figure means little without coverage, the share of questions it answers.

- Formula: `selective risk = wrong numbers / questions answered with a number`
- Computed from: wrong answer
- Part of: scorecard
- Defined in: [Measure declines, not only accuracy](say-when-it-cannot.md#measure-declines)
- Address: https://rollingedition.com/concepts/llm-evaluation/selective-risk

## self-preference

Self-preference is the tendency of a language model that grades answers to favour those it wrote itself over others of equal quality.

- Also: self-enhancement bias
- Defined in: [Calibrate the judge against reference labels](catch-regressions.md#calibrate-the-judge)
- Address: https://rollingedition.com/concepts/llm-evaluation/self-preference

## semantic layer

A semantic layer is a shared set of definitions, kept between a data warehouse and the tools that query it, that states each metric, dimension and join once. Every report or agent that uses it then computes the same metric the same way.

- Also: semantic layers
- True for: metricflow 0.214.0
- Implemented by: metricflow 0.214.0
- Comes before: metrics-first
- Comes before: metric tool
- Comes before: semantic server
- Defined in: [Define metrics once in a semantic layer](semantic-layer.md)
- Address: https://rollingedition.com/concepts/data-warehousing/semantic-layer

## semantic model

A semantic model, in a semantic layer such as MetricFlow, is the description of one table: where to find it, the keys it can be joined on, the columns you can group and filter by, and the date its numbers are counted on. Metrics are then defined on it instead of written as separate SQL queries.

- Also: semantic models
- True for: metricflow 0.214.0
- Part of: semantic layer
- Defined in: [Describe each table as a semantic model](semantic-layer.md#entities-measures-dimensions)
- Address: https://rollingedition.com/concepts/data-warehousing/semantic-model

## semantic server

In this book, the semantic server is the Model Context Protocol (MCP) server that gives AI agents the company's agreed definitions of its business metrics, as tools they can call.

- A kind of: server
- Defined in: [Serve the semantic layer over MCP](serve-over-mcp.md)
- Address: https://rollingedition.com/concepts/ai-agents/semantic-server

## server

A server, in the Model Context Protocol, is a program that offers tools, data or prompts to AI applications through a standard interface. The application that connects to it, called the host, decides what its model sees of them.

- Also: MCP server, servers
- Part of: Model Context Protocol
- Defined in: [Serve the semantic layer over MCP](serve-over-mcp.md)
- Address: https://rollingedition.com/concepts/ai-agents/mcp-server

## ServerToolbox

In this book, ServerToolbox is the class that lets the agent's loop call tools on a Model Context Protocol (MCP) server.

- Part of: host
- Defined in: [Answer questions through a host](serve-over-mcp.md#answer-through-a-host)
- Address: https://rollingedition.com/concepts/ai-agents/server-toolbox

## settling window

In this book, a settling window is the time after a period ends during which events that count towards its figure, such as late refunds, can still arrive.

- Also: settling windows
- Comes before: freshness check
- Defined in: [Check freshness before answering](say-when-it-cannot.md#check-freshness)
- Address: https://rollingedition.com/concepts/data-warehousing/settling-window

## simple metric

A simple metric, in a semantic layer, is one that aggregates a single column or expression of one table, such as the sum of order amounts. Other kinds, such as ratios, are built from simple ones.

- Also: simple metrics
- True for: metricflow 0.214.0
- A kind of: metric
- Defined in: [Build ratio and derived metrics from simple ones](semantic-layer.md#ratio-and-derived-metrics)
- Address: https://rollingedition.com/concepts/data-warehousing/simple-metric

## small-group suppression

Small-group suppression is a privacy rule that hides any figure, such as a total or an average, that covers fewer than a set number of people. It keeps a single result from revealing something about the few people behind it.

- Also: suppression, suppressed group
- Part of: PolicyLayer
- Comes before: secondary suppression
- Defined in: [Suppress groups small enough to identify someone](who-may-see-what.md#suppress-small-groups)
- Address: https://rollingedition.com/concepts/data-governance/small-group-suppression

## Spider 2.0

Spider 2.0 is a public benchmark that tests how well AI systems write SQL for the kind of work companies do. Lei and colleagues drew its tasks from enterprise databases, many with hundreds of columns or more, and one task can take several queries.

- A kind of: public benchmark
- Defined in: [The table with the tempting name](wrong-numbers.md#the-tempting-table)
- Address: https://rollingedition.com/concepts/llm-evaluation/spider-2

## stable break

In this book, a stable break is a question that the old version answered correctly in nearly every repeated run and the new version got wrong in nearly every one.

- Also: stable breaks
- Part of: regression gate
- Defined in: [Gate a change in CI](catch-regressions.md#gate-a-change)
- Address: https://rollingedition.com/concepts/llm-evaluation/stable-break

## step limit

A step limit is the most model calls or actions that an AI agent may take in one run. Reaching it ends the run, finished or not, which stops a stuck agent from running and spending without end.

- Contrasts with: decline
- Defined in: [Measure metrics-first on the golden questions](metrics-first.md#measure-metrics-first)
- Address: https://rollingedition.com/concepts/ai-agents/step-limit

## structured content

Structured content is the part of a Model Context Protocol tool result that carries its data as JSON, in the field structuredContent. A program can read it directly instead of parsing the result's text.

- Also: structuredContent
- Defined in: [Return answers with their provenance](serve-over-mcp.md#return-provenance)
- Address: https://rollingedition.com/concepts/ai-agents/structured-content

## structured reply

A structured reply, from a language model, also called structured output, is an answer in a fixed format, such as JSON with set fields, instead of free text. A program can then read each field and check it before acting on it.

- Also: structured replies
- Kinds: metric request
- Defined in: [Ask for a request, not SQL](metrics-first.md#request-not-sql)
- Address: https://rollingedition.com/concepts/ai-agents/structured-reply

## t interval

A t interval is a confidence interval for a mean: the sample mean plus and minus its standard error times a value from Student's t distribution. The fewer the observations, the larger that value, because the spread itself is then less certain.

- Computed from: paired difference
- Computed from: https://rollingedition.com/concepts/search-and-recommendation/standard-error
- Computed from: https://rollingedition.com/concepts/search-and-recommendation/t-distribution
- Part of: regression gate
- Defined in: [Gate a change in CI](catch-regressions.md#gate-a-change)
- Address: https://rollingedition.com/concepts/llm-evaluation/t-interval

## time spine

A time spine is a table with one row for every day, or other period, and no gaps. Queries can join their data to it so that periods with no activity still appear, running totals cover every day, and each day can be placed in a fiscal calendar.

- True for: metricflow 0.214.0
- Part of: semantic layer
- Defined in: [Describe each table as a semantic model](semantic-layer.md#entities-measures-dimensions)
- Address: https://rollingedition.com/concepts/data-warehousing/time-spine

## token audience

A token audience is the service that an access token was issued for, usually named inside the token. A service should reject any token meant for another, so that a stolen or forwarded token can't be used elsewhere.

- Also: intended audience
- Defined in: [Carry the caller's role into every query](serve-over-mcp.md#carry-the-role)
- Address: https://rollingedition.com/concepts/ai-agents/token-audience

## token budget

A token budget is the most tokens that one model call's prompt may use, after leaving room for the reply. It keeps a prompt within the model's context window and its cost in check, and forces a choice about what to include.

- Defined in: [Fit the context to a budget](layered-context.md#fit-a-context-budget)
- Address: https://rollingedition.com/concepts/large-language-models/token-budget

## token estimate

A token estimate is an approximate count of the tokens in a text, made without the model's tokenizer, often by dividing the number of characters by a fixed ratio. It can be too high or too low, so compare it with the tokenizer's count before a limit depends on it.

- Defined in: [Fit the context to a budget](layered-context.md#fit-a-context-budget)
- Address: https://rollingedition.com/concepts/large-language-models/token-estimate

## TokenVerifier

In the MCP Python SDK, a TokenVerifier is the object a server uses to check the access token sent with a request. Its verify_token() method returns the client's ID and permissions if the token is valid, and None if it isn't.

- Also: AccessToken
- True for: mcp 2.4.1
- Implemented by: mcp 2.4.1
- Defined in: [Carry the caller's role into every query](serve-over-mcp.md#carry-the-role)
- Address: https://rollingedition.com/concepts/ai-agents/token-verifier

## tolerance

A tolerance is the largest difference between two numbers that still counts as a match. When a computed answer is checked against a reference, it allows for rounding, as a percentage of the value, a fixed amount or both.

- Also: absolute slack
- Part of: comparison rule
- Defined in: [Order, rounding and column names](golden-questions.md#order-rounding-names)
- Address: https://rollingedition.com/concepts/llm-evaluation/comparison-tolerance

## tool

A tool, for a language model, is a function that a program lets the model ask for, described by its name, what it does and the arguments it takes. The model writes the request, and the program decides whether to run it.

- Also: tools
- The same as: https://rollingedition.com/concepts/search-and-recommendation/tool
- Comes before: trace
- Defined in: [Answer from one defined metric](bi-agent-end-to-end.md#answer-from-a-metric)
- Address: https://rollingedition.com/concepts/ai-agents/tool

## tool execution error

In the Model Context Protocol, a tool execution error is a failure inside a tool, such as a failed API call or an invalid input, returned as a normal result with isError set to true, so that the model can read it and try again.

- Also: tool error, tool errors, ToolError
- Contrasts with: decline
- Defined in: [Return answers with their provenance](serve-over-mcp.md#return-provenance)
- Address: https://rollingedition.com/concepts/ai-agents/tool-execution-error

## ToolReply

In this book, ToolReply is the object that every tool on the book's MCP server returns. It has a text for the model to read and, when no more calls are needed, the final answer: the data and where it came from, or the reason for declining.

- A kind of: structured content
- Defined in: [Return answers with their provenance](serve-over-mcp.md#return-provenance)
- Address: https://rollingedition.com/concepts/ai-agents/tool-reply

## trace

A trace is the ordered record of everything one run or request did: for an AI agent, each model reply, tool call and tool result. It lets you see afterwards how the answer was reached and where it went wrong.

- Also: traces
- The same as: https://rollingedition.com/concepts/search-and-recommendation/trace
- Defined in: [Read the trace of one run](bi-agent-end-to-end.md#read-one-trace)
- Address: https://rollingedition.com/concepts/ai-agents/trace

## unanswerable question

An unanswerable item, or unanswerable question, is a test question whose answer isn't in the data or documents a system works from. It checks that the system says so instead of making up an answer.

- Also: unanswerable questions
- Kinds: nonexistent SELECT column
- Defined in: [Cover declines and roles, not only answers](golden-questions.md#cover-declines-and-roles)
- Address: https://rollingedition.com/concepts/llm-evaluation/unanswerable-item

## unwritten filter

In this book, an unwritten filter is a rule about which records count, such as leaving out cancelled orders, that the people who own a number follow but never wrote down. A query that leaves it out still runs, but its number is wrong.

- Also: unwritten filters
- A kind of: failure kind
- A kind of: failure kind
- Defined in: [Filters nobody wrote down](wrong-numbers.md#unwritten-filters)
- Address: https://rollingedition.com/concepts/data-warehousing/unwritten-filter

## verified query

A verified query is a question paired with SQL that a person has checked against the business's definitions. Text-to-SQL systems show such pairs to the model as examples, or reuse them when a similar question comes in.

- Also: verified queries
- Part of: layered context
- Part of: verified query repository
- Contrasts with: golden question
- Defined in: [Retrieve verified queries as examples](layered-context.md#retrieve-verified-queries)
- Address: https://rollingedition.com/concepts/artificial-intelligence/verified-query

## verified query repository

A verified query repository, in Snowflake's Cortex Analyst, is a collection of questions paired with SQL that has been checked to answer them. Cortex Analyst, an assistant that answers questions from a company's data, draws on the pairs that resemble a new question.

- Defined in: [Retrieve verified queries as examples](layered-context.md#retrieve-verified-queries)
- Address: https://rollingedition.com/concepts/artificial-intelligence/verified-query-repository

## Wilson interval

A Wilson interval is a confidence interval for a proportion, such as a pass rate. Unlike the simplest formula, it never runs below 0 or above 1, and it is more reliable with small samples or rates near either end.

- Also: Wilson's interval, Wilson score interval
- Formula: `centre = (p + z² / 2n) / (1 + z² / n) half = z × √( p(1 − p) / n + z² / 4n² ) / (1 + z² / n) interval = centre − half to centre + half`
- Part of: scorecard
- A kind of: https://rollingedition.com/concepts/artificial-intelligence/interval
- Defined in: [Score a run on more than accuracy](catch-regressions.md#score-a-run)
- Address: https://rollingedition.com/concepts/llm-evaluation/wilson-interval

## worker

A worker, or worker process, is a separate process that does a job for a main program. A risky or slow job, such as a query written by a model, can then be limited, timed and stopped without harming the main program.

- Also: worker process
- Part of: guarded SQL
- Defined in: [Enforce the deadline by killing a process](guarded-sql.md#time-the-plan)
- Address: https://rollingedition.com/concepts/artificial-intelligence/worker

## wrong answer

A wrong answer, in scoring a system that queries data, is one whose result differs from the reference result, or any result at all for a question that should be declined. Unlike an error, it can look right.

- Also: wrong answers
- Measured from: golden question
- Contrasts with: error
- Defined in: [Score both on five golden questions](bi-agent-end-to-end.md#score-five-questions)
- Address: https://rollingedition.com/concepts/llm-evaluation/wrong-outcome
