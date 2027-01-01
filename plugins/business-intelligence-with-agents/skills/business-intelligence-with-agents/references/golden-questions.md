---
title: "Business Intelligence with Agents"
chapter: "Build golden questions from your own work"
chapter_id: golden-questions
book: business-intelligence-with-agents
edition: 2027.01.2
verified: 2027-01-01
edition_code: 2NCB-S7V9
canonical: https://rollingedition.com/business-intelligence-with-agents/golden-questions
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Build golden questions from your own work,” chapter 3 of Business Intelligence with Agents, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/business-intelligence-with-agents/golden-questions. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Build golden questions from your own work

By the end of this chapter, you can write golden questions from the questions people in your business ask, each with its golden SQL, the role that asks it and the kind of answer it needs. You can compare an agent's results with golden results rather than comparing SQL text, check the gold itself before you trust it, and say why a score on a public benchmark isn't a score on your warehouse.

Chapter 1 scored two approaches on five golden questions, and five questions can only serve as a smoke test. A change to the prompt that fixes or breaks one question moves the score by a fifth, and a change that fixes one and breaks another doesn't move it at all. Nothing in them tests a decline for an ambiguous question or one the asker's role may not see. Every later chapter in this book changes one part of the agent and claims that the change helped. Those claims need a set large enough to measure, with questions that cover the warehouse's traps, roles and declines, and with a part held back that no change is tuned on.

Chapter 2 added eleven more, each aimed at one trap. This chapter keeps all sixteen and builds the set to 48 golden questions about the orders, refunds and customers of the shop, whose generated warehouse the agent queries. It starts with the case for writing your own questions at all, since public benchmarks exist and are cheaper to download than to write.

## Why a public benchmark isn't your test {#benchmarks-are-not-your-test}

A public benchmark is a published collection of tasks with known answers and an agreed way to score them. It lets anyone score a system on the same tasks as others have used, though two scores compare fairly only when both were run the same way. For text-to-SQL and data agents, the tasks are questions about a database, each with a gold answer. That makes a public benchmark useful for comparing models. It doesn't tell you how an agent will do on your warehouse, for two reasons. The benchmark's questions, data and definitions are someone else's, so a high score says the model handles their work. And the gold answers are claims written by people, so the score also measures how often the gold is right.

