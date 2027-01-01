---
title: "Data Pipelines"
chapter: "Change the pipeline without breaking it"
chapter_id: change-it-safely
book: data-pipelines
edition: 2027.01.2
verified: 2027-01-01
edition_code: MFVH-ZXVN
canonical: https://rollingedition.com/data-pipelines/change-it-safely
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Change the pipeline without breaking it,” chapter 11 of Data Pipelines, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines/change-it-safely. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Change the pipeline without breaking it

By the end of this chapter you can change a model, a column, or a version of dbt or DuckDB, and say what the change moves before anyone relies on it.

So far, every change to the dealer's list has come from outside: from NOAA, from the dealer's tanks, or from a machine that stopped. The next one comes from us, and it looks small. Since [chapter 3](#convert-units-in-one-place), a reading that NOAA marked as doubtful has counted as missing, so its day adds no burn. A colleague asks why. NOAA's flag says that a value failed one of its checks, not that the value is wrong ([NOAA's readme for the daily record](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt)). Why not keep those readings, and have fewer days with nothing on them?

The colleague may be right. But the change is one line of SQL, and nothing in that line shows which tanks would be called on another day. The dealer shouldn't have to find out from a dry tank. So we find out what the edit moves first, and leave the decision to someone who can weigh it.

## List what an edit reaches {#list-what-an-edit-reaches}

The proposal edits `station_days`, in the step that sets a flagged value to NULL:

```sql
-- as the pipeline ships
case when qflag is null then value_tenths_c end as value_tenths_c
-- with the edit
value_tenths_c
```

We call it the keep-flagged edit. It is one line in one model, but the refill list is built from that model. Before we build anything, the project itself can show how far an edit reaches. **State comparison**, in dbt, is a way to find what an edit changed in a project, by checking each definition, such as a model or a test, against a saved record of an earlier version. It reads definitions, not data, so it can't show which values move. The comparison is a selector, `state:modified`, and the form with a plus sign, `state:modified+`, adds everything downstream.

The saved record is dbt's manifest file, which describes every node of the project: its models, its tests and the rest. You don't need an old build to have one. Check out the version before the edit and run `dbt parse` there, which writes the file and builds nothing. Then copy it out of dbt's target folder, because the next dbt command overwrites it.

The script makes that file from the project as it ships, and compares five edits with it: the keep-flagged edit, and four smaller ones that show what the comparison notices.

Example `what-a-change-touches` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Lists the nodes that the keep-flagged edit selects, by comparing the edited project with a manifest of the project as it
ships. Four smaller edits show what the comparison sees and misses: the same eleven nodes, or none."""
from lib import runtime

work = runtime.apply(runtime.scratch("what-a-change-touches"))

from pathlib import Path  # noqa: E402

from lib import change as c  # noqa: E402

state = c.parse(Path(work) / "base")                         # the manifest of the project as it ships; nothing is built

MODEL, YAML = "models/marts/station_days.sql", "models/marts/schema.yml"
CONTRACT = "contract: {enforced: true}"                      # in the YAML, only station_days has one
SMALL_EDITS = [                                              # a name, the file, the text to replace, and the new text
    ("a comment in the model", MODEL, "with grid as (", "-- A comment, and nothing else.\nwith grid as ("),
    ("a tag in the YAML", YAML, CONTRACT, CONTRACT + "\n      tags: ['nightly']"),
    ("a meta entry in the YAML", YAML, CONTRACT, CONTRACT + "\n      meta: {owner: 'dispatch'}"),
    # refill_list reads list_day, so this value would make the list stop at 29 November.
    ("another value for list_day", "dbt_project.yml", "models:\n", "vars: {list_day: '2026-11-29'}\nmodels:\n"),
]
for number, (name, file, old, new) in enumerate(SMALL_EDITS):
    c.edit(Path(work) / f"small-{number}", file, old, new)
    print(f"selected by {name}:", len(c.selected(state, "state:modified+")))

c.switch_project(Path(work) / "keep", c.KEEP_FLAGGED)        # the keep-flagged edit, to station_days only
selected = c.selected(state, "state:modified+")              # the + adds everything downstream of what was modified
print("selected by the keep-flagged edit:", len(selected))
for name in selected:
    print(" ", name.removeprefix("data_pipelines.").removeprefix("marts."))
assert {"data_pipelines.marts.station_days", "data_pipelines.marts.refill_list"} <= set(selected)
assert "data_pipelines.marts.readings" not in selected       # readings is upstream of the edit, so it isn't selected
```

Output:

```text
selected by a comment in the model: 11
selected by a tag in the YAML: 0
selected by a meta entry in the YAML: 11
selected by another value for list_day: 0
selected by the keep-flagged edit: 11
  gallons_within_holding
  hdd_null_iff_value_missing
  not_null_refill_list_tank_id
  not_null_station_days_day
  not_null_station_days_station
  refill_list
  station_days
  unique_refill_list_tank_id
  station_day_key_is_unique
  unit_test:data_pipelines.hdd_from_both_values
  unit_test:data_pipelines.hdd_is_null_when_a_value_is_missing
```

That one line of SQL reaches 11 nodes. Two are the models `station_days` and `refill_list`, so the edit can change which tanks are called. The other nine are the tests on those two models. `readings` isn't among them, because it comes before `station_days`, and an edit moves nothing upstream of itself.

The four small edits show how far to trust such a list. A comment in the model selects the same 11 nodes and changes no value, because dbt compares the file's text. That costs a reviewer a few minutes. The dangerous edit is the one that selects nothing. `refill_list` reads a variable, `list_day`, for the last day that it counts. Setting it in `dbt_project.yml` would stop the list at 29 November, and it selects 0 nodes. dbt can't trace a variable's new value to the models that read it, as its [page on the limits of state comparison](https://docs.getdbt.com/reference/node-selection/state-comparison-caveats) says. A deleted test selects nothing either: we deleted one to see.

The same page says that a change to `tags` or `meta` doesn't count as a modification. At dbt-oss 2.0.15 that held for a tag set in the YAML, which selected 0 nodes, but not for a `meta` entry, which selected 11. A macro spreads the furthest. When one changes, dbt selects every model that uses it, even through another macro.

**Working rule:** Run the selection for every edit to the project, and put the names in the review. When a model that feeds a list is among them, build it and compare, as the next section does. When nothing is selected, read the diff for a variable or a deleted test before you believe it.

## Compare two builds before you ship {#compare-two-builds}

The selection reached `refill_list`, so some calls may move. To see which, build the list with the edit and without it, and compare the two. The hard part is making sure that the edit is the only difference between them.

Two lists can differ with no edit at all. [Chapter 6](#see-which-refills-moved) compared two for the night of 29 November, built from the same models and the same K-factors. The list built that night called 104 tanks, and the one from the final readings called 136. Only their files differed. If one of them had also held an edit, nobody could have said which of the added tanks the edit was responsible for.

So both builds must have the same files, the same night and the same history of K-factors. The history is the one that people forget, because a new, empty database looks like the cleanest place to try an edit. Its dbt snapshot starts on the day you build it. For a tank whose K-factor changed during the season, the list then starts counting on the day of the change, and the burn before it is lost.

A copy of the warehouse file has all three. The script builds the season's sixteen nights as the pipeline ships, up to 30 December, copies the warehouse, and builds 30 December again on the copy with the edit. It also builds that night in a fresh database, with no edit, to show what the missing history does.

Example `compare-before-you-ship` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Builds 30 December twice from one season's files and snapshot history: as the pipeline ships, and on a copy of the same
warehouse with the keep-flagged edit laid on. What differs is the edit's effect. A fresh database, with no edit, shows why
both builds need the season's history."""
from lib import runtime

work = runtime.apply(runtime.scratch("compare-before-you-ship"))

from pathlib import Path  # noqa: E402

from lib import change as c  # noqa: E402

root = Path(work)
shipped = c.build_nights(root / "shipped", c.season_nights())
edited = c.copy_warehouse(shipped, root / "edited", fault=c.KEEP_FLAGGED)
c.build_night()                                              # 30 December again, on the copy, with the edit
fresh = c.build_nights(root / "fresh", [c.NIGHT])            # 30 December alone: one version of each tank

moves = c.moves_between(shipped, edited)
print("station-days that gain degree days:", moves["gained"])
print("of those, with a flagged reading:", moves["flagged"])
print("station-days changed in any other way:", moves["changed"])
print("station-days in one build only:", moves["lone_days"])
print("tanks on the shipped list:", len(c.refill_list(shipped)))
print("tanks on one list only:", len(moves["lone_tanks"]))
print("tanks with any figure changed:", moves["tanks"])
print("tanks whose due day moves:", len(moves["moved"]))
for tank, before, after, gained in moves["moved"]:
    print(f"{tank}, due day: from {before} to {after}")
    print(f"{tank}, station-days gained at its station in the season: {gained}")
for name, path in (("shipped", shipped), ("edited", edited)):    # T216 is the tank that gains a due day
    burned = c.read(path, "select gallons_burned from main.refill_list where tank_id = 'T216'")[0][0]
    print(f"T216, gallons burned, {name}: {burned:.1f}")
for name, path in (("shipped", shipped), ("edited", edited), ("fresh database, no edit", fresh)):
    print(f"tanks called, {name}:", sum(is_called for _, is_called in c.refill_list(path).values()))
for name, path in (("shipped", shipped), ("fresh database", fresh)):
    print(f"snapshot versions, {name}:", c.read(path, "select count(*) from main.dealer_tanks_snapshot")[0][0])
# Both builds hold the same snapshot and the same readings, so the edit is the only difference between them.
for table in ("select tank_id, k_factor, dbt_valid_from, dbt_valid_to from main.dealer_tanks_snapshot",
              "select * from main.readings"):
    assert c.digest(shipped, table) == c.digest(edited, table)
assert moves["flagged"] == moves["gained"] and all(gained > 0 for *_, gained in moves["moved"])
```

Output:

```text
station-days that gain degree days: 34
of those, with a flagged reading: 34
station-days changed in any other way: 0
station-days in one build only: 0
tanks on the shipped list: 239
tanks on one list only: 0
tanks with any figure changed: 6
tanks whose due day moves: 5
T031, due day: from 2026-11-29 to 2026-11-28
T031, station-days gained at its station in the season: 2
T144, due day: from 2026-12-09 to 2026-12-07
T144, station-days gained at its station in the season: 1
T211, due day: from 2026-11-16 to 2026-10-31
T211, station-days gained at its station in the season: 20
T216, due day: from none to 2026-12-23
T216, station-days gained at its station in the season: 4
T217, due day: from 2026-12-19 to 2026-12-07
T217, station-days gained at its station in the season: 4
T216, gallons burned, shipped: 173.4
T216, gallons burned, edited: 178.6
tanks called, shipped: 190
tanks called, edited: 191
tanks called, fresh database, no edit: 188
snapshot versions, shipped: 258
snapshot versions, fresh database: 242
```

The edit moves 5 due days on a list of 239 tanks. It gives degree days to 34 station-days that had none, every one of them a day with a flagged reading, and it changes no other. Four of the tanks were already called and are now due earlier. T211 moves the furthest, from 2026-11-16 to 2026-10-31, and its station gains more days than those of the other four.

The fifth tank is the one to talk about. As the pipeline ships, T216 has burned 173.4 gallons by 30 December, a little short of the 175 that calls a tank. With the flagged readings counted, its burn reaches 175, its due day goes from none to 2026-12-23, and the list calls it. That one tank takes the count from 190 to 191.

A count of calls would have hidden the other four, and a comparison of due days alone would hide something too. Some figure changes for 6 tanks, and not all of them have a new due day. The script therefore compares every figure on the list. It names each column of the list one by one, so a column that you add to the list later has to be added to the comparison too. It also looks for tanks and days that only one build has, because an edit that dropped a tank would move no due day at all.

The fresh database calls 188 tanks, and nobody edited anything. Its snapshot has 242 versions, one for each tank the dealer ever had, the three removed ones included. The season's has 258, because each K-factor that changed and each tank that was removed added another. Compare the edited list with this one, and the edit seems to add more calls than it does.

Is the edit right? The comparison doesn't answer that. It shows what would move, and the choice belongs to whoever sends the trucks. We'd take them the five tanks by name, and suggest that someone reads the gauge on T216. They lose nothing by saying no, because the pipeline has kept every flagged reading as NOAA sent it since [chapter 1](#rows-in-a-change-file), and only `station_days` leaves them out. If they say yes next winter, no file has to be loaded again.

The comparison also covers one night. An edit that moves nothing on 30 December could still move a tank on another.

### Refresh an edited incremental model {#refresh-an-edited-incremental-model}

This comparison was a simple one, because dbt rebuilds `station_days` in full every night, so the edit reached every row. An edit to `readings` wouldn't. An incremental model [rewrites only the keys that unbuilt files touch](#rebuild-the-touched-keys), and the copied warehouse has already built every file it holds. There is nothing left for the edit to rewrite.

We tried it, with an edit to `readings` that lowered every value by 5 °C. The comparison found no change of any kind, and a reviewer would have approved it. After a full refresh of the same copy, almost every station-day had changed.

So when the edit is to an incremental model, or to a model that feeds one, build the edited copy with `--full-refresh`. If the warehouse holds a backfill, give the refresh the backfill's range, which [chapter 8](#resume-from-finished-batches) reads from its record, or the older months disappear and look like the edit's work. The shipped side can stay as it is while its table equals a full rebuild. If a loaded file has been [edited since](#repair-after-an-edit), it doesn't, so refresh both.

**Working rule:** Before you merge an edit that reaches a list, build the newest night on a copy of the warehouse, compare every row of the list with the shipped build's, and put what moved in the pull request. Refresh the copy in full if the edit touches an incremental model or anything upstream of one. Don't compare with a fresh database, or with a build that has read other files.

## Add a column to an incremental model {#add-a-column-to-an-incremental-model}

The rows that an incremental build leaves alone are also what makes a new column harder than it looks. A **schema change** is a change to a table's structure and not to its rows: a column added, removed, renamed or given another type. It matters to everything that reads or writes the table, because each was written for the old structure.

Ours adds one column to `readings`. When a value looks odd, the first question is which file it came from, so `last_file_end` holds the end date of the newest change file that has a row for the reading:

```sql
select station, day, element, max(file_end) as last_file_end
from stg
group by station, day, element
```

dbt has a setting for what happens to the table, `on_schema_change`, and [its guide to incremental models](https://docs.getdbt.com/docs/build/incremental-models) lists four values. The default, `ignore`, leaves a new column out of the table, and the run fails when the model drops an old one. `fail` stops the run on any difference. `append_new_columns` adds the new column and removes none, and `sync_all_columns` adds and removes. We use `append_new_columns`, because a column dropped from the model by mistake then stays in the table. None of the four fills the new column for the rows that are already there.

To see what that leaves, we build the season up to 29 December without the column, switch it on, and build 30 December as any other night. A full refresh follows.

Example `add-a-column` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Adds last_file_end to readings, an incremental model, and builds 30 December with it. The count of rows left empty is the
point. After a full refresh none is empty, and the count of different dates shows that the values are each row's own."""
from lib import runtime

work = runtime.apply(runtime.scratch("add-a-column"))

from pathlib import Path  # noqa: E402

from lib import change as c, nightly  # noqa: E402

path = c.build_nights(Path(work), c.season_nights()[:-1])    # the season up to 29 December, before the column exists
c.switch_project(Path(work), c.LAST_FILE_END)                # the model that appends the column
c.build_night()                                              # 30 December, incremental: only the rows its file touches

COUNT = "select count(*) from main.readings"
OTHERS = "select * exclude (last_file_end) from main.readings"
NEWEST = f"select station, day, element from main.readings where last_file_end = date '{c.NIGHT}'"
print("readings:", f"{c.read(path, COUNT)[0][0]:,}")
print("rows left empty by the incremental build:", f"{c.read(path, COUNT + ' where last_file_end is null')[0][0]:,}")
print("rows filled by the incremental build:", c.read(path, COUNT + " where last_file_end is not null")[0][0])
others, newest = c.digest(path, OTHERS), c.digest(path, NEWEST)

ok, _, error = nightly.build(c.NIGHT, full_refresh=True)     # no range: this warehouse has no backfill to keep
assert ok, error
print("rows left empty by a full refresh:", c.read(path, COUNT + " where last_file_end is null")[0][0])
print("different dates after a full refresh:", c.read(path, "select count(distinct last_file_end) from main.readings")[0][0])
assert c.digest(path, OTHERS) == others                      # the refresh changes no other column
assert c.digest(path, NEWEST) == newest                      # and it dates 30 December the rows that the build had filled
```

Output:

```text
readings: 21,537
rows left empty by the incremental build: 21,310
rows filled by the incremental build: 227
rows left empty by a full refresh: 0
different dates after a full refresh: 63
```

The build succeeds, and the column is empty in 21,310 of 21,537 rows. Only the 227 readings in the file ending 30 December have a date. No error says so. Someone who asks which readings came in during December gets one night's worth, and no sign that the rest are missing.

The full refresh leaves 0 rows empty and changes no other column. That count is worth checking, but it shows only that the column is full, not that it's right. Suppose that we had written the newest file loaded at each build, instead of each reading's own. The refresh would have put 30 December on every row, and the count of empty rows would still have been zero. So look at the values as well. Here they are 63 different dates, and the rows dated 30 December are the same ones that the incremental build had filled.

This warehouse has no backfill. With one, the refresh needs the backfill's range, and the readings that only NOAA's full file supplied stay empty, because no change file has a row for them. Leave those out of the count.

**Working rule:** Ship a new column in an incremental model together with a full refresh of that model. Then check that no row is empty that should have a value, and that the values differ where they should. If a full refresh costs too much, fill the old rows with an update of your own, and make the same two checks.

## Move from dbt v1 to v2 {#move-from-dbt-v1-to-v2}

Some changes come with the tools. This book runs dbt v2, and many projects are still on v1. We didn't run v1, so everything in this section about the move comes from [dbt's upgrade guide](https://docs.getdbt.com/docs/dbt-versions/core-upgrade/upgrading-to-v2), and none of it is a result of ours.

You can move gradually. The guide says that v1 remains fully supported, and that v1 can read the manifest file that v2 writes. So the two can run side by side, and `state:modified` works between them. On v1.12 you can also try v2's parser before you move, with `--use-v2-parser`.

Most of the work is in what v2 no longer lets pass. Every deprecation warning has to be resolved first. v1 ignored a misspelled config, an unexpected YAML key or an invalid flag without a word, and v2 raises an error for each. The old flags `--models`, `--model` and `-m` are errors too, and `--select` takes their place. A macro, a generic test or a variable that doesn't exist now fails at the parse. In v1 the parse passed and the compile failed, so v2 reports the same mistake earlier. The guide names a helper, dbt-autofix, that makes many of the repairs.

Two changes are easier to miss, because nothing stops. v2 checks each model's SQL before it runs, and by default it reports what it finds as warnings, so someone has to read them. And `dbt freshness` checks models as well as sources, where `dbt source freshness` still checks sources only.

**Working rule:** Clear the deprecation warnings on v1, then parse with v2 on a branch. Before v2 takes over the nightly run, build one night with each version on copies of the same warehouse, and compare the lists as you would for an edit of your own.

## Match dbt's driver to your DuckDB file {#match-the-driver-to-the-file}

DuckDB can change under the pipeline too, and here there are two copies of it to keep in step. Our Python code loads the files through one. dbt builds the models through another, a driver that it downloads for itself unless it's told otherwise. Both open the same warehouse file.

Whether they can depends on the file. A **storage version** is the label of a database file's on-disk format, which is separate from the version of the program that wrote it. It sets the oldest release of the database engine that can open the file. DuckDB's [page on storage](https://duckdb.org/docs/2.0/internals/storage) says that from 2.0 a new file gets the 2.0.0 format by default, and that earlier releases can't read it. A file made by an earlier release [keeps its storage version](https://duckdb.org/docs/2.0/operations_manual/migration) when 2.0 writes to it.

We met this when we set the project up. Left to itself, dbt downloaded a driver from a DuckDB release older than 2.0, and that driver couldn't open the warehouse that our Python code had made. So the pipeline now writes a small file, the driver manifest, that points dbt to the DuckDB library already installed for Python. To check that it works, ask each side which DuckDB it is:

Example `which-duckdb-runs-dbt` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Asks DuckDB for its version from two sides: from this book's Python, and from inside dbt, where a model calls version().
The two should be equal. It then reads the storage version of the warehouse file, which sets the oldest DuckDB that can
open it."""
from lib import runtime

work = runtime.apply(runtime.scratch("which-duckdb-runs-dbt"))

from pathlib import Path  # noqa: E402

import duckdb  # noqa: E402

from lib import change as c, warehouse as w  # noqa: E402

c.switch_project(Path(work))
# A one-line model, built alone, so that the question runs inside dbt and through the driver that dbt loads.
(Path(work) / "project" / "models" / "version_probe.sql").write_text("select version() as duckdb_version\n")
ok, _, error = w.dbt(["build", "--select", "version_probe"])
assert ok, error
database = Path(work) / "warehouse.duckdb"
inside = c.read(database, "select duckdb_version from main.version_probe")[0][0]
storage = c.read(database, "select tags['storage_version'] from duckdb_databases() where database_name = 'warehouse'")[0][0]
print("DuckDB in this book's Python:", duckdb.__version__)
print("DuckDB inside dbt:", inside.removeprefix("v"))
print("storage version of the warehouse file:", storage)
assert inside == f"v{duckdb.__version__}"
```

Output:

```text
DuckDB in this book's Python: 2.0.1
DuckDB inside dbt: 2.0.1
storage version of the warehouse file: v2.0.0+
```

Both sides run 2.0.1, which the script asserts. The warehouse file's storage version is `v2.0.0+`, where the plus sign means that release or any later one.

Ask for the versions, and don't wait for an error. An older driver fails only when the file's format is newer than it can read. We had DuckDB 2.0.1 write a file for older releases, and a release older than 2.0 opened it without complaint. A pipeline in that position runs half its work on one engine and half on another, and nothing in its log says so.

Sometimes an older reader is the point, as when another team opens your file with a release that you don't control. Create the file for it with the `STORAGE_VERSION` option of `ATTACH`. The option applies when a file is created, so an existing file has to be copied into a new one.

**Working rule:** Point dbt at the DuckDB library that your own code uses, and assert that the two versions are equal in the nightly run. Before you share a file, find out the oldest release that will open it, and create the file with that storage version.

## What goes wrong with changes {#what-goes-wrong-with-changes}

In most of these cases the build finishes, so the last column is a check that someone has to run.

| The change | What happens | What finds it |
| --- | --- | --- |
| A variable gets another value | `state:modified` selects nothing | reading the diff |
| A shared macro is edited | every model that uses it is selected, and all that follows | the selection, and a comparison of builds |
| An incremental model is edited | the comparison shows no change | a full refresh of the edited copy |
| Two builds have different files or history | the difference looks like the edit's work | equal digests of the readings and the snapshot |
| A column is added to an incremental model | old rows stay empty | a count of empty rows, and of different values |
| dbt's driver is older than the file's format | the build fails to open the file | the error, or the version check before it |
| dbt's driver is older, and can read the file | two engines share the work | the version check |

## Decisions about changes {#decisions-about-changes}

- An edit's selection goes into its review, and an empty selection is a reason to read the diff.
- An edit that reaches a list is compared on a copy of the warehouse, so the files, the night and the history are the same.
- A person who answers for the list decides, with the tanks that move in front of them.
- An incremental model that gains a column, or changes its logic, is refreshed in full.
- A new version of a tool is a change like any other, and it's compared like one.

## Keep what outlasts the tools {#keep-what-outlasts-the-tools}

The first list in this book had faults that it gave no sign of. Four rows of [chapter 1's table](#name-each-fault) say "Can't yet tell", because a list that was wrong for one of those reasons looked like any other. Each of the four now shows somewhere, though none of them shows completely.

A day with no reading is counted beside its tank. The tanks to worry about are the ones that the list leaves out, and [someone can read those gauges first](#count-days-without-a-reading). A K-factor that changed [keeps its old value for the old days](#join-to-the-k-in-force), as long as the dealer dates the change. A change file that would remove too large a share of the readings [can be held before it loads](#limit-the-share-deleted), once the schedule reads the same list of held files, and a source that goes quiet [shows in the age of its newest file](#notice-when-no-file-comes). A wrong value in an ordinary file still gets past both. And an edit shows which tanks it moves, when the two builds differ in nothing else.

The tools under all this will change. Suppose that you inherit another pipeline next year, on a database and a scheduler that this book never mentions. You can still ask it four questions. What happens if tonight's load [runs twice](#one-transaction-per-file)? What does [one row of this table](#state-each-grain) stand for? When a key is rebuilt, does the build read [all of its rows](#rebuild-the-touched-keys), or only the newest? And when did anyone last compare the table with [the source's own copy](#reconcile-with-the-source)? If nobody can answer one of them, start there.

One thing no pipeline changes. On the night of 29 November the dealer's list was short. Built from the readings that had arrived, it called 104 tanks. The same night from the final readings, with the same K-factors, calls 136. Nothing had failed. The missing readings hadn't been sent, so no code could have said that night which tanks they would add, or how many. What the list could say was how many days it had no reading for. That is enough for someone in the office to pick up the phone, and ask a customer what the gauge says.
