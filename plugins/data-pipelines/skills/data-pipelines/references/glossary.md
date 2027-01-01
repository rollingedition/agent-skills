---
title: "Glossary"
book: "Data Pipelines"
edition: "2027.01.2"
canonical: "https://rollingedition.com/data-pipelines/glossary"
---

# Glossary of *Data Pipelines*

The 49 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/data-pipelines/glossary

## as-of join

An as-of join matches each row of one table to the most recent row of another at or before its time, usually within a shared key, such as each sale of a product to that product's price when it was made. Unlike an equality join, it doesn't need the times to match.

- Also: ASOF join
- Implemented by: duckdb 2.0.1
- Defined in: [Join each day to the K-factor in force](keep-the-history.md#join-to-the-k-in-force)
- Address: https://rollingedition.com/concepts/data-warehousing/as-of-join

## asset

An asset, in data orchestration, is a stored object that a run produces and the orchestrator tracks by name, such as a table, a file or a trained model.

- Defined in: [Give each change file a partition](run-on-a-schedule.md#a-partition-per-change-file)
- Address: https://rollingedition.com/concepts/data-pipelines/asset

## backfill

A backfill is the work of running a data pipeline over past dates, in one run or several, to fill in dates it never processed or rebuild results that have to change. Ordinary scheduled runs usually handle only new or recent data.

- Defined in: [Take old readings from the full file](backfill-earlier-months.md#take-old-readings-from-the-full-file)
- Address: https://rollingedition.com/concepts/data-pipelines/backfill

## batch

A batch is a slice of a larger data job, such as one week of a long date range, that is processed as a unit. If each is saved whole or not at all, and doesn't depend on the others, one that fails can run again alone.

- Defined in: [Choose the size of a batch](backfill-earlier-months.md#choose-a-batch-size)
- Address: https://rollingedition.com/concepts/data-pipelines/batch

## data pipeline

A data pipeline is a series of automated steps that takes data from a source, reshapes it, and delivers it in a form that someone relies on. It is built to run again and again, as new data arrives.

- Defined in: [Build a pipeline that says which tanks to fill](build-the-refill-pipeline.md)
- Address: https://rollingedition.com/concepts/data-pipelines/data-pipeline

## data source

A data source is the organization or system that a data pipeline takes its data from. What it sends, when it sends it and how it corrects a mistake are usually outside the pipeline's control.

- Defined in: [Read a change file](build-the-refill-pipeline.md#rows-in-a-change-file)
- Address: https://rollingedition.com/concepts/data-pipelines/data-source

## data test

A data test is a query that looks in a table for rows that break a rule, such as a key that appears twice. It checks only the rows that the table holds, so it says nothing about a case that isn't there.

- Defined in: [Know what a data test checks](test-data-and-logic.md#know-what-a-data-test-checks)
- Address: https://rollingedition.com/concepts/data-quality/data-test

## dbt snapshot

A dbt snapshot is a table in which dbt keeps each version of another table's rows that its runs have seen, with dates for when each version held. It preserves earlier values that the original overwrites. The dates come from a last-updated column or from the runs themselves.

- True for: dbt-oss 2.0.15
- Defined in: [Snapshot the dealer's tanks](keep-the-history.md#snapshot-the-dealers-tanks)
- Address: https://rollingedition.com/concepts/data-warehousing/dbt-snapshot

## delete+insert

Delete+insert is a way to write new rows into a table by key: it deletes every row whose key appears among the new rows, then inserts the new rows. None of a key's old rows is left, however many there were.

- Also: delete and insert
- Defined in: [Choose between merge and delete+insert](build-only-what-changed.md#choose-merge-or-delete-insert)
- Address: https://rollingedition.com/concepts/data-warehousing/delete-insert

## dependency graph

A dependency graph is a map of which parts of a project read the results of which others. From it, a tool can build each part after everything that the part reads, and can find all that a change affects.

- Also: dbt DAG
- Defined in: [Give each model one job](model-the-readings.md#give-each-model-one-job)
- Address: https://rollingedition.com/concepts/data-warehousing/dependency-graph

## event time

Event time is the moment when the thing that a row describes happened, as opposed to when the row was recorded or reached the system. Grouping rows by event time puts a late row in the period it belongs to.

- Defined in: [Choose the size of a batch](backfill-earlier-months.md#choose-a-batch-size)
- Address: https://rollingedition.com/concepts/data-pipelines/event-time

## full refresh

A full refresh, in dbt, is a build that ignores what an incremental model's table holds and makes the table again from all its input. It repairs a table that has drifted from that input, at the cost of the work that incremental builds save.

- True for: dbt-oss 2.0.15
- Defined in: [Repair the table after a loaded file is edited](build-only-what-changed.md#repair-after-an-edit)
- Address: https://rollingedition.com/concepts/data-warehousing/full-refresh

## generic test

A generic test, in dbt, is a data test written once as a query with parameters, so that it can be applied by name to many columns or models.

- True for: dbt-oss 2.0.15
- A kind of: data test
- Defined in: [Know what a data test checks](test-data-and-logic.md#know-what-a-data-test-checks)
- Address: https://rollingedition.com/concepts/data-quality/generic-test

## grain

The grain of a table is what one of its rows stands for, such as one order, or one customer on one day. It says which columns together identify a row, so a repeat can be recognized as a fault.

- Defined in: [State the grain of each model](model-the-readings.md#state-each-grain)
- Address: https://rollingedition.com/concepts/data-warehousing/grain

## hard delete

A hard delete is the removal of a row from a table outright, with no mark left in the table to say that it was there. A copy that reads only new or changed rows misses it; finding it takes a full comparison or the database's own log of changes.

- Defined in: [Date versions by the source's clock](keep-the-history.md#date-versions-by-the-source)
- Address: https://rollingedition.com/concepts/data-warehousing/hard-delete

## heating degree days

Heating degree days measure how much heating a day's weather calls for: the number of degrees by which the day's mean temperature falls below a base temperature. A day at or above the base counts zero, and days are added up for a month or a season.

- Also: HDD
- Defined in: [Turn readings into a list with dbt](build-the-refill-pipeline.md#turn-readings-into-a-list)
- Address: https://rollingedition.com/concepts/heating-fuel/heating-degree-days

## idempotent load

An idempotent load is a data load that leaves a table the same whether it runs once or many times on the same input. It can be repeated, by accident or on purpose, without adding or losing rows.

- Also: idempotent
- Comes before: retry
- Defined in: [Replace a file's rows instead of appending them](load-each-file-once.md#replace-instead-of-append)
- Address: https://rollingedition.com/concepts/data-pipelines/idempotent-load

## incremental model

An incremental model, in dbt, is a model whose table is kept between builds, so that each build writes only the rows that new input affects. It saves rebuilding a large table, but the table can drift from what a full rebuild would give.

- True for: dbt-oss 2.0.15
- A kind of: model
- Comes before: full refresh
- Defined in: [Filter on newer rows, and lose a late file](build-only-what-changed.md#lose-a-late-file)
- Address: https://rollingedition.com/concepts/data-warehousing/incremental-model

## K-factor

A K-factor, in heating fuel delivery, is the number of degree days over which a building burns one gallon of fuel. A supplier divides degree days by it to estimate the fuel burned, so a higher K-factor means a slower burn.

- Computed from: heating degree days
- Defined in: [Turn readings into a list with dbt](build-the-refill-pipeline.md#turn-readings-into-a-list)
- Address: https://rollingedition.com/concepts/heating-fuel/k-factor

## late-arriving data

Late-arriving data is data that reaches a pipeline after the period it describes has already been processed. Results for that period stay incomplete until they are worked out again.

- Also: late data
- Defined in: [Measure how late readings arrive](late-changed-and-withdrawn.md#measure-how-late)
- Address: https://rollingedition.com/concepts/data-pipelines/late-arriving-data

## lookback window

A lookback window is the stretch of recent input, such as the last few days, that each run of an incremental job reads again to catch data that arrived late.

- Also: lookback
- Defined in: [Filter on newer rows, and lose a late file](build-only-what-changed.md#lose-a-late-file)
- Address: https://rollingedition.com/concepts/data-pipelines/lookback-window

## materialization

A materialization, in dbt, is the choice of whether and how a model's result is kept in the database, such as a view or a table. It sets how much of the work is done at each build and how much at each read.

- True for: dbt-oss 2.0.15
- Defined in: [Give each model one job](model-the-readings.md#give-each-model-one-job)
- Address: https://rollingedition.com/concepts/data-warehousing/materialization

## merge

A merge, in SQL, is a statement that writes new rows into a table by key: it usually updates the rows whose key matches and inserts the new rows whose key doesn't. A merge that does both is also called an upsert.

- Contrasts with: delete+insert
- Close to: https://rollingedition.com/concepts/data-pipelines/merge-statement
- Close to: https://rollingedition.com/concepts/data-pipelines/upsert
- Defined in: [Choose between merge and delete+insert](build-only-what-changed.md#choose-merge-or-delete-insert)
- Address: https://rollingedition.com/concepts/data-warehousing/merge

## model

A model, in dbt, is a transformation, usually one SQL query, kept in its own file and usually built as a table or a view in the database. Other models can read it by name, so one long calculation becomes a chain of short queries.

- Also: dbt model
- True for: dbt-oss 2.0.15
- Implemented by: dbt-oss 2.0.15
- Defined in: [Give each model one job](model-the-readings.md#give-each-model-one-job)
- Address: https://rollingedition.com/concepts/data-warehousing/model

## model contract

A model contract, in dbt, is a declared list of the columns that a model must return, with the type of each. When it's enforced, the build stops if the query's column names or types don't match. It guards the table's shape, not what its values mean.

- True for: dbt-oss 2.0.15
- Defined in: [Refuse a changed type, and warn on the rest](test-data-and-logic.md#contracts-and-severity)
- Address: https://rollingedition.com/concepts/data-quality/model-contract

## orchestrator

An orchestrator is a program that starts a pipeline's steps at set times or on events, runs them in the order of their dependencies, and records how each run ended. A plain scheduler such as cron only starts commands.

- Implemented by: dagster 1.13.35
- Defined in: [Ask what cron can't answer](run-on-a-schedule.md#what-cron-cannot-answer)
- Address: https://rollingedition.com/concepts/data-pipelines/orchestrator

## partition

A partition, in data orchestration, is a slice of an asset, such as one day or one input file, that is run and tracked by itself, so it can be redone without the rest. It is a unit of work, not a layout of files.

- Part of: asset
- Defined in: [Give each change file a partition](run-on-a-schedule.md#a-partition-per-change-file)
- Address: https://rollingedition.com/concepts/data-pipelines/partition

## quality flag

A quality flag is a code stored beside a measured value that says whether the value passed its publisher's checks. It marks a doubtful value without removing it, so each user can decide whether to use it.

- Defined in: [Read a change file](build-the-refill-pipeline.md#rows-in-a-change-file)
- Address: https://rollingedition.com/concepts/data-quality/quality-flag

## reconciliation

Reconciliation is a check that compares a table with its source, by totals or record by record, and reports where the two differ. It can find a mistake that a pipeline's own tests repeat, because the source doesn't depend on the pipeline.

- Defined in: [Reconcile the table with NOAA's full file](late-changed-and-withdrawn.md#reconcile-with-the-source)
- Address: https://rollingedition.com/concepts/data-quality/reconciliation

## retry

A retry is an automatic new attempt at a step that failed, up to a set number of times. It helps when the cause can pass, such as a dropped connection, and is safe only when repeating the step doesn't change the result.

- Also: retries
- Close to: https://rollingedition.com/concepts/llm-observability/retry
- Defined in: [Retry a load that failed](run-on-a-schedule.md#retry-a-load-that-failed)
- Address: https://rollingedition.com/concepts/data-pipelines/retry

## run

A run is one execution of a data pipeline or another job, with its own start, end and result. The same job can succeed in one run and fail in the next.

- Defined in: [Run the same night again](build-the-refill-pipeline.md#run-the-same-night-again)
- Address: https://rollingedition.com/concepts/data-pipelines/run

## schedule

A schedule is the rule by which an orchestrator starts runs at set times, such as 6 a.m. each day, without a person. In some orchestrators it also works out, at each of those times, which runs are needed, and can start none.

- Defined in: [Decide what to run at 6 a.m.](run-on-a-schedule.md#decide-what-to-run)
- Address: https://rollingedition.com/concepts/data-pipelines/schedule

## schema change

A schema change is a change to a table's structure and not to its rows: a column added, removed, renamed or given another type. It matters to everything that reads or writes the table, because each was written for the old structure.

- Close to: https://rollingedition.com/concepts/data-warehousing/migration
- Defined in: [Add a column to an incremental model](change-it-safely.md#add-a-column-to-an-incremental-model)
- Address: https://rollingedition.com/concepts/data-engineering/schema-change

## schema contract

A schema contract, in dlt, is a rule for what a data load does when the incoming data doesn't match the table it goes into, as with a new column or a changed type. The load can accept the change, stop, or drop what doesn't fit.

- True for: dlt 1.34.0
- Implemented by: dlt 1.34.0
- Defined in: [Hand the load to dlt](load-each-file-once.md#hand-the-load-to-dlt)
- Address: https://rollingedition.com/concepts/data-pipelines/schema-contract

## severity

The severity of a data test is the setting that says what a failure does: stop the work that comes next, or only give a warning.

- Defined in: [Refuse a changed type, and warn on the rest](test-data-and-logic.md#contracts-and-severity)
- Address: https://rollingedition.com/concepts/data-quality/severity

## silent failure

A silent failure is a fault that raises no error, so a pipeline's runs look healthy while its result is wrong, incomplete or out of date. It is found by checking the data itself, not the record of runs.

- Defined in: [Look inside a night that succeeded](recover-and-notice.md#inside-a-night-that-succeeded)
- Address: https://rollingedition.com/concepts/data-quality/silent-failure

## singular test

A singular test, in dbt, is a data test written as a SQL query for one particular rule, such as a total that two tables must share. Unlike a generic test, it takes no parameters, so it can't be applied by name to other tables.

- True for: dbt-oss 2.0.15
- A kind of: data test
- Contrasts with: generic test
- Defined in: [Know what a data test checks](test-data-and-logic.md#know-what-a-data-test-checks)
- Address: https://rollingedition.com/concepts/data-quality/singular-test

## slowly changing dimension

A slowly changing dimension is a table that describes things, such as customers or products, whose attributes change now and then. A change can overwrite the old value, which loses it, or add a dated row, which keeps it.

- Also: SCD
- Defined in: [Snapshot the dealer's tanks](keep-the-history.md#snapshot-the-dealers-tanks)
- Address: https://rollingedition.com/concepts/data-warehousing/slowly-changing-dimension

## soft delete

A soft delete is a way to delete a record by marking its row as deleted instead of removing it. Queries have to leave the marked rows out, but the table still shows that the record existed and was withdrawn.

- Contrasts with: hard delete
- Defined in: [Keep a deleted reading's key](late-changed-and-withdrawn.md#keep-a-deleted-key)
- Address: https://rollingedition.com/concepts/data-warehousing/soft-delete

## source freshness

Source freshness is the age of the newest data received from a source, measured at the moment of a check. A high age can mean a quiet source, a missing delivery or a failed load, and doesn't say which.

- Close to: https://rollingedition.com/concepts/data-warehousing/freshness
- Defined in: [Notice when no file comes](recover-and-notice.md#notice-when-no-file-comes)
- Address: https://rollingedition.com/concepts/data-quality/source-freshness

## source table

A source table is a table that a data transformation project reads but doesn't build, because a load or another system fills it.

- Also: dbt source
- Defined in: [Give each model one job](model-the-readings.md#give-each-model-one-job)
- Address: https://rollingedition.com/concepts/data-warehousing/source-table

## staging model

A staging model, in dbt, is a model that tidies one source table, by steps such as renaming columns and setting types, and leaves joins and sums to the models after it.

- True for: dbt-oss 2.0.15
- A kind of: model
- Defined in: [Give each model one job](model-the-readings.md#give-each-model-one-job)
- Address: https://rollingedition.com/concepts/data-warehousing/staging-model

## state comparison

State comparison, in dbt, is a way to find what an edit changed in a project, by checking each definition, such as a model or a test, against a saved record of an earlier version.

- True for: dbt-oss 2.0.15
- Defined in: [List what an edit reaches](change-it-safely.md#list-what-an-edit-reaches)
- Address: https://rollingedition.com/concepts/data-warehousing/state-comparison

## storage version

A storage version is the label of a database file's on-disk format, which is separate from the version of the program that wrote it. It sets the oldest release of the database engine that can open the file.

- True for: duckdb 2.0.1
- Defined in: [Match dbt's driver to your DuckDB file](change-it-safely.md#match-the-driver-to-the-file)
- Address: https://rollingedition.com/concepts/data-warehousing/storage-version

## transaction

A transaction is a group of database statements that take effect all together or not at all. If the work stops partway, the changes already made are undone, so a failure never leaves a table half changed.

- Comes before: retry
- Defined in: [Put each file in one transaction](load-each-file-once.md#one-transaction-per-file)
- Address: https://rollingedition.com/concepts/data-engineering/transaction

## unit test

A unit test is a check that runs one piece of code, such as a single query, on chosen inputs and compares its output with the output expected. It checks the logic and not the data, so it can cover cases that haven't occurred yet.

- Contrasts with: data test
- Defined in: [Test the formula with inputs you choose](test-data-and-logic.md#test-the-formula-with-chosen-inputs)
- Address: https://rollingedition.com/concepts/data-quality/unit-test

## validity interval

A validity interval is the period over which one version of a record held, from the moment it took effect up to, but not including, the moment it was replaced.

- Also: validity period
- Defined in: [Snapshot the dealer's tanks](keep-the-history.md#snapshot-the-dealers-tanks)
- Address: https://rollingedition.com/concepts/data-warehousing/validity-interval

## volume check

A volume check is a check on whether a data load adds or removes an unusual number of rows, often made before the load is accepted. It catches a load far too small or too large, but can't say whether the values are right.

- Also: volume test
- Defined in: [Set a limit on the share deleted](recover-and-notice.md#limit-the-share-deleted)
- Address: https://rollingedition.com/concepts/data-quality/volume-check

## watermark

A watermark, in a batch pipeline, is a marker of the newest point in the input already processed, such as a date. The next run starts from there, or a little before it to catch late rows, instead of reading all the input again.

- Also: high-water mark
- Comes before: lookback window
- Defined in: [Filter on newer rows, and lose a late file](build-only-what-changed.md#lose-a-late-file)
- Address: https://rollingedition.com/concepts/data-pipelines/watermark