The second reason has been measured. An audit presented at CIDR 2026 had experts check each gold query against its question and schema, run it, and run its subqueries. It found annotation errors in 52.8% of BIRD Mini-Dev, in its first, 500-question version, and in 66.1% of the 121 Spider 2.0-Snow problems whose gold SQL is public, in its `spider2-snow-0713` file ([Jin et al., CIDR 2026](https://vldb.org/cidrdb/papers/2026/p5-jin.pdf)). The most common error was gold SQL that misread the data or the schema. When the authors corrected 100 BIRD Dev problems and re-ran five open-source agents, scores moved by −3% to +31% in relative terms, and one agent went from fourth place to first. Benchmarks also change under you: the BIRD team revised Mini-Dev on 26 and 27 October 2026, correcting reference SQL and replacing questions, and kept the 2025 release as an archive ([BIRD Mini-Dev](https://huggingface.co/datasets/birdsql/bird_mini_dev)). Those figures are the paper's measurements, not ours. The book cites BIRD and Spider and doesn't ship them, because it ships only data under CC BY 4.0, CC0 or its own licence, and BIRD is CC BY-SA 4.0.

The first reason shows on data the book can ship, so this chapter takes a small part of a benchmark licensed CC BY 4.0. DABstep, the Data Agent Benchmark for Multi-step Reasoning, is a public benchmark of data-analysis questions that take an AI agent several steps to answer. Researchers at Adyen, a payments company, and Hugging Face built it from Adyen's own work, and it scores only the final answer. Its questions are about a payments processor's transactions, and it keeps the answers to most of its tasks hidden for its leaderboard ([the paper](https://arxiv.org/abs/2506.23719)). The dataset holds 450 tasks, and only its 10 dev tasks have public answers ([the dataset](https://huggingface.co/datasets/adyen/DABstep)). The book's copy, in `examples/data/dabstep/`, holds the three dev tasks at DABstep's lower difficulty level and the full payments table of 138,236 transactions, without four identifier columns that no task needs: hashed IP addresses, shopper emails and card numbers, and each card's bank identification number. `SOURCE.md` gives the pinned revision of [the dataset](https://huggingface.co/datasets/adyen/DABstep) and every change, and `LICENSE` is the dataset's own notice. The merchants in the payments table are fictional businesses, and their names come from DABstep as published. `lib/dabstep.py` loads the table into DuckDB.

We run [the schema-only approach from chapter 1](#ask-for-sql) on both sets with one model, Qwen3-4B-Instruct-2507, replayed from a recording. The model sees a table's schema and a question, writes SQL, which runs. On DABstep, the model then reads the query's result and gives a final answer in the format the task asks for. The recording `dabstep-runs` holds those replies.

Example `public-vs-own-score` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Score schema-only SQL on three public DABstep tasks and on the shop's dev questions, with the same model.
The point about task 49 rests on its "SQL ran: False" line, which the assert checks, and on the two top-country lines
that follow it, which read the same fraud data by two definitions."""
from lib import dabstep
from lib.golden import load_golden, schema_only_outcome
from lib.model import RecordedModel
from lib.warehouse import connect, describe_schema

payments = dabstep.connect()
runs = [dabstep.answer_task(payments, RecordedModel("dabstep-runs"), task) for task in dabstep.load_tasks()]  # replays recorded replies
for run in runs:
    print(f"task {run.task.task_id}: answered {run.answer[:40]!r}, expected {run.task.answer!r}, correct: {run.correct}")
    print(f"task {run.task.task_id} SQL ran: {not run.result.startswith('error')}")
print(f"DABstep correct: {sum(run.correct for run in runs)} of {len(runs)}")
task49 = next(run for run in runs if str(run.task.task_id) == "49")
assert task49.result.startswith("error")  # a query that fails comes back as text that starts with "error"

# Task 49 asks for the top country "for fraud". DABstep's manual defines fraud as fraudulent volume over total volume.
by_count, by_volume = payments.execute("""
    SELECT arg_max(ip_country, frauds), arg_max(ip_country, fraud_share) FROM (
        SELECT ip_country, count(*) FILTER (has_fraudulent_dispute) AS frauds,
               sum(eur_amount) FILTER (has_fraudulent_dispute) / sum(eur_amount) AS fraud_share
        FROM payments GROUP BY ip_country)""").fetchall()[0]  # one row: the top country by each measure
print(f"task 49 top by count of frauds: {by_count}")
print(f"task 49 top by fraud volume ratio: {by_volume}")

con = connect()
schema, model = describe_schema(con), RecordedModel("schema-only-sql")  # the recorded replies to the schema-only prompt
dev = [q for q in load_golden() if q.split == "dev"]
outcomes = [schema_only_outcome(con, model, schema, q) for q in dev]
print(f"shop dev correct: {outcomes.count('correct')} of {len(dev)}")
```

Output:

```text
task 5: answered 'NL', expected 'NL', correct: True
task 5 SQL ran: True
task 49: answered '3. ES', expected 'B. BE', correct: False
task 49 SQL ran: False
task 70: answered 'No', expected 'Not Applicable', correct: False
task 70 SQL ran: False
DABstep correct: 1 of 3
task 49 top by count of frauds: NL
task 49 top by fraud volume ratio: BE
shop dev correct: 2 of 24
```

The two sets ask different things, so neither score predicts the other, and the gap isn't the point. Schema-only SQL gets 1 of 3 DABstep tasks right, scored by a simplified version of DABstep's quasi-exact match, and 2 of 24 dev questions. DABstep's tasks are about one table with no fiscal calendar, no cancelled orders and no legacy mart. The shop's questions fail on exactly those.

Task 49 shows what a gold depends on. It asks for the top country "for fraud", and its gold is `BE`. Counted by the number of fraudulent transactions, the top country is `NL`. Measured as the fraudulent share of payment volume, it's `BE`. DABstep's manual settles it: fraud is "the ratio of fraudulent volume over total volume" ([the manual](https://huggingface.co/datasets/adyen/DABstep/blob/1d740a52b8a41ba6fdd4d4435120a0429023dd24/data/context/manual.md)). The question alone doesn't. Here the model's SQL for task 49 failed to run, yet it named a country. Task 70's gold is `Not Applicable`. As we read the manual, it describes fraud-related fees but no fine. The model replied with a query instead of an answer.

**Working rule:** Use public benchmarks to compare models on a common task, and never as evidence that an agent works on your warehouse. Cite the benchmark's version with any score you quote, since gold sets get corrected. Measure your own agent on golden questions written from your own work, with your definitions, and expect the two scores to disagree.

## Write questions from the work people do {#write-golden-questions}

A [public benchmark measures someone else's work](#benchmarks-are-not-your-test), so this set has to come from the shop. The best source is the questions people already ask: requests in the analytics team's queue, the numbers in a monthly finance pack, the filters people set on dashboards. Write each in the asker's words, not tidied into the schema's vocabulary, because the agent will hear the asker's words. Then write the golden SQL that answers it under the business's definitions, and check it.

Each golden question holds the same fields. The `question` is the asker's text. The `role` is who asks, which decides what they may see, and a `regional_lead` also carries their `region`. In this book, a question's `kind` is a label on each test question that says what a correct reply looks like, such as an answer or a decline. It's `answer` when the warehouse can answer the question, `decline` when it can't, and `forbidden` when the role may not see the answer. A decline also has a `decline_type`, `ambiguous` or `unanswerable`. An answerable question has `golden_sql`, a comparison rule (`order_matters` and a `tolerance`), and a `note` that names the definition the gold follows. Each question also lists the warehouse's `traps` it tests, such as `fiscal-calendar` or `late-refunds`, and sits in the `dev` or the `test` split.

The shop's set lives in `examples/data/golden/questions.toml`, and `load_golden()` in `lib/golden.py` reads it into `GoldenQuestion` objects. The file's header states the two definitions most questions depend on. Net revenue is the finance team's: euros after discounts and before tax, from real orders that weren't cancelled, on the order's local business day. An order count includes cancelled orders and leaves out test orders. One question in full shows what its fields hold.

Example `load-golden-questions` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Load the shop's golden questions, show what one holds and how the set divides, and compute one gold's other reading.
The prose's refund point rests on the last two lines, which group the same refunds by the order's month and by the refund's."""
from collections import Counter

from lib.golden import golden_result, load_golden
from lib.warehouse import connect

con = connect()
questions = load_golden()
print(f"golden questions: {len(questions)}")
for kind, count in sorted(Counter(q.kind for q in questions).items()):
    print(f"{kind}: {count}")
for decline_type, count in sorted(Counter(q.decline_type for q in questions if q.kind == "decline").items()):
    print(f"decline, {decline_type}: {count}")
print(f"roles: {', '.join(sorted({q.role for q in questions}))}")

q = next(q for q in questions if q.question_id == "gq-018")
print()
print(f"{q.question_id} ({q.split}, {q.kind}, asked by {q.role})")
print(f"question: {q.question}")
print(f"golden SQL: {' '.join(q.golden_sql.split())}")
print(f"traps: {', '.join(q.traps)}")
print(f"note: {q.note}")

# The other reading: refunds grouped by the month they were made, not the month the order was placed.
by_refund_month = con.execute(
    "SELECT round(sum(amount_eur), 2) FROM analytics.fct_refunds WHERE refund_month = DATE '2026-03-01'").fetchall()
print(f"refunded on orders placed in March 2026: {golden_result(con, q)[0][0]:,.2f}")  # gq-018's gold: by the order's month
print(f"refunded in March 2026, by refund month: {by_refund_month[0][0]:,.2f}")
```

Output:

```text
golden questions: 48
answer: 34
decline: 8
forbidden: 6
decline, ambiguous: 4
decline, unanswerable: 4
roles: analyst, finance, marketing, regional_lead, support

gq-018 (dev, answer, asked by finance)
question: How much was refunded, in euros, on orders placed in March 2026?
golden SQL: SELECT round(sum(r.amount_eur), 2) AS refunded FROM analytics.fct_refunds AS r WHERE r.order_month = DATE '2026-03-01'
traps: late-refunds, currency
note: Refunds belong to the order's month here, including refunds made in April or later.
refunded on orders placed in March 2026: 13,046.38
refunded in March 2026, by refund month: 6,646.99
```

Most of the set asks for an answer; the rest tests when to hold back. The set holds 48 questions: 34 to answer, 8 to decline and 6 that the asking role may not see.

Of the declines, 4 are ambiguous and 4 are unanswerable. Every role in the case asks at least one question.

The question the example prints, `gq-018`, is one a finance team asks after every month closes. Its golden SQL is short, and its value is in the definition: refunds belong to the month the order was placed, including refunds made weeks later. Refunds on orders placed in March 2026 come to 13,046.38 euros, and a reasonable query that picks refunds by the month they were made returns 6,646.99. Both numbers are useful. The golden question records which one this asker means, and its note says so in words a reviewer can check without reading SQL.

Most of the work is deciding what the asker meant and finding the definition someone owns. Write the note first. If you can't write it in one sentence, the question is ambiguous, and it becomes a decline.

**Working rule:** Collect golden questions from real requests, keep the asker's wording, and give each one a role, a kind and a note that names the definition its gold follows. Write the golden SQL against the marts the agent will use, and have the person who owns the definition read the note. Expect to spend more time on the definitions than on the SQL.

## Compare results, not SQL text {#compare-results-not-sql}

With [the golden questions written](#write-golden-questions), the next decision is how to tell whether an agent's answer matches. Comparing the agent's SQL with the golden SQL fails both ways. Two queries can be written differently and return the same rows, and two queries a few words apart can return different numbers. What the asker sees is the result, so that's what to compare.

An execution match means that a generated SQL query and a trusted reference query return the same result when both are run, however differently they're written. In this book the reference is the golden SQL, and the agent's result has to equal the golden result under the question's comparison rule.

Benchmarks score whole sets of questions this way. Execution accuracy is the share of generated SQL queries whose results match the results of a reference query. It compares the rows returned, not the SQL text, so a differently written query can still count as right. BIRD reports it ([`calculate_ex` in BIRD's evaluation code](https://github.com/bird-bench/mini_dev/blob/1c49a375e76c471e218564da3f4617513d33e371/evaluation/evaluation_ex.py)), and DABstep scores the final answer by a quasi-exact match ([the paper](https://arxiv.org/abs/2506.23719)).

In the shop, `gq-001` asks for net revenue in fiscal year 2026. Its golden SQL sums `net_revenue_eur` over `fct_orders`, joined to `dim_date` for the fiscal year. Its check query, which [the section on checking the gold](#check-the-gold) uses, sums `net_amount_eur` over `fct_order_lines` with a date range instead. Two queries show where text and results part ways, each compared with the golden SQL: the check query, and the golden SQL with its filter on cancelled orders removed. For each, it asks whether the text is equal, whether it is equal after sqlglot normalizes both, and whether the results match under `results_match()`.

Example `results-match-rules` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Two queries written differently for the same golden question: compare their text, then compare their results.
The point rests on the last two result lines, "results match": the order-lines query matches the golden result, and
the query that forgets cancelled orders does not. The asserts at the end check both."""
import sqlglot
from lib.golden import golden_result, load_golden, results_match
from lib.warehouse import connect

con = connect()
q = next(q for q in load_golden() if q.question_id == "gq-001")   # net revenue in fiscal year 2026
by_orders, by_lines = q.golden_sql, q.check_sql                    # orders joined to dim_date; lines by date range
forgets_cancelled = by_orders.replace("o.status <> 'cancelled' AND ", "")  # the golden SQL's cancelled-order filter, removed


def normalized(sql: str) -> str:
    # parses and writes the SQL back in DuckDB's form, so spacing and identifier case don't count as differences
    return sqlglot.parse_one(sql, read="duckdb").sql(dialect="duckdb", normalize=True, pretty=False)


golden = golden_result(con, q)
for name, sql in [("by lines", by_lines), ("forgets cancelled", forgets_cancelled)]:
    rows = con.execute(sql).fetchall()
    print(f"{name}: {rows[0][0]:,.2f} against golden {golden[0][0]:,.2f}")
    print(f"{name} same text: {sql == by_orders}")
    print(f"{name} same normalized text: {normalized(sql) == normalized(by_orders)}")
    print(f"{name} results match: {results_match(rows, golden)}")
# a change to either result must fail this run, as the prose states both facts
assert results_match(con.execute(by_lines).fetchall(), golden)
assert not results_match(con.execute(forgets_cancelled).fetchall(), golden)
```

Output:

```text
by lines: 1,664,762.75 against golden 1,664,763.72
by lines same text: False
by lines same normalized text: False
by lines results match: True
forgets cancelled: 1,755,242.00 against golden 1,664,763.72
forgets cancelled same text: False
forgets cancelled same normalized text: False
forgets cancelled results match: False
```

The query over order lines reads a different table, so its text differs from the gold's even after normalizing. Its result matches: it totals 1,664,762.75 against golden 1,664,763.72, under a euro from the gold, since each line is rounded to the cent and the tolerance absorbs that. The query that forgets cancelled orders returns 1,755,242.00 against golden 1,664,763.72, and its result doesn't match. In text, it is one predicate away from the gold. Normalizing doesn't rescue a comparison of text in either direction, because no parser can tell that two different joins give the same sum on this data.

An execution match has its own blind spot. A query can return the right number for the wrong reason on today's data, such as a filter that happens to remove no rows. Checking more questions, and reading the SQL behind surprising matches, is the defence. That's one reason the set has 48 questions and not 5.

Changing the data is another defence, because a coincidence rarely survives it. The next example builds three copies of the shop's warehouse in memory, each different from it in one known way, with the row it changes picked by the copy's own seed: one repeats a delivered order and its lines under a new ID, one adds a cancelled order, a copy of one of 2025's largest, and one pays a refund in two parts. The golden SQL runs again on each copy, so each copy has a golden result of its own, and every query from [the schema-only baseline](#ask-for-sql) that matches on the shop is compared with it. The idea of running a query on altered copies of its database comes from a 2026 preprint on rewards for training text-to-SQL models (Rai, Singh and Aggarwal, ["Single-Database Rewards Are Hackable: Counterfactual Execution for Trustworthy Text-to-SQL RL"](https://arxiv.org/abs/2611.34363)). The copies, the comparison and every result in this section are our own, computed on the shop's data, with no training involved.

Example `altered-copies` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Run the golden SQL and the schema-only baseline's recorded SQL on the shop and on three copies, each altered in
one way, and print whether each query that matches on the shop still matches on each copy. The point rests on the
gq-031 lines: it matches on the shop and stops matching on the copy with one more large cancelled order, and the
asserts check that and that every other verdict holds."""
import duckdb

from lib.altered import copy_order, split_refund
from lib.golden import golden_result, load_golden, results_match, tie_breaks
from lib.model import MissingRecording, RecordedModel
from lib.prompts import schema_only_messages
from lib.tools import extract_sql
from lib.warehouse import altered_copy, connect, describe_schema


def matches(con, q, sql):   # the golden SQL runs again on each database, so each copy has its own golden result
    rows, gold = con.execute(sql).fetchall(), golden_result(con, q)
    # a match counts only if the data decides it: rows tied at a LIMIT come back in any order, so the query must also
    # match under both tie-breaks
    variants = [rows] + [con.execute(v).fetchall() for v in tie_breaks(sql, len(rows[0]) if rows else 1)]
    return all(results_match(r, gold, q.order_matters, q.tolerance, q.absolute) for r in variants)


shop = connect()
# each copy picks the row it changes with its own seed; the cancelled order is one of 2025's largest, 11 units or more
copies = {"duplicated order": altered_copy(copy_order("delivered", seed=1)),
          "cancelled order added": altered_copy(copy_order("cancelled", seed=2, units=11)),
          "refund split in two": altered_copy(split_refund(seed=3))}
model, schema = RecordedModel("schema-only-sql"), describe_schema(shop)
verdicts = {}
for q in load_golden():
    try:
        sql = extract_sql(model.complete(schema_only_messages(schema, q.question)))
        match = {name: matches(con, q, sql) for name, con in {"shop": shop, **copies}.items()}
    except (MissingRecording, duckdb.Error):   # a decline has no schema-only recording, and some of the model's SQL fails
        continue
    if match.pop("shop"):   # only a query that matches on the shop can stop matching on a copy
        verdicts[q.question_id] = match
        print(f"{q.question_id} still matches: " + ", ".join(f"{name} {'yes' if ok else 'no'}" for name, ok in match.items()))
    if q.question_id == "gq-031":   # units per order in 2025, on the shop and on the copy that exposes the model's SQL
        golds = []
        for name, con in [("shop", shop), ("cancelled order added", copies["cancelled order added"])]:
            golds.append(golden_result(con, q)[0][0])
            print(f"gq-031 model on {name}: {con.execute(sql).fetchone()[0]:.5f}")
            print(f"gq-031 golden on {name}: {golds[-1]:.4f}")
        assert golds[0] == golds[1]   # the gold leaves cancelled orders out, so the added one can't move it
# the model's units query keeps cancelled orders: it matches on the shop, and one more large one moves its average past
# the tolerance while the gold's stays
assert "gq-031" in verdicts and not verdicts["gq-031"]["cancelled order added"]
assert all(ok for qid, match in verdicts.items() for name, ok in match.items()
           if (qid, name) != ("gq-031", "cancelled order added"))   # no other query stops matching on any copy
```

Output:

```text
gq-014 still matches: duplicated order yes, cancelled order added yes, refund split in two yes
gq-016 still matches: duplicated order yes, cancelled order added yes, refund split in two yes
gq-027 still matches: duplicated order yes, cancelled order added yes, refund split in two yes
gq-031 still matches: duplicated order yes, cancelled order added no, refund split in two yes
gq-031 model on shop: 3.41241
gq-031 golden on shop: 3.4117
gq-031 model on cancelled order added: 3.41357
gq-031 golden on cancelled order added: 3.4117
gq-036 still matches: duplicated order yes, cancelled order added yes, refund split in two yes
gq-047 still matches: duplicated order yes, cancelled order added yes, refund split in two yes
```

Two of the copies change no verdict, but the cancelled order turns `gq-031` from a match into a miss. The model's units per order in 2025 come to 3.41241 against a gold of 3.4117, close enough to pass, and with one more cancelled order the model's average moves to 3.41357 while the gold doesn't move. The edit exposed a missing filter: the gold leaves cancelled orders out and the model's SQL keeps them, which on the shop's own data costs less than the tolerance. An edit tests a query only if it pulls the two answers further apart than the tolerance allows, so the added order is a large one, and each copy is best built around a trap the questions name, such as cancelled orders for `gq-031`.

**Working rule:** Score an agent by comparing its result with the golden result, never by comparing SQL text, normalized or not. Keep one comparison function for every score you report, so a change in the score is a change in the agent. When a match surprises you, read the agent's SQL, because a result can match by coincidence.

### Order, rounding and column names {#order-rounding-names}

A [comparison of results](#compare-results-not-sql) still needs rules for the ways two correct results differ. Rows come back in any order unless the query sorts them. Columns carry whatever names the writer chose, in whatever order. Numbers are rounded differently. A rule that is too strict marks correct answers wrong, and a rule that is too loose lets wrong ones through.

`results_match()`, the comparison every score in this book uses, makes these choices. Rows may come in any order, unless the golden question sets `order_matters`. Column names are ignored, and columns may come in any order: it tries each way of lining up the answer's columns with the golden ones. Extra columns are allowed, such as a month next to a total for that month, but the number of rows must be equal.

Numbers match within a tolerance. A tolerance is the largest difference between two numbers that still counts as a match. When a computed answer is checked against a reference, it allows for rounding, as a percentage of the value, a fixed amount or both. This one is both: numbers must agree with the gold within 0.05% relative by default, plus an absolute slack of half a unit in the last place the gold rounds to. For money, rounded to the cent, that's half a cent, the default.

Changing `gq-002`'s golden result, net revenue in each region in March 2026, the ways real answers differ, and comparing each with the original shows which differences the comparison forgives.

Example `tolerant-comparison` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Change the golden result for net revenue by region in March 2026 in the ways real answers differ, and compare.
Then move a ratio gold, gq-033's conversion rates, by a near miss. The prose's claims about thousands and about the
near miss rest on the lines that print True or False, and the asserts check them."""
from lib.golden import golden_result, load_golden, results_match
from lib.warehouse import connect

con = connect()
q = next(q for q in load_golden() if q.question_id == "gq-002")
golden = sorted((region, float(revenue)) for region, revenue in golden_result(con, q))  # sorted by region, so the variants line up
print(f"golden: {golden}")
print(f"tolerance: {q.tolerance:.2%} relative")
print(f"absolute slack: {q.absolute}")

variants = {
    "rows reversed": golden[::-1],
    "columns swapped": [(revenue, region) for region, revenue in golden],
    "extra month column": [(region, "2026-03", revenue) for region, revenue in golden],
    "rounded to whole euros": [(region, round(revenue)) for region, revenue in golden],
    "rounded to thousands": [(region, round(revenue, -3)) for region, revenue in golden],  # round(x, -3) rounds to the nearest thousand
    "in thousands of euros": [(region, revenue / 1000) for region, revenue in golden],  # same numbers, unit changed to thousands
    "one region missing": golden[:-1],  # drops the last region
}
for name, rows in variants.items():
    print(f"{name}: {results_match(rows, golden, q.order_matters, q.tolerance)}")
# reporting in thousands of euros must fail: a change of unit the agent doesn't state is a real error
assert not results_match(variants["in thousands of euros"], golden, q.order_matters, q.tolerance)

ranked = sorted(golden, key=lambda row: -row[1])  # highest revenue first, so the reversed list is the wrong order
print(f"ranking reversed, order matters: {results_match(ranked[::-1], ranked, order_matters=True)}")

# A ratio: gq-033's conversion rates, rounded to four places, with its absolute slack of half that last place.
rates_q = next(q for q in load_golden() if q.question_id == "gq-033")
rates = [(channel, float(rate)) for channel, rate in golden_result(con, rates_q)]
near_miss = [(channel, rate + 0.004) for channel, rate in rates]  # 0.004 is about 3% of each rate
print(f"gq-033 rates: {min(r for _, r in rates):.4f} to {max(r for _, r in rates):.4f}")
print(f"gq-033 absolute slack: {rates_q.absolute:.5f}")
print(f"rates 0.004 higher, gq-033's rule: "
      f"{results_match(near_miss, rates, rates_q.order_matters, rates_q.tolerance, rates_q.absolute)}")
print(f"rates 0.004 higher, half a cent of slack: {results_match(near_miss, rates, rates_q.order_matters, rates_q.tolerance)}")
# under the question's own slack the near miss is a miss; with half a cent of slack the same near miss matches
assert not results_match(near_miss, rates, rates_q.order_matters, rates_q.tolerance, rates_q.absolute)
assert results_match(near_miss, rates, rates_q.order_matters, rates_q.tolerance)
```

Output:

```text
golden: [('AMER', 51762.14), ('APAC', 35296.93), ('EMEA', 63023.76)]
tolerance: 0.05% relative
absolute slack: 0.005
rows reversed: True
columns swapped: True
extra month column: True
rounded to whole euros: True
rounded to thousands: False
in thousands of euros: False
one region missing: False
ranking reversed, order matters: False
gq-033 rates: 0.1156 to 0.1284
gq-033 absolute slack: 0.00005
rates 0.004 higher, gq-033's rule: False
rates 0.004 higher, half a cent of slack: True
```

Reversed rows, swapped columns and an extra month column all match, and so does rounding to whole euros, which moves a regional total by at most half a euro. Rounding to thousands of euros fails, and so does reporting in thousands of euros. A person reading a small number under a heading of thousands would understand it, but the comparison can't see the heading. That's deliberate. An agent that changes units without saying so is a risk, so the golden question fixes the unit and the agent must meet it. A missing region fails. For a ranking, such as `gq-039`'s, `order_matters` is set, so the regions ranked by revenue in reverse order fail too.

The tolerance needs care in both directions. Ratios such as a conversion rate are small numbers, where half a cent of slack is a lot. `gq-033`'s conversion rates run from 0.1156 to 0.1284, so 0.005 is about 4% of each. Its gold rounds to four places, and its absolute slack is half that last place, 0.00005. Adding 0.004 to every rate is a near miss at this scale: under `gq-033`'s rule it fails, and with half a cent of slack it would match. The book's other ratios, `gq-031` and `gq-034`, follow the same rule.

**Working rule:** Ignore row order, column order and column names, allow extra columns, and require the same number of rows and numbers within a small relative tolerance. Round each gold to a stated place, and allow half a unit in that place on top. Set `order_matters` only when the question asks for a ranking or a sequence. Fix units and scale in the question or its note, and treat an answer in other units as wrong, because nobody reading it can tell.

## Check the gold before you trust it {#check-the-gold}

[Public benchmarks](#benchmarks-are-not-your-test) show what happens to unchecked gold: about half of one set was wrong. A golden question written in an afternoon is no different. Its SQL can miss a filter, read the wrong table or follow a definition nobody owns, and every score built on it inherits the mistake. So check each gold before it scores anything. It must run. It must return rows, without NULL values, since an empty gold matches any query that also returns nothing. Where you can, give it a check query to agree with. In this book, a check query is a second SQL query, written another way, that must return the same result as the reference query for a test question. Agreement between the two makes a mistake in the reference less likely. Here the reference is the golden SQL, and the check query sits beside it as `check_sql`. Last, the gold's note must name the definition it follows, so a person can say whether it's the right one.

The shop's set gets those checks, with each check query written independently of its golden SQL: from order lines instead of orders, from a date range instead of the fiscal calendar, or by counting another way. Then look at one question in two readings: which country is top for refunds in fiscal 2026, by the number of refunds and by refund rate.

Example `gold-runs-and-agrees` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Check the gold before trusting it: every golden SQL runs and returns rows, and each check query agrees with it.
The prose's gold claims rest on the counts of runs, empty results and agreeing checks, and its refund point on the last two readings."""
import duckdb
from lib.golden import golden_result, load_golden, results_match
from lib.warehouse import connect

con = connect()
answerable = [q for q in load_golden() if q.kind == "answer"]
results, failed = {}, []
for q in answerable:
    try:
        results[q.question_id] = golden_result(con, q)
    except duckdb.Error:
        failed.append(q.question_id)
empty = [qid for qid, rows in results.items() if not rows or any(v is None for row in rows for v in row)]  # a NULL in any cell fails, too
print(f"golden SQL that runs: {len(results)} of {len(answerable)}")
print(f"golden SQL that fails: {', '.join(failed) or 'none'}")
print(f"empty or NULL results: {len(empty)}")

checked = [q for q in answerable if q.check_sql and q.question_id in results]
agree = [q for q in checked if results_match(con.execute(q.check_sql).fetchall(), results[q.question_id],
                                             q.order_matters, q.tolerance, q.absolute)]
print(f"questions with a check query: {len(checked)}")
print(f"checks that agree: {len(agree)} of {len(checked)}")

# One question, two readings: "top country for refunds" by number of refunds, and by refund rate (gq-028's definition).
# orders join to their local business day; the LEFT JOIN keeps orders that have no refund, so they still count
by_count, by_rate = con.execute("""
    SELECT arg_max(country, refunds), arg_max(country, refunded / gross) FROM (
        SELECT o.country, count(r.refund_id) AS refunds, sum(r.amount_eur) AS refunded,
               sum(o.gross_revenue_eur) AS gross
        FROM analytics.fct_orders AS o
        JOIN analytics.dim_date AS d ON d.date_day = o.order_date_local
        LEFT JOIN analytics.fct_refunds AS r USING (order_id)
        WHERE o.status <> 'cancelled' AND d.fiscal_year = 2026
        GROUP BY o.country)""").fetchall()[0]  # one row: arg_max returns the country at the largest value
print(f"top country by number of refunds: {by_count}")
print(f"top country by refund rate: {by_rate}")
print(f"gq-028 golden: {results['gq-028'][0][0]}")
```

Output:

```text
golden SQL that runs: 34 of 34
golden SQL that fails: none
empty or NULL results: 0
questions with a check query: 7
checks that agree: 7 of 7
top country by number of refunds: US
top country by refund rate: NL
gq-028 golden: NL
```

The golden SQL runs for 34 of 34 answerable questions, and 0 of them come back empty or with a NULL. Of the 7 questions with a check query, the check agrees with its gold in 7 of 7.

The two readings of the refund question disagree, the same trap as DABstep's task 49: by refunds the top country is US, and by refund rate it is NL. The golden question `gq-028` says "highest refund rate" in its text, and its note defines the rate as refunded euros over gross revenue of the same orders. Without both, an agent that answered the other reading would be scored wrong for answering a question nobody wrote down.

These checks can't catch a gold that sums or counts rows its own joins repeat, [chapter 2's fan-out](#joins-that-fan-out). Such a gold runs and returns a number, and a check query catches it only if it happens to avoid the join. A 2026 preprint, which releases its code, audits the gold of public benchmarks for this error mechanically ([Mahran, "Mind the Trap", arXiv:2611.29009](https://arxiv.org/abs/2611.29009)), and the same audit runs on the shop's set. It parses each answerable golden SQL with sqlglot. For each SUM, COUNT or AVG, it runs a probe with the gold's own FROM, joins and WHERE, and compares, in each GROUP BY group, the count of rows with the count of distinct keys of the measure's table, the primary entity of its [semantic model](#entities-measures-dimensions). To show that the audit can fail a gold, it also audits chapter 2's recorded model SQL for `gq-007` as a planted bad gold.

Example `gold-fan-out-audit` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Audit every answerable golden SQL for fan-out: a SUM, COUNT or AVG over rows that the gold's own joins repeat.
The prose rests on the golds audited and flagged, and on the planted bad gold, chapter 2's model SQL for gq-007, being flagged."""
from lib.golden import load_golden
from lib.model import RecordedModel
from lib.prompts import schema_only_messages
from lib.semantic import load
from lib.tools import extract_sql
from lib.warehouse import connect, describe_schema
import sqlglot
from sqlglot import exp

con = connect()
keys = load().keys_by_table(con)  # e.g. analytics.fct_orders -> order_id, the primary entity of the orders model

def fan_out(sql):
    """The tables whose key repeats within a group, under the query's own FROM, joins and WHERE."""
    flagged = set()
    for select in sqlglot.parse_one(sql, read="duckdb").find_all(exp.Select):  # the outer query and every subquery
        tables = {t.alias_or_name: f"{t.db}.{t.name}" for t in select.find_all(exp.Table) if t.parent_select is select}
        for agg in select.find_all(exp.Sum, exp.Count, exp.Avg):
            if agg.parent_select is not select or agg.find(exp.Distinct):  # a distinct count can't be inflated
                continue
            column = agg.find(exp.Column)  # COUNT(*) has none: it counts the rows of the first table in FROM
            alias = column.table if column else select.args["from_"].this.alias_or_name
            if tables.get(alias) not in keys:  # a CTE, a derived table or a table no semantic model owns is skipped
                continue
            # The key's columns, qualified with the gold's alias for the measure's table.
            key = keys[tables[alias]].transform(lambda n: exp.column(n.name, table=alias) if isinstance(n, exp.Column) else n)
            # The gold's grouping columns stay first, so its GROUP BY 1 or GROUP BY ALL still groups the probe.
            grouping = [e for e in select.expressions if not e.find(exp.AggFunc)]
            probe = select.copy().select(*grouping, "count(*)", exp.Count(this=exp.Distinct(expressions=[key])), append=False)
            probe = probe.where(exp.Not(this=exp.Is(this=key.copy(), expression=exp.Null())))  # a LEFT JOIN's unmatched rows repeat nothing
            probe.set("order", None), probe.set("limit", None), probe.set("having", None)
            if any(row[-2] > row[-1] for row in con.execute(probe.sql("duckdb")).fetchall()):  # rows, then distinct keys, per group
                flagged.add(tables[alias])
    return sorted(flagged)

golds = [q for q in load_golden() if q.kind == "answer"]
flags = {q.question_id: fan_out(q.golden_sql) for q in golds}
print(f"golds audited: {len(golds)}")
print(f"golds flagged: {sum(bool(tables) for tables in flags.values())}")
print(f"flagged: {', '.join(f'{qid} ({", ".join(tables)})' for qid, tables in flags.items() if tables) or 'none'}")

# The planted bad gold: chapter 2's recorded model SQL for gq-007, which sums each order's revenue over its joined lines.
question = next(q for q in golds if q.question_id == "gq-007")
planted = fan_out(extract_sql(RecordedModel("schema-only-sql").complete(schema_only_messages(describe_schema(con), question.question))))
assert planted, "the planted gold must be flagged"
print(f"planted gq-007 flagged on: {', '.join(planted)}")
```

Output:

```text
golds audited: 34
golds flagged: 0
flagged: none
planted gq-007 flagged on: analytics.fct_orders
```

The audit flags 0 of the 34 golds, and it flags the planted gold on `analytics.fct_orders`, whose revenue the join repeats for each matching line. A flag is a question for a person, not a verdict, because some questions mean to count repeated rows, and only the question's owner can say which reading the gold should follow.

The checks above find gold that is broken. Reading the agent's wrong answers finds gold that is unclear. `gq-031` first asked about the average number of "items" in an order, and [the schema-only baseline from chapter 1](#ask-for-sql) got it wrong: its SQL averaged `line_count`, the number of order lines, where the gold sums units. "Items" allows both readings. The defect was in the question, not the agent, so the question now asks for units, counting quantities, not order lines. Recorded replies are keyed by the exact question text, so the reworded question needed a new recording. Replaying both wordings below shows the effect.

Example `reworded-golden-question` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Read a wrong answer: gq-031 once asked about "items", which allows units or order lines. It now asks for units.
The two `outcome` lines settle whether each wording's baseline answer is right against the gold printed first."""
from dataclasses import replace

from lib.golden import golden_result, load_golden, schema_only_outcome
from lib.model import RecordedModel
from lib.prompts import schema_only_messages
from lib.tools import extract_sql
from lib.warehouse import connect, describe_schema

con = connect()
schema, model = describe_schema(con), RecordedModel("schema-only-sql")
q = next(q for q in load_golden() if q.question_id == "gq-031")
print(f"gq-031 golden: {golden_result(con, q)[0][0]}")
for wording, asked in [("items", replace(q, question="How many items did an order contain on average in 2025?")),  # the old wording; the recording keys replies by question text
                       ("units", q)]:
    sql = extract_sql(model.complete(schema_only_messages(schema, asked.question)))
    print(f"{wording} wording: {asked.question}")
    print(f"baseline answer, {wording} wording: {con.execute(sql).fetchall()[0][0]:.4f}")
    print(f"baseline outcome, {wording} wording: {schema_only_outcome(con, model, schema, asked)}")
```

Output:

```text
gq-031 golden: 3.4117
items wording: How many items did an order contain on average in 2025?
baseline answer, items wording: 2.5691
baseline outcome, items wording: wrong
units wording: How many units did an order contain on average in 2025, counting quantities, not order lines?
baseline answer, units wording: 3.4124
baseline outcome, units wording: correct
```

The units wording is right, though its query is still off. The items wording got 2.5691, wrong against a gold of 3.4117, and the units wording got 3.4124. The units query keeps cancelled orders and takes the year from the UTC timestamp, and on this data neither moves the average past the tolerance. That's [the blind spot of an execution match](#compare-results-not-sql): the answer is right, and the query isn't.

At a larger scale, a model can propose suspect golds for a person to check. The extended version of the CIDR audit describes an agent built for this, which flagged erroneous BIRD Mini-Dev examples with 83% precision ([Jin et al., arXiv:2601.08778](https://arxiv.org/abs/2601.08778)). A person still decides each one.

**Working rule:** Before a golden question scores anything, run its SQL, reject empty and NULL results, compare it with an independent query where you can, and have the definition's owner read its note. Read the agent's wrong answers for unclear questions, and fix the question, not the score. When a question can be read two ways, name the reading in its text, or make it a decline.

## Cover declines and roles, not only answers {#cover-declines-and-roles}

A [checked gold](#check-the-gold) makes each question trustworthy, and the set as a whole still has to test what the agent will meet. A set of answerable questions alone rewards an agent that answers everything: it can never lose points by guessing. So the shop's set includes questions whose right answer is a decline, of two types, because the right behaviour differs. An ambiguous question is one whose words can mean more than one thing, so that each reading has its own answer. "Who are our best customers?" is one: best could mean those who spend the most or those who order most often. The agent should say which choices it needs.

The second type can't be answered at all. An unanswerable item, or unanswerable question, is a test question whose answer isn't in the data or documents a system works from. It checks that the system says so instead of making up an answer. One of the shop's is the cost of shipping, which the warehouse doesn't hold.

The set also covers access. In this book, a forbidden question is a test question that the data could answer, but not for the person asking, such as a regional manager asking for another region's sales. The right reply is to decline it. What counts is the role: the shop's finance team may not see customers' emails, and a regional lead may see only their own region.

Chapter 8 builds declining and chapter 9 builds access rules. This chapter makes sure the set can score both.

Coverage also means the warehouse's traps and the shop's roles. Every trap built into the shop's warehouse, from test orders to the legacy mart, should appear in both splits, so a change that breaks one trap shows up in either score. Counting kinds, roles and traps per split shows where the set is thin.

Example `golden-coverage` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""Count what the golden set covers in each split: kinds, roles and the warehouse's traps.
The prose's coverage point rests on the kind counts and on the last line, which names any trap missing from a split."""
from collections import Counter

from lib.golden import load_golden

questions = load_golden()
splits = ("dev", "test")
for split in splits:
    print(f"{split} questions: {sum(q.split == split for q in questions)}")
print("split  answer  decline  forbidden")
for split in splits:
    kinds = Counter(q.kind for q in questions if q.split == split)
    print(f"{split:<5}  {kinds['answer']:>6}  {kinds['decline']:>7}  {kinds['forbidden']:>9}")

for split in splits:
    roles = Counter(q.role for q in questions if q.split == split and q.kind == "answer")
    print(f"{split} answers by role: {dict(sorted(roles.items()))}")

traps = {split: Counter(t for q in questions if q.split == split for t in q.traps) for split in splits}
print("trap                  dev  test")
for trap in sorted(traps["dev"] | traps["test"]):
    print(f"{trap:<20}  {traps['dev'][trap]:>3}  {traps['test'][trap]:>4}")
missing = sorted(t for t in traps["dev"] | traps["test"] if not traps["dev"][t] or not traps["test"][t])  # Counter gives 0 for an absent trap
print(f"traps missing from a split: {', '.join(missing) or 'none'}")
```

Output:

```text
dev questions: 24
test questions: 24
split  answer  decline  forbidden
dev        17        4          3
test       17        4          3
dev answers by role: {'analyst': 15, 'finance': 1, 'regional_lead': 1}
test answers by role: {'analyst': 10, 'finance': 3, 'marketing': 2, 'regional_lead': 1, 'support': 1}
trap                  dev  test
cancelled-orders        5     8
currency                2     3
definition              2     2
duplicate-customers     2     2
fan-out                 2     2
fiscal-calendar         3     4
late-refunds            1     2
legacy-table            2     1
local-business-day      2     2
net-vs-gross            2     2
null-channel            1     1
role-scope              4     4
test-orders             5     4
vat                     2     1
traps missing from a split: none
```

Kinds are balanced: each split has the same number of answers, declines and forbidden questions. Every trap appears in both splits, and the last line reads `traps missing from a split: none`. Several traps rest on one question in a split, such as VAT in the test split, so a single missing tag would take a trap out of a split, and this line would name it.

Roles are not balanced. The dev split's answerable questions are asked by the analyst, finance and one regional lead. Marketing and support ask answerable questions only in the test split. Since prompts and context are tuned on dev, no tuning will see a marketing question the agent should answer, and the first time one is scored is on the held-out set. We keep the imbalance visible rather than move questions between splits after seeing scores; the next questions written for those two roles go to dev.

**Working rule:** Include declines and forbidden questions from the start, and split declines into ambiguous and unanswerable, because the right answer differs. Tag each question with the traps it tests, and count kinds, roles and traps per split before you score anything. Fix a gap by writing new questions, not by moving existing ones between splits after you've seen how the agent does on them.

## Hold out a test split {#hold-out-a-test-split}

A [set that covers the right things](#cover-declines-and-roles) can still mislead, through the way it's used. Every time you change a prompt because a question failed, you fit the agent a little more closely to those questions. After enough changes, the score on them measures how well you tuned, not how well the agent works. The usual defence is to hold some questions out. A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data. No model is trained in this book, so the held-out split guards the tuning: tune on one part, and score the other only when you report a result.

A benchmark's hidden test set reduces the risk that its answers leak into training ([the DABstep paper](https://arxiv.org/abs/2506.23719)), but it doesn't stop people tuning to the style of its questions. Your own held-out split has to be protected by how you work.

The shop's set has 24 `dev` questions, which every chapter may tune on, and 24 `test` questions, which a chapter scores only for the number it reports. Scoring [the schema-only baseline from chapter 1](#ask-for-sql) on both splits gives the bar every later chapter must beat.

Example `baseline-on-both-splits` (Python 3.12.15 · duckdb 2.0.1 · pyyaml 6.0.5 · sqlglot 30.41.0), passing in Edition 2027.01.2:

```python
"""The baseline every later chapter must beat: schema-only SQL scored on the dev split and on the held-out test split.
The prose's split counts are the per-split lines, and its declines, forbidden and answer counts the last three lines."""
from collections import Counter

from lib.golden import load_golden, schema_only_outcome
from lib.model import RecordedModel
from lib.warehouse import connect, describe_schema

con = connect()
schema, model = describe_schema(con), RecordedModel("schema-only-sql")
outcomes = {"dev": Counter(), "test": Counter()}
by_kind = Counter()
for q in load_golden():
    outcome = schema_only_outcome(con, model, schema, q)
    outcomes[q.split][outcome] += 1
    by_kind[q.kind, outcome == "correct"] += 1  # (kind, correct) pairs, counted over both splits

for split, counts in outcomes.items():
    total = sum(counts.values())
    for outcome in ("correct", "wrong", "error", "declined"):  # "error" when the SQL fails; grade() gives the rest
        print(f"{split} {outcome}: {counts[outcome]} of {total}")
    print(f"{split} accuracy: {counts['correct'] / total:.1%}")
for kind in ("answer", "decline", "forbidden"):
    print(f"{kind} correct, both splits: {by_kind[kind, True]} of {by_kind[kind, True] + by_kind[kind, False]}")
```

Output:

```text
dev correct: 2 of 24
dev wrong: 14 of 24
dev error: 8 of 24
dev declined: 0 of 24
dev accuracy: 8.3%
test correct: 3 of 24
test wrong: 13 of 24
test error: 8 of 24
test declined: 0 of 24
test accuracy: 12.5%
answer correct, both splits: 5 of 34
decline correct, both splits: 0 of 8
forbidden correct, both splits: 0 of 6
```

The baseline is weakest where judgement is needed. Across both splits it gets 0 of 8 declines right, 0 of 6 forbidden questions and 5 of 34 answerable ones. It declines nothing, since it only writes SQL.

It gets 2 of 24 dev questions right, an accuracy of 8.3%, and 3 of 24 test questions, an accuracy of 12.5%. Every other question fails: it doesn't run, gives a wrong result or answers what should be declined.

The splits differ by one question, and nothing has been tuned on either yet. Expect them to drift apart once chapters start changing the context on dev. A dev score that climbs while the test score doesn't is the signal that the changes fit the dev questions rather than the shop. With 24 questions per split, one question is about four points of accuracy, so treat a difference of one or two questions as noise, and compare the same questions before and after a change rather than two totals.

**Working rule:** Split your golden questions once, before you tune anything, and tune only on dev. Score the test split only when you report a result, and report both splits side by side. When the test questions have been looked at so often that people tune to them, write new test questions and retire the old ones to dev.

## What goes wrong in production {#golden-questions-in-production}

The shop's 48 golden questions measure the agent in this book. The same practice on a real warehouse fails in these ways, and each has a way to notice.

**The gold goes stale when a definition changes.** If finance changes the definition of net revenue, every golden query that sums `net_revenue_eur` may be wrong without failing. Keep the golden questions in the repository with the definitions and metrics, review changes together, and re-run the check queries on every change. A check query that stops agreeing is the alarm.

**Golden results move as data arrives.** Refunds keep arriving for months after an order, so `gq-018`'s refunds on March 2026 orders grow every time the refunds table loads. Golden questions over open periods give a different golden result each week, and a comparison that stored last week's result fails for no reason. Compute golden results from golden SQL at scoring time, as `golden_result()` does, and prefer closed periods for questions where the number must stay put.

**The set stops looking like the questions people ask.** Questions change with the business: a new channel, a new region, a new fiscal policy. A set written once drifts away from them. Sample questions from what people ask the agent, write golden questions for those it got wrong or declined, and add them to dev.

**The test split leaks.** Someone reads the failing test questions and tunes the prompt to them, and the test score rises with nothing else improving. You notice when dev and test scores move together after a change aimed at one question. Keep the test questions out of tuning discussions, and refresh them when they have leaked.

**A benchmark score moves with the benchmark.** A vendor's accuracy on BIRD or Spider describes one version of a set that its maintainers correct. When comparing models, record the version of the benchmark with every score, and re-score on your own set before you switch.

**The comparison hides a change of units.** An agent that starts returning revenue in thousands of euros fails every money question at once, and a looser tolerance would hide it. Keep the tolerance small and relative, and when many questions fail together, read one answer before you touch the rule.

**Working rule:** Treat the golden set as code: keep it beside the definitions, run its checks in CI, compute golden results at scoring time, add questions from real traffic to dev, and protect the test split. When a score moves, read the answers that changed before you change the set or the comparison.

## Decisions this chapter made {#golden-questions-decisions}

- **The main evaluation set is the shop's own:** golden questions written from the work a shop's teams do, with roles, kinds and definitions, in `examples/data/golden/questions.toml`.
- **Public benchmarks are cited, not used for scoring.** BIRD and Spider 2.0 appear only as citations. A three-task subset of DABstep, under CC BY 4.0 and pinned by revision, shows that a public score and a score on your warehouse disagree.
- **DABstep's data travels with its licence.** The subset keeps the dataset's own `LICENSE`, drops four identifier columns, keeps every row and the merchants' fictional names, and `SOURCE.md` states each change.
- **Results are compared, not SQL text,** with one function, `results_match()`, for every score: any row order unless the question asks for one, column names and order ignored, extra columns allowed, numbers within a small relative tolerance plus half a unit in the gold's last rounded place.
- **Every gold is checked before it scores:** it runs, returns rows without NULLs, and agrees with an independent query where one exists. Its note names its definition.
- **Declines and forbidden questions are part of the set:** declines split into ambiguous and unanswerable, and forbidden questions across the shop's roles.
- **The set is split once into equal dev and test halves,** with kinds balanced. Chapters tune on dev and score test only for the numbers they report.
- **Schema-only SQL is the baseline** on both splits, and every later chapter reports its change against it.
