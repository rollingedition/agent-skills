---
title: "Data Pipelines"
chapter: "Load each file exactly once"
chapter_id: load-each-file-once
book: data-pipelines
edition: 2027.01.1
verified: 2027-01-01
edition_code: QP46-NCR4
canonical: https://rollingedition.com/data-pipelines/load-each-file-once
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Load each file exactly once,” chapter 2 of Data Pipelines, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines/load-each-file-once. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Load each file exactly once

By the end of this chapter you'll be able to write a load that you can run again, that never leaves half a file in the table, and that says when a file is missing between two others. You'll build it a step at a time, and each step answers a failure that the step before showed.

Run chapter 1's pipeline twice on one night, as its [second run](#run-the-same-night-again) did, and nearly every tank is called, with no error. The table has doubled, and the dealer's refill list is built from it. This chapter sets out what a load has to do so that the table holds each change file once, and how to tell that a file is missing. [Chapter 1's exercise](#turn-readings-into-a-list) removes the file ending 25 November, and nothing reports that either. The season's folder holds 65 change files, and some of them cover several days, so a load has to get all of them right: each file in the table once, the chain of files without a gap, and no file half loaded.

## Replace a file's rows instead of appending them {#replace-instead-of-append}

Each file holds the changes between the two dates in its name. A load that appends a file's rows has no record of which files it has added, so running it again adds them again. A load that replaces a file's rows first removes the rows that the file's end date already holds, and then writes the file's rows. Does a second run change the table? Here the load runs up to 29 November twice by appending and twice by replacing, and the insert rows print after each run:

Example `load-twice` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Load the files up to 29 November twice by appending, then twice by replacing, and print the insert rows after each run.
Appending doubles the table on the second run. Replacing leaves it as the first run did, and the digests show the rows agree."""
from lib import runtime

work = runtime.apply(runtime.scratch("load-twice"))

import duckdb  # noqa: E402

from lib import files, warehouse  # noqa: E402

TO_LOAD = [f for f in files.change_files() if f["end"] <= "2026-11-29"]
DIGEST = "select file_end, kind, station, day, element, value, qflag from raw.reading_changes"


def append(con, f):
    """Add one file's rows. Nothing removes the rows an earlier run loaded for the same file."""
    con.execute("""
        insert into raw.reading_changes
        select ?::date, row_number() over (), kind, id, strptime(date, '%Y%m%d')::date, element, value::int,
               mflag, qflag, sflag, obs_time
        from read_csv(?, header=true, all_varchar=true)
        """, [f["end"], str(f["path"])])


def run(name, how):
    """Two runs of the load on one warehouse. Prints each run's counts and returns each run's digest."""
    con = duckdb.connect()
    warehouse.create_raw(con)
    digests = []
    for run_no in (1, 2):
        for f in TO_LOAD:
            how(con, f)
        inserts = con.sql("select count(*) from raw.reading_changes where kind = 'insert'").fetchall()[0][0]
        rows = con.sql("select count(*) from raw.reading_changes").fetchall()[0][0]
        digests.append(warehouse.digest(con, DIGEST))
        print(f"{name}, run {run_no}, insert rows in raw.reading_changes: {inserts:,}")
        print(f"{name}, run {run_no}, all rows in raw.reading_changes: {rows:,}")
    con.close()
    return digests


run("append", append)
digests = run("replace", files.load_change_file)
assert digests[0] == digests[1]  # the second replacement leaves the rows the first one did
print("replace, second run equals the first: yes")
```

Output:

```text
append, run 1, insert rows in raw.reading_changes: 14,943
append, run 1, all rows in raw.reading_changes: 19,915
append, run 2, insert rows in raw.reading_changes: 29,886
append, run 2, all rows in raw.reading_changes: 39,830
replace, run 1, insert rows in raw.reading_changes: 14,943
replace, run 1, all rows in raw.reading_changes: 19,915
replace, run 2, insert rows in raw.reading_changes: 14,943
replace, run 2, all rows in raw.reading_changes: 19,915
replace, second run equals the first: yes
```

Appending gives 14,943 insert rows after its first run and 29,886 after its second. Replacing gives 14,943 after its first run and 14,943 after its second. Replacing gives the same table both times, which the example checks row by row. An **idempotent** load is a data load that leaves a table the same whether it runs once or many times on the same input. It can be repeated, by accident or on purpose, without adding or losing rows. Replacing makes this load idempotent, and appending does not.

RFC 9110 uses the word for HTTP requests, where repeating an identical request has the effect of sending it once ([RFC 9110, section 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)). Airflow's [best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html) say that tasks should produce the same outcome on every re-run, and warn against a plain `INSERT`. The idempotent load doesn't promise that nothing changes: a log that records when each run happened still gains a line.

The insert rows are the ones [chapter 1 counted](#turn-readings-into-a-list). A file also holds updates and deletes, so the table holds 19,915 change rows in all. A reading can appear in several files, and replacing keeps every copy. Both copies stay in the table, because each file records the change it made on its own dates.

**Working rule:** Load a file by replacing the rows that its key already holds, not by appending. When you test the load, compare the table's contents after each run, because two different tables can have the same count.

## Put each file in one transaction {#one-transaction-per-file}

A replacement is two statements: delete the rows the file's end date holds, then insert the file's rows. If the load fails between them, the old rows are gone and the new ones never came. A load that inserts in several statements can also stop with some of its rows in. A **transaction** is a group of database statements that take effect all together or not at all. If the work stops partway, the changes already made are undone, so a failure never leaves a table half changed. DuckDB's documentation says it supports ACID transactions, and that a rollback discards the changes the transaction made ([DuckDB, transactions](https://duckdb.org/docs/2.0/sql/statements/transactions.html)). `files.load_change_file` runs a file's delete, its insert and its manifest row inside one transaction. The next example doesn't call it, so that the failure can happen partway through.

A bad value goes into row 60 of a copy of one file. It then inserts the rows one statement at a time, first without a transaction and then inside one, to show what a failure partway through leaves behind:

Example `fail-mid-load` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Load one file a row at a time, where row 60 holds a value that isn't a number, first without a transaction and then
inside one. The first load leaves half a file in the table, and the rolled-back one leaves none of it."""
from lib import runtime

work = runtime.apply(runtime.scratch("fail-mid-load"))

import csv  # noqa: E402

import duckdb  # noqa: E402

from lib import files  # noqa: E402

BAD_ROW = 60  # counting from 1, the change row whose value is made not a number
VALUE = 4  # the value is the fifth column, after kind, id, date and element
source = next(f for f in files.change_files() if f["end"] == "2026-10-03")
with open(source["path"], newline="") as f:
    good = list(csv.reader(f))[1:]  # row 0 is the header
bad = [list(r) for r in good]
bad[BAD_ROW - 1][VALUE] = "x"  # row 60, counting from 1, is index 59 of the list


def load(data, transaction):
    """Insert the rows one statement at a time, as a job that dies partway does. Returns the connection and any error."""
    con = duckdb.connect()
    con.execute("create table loaded (row_no integer, station varchar, element varchar, value integer)")
    if transaction:
        con.execute("begin")
    error = None
    try:
        for n, r in enumerate(data, start=1):
            con.execute("insert into loaded values (?, ?, ?, ?::integer)", [n, r[1], r[3], r[VALUE]])  # id, element
        if transaction:
            con.execute("commit")
    except duckdb.Error as err:
        error = err
        if transaction:
            con.execute("rollback")
    return con, error


for transaction in (False, True):
    con, error = load(bad, transaction)
    label = "transaction" if transaction else "no transaction"
    print(f"{label}, error at row {BAD_ROW}: {type(error).__name__}")
    print(f"{label}, rows of the file left in the table: {con.sql('select count(*) from loaded').fetchall()[0][0]}")

con, error = load(good, True)  # the good file, loaded whole, as a retry after the rollback would load it
assert error is None
print(f"good file, rows loaded: {con.sql('select count(*) from loaded').fetchall()[0][0]}")
```

Output:

```text
no transaction, error at row 60: ConversionException
no transaction, rows of the file left in the table: 59
transaction, error at row 60: ConversionException
transaction, rows of the file left in the table: 0
good file, rows loaded: 164
```

Without a transaction the load stops at row 60 with a `ConversionException`, and 59 rows of the file stay in the table. That is half a file, and nothing in the table marks it. Inside a transaction the rollback leaves 0 rows, and the good copy of the file loads whole, with 164 rows.

The example's error is raised in a live process, which rolls back its own work, so it doesn't show a killed job. A process that is killed runs no rollback, and needs none: DuckDB writes a transaction to its file at the commit, so what wasn't committed isn't there when the file is next opened. The [DuckDB transactions page](https://duckdb.org/docs/2.0/sql/statements/transactions.html) says that a commit writes to persistent storage. [Chapter 10 kills a real build](#kill-a-build-and-rerun) and reruns it.

We keep one transaction per file, not one for the whole season. That choice has a price. A run that stops leaves the season partly loaded, up to a file boundary. The manifest says how far it got, and the next run carries on from there. One transaction for all 65 files would undo 64 good files for one bad one.

## Keep a manifest of loaded files {#keep-a-load-manifest}

A replacement stops a rerun from doubling, but it still reloads all 65 files on every run. It can't tell a file that has changed from one that hasn't, and a file's name doesn't change when its contents do. A **load manifest** is a data pipeline's record of the files it has loaded, each with a fingerprint of its contents, such as a hash. It lets a later run skip what is already loaded and notice a file that has changed. Ours is a table with one row for each file: the file's name, the SHA-256 hash of its bytes, and the number of rows it held. The load writes the manifest row in the same transaction as the file's rows. On the next run, it compares each file's hash with the manifest, skips the file when they match, and loads the file when they don't.

Each file also has a place in the order the load applies them. **Load order** is the order in which the changes from several files take effect in a table, which need not be the order in which the files arrive. When two files change the same record, the value from the later one in load order stands. Ours is set by the files' end dates, not by when they reach us. Take the file ending 25 November, which arrives after the file ending 27 November. Numbered as it arrives, it would take a later number and apply last, so a reading that both files change would end with the older value. Ordered by its end date, it applies before the 27th, in its place. Our raw table keeps every file's rows under its end date, so the table comes out the same in whatever order the files are loaded. The order matters when [chapter 3](#state-each-grain) picks each reading's last change.

What should a second night do when one of the files has changed? Load the season through the manifest, then again, then once more after one file has been edited in scratch:

Example `skip-what-is-loaded` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Load the season through a manifest of SHA-256 hashes, then again, then once more after one file is edited in scratch.
A pass skips every file whose hash the manifest holds, so the second pass loads nothing and the third loads the edited
file alone."""
from lib import runtime

work = runtime.apply(runtime.scratch("skip-what-is-loaded"))

import csv  # noqa: E402

import duckdb  # noqa: E402

from lib import files, warehouse  # noqa: E402

SEASON = files.change_files()
assert len({f["end"] for f in SEASON}) == len(SEASON)  # each end date is one file's key, so none may repeat
print(f"files in the season: {len(SEASON)}")
print(f"distinct end dates: {len({f['end'] for f in SEASON})}")
con = duckdb.connect()
warehouse.create_raw(con)


def load_if_new(label, fs):
    """Load each file whose hash the manifest doesn't hold, and skip the rest. Prints the counts under `label`."""
    loaded, skipped = [], []
    for f in fs:
        if files.is_loaded(con, f):  # the manifest holds this end date with this hash
            skipped.append(f["file"])
        else:
            files.load_change_file(con, f)
            loaded.append(f["file"])
    print(f"{label} pass, files loaded: {len(loaded)}")
    print(f"{label} pass, files skipped: {len(skipped)}")
    print(f"{label} pass, rows in raw.reading_changes: {con.sql('select count(*) from raw.reading_changes').fetchall()[0][0]:,}")
    return loaded


load_if_new("first", SEASON)
load_if_new("second", SEASON)

# Edit one file in scratch: the file ending 3 October, with its first change row's value raised by ten tenths of a degree.
source = next(f for f in SEASON if f["end"] == "2026-10-03")
with open(source["path"], newline="") as f:
    data = list(csv.reader(f))
data[1][4] = str(int(data[1][4]) + 10)  # row 0 is the header; column 4 is the value
with open(work / source["file"], "w", newline="") as f:
    csv.writer(f).writerows(data)
edited = [dict(f, path=work / f["file"]) if f is source else f for f in SEASON]

changed = load_if_new("third", edited)
print(f"third pass, changed file: {changed[0]}")
sha, count = con.execute("select sha256, rows from raw.load_manifest where file_end = ?", [source["end"]]).fetchall()[0]
print(f"changed file, rows in the manifest: {count}")
print(f"changed file, sha256 starts with: {sha[:10]}")
```

Output:

```text
files in the season: 65
distinct end dates: 65
first pass, files loaded: 65
first pass, files skipped: 0
first pass, rows in raw.reading_changes: 30,198
second pass, files loaded: 0
second pass, files skipped: 65
second pass, rows in raw.reading_changes: 30,198
third pass, files loaded: 1
third pass, files skipped: 64
third pass, rows in raw.reading_changes: 30,198
third pass, changed file: superghcnd_diff_20261002_to_20261003.csv
changed file, rows in the manifest: 164
changed file, sha256 starts with: 4ed06a2a97
```

The first pass loads all of the season's files. A second run adds nothing: it loads 0 files and skips 65. The test that skips a file is `files.is_loaded`, which compares the manifest's hash with the file's. Every later chapter's load uses the same test.

The third pass edits the file ending 3 October: one value changes, and the name stays the same. A check on the name or the row count would have skipped this file, because neither changed. Only the hash shows the edit. The changed file loads again, and its manifest row holds 164 rows, the same count as before the edit. Each run reads every file to hash it. For files of this size that is cheap. For large files, compare size and modification date first, and accept that a file can change without either showing it.

The end date is the file's key in the manifest, in the table and in the list of nights. The check confirms that the season's 65 files have 65 distinct end dates. Check your own files the same way before you key on their end dates. Two files that share an end date would delete each other's rows: the second deletes the first one's rows and its manifest row, and every run then loads both again. If yours can share one, key on both dates or on the file's name, and decide which of the two applies last.

## Check the chain of dates {#check-the-dates-join-up}

Chapter 1 promised that a missing file would show. A load can't show it, because a load works on the files it has, and a file that never arrived gives it nothing to fail on. The check has to read the dates of the files, and three things look alike there:

- A **day with no file** is a day that no file ends on. The next file starts where the last one ended, so the day lies inside that file. The season has 25 such days, and none of them is missing.
- An **empty file** has dates and no rows: in this extract, its two dates hold no changes, and the chain is whole through it. The season has 2 empty files, the ones ending 2 October and 7 October.
- A **missing file** is a break in the chain. A file starts after the end of the file before it, and the changes between those two dates aren't in any file we have.

A fourth case is an overlap, where two files cover some of the same changes. The season has one such pair, the files ending 14 and 19 December, and chapter 6 says what that does to a table.

Here the check reads every file's dates and reports each of the three cases:

Example `check-the-chain` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Check the chain of change files for breaks, overlaps and empty files. Counting the days that no file touches finds the
eight-day gap and misses the one-day gap, which the breaks name. The last lines count the losses that the check can't see."""
from lib import runtime

work = runtime.apply(runtime.scratch("check-the-chain"))

from datetime import date, timedelta  # noqa: E402

from lib import files  # noqa: E402

SEASON = files.change_files()


def days(a, b):
    """The number of days from one date to the other."""
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def change_rows(f):
    return len(f["path"].read_text().splitlines()) - 1  # less the header


def untouched(fs):
    """Days from the first start to the last end that no file's two dates cover."""
    covered = {date.fromisoformat(f["start"]) + timedelta(days=n) for f in fs for n in range(days(f["start"], f["end"]) + 1)}
    lo = date.fromisoformat(min(f["start"] for f in fs))
    hi = date.fromisoformat(max(f["end"] for f in fs))
    return sum(1 for n in range(days(lo.isoformat(), hi.isoformat()) + 1) if lo + timedelta(days=n) not in covered)


print(f"files spanning more than one day: {sum(1 for f in SEASON if days(f['start'], f['end']) > 1)}")
breaks, overlaps = files.gaps_and_overlaps(SEASON)
print(f"breaks in the chain: {len(breaks)}")
assert breaks == [] and len(overlaps) == 1
ends = sorted(f["end"] for f in SEASON if f["file"] in overlaps[0])
print(f"overlap: files ending {ends[0]} and {ends[1]}")

# A day that no file ends on is not a missing file: the next file starts where the last one ended, so the day is inside it.
print(f"days with no file: {days(SEASON[0]['end'], SEASON[-1]['end']) + 1 - len(SEASON)}")  # SEASON is in load order

empty = [f for f in SEASON if change_rows(f) == 0]
print(f"empty files: {len(empty)}")
print(f"empty files, by end date: {', '.join(f['end'] for f in empty)}")
print(f"days no file touches, season: {untouched(SEASON)}")

# Leave out a file, as chapter 1's exercise does, and the check names the break it leaves.
expected = {
    "2026-11-25": ("2026-11-17", "2026-11-25"),  # the eight-day file
    "2026-11-11": ("2026-11-10", "2026-11-11"),  # a one-day file
}
for lost, pair in expected.items():
    left = [f for f in SEASON if f["end"] != lost]
    left_breaks, _ = files.gaps_and_overlaps(left)
    assert left_breaks == [pair]
    print(f"break, lost file ending {lost}: {pair[0]} to {pair[1]}")
    print(f"days no file touches, without the file ending {lost}: {untouched(left)}")

# Which losses can the check not see? Leave out each file of the season in turn, and keep those that leave no break.
unseen = [lost["end"] for lost in SEASON if not files.gaps_and_overlaps([f for f in SEASON if f is not lost])[0]]
print(f"files whose loss leaves a break: {len(SEASON) - len(unseen)}")
print(f"files whose loss leaves none, by end date: {', '.join(unseen)}")
```

Output:

```text
files spanning more than one day: 12
breaks in the chain: 0
overlap: files ending 2026-12-14 and 2026-12-19
days with no file: 25
empty files: 2
empty files, by end date: 2026-10-02, 2026-10-07
days no file touches, season: 0
break, lost file ending 2026-11-25: 2026-11-17 to 2026-11-25
days no file touches, without the file ending 2026-11-25: 7
break, lost file ending 2026-11-11: 2026-11-10 to 2026-11-11
days no file touches, without the file ending 2026-11-11: 0
files whose loss leaves a break: 62
files whose loss leaves none, by end date: 2026-10-02, 2026-12-14, 2026-12-30
```

The season has 0 breaks. Of its files, 12 span more than one day, and the check names the overlap. Then it leaves out a file, as chapter 1's exercise did, and reads the break that results. Left out, the file ending 25 November leaves a break from 17 to 25 November: the changes from those dates aren't in any file we have. Leave out a file of one day, the one ending 11 November, and the break is from 10 to 11 November.

A check that counted the days that no file's dates cover would catch the eight-day gap and miss the one-day gap. Without the file ending 25 November, 7 days go uncovered; without the file ending 11 November, 0 do, because the files on either side of the one-day file still cover its dates. So the check compares the start of each file with the greatest end date reached so far.

The check can't see every loss. Leave out each file in turn, and 62 of the files leave a break. A file at either end of the chain leaves none, because nothing comes before the first or after the last. Neither does the file ending 14 December, whose dates the overlapping file covers. So if tonight's file never comes, the chain looks whole until the next one arrives. The check reads the names of the files in the folder, so it reports what arrived. A file that arrived and failed to load shows no break. To learn what loaded, run the same check on `raw.load_manifest`, which holds both dates. [Chapter 10 checks how late the source is](#notice-when-no-file-comes).

**Working rule:** Run the chain check before anything is built on the table, and read every break it names. Treat a break as a reason to stop the load, and let an empty file or a day with no file pass, because neither is a missing file.

## Hand the load to dlt {#hand-the-load-to-dlt}

dlt is a Python library that loads rows into a database and creates and alters the table to fit them. It takes over part of this chapter's work. It writes each [merge](#choose-merge-or-delete-insert) in one transaction and can check the columns. As we use it here, it doesn't record which files it has loaded or check the chain of dates, so the two steps in [keeping a manifest](#keep-a-load-manifest) and [checking the dates](#check-the-dates-join-up) stay ours.

A dlt resource is a source of rows, and a pipeline writes them to a table. With the `merge` write disposition and a primary key, dlt replaces a row whose key is already in the table and adds a row whose key is new. Its default merge keeps one row for each key, and which duplicate survives is arbitrary unless you set an order ([dlt, merge loading](https://dlthub.com/docs/general-usage/merge-loading)). The examples merge on station, day and element, so the table's counts are keys, not change rows.

A **schema contract**, in dlt, is a rule for what a data load does when the incoming data doesn't match the table it goes into, as with a new column or a changed type. The load can accept the change, stop, or drop what doesn't fit. You can set the rule for tables, columns and types, and we set it for columns only. Its `evolve` contract accepts a new column, and its `freeze` contract stops the load ([dlt, schema contracts](https://dlthub.com/docs/general-usage/schema-contracts)). `evolve` is dlt's default, so a pipeline that sets nothing accepts every new column. A table's first load has nothing to compare with, so even `freeze` accepts all of its columns. The resource and its pipeline are in `examples/lib/dltload.py`, which both dlt examples import.

Is a rerun as safe here as it was for our own load? The first file of the season has no rows, so dlt writes no table for it, and the count has to allow for a table that isn't there. The first three files that have rows load in turn, then the first of them again:

Example `load-with-dlt` (Python 3.13.16 · dbt-oss 2.0.15 · dlt 1.34.0 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Load three change files with dlt, merging each row on station, day and element, then load the oldest of them again.
The rerun leaves the row count alone and puts readings back to older values, which only comparing the contents shows."""
from lib import runtime

work = runtime.apply(runtime.scratch("load-with-dlt"))

import duckdb  # noqa: E402

from lib import dltload, files  # noqa: E402

EMPTY, *THREE = files.change_files()[:4]  # the season's first file, ending 2 October, has no rows
pipe = dltload.pipeline("changes", work)


def load(f):
    pipe.run(dltload.resource(f["path"])).raise_on_failed_jobs()


def table():
    """What the table holds: each key with its kind and value. Empty when dlt has written no table yet."""
    with duckdb.connect(str(work / "dlt" / "changes.duckdb"), read_only=True) as con:
        if not con.execute("select 1 from information_schema.tables where table_name = 'reading_changes'").fetchall():
            return {}
        rows = con.execute("select station, day, element, kind, value from raw.reading_changes").fetchall()
    return {row[:3]: row[3:] for row in rows}


load(EMPTY)
assert table() == {}  # dlt writes no table for a file with no rows
for f in THREE:
    load(f)
    print(f"change rows in file ending {f['end']}: {sum(1 for _ in dltload.rows_of(f['path']))}")
    print(f"after file ending {f['end']}, rows in table: {len(table()):,}")

before = table()
load(THREE[0])  # the oldest file again, after the two that follow it
after = table()
older = sorted(key for key in before if after[key] != before[key])
oldest = {(r["station"], r["day"], r["element"]): (r["kind"], r["value"]) for r in dltload.rows_of(THREE[0]["path"])}
assert after == before | oldest  # the oldest file's rows win, and no other row moves
print(f"rerun of file ending {THREE[0]['end']}, rows in table: {len(after):,}")
print(f"rerun, readings put back to an older value: {len(older)}")
station, day, element = older[0]
print(f"one of them: {station} {element} on {day}")
print(f"its value before the rerun, tenths of a degree: {before[older[0]][1]}")
print(f"its value after the rerun, tenths of a degree: {after[older[0]][1]}")

for f in THREE[1:]:  # the files that follow it, in load order
    load(f)
assert table() == before
print("after loading the later files again, same contents as before the rerun: yes")
```

Output:

```text
change rows in file ending 2026-10-03: 164
after file ending 2026-10-03, rows in table: 164
change rows in file ending 2026-10-04: 241
after file ending 2026-10-04, rows in table: 395
change rows in file ending 2026-10-05: 213
after file ending 2026-10-05, rows in table: 608
rerun of file ending 2026-10-03, rows in table: 608
rerun, readings put back to an older value: 10
one of them: USC00173295 TMAX on 20261001
its value before the rerun, tenths of a degree: 233
its value after the rerun, tenths of a degree: 161
after loading the later files again, same contents as before the rerun: yes
```

The table grows by keys, not by the rows of each file. After the file ending 3 October it holds 164 rows. The file ending 4 October holds 241 change rows, and the table reaches only 395 rows, because merge replaces each row whose key is already there and adds only the new keys. The rerun of the file ending 3 October leaves the table at 608 rows.

The count is the same after the rerun, and the table is wrong. 10 readings go back to older values, and nothing in the count shows it. Take station USC00173295's high for 1 October. After NOAA's update it held 233 tenths of a degree, and the rerun puts back the first value, 161, so the day looks colder than it was. The cause is that a merge keeps whatever was loaded last, and doesn't use the files' end dates. Our own load keeps each file's rows under its end date, so rerunning an old file changes nothing. Loading the two later files again repairs the table, and the example checks the contents row by row.

A new column is the case the contract exists for, and no file of the season has one. A scratch copy of the file ending 4 October gains a `unit` column, as a source might add one. It loads the file ending 3 October, then the copy, under `evolve`, and then under `freeze`:

Example `refuse-a-new-column` (Python 3.13.16 · dbt-oss 2.0.15 · dlt 1.34.0 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Add a column to a scratch copy of a change file, as a source might, and load it under dlt's evolve contract and then
under freeze. Evolve adds the column. Freeze stops the load and leaves its package pending, to be aborted or fixed."""
from lib import runtime

work = runtime.apply(runtime.scratch("refuse-a-new-column"))

import csv  # noqa: E402

import duckdb  # noqa: E402
from dlt.pipeline.exceptions import PipelineStepFailed  # noqa: E402

from lib import dltload, files  # noqa: E402

FIRST = next(f["path"] for f in files.change_files() if f["end"] == "2026-10-03")  # the first file with rows
NEXT = next(f["path"] for f in files.change_files() if f["end"] == "2026-10-04")
WIDER = work / NEXT.name
with open(NEXT, newline="") as source, open(WIDER, "w", newline="") as copy:
    header, *rows = csv.reader(source)
    csv.writer(copy).writerows([header + ["unit"], *(row + ["tenths of a degree C"] for row in rows)])


def report(name, label):
    """Print the rows in the table, and whether it has the new column."""
    with duckdb.connect(str(work / "dlt" / f"{name}.duckdb"), read_only=True) as con:
        table = con.sql("select * from raw.reading_changes")
        print(f"{label}, rows: {len(table.fetchall()):,}")
        print(f"{label}, unit column in the table: {'yes' if 'unit' in table.columns else 'no'}")


for contract in ("evolve", "freeze"):
    pipe = dltload.pipeline(contract, work)
    pipe.run(dltload.resource(FIRST)).raise_on_failed_jobs()
    try:
        pipe.run(dltload.resource(WIDER), schema_contract={"columns": contract}).raise_on_failed_jobs()
    except PipelineStepFailed as err:
        print(f"{contract}, stopped with {type(err).__name__} at step {err.step}")
    report(contract, contract)
    print(f"{contract}, package left pending: {'yes' if pipe.has_pending_data else 'no'}")

# The stopped package blocks the pipeline: every later run tries it again first. Abort it, then load the file once more
# under evolve, as someone would who has read the change and accepts it.
pipe.abort_packages()
assert not pipe.has_pending_data
pipe.run(dltload.resource(WIDER), schema_contract={"columns": "evolve"}).raise_on_failed_jobs()
report("freeze", "freeze, then accepted")
```

Output:

```text
evolve, rows: 395
evolve, unit column in the table: yes
evolve, package left pending: no
freeze, stopped with PipelineStepFailed at step normalize
freeze, rows: 164
freeze, unit column in the table: no
freeze, package left pending: yes
freeze, then accepted, rows: 395
freeze, then accepted, unit column in the table: yes
```

Under `evolve` the column is added, and the table holds 395 rows. Under `freeze` the load stops at `normalize`, the step where dlt fits the rows to the table. The table keeps its 164 rows without the column. The stopped package stays pending. Each later run tries it again before anything else and fails the same way, so the next night's file doesn't load either, even if you switch the contract to `evolve`. Once someone has read the change, `pipe.abort_packages()` clears the package, and the file can be loaded again under the contract they chose. That step runs in the example, and the table then holds 395 rows with the column. `drop_pending_packages` is the older name for the same step, and the pinned dlt deprecates it, so use `abort_packages`. Our own load would drop the new column without an error, because `files.load_change_file` names the columns it reads.

Which contract a pipeline uses is a decision. We recommend `freeze` for a table that others build on, because a new column can mean that an old one has changed its meaning: a file that starts to state its `unit` may be about to change it. Its cost is a late load until someone looks. Choose `evolve` for a landing table that nothing reads directly.

We recommend dlt where the source has many tables or a schema that moves, and where the newest row is all you need. The rest of the book keeps its own load, because the raw table must hold every file's change rows under their end dates, and a merge keeps one row for each key. Add one caution: a `delete` row is merged in like any other, with `kind` as a column, so this resource would keep readings that NOAA withdrew. None of the three files loaded here has one.

**Working rule:** After you rerun an old file through a merge, load every later file again, in load order, and compare the table's contents, not its count.

## Decisions about the load {#decisions-about-the-load}

- Each file's rows replace the rows that its end date holds, because appending doubles the table on every run.
- Each file has its own transaction, so a load that stops leaves each file whole or absent, and the manifest says how far it got.
- The manifest keeps a hash, because a file's contents can change while its name and its row count don't.
- The end date orders the files, and no two files may share one.
- A break in the chain stops the load. A day with no file and an empty file don't.
- A table that others build on has a frozen schema contract, so a new column waits for a person.

Two of the failures in this chapter pass without a sign: a file that never arrives, and one that the source edits after it was loaded. The chain check finds the first when it falls between two others, and the manifest's hashes find the second on the next run. A run that finishes shows only that it finished.

Each file is now in the table once, but a reading may not be. One that NOAA inserted, withdrew and inserted again has a row for each of those changes, and [chapter 3](#state-each-grain) shows which row to count.
