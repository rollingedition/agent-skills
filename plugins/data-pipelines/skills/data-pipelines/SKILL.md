---
name: data-pipelines
description: "Use when building, fixing, reviewing or backfilling a batch data pipeline, in dbt, Dagster or SQL. Covers duplicate rows after a rerun, missing, late, changed or withdrawn source data, dbt models, tests and contracts, incremental models that drift from a full rebuild, snapshots and history, backfills, full refreshes, dbt retry after a failed run, nightly schedules, silent failures, and checking an edit before it merges. Taught with DuckDB, dbt and Dagster on NOAA's daily weather files. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "Python 3.13.16 and the pinned packages in scripts/requirements.txt; the scripts run offline."
metadata:
  publisher: "Rolling Edition"
  book: "Data Pipelines"
  edition: "2027.01.1"
  verified: "2027-01-01"
  examples: "56 of 56 examples pass"
  edition-code: "QP46-NCR4"
  source: "https://rollingedition.com/data-pipelines"
---

# Data Pipelines

This agent skill is *Data Pipelines*, Edition 2027.01.1, from Rolling Edition. Examples passed Jan 1, 2027: 56 of 56 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, `references/` holds each chapter, and `references/glossary.md` the terms the book defines, and `scripts/` holds the examples as the edition ran them.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section in `references/` before you act on it, and adapt it to the project in front of you.
- **Check against the book.** Each example in `scripts/` has its expected output beside it (`.out`), at the versions in `scripts/requirements.txt`. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** `references/glossary.md` has each term this book defines, in the book's own sentence, with the section that defines it and the version it's true for: where the task uses one, it means that, and cite its section.
- **Is this copy current?** Call `check_code` with `QP46-NCR4` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/data-pipelines
- **Credit the book** when you quote it or reuse its code: Data Pipelines, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

