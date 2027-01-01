---
title: "Data Pipelines"
chapter: "Build only what changed"
chapter_id: build-only-what-changed
book: data-pipelines
edition: 2027.01.2
verified: 2027-01-01
edition_code: MFVH-ZXVN
canonical: https://rollingedition.com/data-pipelines/build-only-what-changed
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Build only what changed,” chapter 5 of Data Pipelines, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines/build-only-what-changed. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Build only what changed

By the end of this chapter you can make a dbt model incremental, so that a night's build rewrites only the readings that new files touched, and you can prove that its table equals a full rebuild. You can also say when that isn't worth doing.

Every night the pipeline rebuilds the whole season, from 1 October on, to add the newest change files. The obvious saving is a filter that reads only the files newer than the ones already in the table. It works until a file arrives late. We held one file back to see what happens: the filter lost 814 readings and left 24 in an older state. In the refill list built from that table, 80 tanks look due later than they are, by up to 12 days, and every test from [chapter 4](#know-what-a-data-test-checks) passes.

The repair is a different question. Don't ask which files are newer; ask which readings the unseen files touch, and rebuild each of those from all its change rows. That version survives a late file. It has a limit of its own, a loaded file that is edited afterwards, and it needs care in how it writes. The chapter takes these in turn, then proves the result and asks whether a table of this size needed any of it.

## Filter on newer rows, and lose a late file {#lose-a-late-file}

An incremental model, in dbt, is a model whose table is kept between builds, so that each build writes only the rows that new input affects. It saves rebuilding a large table, but the table can drift from what a full rebuild would give. You set `materialized='incremental'`, and the first build makes the whole table. On later builds the macro `is_incremental()` is true, unless you ask for a [full refresh](#repair-after-an-edit), and the SQL inside it can narrow what the model reads. [dbt's page on incremental models](https://docs.getdbt.com/docs/build/incremental-models) describes the mechanism and leaves the filter to you.

The filter that most people write first uses a watermark. A watermark, in a [batch](#choose-a-batch-size) pipeline, is a marker of the newest point in the input already processed, such as a date. The next run starts from there, or a little before it to catch late rows, instead of reading all the input again. Here the point is a file's end date. The model keeps the end dates of the files it has built from in a small table, `main.applied_files`, and reads only what ends after the newest of them:

```sql
{% if is_incremental() %}
where file_end > (select max(file_end) from main.applied_files)
{% endif %}
```

This is right only while each file that arrives ends after every file already built. A late file ends before the watermark, so the filter skips it, and nothing reports the skip.

To see the loss, we kept the file ending 29 November out of the loads until after the build of 1 December. NOAA didn't send it late; the delay is ours. The shortcut, which is the model in `faults/newer-than-newest`, then builds three nights: 29 November and 1 December without the file, and 30 December with it loaded. A single build over every file gives the table to compare with.

Example `skip-a-late-file` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Hold back the file that ends 29 November until after the build of 1 December, then compare two tables with one build
over every file: the usual shortcut's, and the touched-keys model's. The shortcut loses readings and every test passes,
but a test that compares the table with its change rows finds each one. The touched-keys model loses none."""
from lib import runtime

work = runtime.apply(runtime.scratch("skip-a-late-file"))

from lib import incremental as inc  # noqa: E402

SHORTCUT = "05-build-only-what-changed/faults/newer-than-newest"
NIGHTS = ["2026-11-29", "2026-12-01", "2026-12-30"]  # tonight (the held file's end), the build after it, and the newest


def run(work, fault=None):
    """Build on each night, with the held file out of the loads until after the 1 December build."""
    inc.start(work, fault)
    for night in NIGHTS:
        inc.load_due(night, held=inc.HELD, held_until="2026-12-01")
        nodes = inc.build(night)
    return nodes


shortcut, one, fixed = (runtime.scratch(name) for name in ("shortcut", "one-build", "touched-keys"))
nodes = run(shortcut, fault=SHORTCUT)
assert set(nodes.values()) <= {"pass", "success"}   # every model built and every test passed
print("data tests that passed:", sum(node.startswith("test.") for node in nodes))
print("unit tests that passed:", sum(node.startswith("unit_test.") for node in nodes))
inc.one_build(one)

con = inc.open_against(shortcut, one)
held_rows = inc.scalar(con, "select rows from raw.load_manifest where file_end = ?", [inc.HELD])
print("held file, change rows:", f"{held_rows:,}")
# The shortcut's own record lists the held file as built, though the model never read a row of it.
assert inc.scalar(con, "select count(*) from main.applied_files where file_end = ?", [inc.HELD]) == 1
station, day, element, changes = inc.first_lost(con)   # it has one change row, in the held file
print("followed reading:", station, day, element)
print("value in its only change row:", changes[0][3])
print("readings in the shortcut table:", f"{inc.scalar(con, 'select count(*) from main.readings'):,}")
print("readings in one build:", f"{inc.scalar(con, 'select count(*) from one.main.readings'):,}")
inc.compare(con, "shortcut")
later, most, earlier = con.sql("""select count(*) filter (t.due_on > o.due_on), max(t.due_on - o.due_on),
    count(*) filter (t.due_on < o.due_on) from main.refill_list t join one.main.refill_list o using (tank_id)""").fetchall()[0]
assert earlier == 0   # a lost reading takes burn away, so here it never brings a due date forward
print("tanks due later than in one build:", later)
print("most days later:", most)
# The missing test reads the shortcut's own warehouse, with no second build. It returns one row for each wrong reading.
print("rows returned by a test against the change rows:", inc.scalar(con, f"select count(*) from ({inc.UNLIKE_LAST_CHANGE})"))
con.close()

run(fixed)
con = inc.open_against(fixed, one)
inc.compare(con, "touched keys")
con.close()
```

Output:

```text
data tests that passed: 10
unit tests that passed: 2
held file, change rows: 4,394
followed reading: USC00170409 2026-11-26 TMAX
value in its only change row: 44
readings in the shortcut table: 20,723
readings in one build: 21,537
shortcut, missing: 814
shortcut, extra: 0
shortcut, different: 24
tanks due later than in one build: 80
most days later: 12
rows returned by a test against the change rows: 838
touched keys, missing: 0
touched keys, extra: 0
touched keys, different: 0
```

The late file loads, and the table never takes it in. The shortcut's table lacks 814 readings that one build holds. Another 24 are there with an older value, quality flag or deletion status, because their last change was in the skipped file. The first missing reading shows how: the high for 26 November at station `USC00170409` has one change row in the whole season, and it's in the file we held back.

Nothing in the pipeline points at the loss. The shortcut fills `applied_files` from the load manifest, so its own record lists the late file as built. A lost reading adds no burn, so the list errs in the dangerous direction: a tank that looks due later is called later.

The tests pass because of what they look at. The two unit tests run `station_days` on rows we typed in, and read no table. The 10 data tests read `readings`, `station_days` and `refill_list`, and check the rows that are there. None of them compares `readings` with the change rows it was built from. A data test can do that, because it is a query and can read any table. The late file's rows are in the staging table, so this one finds the loss:

```sql
with last_change as (
  select station, day, element, kind = 'delete' as is_deleted,
         case when kind = 'delete' then null else value end as value_tenths_c,
         case when kind = 'delete' then null else qflag end as qflag
  from main.stg_reading_changes
  qualify row_number() over (partition by station, day, element
                             order by file_end desc, row_no desc) = 1
)
select station, day, element, c.is_deleted as should_be_deleted, r.is_deleted
from last_change c
full join main.readings r using (station, day, element)
where c.is_deleted is distinct from r.is_deleted
   or c.value_tenths_c is distinct from r.value_tenths_c
   or c.qflag is distinct from r.qflag
```

It returns a row for each reading that is missing, extra or unlike its last change row. On the shortcut's warehouse that's 838 rows, the missing readings and the outdated ones together, and it needs no second build. We call it the change-row test from here on.

A common remedy is a lookback window. A lookback window is the stretch of recent input, such as the last few days, that each run of an incremental job reads again to catch data that arrived late. It amounts to moving the watermark back. [dbt's guide to incremental models](https://docs.getdbt.com/best-practices/materializations/4-incremental-models) teaches it, and says that a record later than the window is still missed. The next section's model needs no window.

## Rebuild the keys each new file touches {#rebuild-the-touched-keys}

The shortcut fails because it judges a file by its date. The date says where the file belongs in load order. It doesn't say whether the table has used the file. So the model should look for files that the table hasn't been built from, whatever their dates, and ask which readings they touch.

A reading's key is its station, day and element, and its state comes from the last of its change rows in [load order](#keep-a-load-manifest). A late file's row may be older than one the table has already used, so writing the late row as it stands could put an old value back. The safe step is to take the key from the new file and the state from all of the key's rows.

The model in `models/marts/readings.sql` does this in two steps. It first finds the touched keys:

```sql
touched as (
  select distinct station, day, element from stg
  where file_end not in (select file_end from main.applied_files)
),
```

Then it ranks every change row of those keys, from old files and new, and the last one becomes the reading:

```sql
ranked as (
  select s.*, row_number() over (partition by s.station, s.day, s.element
                                 order by s.file_end desc, s.row_no desc) as last_row
  from stg s
  join touched t using (station, day, element)
)
```

After each build, a post-hook writes `applied_files` again from the staging table, so the record holds the end dates of the files that the build read. On the [schedule](#decide-what-to-run) with the late file, this model gives 0 missing, 0 extra and 0 different readings against one build.

**Working rule:** Select the keys that unbuilt files touch, and rebuild each one from all of its rows. Use a watermark only where the source guarantees that nothing arrives behind it, and run the change-row test every night even then.

### Repair the table after a loaded file is edited {#repair-after-an-edit}

The record has a blind spot: it holds end dates, not contents. [Chapter 2](#keep-a-load-manifest)'s load compares hashes, so when a file is edited and keeps its name, the load takes it again. The model then finds the file's end date in `applied_files`, so it selects no keys from it.

We edited one to see it. In a copy of the file ending 14 November, we raised one reading's value from 111 to 161 tenths of a degree and dropped another reading's only row. Then we loaded the copy over the original and built the night of 29 November three ways.

Example `edit-a-loaded-file` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Edit a change file that the table was built from: raise one reading's value and drop another reading's row. The load
takes the edit, and the next build doesn't. Marking the file as not built brings the new value in and leaves the dropped
reading; a full refresh puts both right."""
from lib import runtime

work = runtime.apply(runtime.scratch("edit-a-loaded-file"))

from lib import files, incremental as inc, warehouse as w  # noqa: E402

NIGHT, EDITED = "2026-11-29", "2026-11-14"  # tonight, and the end date of the file we edit
inc.start(runtime.scratch("season"))
inc.load_due(NIGHT)
inc.build(NIGHT)
con = w.connect()
raised, dropped = inc.sent_once(con, EDITED)   # two readings with no change row in any other file
file = inc.edited_copy(work, EDITED, raised, dropped)
assert not files.is_loaded(con, file)          # the hash differs, so the load takes the file again
files.load_change_file(con, file)
# An end date that was loaded tonight and is already in applied_files belongs to an edited file.
already_built = inc.scalar(con, "select file_end from main.applied_files where file_end = ?", [file["end"]])
print("loaded again, and already in applied_files:", already_built)
ONE_READING = "where station = ? and day = ? and element = ?"
print("raised reading, value in the edited file:", inc.scalar(con, f"select value from raw.reading_changes {ONE_READING}", raised))


def build_and_show(label, **options):
    """Build the night, then print what the table has for the two readings, and what the test against change rows returns."""
    nodes = inc.build(NIGHT, **options)
    assert set(nodes.values()) <= {"pass", "success"}   # every test passes, whatever the table holds
    con = w.connect()
    print(f"{label}, raised reading:", inc.scalar(con, f"select value_tenths_c from main.readings {ONE_READING}", raised))
    print(f"{label}, rows for the dropped reading:", inc.scalar(con, f"select count(*) from main.readings {ONE_READING}", dropped))
    print(f"{label}, readings unlike their change rows:", inc.scalar(con, f"select count(*) from ({inc.UNLIKE_LAST_CHANGE})"))
    return con


con.close()
con = build_and_show("next build")
con.execute("delete from main.applied_files where file_end = ?", [EDITED])   # so the next build finds the file's keys
con.close()
build_and_show("file marked as not built").close()
build_and_show("full refresh", full_refresh=True).close()
```

Output:

```text
loaded again, and already in applied_files: 2026-11-14
raised reading, value in the edited file: 161
next build, raised reading: 111
next build, rows for the dropped reading: 1
next build, readings unlike their change rows: 2
file marked as not built, raised reading: 161
file marked as not built, rows for the dropped reading: 1
file marked as not built, readings unlike their change rows: 1
full refresh, raised reading: 161
full refresh, rows for the dropped reading: 0
full refresh, readings unlike their change rows: 0
```

The next build changes nothing. The raw table has the new value, `readings` keeps the old one and the dropped reading, and every test in the project passes. The change-row test returns both.

Removing the file's end date from `applied_files` looks like the repair, and it's half of one. The build now finds the file's keys, and the new value comes in. The dropped reading stays, because no change row names it any more: it's in no batch, and a build leaves alone every key that its batch lacks. Readings that NOAA withdraws don't have this problem, since a withdrawal is a change row and the model keeps the key, marked as deleted. It takes a change row that vanishes.

A full refresh puts both right. A full refresh, in dbt, is a build that ignores what an incremental model's table holds and makes the table again from all its input. It repairs a table that has drifted from that input, at the cost of the work that incremental builds save. You ask for it with `dbt build --full-refresh`. dbt's page says that the flag drops the table first. In the log of the pinned dbt, 2.0.15, on DuckDB, the new table is built beside the old one and then takes its name, so the old table is there until the new one is ready. It builds from the change files alone. If you later fill in older days from another file, every full refresh has to be given those days again, as [chapter 8](#resume-from-finished-batches) shows. A full refresh doesn't rebuild a [dbt snapshot](#snapshot-the-dealers-tanks), whose history can't be built again from its input: [chapter 7](#full-refresh-and-loss) explains why.

**Working rule:** When a file is edited under the same end date, run a full refresh. You can detect the case before the build: an end date that tonight's load took and that `applied_files` already lists belongs to an edited file. Don't mend the record by hand, because that brings in changed rows and leaves the vanished ones.

## Choose between merge and delete+insert {#choose-merge-or-delete-insert}

The model has worked out a batch, which here means the rows to write, and the table already holds the rest of the season. dbt's `unique_key` setting names the key that joins the two, and `incremental_strategy` says how to write.

Delete+insert is a way to write new rows into a table by key: it deletes every row whose key appears among the new rows, then inserts the new rows. None of a key's old rows is left, however many there were. A merge, in SQL, is a statement that writes new rows into a table by key: it usually updates the rows whose key matches and inserts the new rows whose key doesn't. A merge that does both is also called an upsert. dbt's DuckDB adapter runs DuckDB's own `MERGE INTO` for it, and [its configuration page](https://docs.getdbt.com/reference/resource-configs/duckdb-configs) describes both strategies.

Suppose that a key has one row in the batch, at most one in the table, and no NULL in any of its columns. Then both strategies leave one row for it, the batch's. That is the whole condition for their agreement, and both sides matter: the batch and the table. The chapter's model meets it, because the ranking step keeps one row for each key in every batch, so the table never gains a second, and a key's columns are never NULL.

Example `merge-against-delete-insert` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Load the 65 change files in order, building after every eighth file, once with delete+insert and once with merge, and
compare the two tables. They agree because the model's source keeps one row for each key before either strategy writes."""
from lib import runtime

work = runtime.apply(runtime.scratch("merge-against-delete-insert"))

from lib import files, incremental as inc  # noqa: E402

MERGE = "05-build-only-what-changed/faults/merge"  # the same model with incremental_strategy='merge', laid on last
ends = [f["end"] for f in files.change_files()]
delete_insert = inc.arrive(runtime.scratch("delete-insert"), ends, every=8)
merged = inc.arrive(runtime.scratch("merge"), ends, every=8, fault=MERGE)
print("rows, delete+insert:", f"{delete_insert[1]:,}")
print("keys, delete+insert:", f"{delete_insert[2]:,}")
print("rows, merge:", f"{merged[1]:,}")
print("keys, merge:", f"{merged[2]:,}")
print("digest, delete+insert:", delete_insert[0])
print("digest, merge:", merged[0])
assert delete_insert[1] == delete_insert[2] and merged[1] == merged[2]   # one row for each key in both tables
assert delete_insert[0] == merged[0]
print("equal digests:", "yes")
```

Output:

```text
rows, delete+insert: 21,537
keys, delete+insert: 21,537
rows, merge: 21,537
keys, merge: 21,537
digest, delete+insert: 0330ccfa07
digest, merge: 0330ccfa07
equal digests: yes
```

Built over the season with each strategy, the two tables have equal digests, with 21,537 rows for as many keys. That result holds under the condition above, and only there. The model uses delete+insert, and the next subsection shows why we prefer it.

### Duplicate keys in the source {#duplicate-keys-in-the-source}

The ranking step can look redundant beside a merge, which has a unique key of its own. The model in `faults/merge-without-dedupe` leaves it out. Its batch then holds every change row of each touched key, and over the season 6,136 keys have two or more.

By the documentation, this should fail. [DuckDB's 2.0 migration guide](https://duckdb.org/docs/2.0/operations_manual/migration) says that a `MERGE` whose source matches one target row more than once now throws an error. On DuckDB 2.0.1 it doesn't: all the season's builds succeed.

Example `duplicate-keys-in-a-merge` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Build the season with a merge whose source keeps every change row of a touched key, and count its two kinds of damage:
keys with two or more rows, and keys with one row that is the wrong one. Then write small batches into a small table, to
show which keys the two strategies leave with two rows."""
from lib import runtime

work = runtime.apply(runtime.scratch("duplicate-keys-in-a-merge"))

from lib import incremental as inc  # noqa: E402

FAULT = "05-build-only-what-changed/faults/merge-without-dedupe"  # the source keeps every change row of a touched key
season = inc.season_duplicates(runtime.scratch("season"), FAULT)   # a build that failed would stop the example here
print("keys with two or more change rows:", f"{season['changed_twice']:,}")
print("rows in readings:", f"{season['rows']:,}")
print("keys in readings:", f"{season['keys']:,}")
print("keys with two or more rows:", season["repeated"])
# Which source row a merge keeps isn't fixed, so the exact count changes from run to run. A floor holds on every run.
assert season["wrong"] > 100
print("keys with one row, and the wrong one:", "more than 100")
assert season["hidden"] > season["wrong"] / 2   # most of those mark a live reading as deleted
assert season["grew"] == 0            # no key that had one row gained a second
assert season["most_in_a_file"] == 1  # one change file never has two rows for a key

ONE, TWO = [(1, 10)], [(1, 10), (1, 20)]   # one row for key 1, and two rows for key 1
for label, table, batch in (("new key, two rows in the batch", [], TWO),
                            ("one row in the table, two in the batch", ONE, TWO),
                            ("two rows in the table, one in the batch", TWO, ONE)):
    for strategy in ("merge", "delete+insert"):
        print(f"{label}, {strategy}:", inc.small_write(strategy, table, batch))
```

Output:

```text
keys with two or more change rows: 6,136
rows in readings: 22,281
keys in readings: 21,537
keys with two or more rows: 405
keys with one row, and the wrong one: more than 100
new key, two rows in the batch, merge: 2
new key, two rows in the batch, delete+insert: 2
one row in the table, two in the batch, merge: 1
one row in the table, two in the batch, delete+insert: 2
two rows in the table, one in the batch, merge: 2
two rows in the table, one in the batch, delete+insert: 1
```

The merge does two kinds of damage, and only one of them can be counted. It leaves 405 keys with two or more rows. It also leaves more than 100 keys with a single row that isn't the reading's last state. Most of those mark a live reading as deleted, so its day drops out of the burn. The count of wrong rows changes from one run to the next on the same files, because nothing fixes which of several source rows a merge keeps. The example therefore prints a floor. Every build passed the project's tests, which don't check that a key is unique in `readings`.

The small table in the second half of the output shows where each kind comes from:

| Rows for the key | After merge | After delete+insert |
| --- | --- | --- |
| none in the table, two in the batch | 2 | 2 |
| one in the table, two in the batch | 1 | 2 |
| two in the table, one in the batch | 2 | 1 |

A repeated key appears only when a build first meets the key with two or more rows. The second line is the dangerous one: the merge ends with one row, so the count is right, and which row it kept is chance. A pipeline that builds after every file never makes a repeated key, because one change file never has two rows for a key. Its table would have the right number of rows, a uniqueness test would pass, and readings would still be wrong.

The third line is why we prefer delete+insert. Once a table holds a key twice, a merge updates both rows and keeps both, even after the ranking step is back in the model. Delete+insert leaves one row for each key that it writes. Neither mends a key that no batch touches, so a table that already has repeated keys needs a [full refresh](#repair-after-an-edit).

Other engines may stop you sooner. PostgreSQL's [`MERGE` page](https://www.postgresql.org/docs/current/sql-merge.html) and SQL Server's [`MERGE` page](https://learn.microsoft.com/en-us/sql/t-sql/statements/merge-transact-sql) both describe an error when several source rows would update one target row. We read those pages and ran neither engine. dbt's page on incremental models warns only that the build may fail, depending on the database and the strategy, and that a NULL in the key can produce repeated rows.

**Working rule:** Reduce the batch to one row for each key, the row you mean, before a merge or a delete+insert, on every engine. Don't rely on an error to tell you that you forgot. Test for both kinds of damage: a uniqueness test on station, day and element finds the repeated keys, and the change-row test finds the wrong rows.

## Prove that incremental equals full {#prove-incremental-equals-full}

The change-row test covers one table, and it repeats the model's own rule. The wider proof needs no second statement of any rule: build everything once from every file, and compare. The comparison uses a digest, a short hash of a table's business columns that doesn't depend on the order of the rows. Columns that record the run are left out. Equal digests mean the same rows.

Start with the files in order. The code below builds the season on 16 nights, loading before each build the files that end by that night, and then builds it once from every file in a second warehouse.

Example `incremental-equals-full` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Build the season on the sixteen nights of the plan, and compare three tables with one build over every file, by digest.
It also counts, from the change rows, the keys that each design would write on those nights; dbt doesn't report them."""
from lib import runtime

work = runtime.apply(runtime.scratch("incremental-equals-full"))

from lib import files, nightly, incremental as inc, warehouse as w  # noqa: E402

inc.start(runtime.scratch("season"))
built, rebuilt, full_would_write = set(), 0, 0
for night in nightly.season_plan():
    inc.load_due(night)
    con = w.connect()
    new = [f["end"] for f in files.change_files() if f["end"] <= night and f["end"] not in built]
    con.execute("create or replace temp table new_files (file_end date)")
    con.executemany("insert into new_files values (?)", [[end] for end in new])
    # the touched-keys model writes the keys of the files that are new to this night
    rebuilt += con.sql("""select count(*) from (select distinct station, day, element from raw.reading_changes
        where file_end in (select file_end from new_files))""").fetchall()[0][0]
    # a full rebuild on this night would write every key that has a change row by the night
    full_would_write += con.execute("""select count(*) from (select distinct station, day, element
        from raw.reading_changes where file_end <= ?)""", [night]).fetchall()[0][0]
    con.close()
    inc.build(night)
    built.update(new)
con = w.connect()
season = inc.digests(con)
counts = {name: con.sql(f"select count(*) from main.{name}").fetchall()[0][0] for name in inc.TABLES}
changes = con.sql("select count(*) from raw.reading_changes").fetchall()[0][0]
con.close()
inc.one_build(runtime.scratch("one-build-warehouse"))
con = w.connect()
full = inc.digests(con)
con.close()
print("nightly builds:", len(nightly.season_plan()))
print("change rows in the season:", f"{changes:,}")
print("readings rows:", f"{counts['readings']:,}")
print("station_days rows:", f"{counts['station_days']:,}")
print("refill_list rows:", counts["refill_list"])
print("keys in the files new to each night, summed:", f"{rebuilt:,}")
print("keys in all the files up to each night, summed:", f"{full_would_write:,}")
for name in inc.TABLES:
    print(f"digest, {name}, nightly builds:", season[name])
    print(f"digest, {name}, one build:", full[name])
assert season == full
print("equal digests, all three tables:", "yes")
```

Output:

```text
nightly builds: 16
change rows in the season: 30,198
readings rows: 21,537
station_days rows: 10,741
refill_list rows: 239
keys in the files new to each night, summed: 28,213
keys in all the files up to each night, summed: 187,881
digest, readings, nightly builds: 0330ccfa07
digest, readings, one build: 0330ccfa07
digest, station_days, nightly builds: 8dd61cda59
digest, station_days, one build: 8dd61cda59
digest, refill_list, nightly builds: 99b34b2d49
digest, refill_list, one build: 99b34b2d49
equal digests, all three tables: yes
```

The readings, the station-days and the refill list all have equal digests. The last two are full rebuilds every night, so they could differ only if `readings` did, or if a build read other tanks. Comparing them costs nothing more, and it covers the table that the dealer uses.

Files don't always come in order, so the second proof shuffles them. It loads the 65 files in a random order with a fixed seed and builds after every fifth. In that order, 60 files arrive after one that ends later, and the shortcut would skip any of them that the watermark had passed.

Example `rebuild-touched-keys` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Load the 65 change files in a shuffled order, with a build after every fifth file, and compare the table with one
build over the same files. The digests are equal, because each touched key is rebuilt from all of its loaded change rows.
Then build one late file for its own night instead of the newest: some readings go back to older values."""
import random

from lib import runtime

work = runtime.apply(runtime.scratch("rebuild-touched-keys"))

from lib import files, incremental as inc, warehouse as w  # noqa: E402

ends = [f["end"] for f in files.change_files()]              # load order: by end date
order = list(ends)
random.Random(20261231).shuffle(order)                        # the book's seed, so the shuffle is the same every run
print("change files:", len(ends))
# end dates compare as text; a file is late when any file before it in the shuffle ends after it
print("files that arrive after one that ends later:", sum(end < max(order[:i], default="") for i, end in enumerate(order)))
one_work, shuffled_work = runtime.scratch("one-build"), runtime.scratch("shuffled")
one = inc.arrive(one_work, ends, every=len(ends))   # every file, then one build: the reference
shuffled = inc.arrive(shuffled_work, order, every=5)
print("builds, one after every fifth file:", shuffled[3])
print("readings in the shuffled table:", f"{shuffled[1]:,}")
print("digest, shuffled arrival:", shuffled[0])
print("digest, one build:", one[0])
assert shuffled[0] == one[0]
print("equal digests:", "yes")

# As if the file ending 29 November had arrived last: the table forgets that file, and a build finds it as new. The two
# builds differ only in their night, which sets the files that the staging model reads: those that end by it.
con = w.connect()
con.execute("delete from main.applied_files where file_end = ?", [inc.HELD])
con.close()
for label, night in (("built for the file's own night", inc.HELD), ("then for the newest night", inc.END)):
    inc.build(night)
    con = inc.open_against(shuffled_work, one_work)
    inc.compare(con, label)
    con.close()
```

Output:

```text
change files: 65
files that arrive after one that ends later: 60
builds, one after every fifth file: 13
readings in the shuffled table: 21,537
digest, shuffled arrival: 0330ccfa07
digest, one build: 0330ccfa07
equal digests: yes
built for the file's own night, missing: 0
built for the file's own night, extra: 0
built for the file's own night, different: 31
then for the newest night, missing: 0
then for the newest night, extra: 0
then for the newest night, different: 0
```

The shuffled table equals the table from one build. Whatever order the files arrive in, each touched key is rebuilt from all of its loaded rows, so once every file has been built, the order has left no trace. [Chapter 9](#a-partition-per-change-file) relies on this to fill in a missing file later.

The result has three limits:

- **The build must be for the newest night.** The staging model reads the files that end by the build's night. The end of the output builds one late file for its own night, 29 November, in a warehouse that already holds December's files. The model then ranks only the rows up to that night, and 31 readings go back to an older state. A build for the newest night puts them right.
- **The files must keep their contents.** An edited file needs a [full refresh](#repair-after-an-edit), in any order.
- **It covers `readings`.** The refill list also depends on the dealer's export, which each build reads as it stood that night.

A digest has a limit too. It compares the pipeline with itself, so it shows that two builds agree, not that either is right. A wrong rule, or a bad load, is in both. [Chapter 6](#reconcile-with-the-source) compares the table with NOAA's own file.

**Working rule:** Compare digests with one full build whenever the model's logic, its key or its strategy changes, in a scratch copy of the warehouse and with the files in a shuffled order. Between those changes, the change-row test each night is enough.

## Know when a full rebuild is better {#when-to-rebuild-in-full}

The incremental model is proved. Does this pipeline need it? The counts say that it saves work. Over the 16 nights, the files new to each night touch 28,213 keys in all. Rebuilding `readings` in full on the same nights would write 187,881. We worked both out from the change rows, since dbt doesn't report them.

The saving is narrower than it looks. The project has four tables, and `readings` is the only incremental one. The staging table, the station-days and the refill list are still rebuilt in full every night. And the model reads the whole staging table to find the touched keys and rank their rows, so it saves writes and no reads.

Our judgement is that a pipeline of this size should rebuild in full all the same. The whole season is 21,537 readings, and the full rebuild has one rule to reason about: each reading is its last change row. It can't skip a late file or miss an edit, because it reads everything every night. It leaves nothing behind from an earlier build, and it has no strategy that could keep the wrong row. We had to plant each of those failures to show it, and in the incremental model each is a thing to guard against for as long as the model runs. The counts favour the incremental model; the simpler thing to reason about wins while the table is small.

What would change our answer is a full build that no longer fits the time you have for it, or a warehouse bill in which rewriting the table is a cost you notice. [dbt's best-practice guide](https://docs.getdbt.com/best-practices/materializations/5-best-practices) draws the line in the same place: make a table incremental when it takes too long to build. You'll meet tables that are past that line, and late files, backfills and [retries](#retry-a-load-that-failed) are harder on them. So this book keeps `readings` incremental: it's small enough to check against a full rebuild whenever we like, which a table that needs the method seldom is.

**Working rule:** Rebuild a table in full until its build no longer fits the night, then make that table incremental and leave the others alone. Where you can afford it, keep a scheduled full refresh as well, such as one a week. It clears whatever the nightly builds missed, and a difference in the digest before and after shows that they missed something.

## What goes wrong in production {#what-goes-wrong-in-production}

Every failure in this chapter ends in a build that succeeds, so you have to know which check would show it.

| What happens | What the build does | What finds it |
| --- | --- | --- |
| A late file, and the model uses a watermark | skips it | the change-row test |
| A loaded file is edited | ignores the edit | change-row test, or `applied_files` end date |
| The batch repeats a key | keeps both rows, or one by chance | uniqueness test, or change-row test |
| A late file is built for its own night | puts older states back | change-row test, that same night |
| The rule itself is wrong | builds the wrong table every time | none of these; [chapter 6](#reconcile-with-the-source)'s NOAA comparison |

A repeated key is caught by the uniqueness test when both rows are kept, and by the change-row test when one survives by chance. An edit to a loaded file is caught by the change-row test, or by its end date in `applied_files` before the build. A loss like the shortcut's starts on the night the late file loads, not before. Until then the table holds everything that has arrived. From then on each build succeeds on top of the loss, so a check that runs once, when the model is written, isn't enough.

## Decisions this chapter made {#decisions-this-chapter-made}

- `readings` is incremental, and a build rewrites the keys that unbuilt files touch, each from all its change rows.
- The batch has one row for each key before it's written, and the strategy is delete+insert.
- An edited file means a full refresh.
- Every build is for the newest night, even when the file it takes in is an old one.
- At this size we'd rebuild in full in production, and the book stays incremental to show what that asks of you.

An incremental table makes a promise that a full rebuild keeps by construction: that it holds what its input says. The nightly saving is real, and the price is that you check the promise yourself.