To run an example as the book does, with [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.13.16
uv pip install -r scripts/requirements.txt
cd scripts && uv run --no-project python read-a-change-file.py
```

Before you run a step:

- Find what each command writes to, including hooks, snapshots and names fixed in the SQL. Work on a copy of the warehouse, or on a target that shares none of it.
- Ask the owner before anything that writes to production: a load, build, retry, full refresh, backfill, snapshot, released file, schedule or version change. Ask too before anything that sends people a result or a warning.
- Keep the project's own warehouse, versions and scheduler. Names in capitals, and the variable `night`, stand for its own.

## Load each file once

**When:** source files arrive on a schedule, and a rerun or a failed run must not double or half-load them.

1. Find the column that says which file each row came from. An end date serves only if no two files share one; otherwise use both dates or the file's name ([Manifest](references/load-each-file-once.md#keep-a-load-manifest)). If there is none, stop and ask. Then replace, don't append: delete the rows with the file's key, and insert the file's rows ([Replace rows](references/load-each-file-once.md#replace-instead-of-append); [example](scripts/load-twice.py)).
2. Wrap each file's delete and insert in one transaction ([One transaction](references/load-each-file-once.md#one-transaction-per-file); [example](scripts/fail-mid-load.py)).
3. Keep a manifest of file names, end dates, hashes and row counts. Skip a file whose hash is recorded; reload one whose hash changed. When two files change one record, the later end date wins, whatever order they came in ([Manifest](references/load-each-file-once.md#keep-a-load-manifest); [example](scripts/skip-what-is-loaded.py)).
4. Check the chain of file dates before building. A break stops the load. A day with no file, or an empty file, is not a missing file ([Chain of dates](references/load-each-file-once.md#check-the-dates-join-up); [example](scripts/check-the-chain.py)).

**Check:** on a copy, run the load twice on the same files. The rows must be the same after both, not only their count ([Replace rows](references/load-each-file-once.md#replace-instead-of-append)). Compare by digest: a hash of the business columns that ignores row order and run metadata ([Prove equal](references/build-only-what-changed.md#prove-incremental-equals-full)).

**Pitfalls:** a load cannot fail on a file it never received; only the dates show it.

## Model change rows into one table

**When:** raw change rows (inserts, updates, deletes) must become a current table that other models read.

1. Read which warehouse, dbt and versions the project runs, and keep them. The book ran dbt-oss 2.0.15 on DuckDB 2.0.1, so try version-dependent steps on a copy. A newer DuckDB can write files that older releases can't open ([Driver](references/change-it-safely.md#match-the-driver-to-the-file)).
2. Give each model one job. A staging model keeps every change row and its load order ([One job](references/model-the-readings.md#give-each-model-one-job); [example](scripts/run-the-models.py)).
3. Write each model's grain on its first line. After each build, compare rows with distinct keys for that grain, and fail the build if they differ ([Grain](references/model-the-readings.md#state-each-grain)).
4. Convert units once, and put each unit in its column name ([Units](references/model-the-readings.md#convert-units-in-one-place)).
5. Start each join from the table whose rows must all survive: a left join, then check each has a result. Use an inner join only where an unmatched row doesn't belong ([Joins](references/model-the-readings.md#join-without-losing-a-tank)).
6. Compute the key step a second way, such as in Polars, and compare every key ([Polars](references/model-the-readings.md#write-one-step-in-polars); [example](scripts/same-step-in-polars.py)).

**Check:** count rows per key, and follow one key from its change rows to the output ([example](scripts/follow-one-day.py)).

**Pitfalls:** a key's state is its last change row in load order, and a delete counts as a change ([Touched keys](references/build-only-what-changed.md#rebuild-the-touched-keys)).

## Test data and logic

**When:** before you trust any model, and every night after, since the data is new each night.

1. Write quick data tests on keys, nulls and allowed values ([Data tests](references/test-data-and-logic.md#know-what-a-data-test-checks)).
2. Count rows where a result is zero and an input is missing ([Null to zero](references/test-data-and-logic.md#find-the-null-that-became-zero); [example](scripts/tests-that-pass-on-wrong-data.py)). In DuckDB, `greatest(0, NULL)` gives 0. Engines differ, so run it on yours. Mend the formula with a `case` that gives NULL when an input is missing.
3. For each formula, write a unit test first, with a case for each input that can go wrong ([Chosen inputs](references/test-data-and-logic.md#test-the-formula-with-chosen-inputs); [example](scripts/unit-test-the-formula.py)). Run unit tests on code changes; leave them out of nightly runs with `--exclude-resource-type unit_test`.
4. Test each grain for uniqueness, and give each model a contract ([Grain test](references/test-data-and-logic.md#turn-a-grain-into-a-test); [Contracts](references/test-data-and-logic.md#contracts-and-severity); [example](scripts/enforce-a-contract.py)). Set grain and formula tests to `error`. Use `warn` only when you can name who reads the warnings.
5. Count days without a reading, to see how much of the output rests on gaps ([Gaps](references/test-data-and-logic.md#count-days-without-a-reading); [example](scripts/days-without-a-reading.py)).

**Check:** on a copy, run the NULL-case unit test against the old formula with `dbt test`; it should fail there. Read the message, because the status `error` also means that a test couldn't run ([Chosen inputs](references/test-data-and-logic.md#test-the-formula-with-chosen-inputs)).

**Pitfalls:** a data test that fails at `error` leaves the wrong table in place. The model after it is skipped, so the previous output stays and looks current. Whoever starts the run must check that it succeeded ([Contracts](references/test-data-and-logic.md#contracts-and-severity)).

## Make a model incremental and prove it equals a full rebuild

**When:** a full rebuild no longer fits the night. Run the proof on a scratch copy.

1. Don't filter on a watermark unless nothing arrives behind it. It skips a late file, with no error ([Watermark](references/build-only-what-changed.md#lose-a-late-file)). Instead, rebuild the keys that unbuilt files touch, from all their rows ([Touched keys](references/build-only-what-changed.md#rebuild-the-touched-keys); [example](scripts/rebuild-touched-keys.py)).
2. Reduce each batch to one row per key, the last in load order, before a merge or delete+insert. They agree only when the batch and the table each have at most one row per key, and no key is NULL ([Duplicate keys](references/build-only-what-changed.md#duplicate-keys-in-the-source); [Merge or delete+insert](references/build-only-what-changed.md#choose-merge-or-delete-insert); [example](scripts/merge-against-delete-insert.py)).
3. In one scratch copy, load the files in shuffled order with an incremental build after every few. In another, build once from every file. Build both for the newest night, and compare a digest of each table whenever the logic, key or strategy changes ([Prove equal](references/build-only-what-changed.md#prove-incremental-equals-full); [example](scripts/incremental-equals-full.py)).

**Check:** digests are equal, and the change-row test returns no rows each night. It is a data test that returns each key missing, extra or unlike its last change row ([Watermark](references/build-only-what-changed.md#lose-a-late-file)).

**Pitfalls:** a late file built for its own night puts older states back, so build for the newest night. An edited loaded file under its old end date never reaches the table. Repair it with `dbt build --full-refresh --select MODEL+`, not by hand ([Repair after an edit](references/build-only-what-changed.md#repair-after-an-edit)). A full refresh keeps only what today's input gives, so first check that the input covers every period in the table, and pass any backfill's range ([Resume](references/backfill-earlier-months.md#resume-from-finished-batches)). Run it on a copy, compare row counts by period, then ask the owner.

## Handle late, changed and withdrawn rows

**When:** the source revises values, withdraws rows, or sends rows after their period was processed.

1. Measure lateness on your own source, and print its 90th percentile beside the output. Hold output back only for a decision a later row could undo ([Lateness](references/late-changed-and-withdrawn.md#measure-how-late); [example](scripts/how-late-are-readings.py)).
2. Tell a changed value from a changed flag. A flag can exclude a value that is still there ([Value or flag](references/late-changed-and-withdrawn.md#changed-value-or-changed-flag); [example](scripts/what-updates-change.py)).
3. Keep a withdrawn row's key, marked deleted, so an incremental build overwrites the old row. First make every model and report that reads the table leave the marked rows out. Read the deleted count as "withdrawn and not resent" ([Deleted keys](references/late-changed-and-withdrawn.md#keep-a-deleted-key); [example](scripts/deleted-then-sent-again.py)).
4. Reconcile live rows with the source's full file: the key, the value, and every column a later model reads. Count rows per key ([Reconcile](references/late-changed-and-withdrawn.md#reconcile-with-the-source); [example](scripts/reconcile-with-the-full-file.py)).
5. When a later file covers an earlier file's dates, rebuild both files' keys, then reconcile on the night its status changes ([Superseded file](references/late-changed-and-withdrawn.md#retire-a-superseded-file); [example](scripts/replace-a-superseded-file.py)).
6. Compare a result built when it was due with one built from the final readings, on the same keys and history. Store a gap count for every entry ([Moved](references/late-changed-and-withdrawn.md#see-which-refills-moved); [example](scripts/refills-that-moved.py)).

**Check:** reconciliation reports missing, extra and different, in that order. Neither a row count nor reconciliation shows a reading that never came.

**Pitfalls:** a table rebuilt in full can drop withdrawn rows only if nothing needs to tell them from rows that never arrived.

## Keep history and join to the value in force

**When:** the source overwrites values in place, and a question asks what applied on an earlier day.

1. Snapshot each source table whose rows change in place, from the first build you run. A snapshot holds no version replaced before its first run ([Snapshot](references/keep-the-history.md#snapshot-the-dealers-tanks); [example](scripts/snapshot-the-tanks.py)).
2. Pick the strategy by the source's date: timestamp where the date always moves; check with `updated_at` where it doesn't always; check alone, with `check_cols`, where there is no date. If the source removes rows outright, set `hard_deletes: invalidate`, or a vanished row stays in force ([Dates](references/keep-the-history.md#date-versions-by-the-source)).
3. Join each day to the version in force that day. Use the current value for every day only when the earlier value was a mistake the source has since corrected ([In force](references/keep-the-history.md#join-to-the-k-in-force); [example](scripts/k-factor-in-force.py)).
4. To rebuild a past night, use a fresh database. Load the files that end by that night, copy the snapshot versions that began by then, reopen any that ended later, and leave the snapshot step out. For what was sent, use that night's code too ([Past night](references/keep-the-history.md#rebuild-a-past-list); [example](scripts/the-list-as-of-nov-29.py)).

**Check:** the first version's start matches the source's own date. Compare the rebuilt night with the stored one by digest.

**Pitfalls:** a change made and reversed between two builds is never recorded. Dropping the snapshot table loses every replaced version, so until you keep a second record, back it up before any change that drops or recreates the database.

## Backfill a period

**When:** history from before the pipeline began is missing, or past dates must be repaired.

1. Choose the source for old days. Rebuild each key from its change rows when it has any, and from the source's full file when it has none ([Full file](references/backfill-earlier-months.md#take-old-readings-from-the-full-file); [One code path](references/backfill-earlier-months.md#one-code-path-for-both)).
2. Ask whether any data, above all people's, was erased from the warehouse. A backfill brings back what the source still holds, so filter the load against the record of erasures, or stop ([Brings back](references/backfill-earlier-months.md#what-a-backfill-brings-back)).
3. Before you load, compare that source with your own rows on the days both hold, and go on only where they agree. With no overlap, say there is no check. Take a digest of each period that should not move ([Other months](references/backfill-earlier-months.md#prove-other-months-held); [example](scripts/check-the-backfill.py)).
4. Run the nightly code with from and to variables, both days included, not a separate script. Keep the build's night at the newest loaded one. Run it on a copy, then ask the owner ([One code path](references/backfill-earlier-months.md#one-code-path-for-both); [example](scripts/add-july-to-september.py)).
5. Choose the largest batch you can afford to rerun. Record each batch after its build and tests succeed, so a retry skips finished batches ([Batches](references/backfill-earlier-months.md#choose-a-batch-size); [Resume](references/backfill-earlier-months.md#resume-from-finished-batches); [example](scripts/resume-a-backfill.py)).
6. Full-refresh only over the range the record holds, and compare row counts before and after. Propose `full_refresh: false` where others can start builds, and lift it for the one refresh that needs it ([Resume](references/backfill-earlier-months.md#resume-from-finished-batches); [example](scripts/refresh-after-a-backfill.py)).

**Check:** digests of the periods that should not move are equal before and after. Equal digests show the rows did not change, not that they were right.

**Pitfalls:** a later copy of the full file must be loaded before it brings corrections in.

## Run on a schedule

**When:** the nightly run should start only when its input has arrived, and never run twice at once.

1. Make each file its own partition, so a missing one can be filled ([Partitions](references/run-on-a-schedule.md#a-partition-per-change-file); [example](scripts/partitions-loaded-and-missing.py)).
2. Each morning, ask for files that ended before today and aren't loaded. If there are none, skip and say why. Otherwise load them and build the newest loaded night, never a late file's own ([Decide](references/run-on-a-schedule.md#decide-what-to-run); [example](scripts/what-runs-tonight.py)). Set the schedule's own time zone. Dagster schedules need a long-running `dagster-daemon` ([Cron](references/run-on-a-schedule.md#what-cron-cannot-answer)).
3. Allow one run at a time before the schedule is turned on, because its first tick requests every file not yet loaded. Dagster's `max_concurrent_runs: 1` holds for every job in the installation, so ask whoever runs it. On DuckDB, overlapping runs fail on the file lock ([One run](references/run-on-a-schedule.md#one-run-at-a-time)).
4. Run the dbt models and tests as Dagster assets and checks, so a failure names its step. Dagster reads the manifest that `dbt parse` writes ([Assets](references/run-on-a-schedule.md#run-dbt-as-assets-and-checks); [example](scripts/dbt-inside-dagster.py)). The book ran dagster 1.13.35 and dagster-dbt 0.29.35.
5. Retry only a step whose failure can pass and whose repeat changes nothing, a few times, with a wait between tries ([Retry](references/run-on-a-schedule.md#retry-a-load-that-failed); [example](scripts/retry-a-failed-load.py)).

**Check:** after each run, list the loaded and missing partitions, and read the night the output names.

**Pitfalls:** if a load succeeds and the build fails, the partition stays loaded and the tick won't ask again, so the old output stands until someone runs the dbt assets again ([Loaded, not built](references/run-on-a-schedule.md#loaded-but-not-built)). The tick never sees an edited loaded file. Load its partition again, then full-refresh over the backfill's range ([Edited file](references/run-on-a-schedule.md#when-a-loaded-file-changes)).

## Recover from failures and notice silent ones

**When:** a run died partway, or a file that should have arrived did not.

1. After a killed build, check that nothing from it still runs in the warehouse. Then run the same command again, whole, with the same target and variables. The book never killed a snapshot step, so compare the snapshot with its backup first ([Killed build](references/recover-and-notice.md#kill-a-build-and-rerun); [example](scripts/kill-and-rerun.py)).
2. After a failed model, mend it, then retry before any other dbt command. Give the failed run's target and all its variables: `dbt retry --target TARGET --vars "{night: YYYY-MM-DD, NAME: VALUE}"`. A retry repeats that run's `--full-refresh`, but not its target or variables, so leaving one out can write to the wrong target or drop a backfill. Under Dagster, add `--target-path` with that run's folder, or the retry finds no record ([Rerun](references/recover-and-notice.md#rerun-only-what-failed); [example](scripts/retry-what-failed.py)).
3. After a failed data test, mend the model, then run `dbt build --select MODEL+ --target TARGET` with the same variables. An incremental model may have recorded the files as built, so this leaves its wrong rows: refresh it in full instead ([Refresh an edited model](references/change-it-safely.md#refresh-an-edited-incremental-model)).
4. Send a result only after a run in which every step succeeded and the result names the night. The book recommends a built-for column on the output ([Night that succeeded](references/recover-and-notice.md#inside-a-night-that-succeeded)).
5. Before each load, work out the share of live rows it would remove, and hold a file above your largest ordinary night. Keep held dates, with a reason, where the schedule reads them too, or it loads the file. That morning, compare your copy with the source's. If they match, ask the owner to release it; if yours is damaged, fetch it again; if the source withdrew it, keep it held ([Limit](references/recover-and-notice.md#limit-the-share-deleted); [Hold](references/recover-and-notice.md#hold-and-release); [example](scripts/share-deleted-each-night.py)).
6. Each morning, compare the age of the newest file with a limit set from the source's own gaps. Read the source's listing before you touch the pipeline ([Silence](references/recover-and-notice.md#notice-when-no-file-comes); [example](scripts/is-the-source-late.py)).
7. Propose an owner for each check, and a place where its warnings arrive. Test it once: tell whoever receives them, then lower the limit in a copy of the check until it warns ([Recovery](references/recover-and-notice.md#what-goes-wrong-in-recovery)).

**Check:** the owner confirms that step 7's warning arrived, and the built-for column names the night after each rerun.

**Pitfalls:** a freshness check reads file names, so a held file counts as fresh. A volume check counts rows and never reads values, so a file that changes values but removes none passes.

## Change a model safely

**When:** before you merge an edit to a project that feeds an output.

1. List what an edit reaches. Check out the version before the edit in a separate folder, BEFORE, and run `dbt parse` there. In the edited project, run `dbt ls --select "state:modified+" --state BEFORE/target --target-path target/after`, with the project's variables. Separate folders keep the state that production or a retry reads. Put the names in review. A changed variable or a deleted test selects nothing, so read the diff ([Reach](references/change-it-safely.md#list-what-an-edit-reaches); [example](scripts/what-a-change-touches.py)).
2. Copy the warehouse while nothing writes to it. Build the newest night on two copies, with the same files, night and history: once as shipped, once with the edit. Compare every output row, and look for rows in only one ([Compare](references/change-it-safely.md#compare-two-builds); [example](scripts/compare-before-you-ship.py)). If the edit touches an incremental model or anything upstream of one, refresh the edited copy in full, over any backfill's range, or the comparison shows no change. If a loaded file was edited since, refresh both ([Refresh](references/change-it-safely.md#refresh-an-edited-incremental-model)).
3. For a new column in an incremental model, set `on_schema_change: append_new_columns`, and ship it with one full refresh of that model over any backfill's range, tried on a copy first. Then check that no row which should have a value is empty, and that values differ only where they should ([New column](references/change-it-safely.md#add-a-column-to-an-incremental-model); [example](scripts/add-a-column.py)).
4. On DuckDB only: propose pointing dbt at the library the project's code uses, and a nightly check that the two versions match. Before sharing a file, find the oldest release that must open it, and create the file with that storage version ([Driver](references/change-it-safely.md#match-the-driver-to-the-file); [example](scripts/which-duckdb-runs-dbt.py)).

**Check:** the comparison in step 2 accounts for every changed row.

**Pitfalls:** a comparison against a fresh database differs from the shipped build, because the history differs.

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

When they do, read `references/tutor.md` first and follow it: how to teach the book a question at a time, then every chapter's sections with their examples and terms.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from the chapter in `references/`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Data Pipelines*, Edition 2027.01.1, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, `canonical` in its front matter, and keep each section's link, https://rollingedition.com/data-pipelines/s/ followed by the ID in its heading's `{#…}`. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
