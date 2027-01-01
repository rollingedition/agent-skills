---
title: "Data Pipelines"
chapter: "Model readings into station-days and a refill list"
chapter_id: model-the-readings
book: data-pipelines
edition: 2027.01.1
verified: 2027-01-01
edition_code: QP46-NCR4
canonical: https://rollingedition.com/data-pipelines/model-the-readings
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Model readings into station-days and a refill list,” chapter 3 of Data Pipelines, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines/model-the-readings. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Model readings into station-days and a refill list

By the end of this chapter you can turn the loaded change rows into three tables, each with one job and one stated grain, and a refill list that keeps every tank on the books. You'll also see one place where two engines agree and are still wrong.

The problem is in the readings. The dealer's truck fills a tank once its burn reaches 175 gallons, and chapter 1's list said that T179 had burned 733.9 gallons, out of a tank that holds 275. Nobody pumped that oil. NOAA inserted some of its station's readings, withdrew them and inserted them again, and the list counted each insert. [Chapter 2](#keep-a-load-manifest) made each file load once, which doesn't help, because the repeats sit in different files. A tank whose cold days were counted twice looked nearly empty, so the truck went out early. Nothing in that run failed. The list had a number for every tank, and the numbers were built on rows that didn't say what they were.

So the question is which of a table's rows count. This chapter answers it for each table by saying what one of its rows stands for, and then by checking that each table keeps its rows the way it claims.

## Give each model one job {#give-each-model-one-job}

A **model**, in dbt, is a transformation, usually one SQL query, kept in its own file, whose result dbt usually stores as a table or a view. Other models can read that result by name, so one long calculation becomes a chain of short queries. dbt reads every model in the project, works out which ones read which, and builds them in that order, so a model never runs before the tables it reads.

The load fills the raw tables before dbt runs. A **source table** is a table that a data transformation project reads but doesn't build, because a load or another system fills it. dbt calls such a table a source; this book always says source table, because the source is still NOAA.

Chapter 1's three queries read the inserts, paired highs with lows and summed degree days, and none of them made each reading appear once. When the pairing multiplied a repeated row, nothing in the project said how many rows there should have been. This project has four models, and each one does one job:

- `stg_reading_changes` is a **staging model**. A staging model, in dbt, is a model that tidies one source table, by steps such as renaming columns and setting types, and leaves joins and sums to the models after it. Those models then all start from the same tidy rows. This one keeps every change row up to the night, and keeps each row's place in load order, since the load records it.
- `readings` keeps one row for each reading.
- `station_days` converts the units and works out degree days. A **station-day** is one station and one day that has a live reading, meaning a reading whose last change is not a withdrawal.
- `refill_list` keeps one row for each tank on the books, says how much each tank has burned, when it is due (`due_on`), and whether it is called.

When a number looks wrong, count one day's rows in each model in turn. The fault is in the first model whose count isn't what its first line promises, and [the day followed through the models](#state-each-grain) shows how that count goes.

Each file opens with a comment that says what the model holds and what one of its rows stands for, so the answer comes before the query.

Every model here is materialized as a `table`. A **materialization**, in dbt, is the choice of whether and how a model's result is kept in the database, such as a view or a table. It sets how much of the work is done at each build and how much at each read. A third form is a table that each build adds to. A view stores only the query and runs it at each read. A table stores the rows once for each build, as [dbt's materializations guide](https://docs.getdbt.com/docs/build/materializations) describes. The project's `dbt_project.yml` sets every model to `table`, so each run rebuilds each one in full, until chapter 5 changes that for `readings`. dbt's [staging guide](https://docs.getdbt.com/best-practices/how-we-structure/2-staging) says that staging models should typically be views. We recommend that in production, and tables for models that several others or a person read. This project makes all four tables, to keep one setting for the whole project. dbt has other forms that this book doesn't use.

The raw tables are the **source tables** defined above. [dbt's sources guide](https://docs.getdbt.com/docs/build/sources) says that a `source()` call names one of them and makes the model depend on it, and `sources.yml` here declares four. dbt's [staging guide](https://docs.getdbt.com/best-practices/how-we-structure/2-staging) says that only staging models read a source table, with one staging model for each. This project keeps that rule for the change rows. `refill_list` reads `raw.dealer_tanks` directly, since the dealer's table has nothing to tidy, and that is the one exception.

The dealer's tanks could have been a seed, a CSV file that `dbt seed` loads into the warehouse. [dbt's seeds guide](https://docs.getdbt.com/docs/build/seeds) says seeds are not for raw exports, and this project's dealer export can change on any night, so the pipeline loads it into the warehouse each night as a source table instead.

A **dependency graph** is a map of which parts of a project read the results of which others. From it, a tool can build each part after everything that the part reads, and can find all that a change affects. In dbt's graph, each model and each source table is a node. Each `ref()` adds an arrow to it, as [dbt's `ref` reference](https://docs.getdbt.com/reference/dbt-jinja-functions/ref) describes, and each `source()` adds one as [dbt's sources guide](https://docs.getdbt.com/docs/build/sources) describes. Figure 3.1 draws this project's graph, read from the manifest that dbt writes when it parses the project, before any data is loaded. It has 8 nodes and 5 arrows.

*Figure 3.1. The project's dependency graph, read from dbt's manifest.*

![One chain runs from the change rows through staging, readings and station-days to the refill list, which also reads the dealer's tanks](https://rollingedition.ai/books/data-pipelines/2027.01.1/figures/dependency-graph.svg)

Follow the top row from left to right: the change rows become staged rows, readings, station-days and the refill list. The dealer's tanks join only at the end. So a fault in `station_days` can reach the list but not `readings`, and that tells you where to look. The two dashed boxes, `raw.full_file` and `raw.load_manifest`, are source tables that no model in this chapter reads.

Example `draw-the-dependency-graph` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · matplotlib 3.11.2 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Draw the chapter's dependency graph from dbt's manifest, the file dbt writes when it reads the project: each box is a
source table or a model, and each arrow runs from what a node reads to the node that reads it. The printed lines are the
ones the prose says about the figure."""
from lib import runtime

work = runtime.apply(runtime.scratch("draw-the-dependency-graph"))

import json  # noqa: E402

from lib import graph, project, warehouse as w  # noqa: E402
from lib.figures import save  # noqa: E402

w.setup(work, project.make_project(work, 3))
ok, _, error = w.dbt(["parse"])   # reads the project and writes the manifest; no data is loaded
assert ok, error
manifest = json.loads((work / "target" / "manifest.json").read_text())

names = {uid: n["name"] for uid, n in manifest["nodes"].items() if n["resource_type"] == "model"}
names.update({uid: f"{s['source_name']}.{s['name']}" for uid, s in manifest["sources"].items()})
parents = {uid: sorted(p for p in manifest["parent_map"].get(uid, []) if p in names) for uid in names}

depth = {}   # a source sits at 0; a model one step past the deepest node it reads
def level(uid):
    if uid not in depth:
        depth[uid] = 1 + max((level(p) for p in parents[uid]), default=-1)
    return depth[uid]
[level(uid) for uid in names]

print("nodes:", len(names))
print("arrows:", sum(len(p) for p in parents.values()))
for uid in sorted(names, key=names.get):
    if parents[uid]:
        print(f"{names[uid]} reads: {', '.join(sorted(names[p] for p in parents[uid]))}")

save(graph.draw(names, parents, depth), "dependency-graph")
```

Output:

```text
nodes: 8
arrows: 5
readings reads: stg_reading_changes
refill_list reads: raw.dealer_tanks, station_days
station_days reads: readings
stg_reading_changes reads: raw.reading_changes
figure: figures/dependency-graph.svg
```

**Working rule:** Give each model one job, and write its grain on the first line of its file. A model that has to state two grains is two models.

## State the grain of each model {#state-each-grain}

Each model's file opens by stating its table's **grain**. The grain of a table is what one of its rows stands for, such as one order, or one customer on one day. It says which columns together identify a row, so a repeat can be recognized as a fault. Settle it before you write the query, because the query's joins and sums inherit whatever the answer turns out to be.

A reading has a station, a day and an element, where the element is `TMAX` for the high or `TMIN` for the low. If the table has one row for each reading, every reading appears once. The Kimball Group's guidance on fact tables, in [its note on declaring the grain](https://www.kimballgroup.com/2003/03/declaring-the-grain/), says the same thing: saying exactly what a record stands for comes first, because leaving that out is the most frequent design error, and the declaration is a contract that every column has to keep.

Take one day to see what a repeated row does. T179 is the tank at the top of chapter 1's list, and its station's day was 4 October. By 29 November NOAA had inserted that day's high 4 times and withdrawn it 3 times, always at the same value, and had done the same to the low: 14 change rows in all.

The rough list joined every inserted high to every inserted low, so its table held 16 rows for the day, and the tank burned that day's oil that many times over.

Here the same rows become 2 readings, then 1 station-day. T179 goes from 733.9 gallons, which its 275-gallon tank can't hold, to 106.7, and is no longer called. Every step down is a change of grain, and each one happens in a model whose first line says so.

Example `follow-one-day` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Follow one day of tank T179's station, 4 October 2026, from its change rows to the refill list built for 29 November.
The point rests on the change rows, readings and station-days lines: many rows go in, and one station-day comes out."""
from lib import runtime

work = runtime.apply(runtime.scratch("follow-one-day"))

from lib import nightly, project, rough, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
DAY = "where station = 'USW00004743' and day = date '2026-10-04'"   # T179's station

def one(con, sql):
    return con.sql(sql).fetchall()[0]

rough_con, _ = rough.build(runtime.scratch("rough-list"), NIGHT)
pairs, = one(rough_con, f"select count(*) from main.rough_station_days {DAY}")
rough_gallons, = one(rough_con, "select gallons_burned from main.rough_refill_list where tank_id = 'T179'")
rough_con.close()

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, _, error = nightly.build(NIGHT)
assert ok, error
con = w.connect()

for kind, rows in con.sql(f"""select kind, count(*) from main.stg_reading_changes {DAY} and element = 'TMAX'
        group by kind order by kind""").fetchall():
    print(f"change rows for the high, {kind}: {rows}")
print("change rows, high and low:", *one(con, f"select count(*) from main.stg_reading_changes {DAY}"))
print("readings:", *one(con, f"select count(*) from main.readings {DAY}"))
print("station-days:", *one(con, f"select count(*) from main.station_days {DAY}"))
print("station-day rows in the rough list's table:", pairs)
high, low, hdd = one(con, f"select high_f, low_f, hdd65 from main.station_days {DAY}")
print(f"high in F: {high:.2f}")
print(f"low in F: {low:.2f}")
print(f"degree days: {hdd:.2f}")
gallons, = one(con, "select gallons_burned from main.refill_list where tank_id = 'T179'")
print(f"T179's gallons on the rough list: {rough_gallons:.1f}")
print(f"T179's gallons on this list: {gallons:.1f}")

# A key whose last row is a delete also has an older row, which would stand again if deletes were dropped before ranking.
withdrawn, returning = one(con, """select count(*), count(*) filter (where exists (from main.stg_reading_changes c
    where c.kind <> 'delete' and (c.station, c.day, c.element) = (r.station, r.day, r.element)))
    from main.readings r where is_deleted""")
assert returning == withdrawn
print("withdrawn readings that dropping the deletes would bring back:", returning)
```

Output:

```text
change rows for the high, delete: 3
change rows for the high, insert: 4
change rows, high and low: 14
readings: 2
station-days: 1
station-day rows in the rough list's table: 16
high in F: 64.04
low in F: 44.96
degree days: 10.50
T179's gallons on the rough list: 733.9
T179's gallons on this list: 106.7
withdrawn readings that dropping the deletes would bring back: 200
```

NOAA's change files hold change rows, not readings. Each row is an insert, an update or a delete for one station, day and element. Chapter 2 set the order of the files, by end date. Within a file, this model takes rows in the order they sit. For `readings`, the grain is one row for each station, day and element, so for each key, the last change row in load order gives the reading. A delete is a row like any other. When a delete is the last row for its key, the key stays in `readings`, marked `is_deleted`, with no value.

It's tempting to throw the deletes away first, since a deleted reading has no value to use. Do that and the last row left for the key is the old insert, so a reading that NOAA withdrew comes back. That would happen to all 200 readings that are withdrawn on 29 November. The model keeps the deletes, and `models/marts/readings.sql` numbers each key's change rows from the newest, then keeps the one numbered 1:

```sql
row_number() over (partition by station, day, element
                   order by file_end desc, row_no desc) as last_row
```

The key stays, marked `is_deleted`, because a missing row could mean that NOAA never sent the reading or that it withdrew it, and the mark tells the two apart.

That is the rule chapter 1's list left out. It read inserts and ignored updates and deletes, so an update's new value never reached the list. Chapter 1 counted those updates as its own fault, and this table applies them. Chapter 6 checks the rule against NOAA's full file.

Example `run-the-models` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Build the chapter's four models for the night of 29 November 2026 and print the rows of the three after staging. Each
grain is checked by an assert, so a key that appears twice in a model fails the run. The rough list from chapter 1 is built
in its own folder, to compare the tanks it calls with the tanks this list calls."""
from lib import runtime

work = runtime.apply(runtime.scratch("run-the-models"))

from lib import nightly, project, rough, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"

rough_con, _ = rough.build(runtime.scratch("rough-list"), NIGHT)
rough_called = {tank for (tank,) in rough_con.sql("select tank_id from main.rough_refill_list where is_called").fetchall()}
rough_con.close()

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

def count(sql):
    return con.sql(sql).fetchall()[0][0]

for node, status in nodes.items():
    print(f"{node}: {status}")
readings = count("select count(*) from main.readings")
print(f"readings rows: {readings:,}")
print("readings deleted:", count("select count(*) from main.readings where is_deleted"))
assert count("select count(*) from (select station, day, element from main.readings group by all having count(*) > 1)") == 0
station_days = count("select count(*) from main.station_days")
print(f"station_days rows: {station_days:,}")
assert count("select count(*) from (select station, day from main.station_days group by all having count(*) > 1)") == 0
tanks = count("select count(*) from main.refill_list")
print(f"refill_list rows: {tanks:,}")
assert count("select count(distinct tank_id) from main.refill_list") == tanks
ours = {tank for (tank,) in con.sql("select tank_id from main.refill_list where is_called").fetchall()}
print("called, this list:", len(ours))
print("called by the rough list only:", len(rough_called - ours))
print("called by this list only:", len(ours - rough_called))
assert not ours - rough_called   # no tank joins the list
```

Output:

```text
model.data_pipelines.readings: success
model.data_pipelines.refill_list: success
model.data_pipelines.station_days: success
model.data_pipelines.stg_reading_changes: success
readings rows: 13,784
readings deleted: 200
station_days rows: 6,803
refill_list rows: 237
called, this list: 104
called by the rough list only: 39
called by this list only: 0
```

Each model holds one row for each key of its grain, and the example asserts it for the three tables after staging. On 29 November, `readings` holds 13,784 rows, of which 200 are withdrawn. `station_days` holds 6,803 station-days, and `refill_list` holds 237 tanks, one row each.

The grain also changes the answer. This list calls 104 tanks. The rough list from chapter 1 called 39 tanks that this list doesn't, and this list calls none that the rough list missed. Those are stops that the readings in hand didn't justify. In nearly every case the cause is the one that T179 shows, a repeated day multiplied in the join. T082 is the exception: the rough list counted 19 November for it, a day that NOAA had sent and then withdrawn. Some of those tanks will be due once later readings arrive, which chapter 6 covers.

To try this yourself, add `models/marts/days_per_station.sql` to the project. It reads `ref('station_days')` and counts the station-days in each station, so its grain is one row for each station. Run `run-the-models`, and it lists the model as built. Then ask a question worth answering: does every station that serves a tank have a row? It doesn't. `USC00272174` has no row, because a table grouped from station-days can't have a row for a station that sent none. Two tanks use that station, and [the join](#join-without-losing-a-tank) has to keep them. Delete the file afterwards, because later chapters build on this folder.

**Working rule:** State a model's grain before you write it, and check it after every build: count the rows, count the distinct keys, and fail the build when the two differ. If the key isn't unique, fix the model that first repeats it, never the total at the end.

## Convert units in one place {#convert-units-in-one-place}

A day's degree days measure how far its temperature falls below a base. This book uses a base of 65 °F. A day's degree days are 65 minus the mean of its high and low, or zero when that mean is above 65. A cold day burns more heating fuel than a mild one, so the burn follows degree days, and a warm day adds nothing to it.

NOAA gives each temperature in tenths of a degree Celsius, so `178` means 17.8 °C. The model keeps NOAA's units in `readings` and converts once, in `station_days`, to degrees Fahrenheit, the unit the dealer works in. Each column says its unit in its name: `high_tenths_c`, `high_f`, and `hdd65` for the degree days. Three expressions from `station_days.sql` do the conversion and the degree days:

```sql
high_tenths_c / 10.0 * 9 / 5 + 32 as high_f,
low_tenths_c / 10.0 * 9 / 5 + 32 as low_f,
greatest(0, 65 - (high_f + low_f) / 2) as hdd65
```

The first two convert the high and the low from tenths of a degree Celsius to degrees Fahrenheit: divide by ten, multiply by nine, divide by five, and add 32. The third takes 65 minus their mean, and keeps the larger of that and zero.

Take 4 October at T179's station. Its high is `178` and its low is `72`, which are 17.8 °C and 7.2 °C, or 64.04 °F and 44.96 °F. Their mean is 54.5 °F, so the day has 10.50 degree days, and at T179's K-factor of 5.6 it burns about 1.9 gallons.

Why do the conversion in one place? Suppose that a second model converted for itself and forgot to divide the high by ten. The high would be 352.4 °F, the mean far above 65, and `greatest` would turn the day into 0 degree days. Nothing would fail. The day would look warm, and the tank would be called late. With one conversion, there is one line to get right and one line to test.

NOAA also sets a quality flag on some values. A flag means that a value failed one of NOAA's checks, which doesn't prove the value wrong. We leave a flagged value out of the degree days, as our judgement, because a wrong temperature would enter the burn looking like any other, while a missing one can be counted. The price is that some good values go unused. `readings` keeps each value and its flag, so changing this decision means changing one line of `station_days`. What the formula does when one of the two values is missing is the subject of [the last section](#write-one-step-in-polars), and of chapter 4.

Example `degree-days-by-station` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Work out the degree days of one station for 1 to 7 October 2026 twice: from the change files by hand, and from
station_days in the model. The two columns agree on every day, which the assert checks."""
from lib import runtime

work = runtime.apply(runtime.scratch("degree-days-by-station"))

import csv  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from lib import files, nightly, project, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
STATION = "USC00170409"
FIRST, LAST = date(2026, 10, 1), date(2026, 10, 7)

# By hand: each change row replaces the one before it for its station, day and element, and a delete leaves no value.
# Files apply by end date and rows by their order in the file, so the last row read is the one that stands.
latest = {}
for f in files.change_files():
    if f["end"] > NIGHT:
        continue
    with open(f["path"], newline="") as fh:
        for row in csv.DictReader(fh):
            if row["id"] != STATION:
                continue
            day = date.fromisoformat(f"{row['date'][:4]}-{row['date'][4:6]}-{row['date'][6:]}")
            latest[(day, row["element"])] = None if row["kind"] == "delete" else int(row["value"])
# No reading of this week has a quality flag, so the hand calculation doesn't look for one.
by_hand = {}
for day in (FIRST + timedelta(days=i) for i in range(7)):
    high = latest[(day, "TMAX")] / 10 * 9 / 5 + 32      # tenths of a degree Celsius to degrees Fahrenheit
    low = latest[(day, "TMIN")] / 10 * 9 / 5 + 32
    by_hand[day] = max(0, 65 - (high + low) / 2)        # degree days against a 65 F base

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

model = {day: hdd for day, hdd in con.execute(
    "select day, hdd65 from main.station_days where station = ? and day between ? and ? order by day",
    [STATION, FIRST, LAST]).fetchall()}
for day in sorted(by_hand):
    print(f"{day.isoformat()}, degree days by hand: {by_hand[day]:.2f}, from the model: {model[day]:.2f}")
    assert abs(by_hand[day] - model[day]) < 1e-9
print("days in the model:", len(model))
print("degree days, 1 to 7 October, by hand:", f"{sum(by_hand.values()):.2f}")
```

Output:

```text
2026-10-01, degree days by hand: 4.47, from the model: 4.47
2026-10-02, degree days by hand: 1.50, from the model: 1.50
2026-10-03, degree days by hand: 4.47, from the model: 4.47
2026-10-04, degree days by hand: 14.55, from the model: 14.55
2026-10-05, degree days by hand: 15.99, from the model: 15.99
2026-10-06, degree days by hand: 14.01, from the model: 14.01
2026-10-07, degree days by hand: 21.48, from the model: 21.48
days in the model: 7
degree days, 1 to 7 October, by hand: 76.47
```

The model and a calculation straight from NOAA's files agree on every day of the week, and the example asserts that. Over 1 to 7 October, station `USC00170409` comes to 76.47 degree days, across 7 station-days.

## Join without losing a tank {#join-without-losing-a-tank}

The list has to keep every tank on the books, including one whose station has gone quiet.

`refill_list` needs each tank's burn, which the list adds up day by day from the tank's fill day: the station's degree days divided by the tank's K-factor, which is the number of degree days that burn one gallon. [Chapter 1](#turn-readings-into-a-list) built the list from that sum. The list stops on the first day the total reaches 175 gallons, because that's the day the truck was due, and records it as `due_on`. A tank that hasn't reached 175 gallons is counted to the night, and its `due_on` is empty. The model rounds the total to six places first, so that a difference in the last digits of a sum can't change whether a tank is called.

To get the degree days, the list joins each tank to the station-days for its station and its days. An inner join keeps a tank only when it finds at least one match. A left join keeps every tank on the books, and a day with no match adds nothing. `refill_list` uses the left join.

The left join rests on one rule, which the list states in its file. A day with no station-day adds no burn, so a gap can make a tank late and never early. A gap means less burn gets counted, and the tank reaches 175 gallons on a later day. The pipeline doesn't guess the missing day's degree days, because the guess would be a number nobody measured. A day with only a high or only a low does have a station-day, but this chapter's formula gives it 0 degree days, so it adds no burn either. That errs late too, and it is harder to see: `days_without_reading` counts a day with no station-day, and doesn't count this one. [The last section](#write-one-step-in-polars) shows why, and chapter 4 fixes it.

Example `keep-every-tank` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Count the tanks on the night of 29 November 2026 two ways: with an inner join to station_days, which keeps only the
tanks that have a station-day to join, and with the left join refill_list uses, which keeps every tank on the books.
The two tanks the inner join drops are the two a list built that way would lose without a sign. T240's line shows the
same gap on a tank that is not called."""
from lib import runtime

work = runtime.apply(runtime.scratch("keep-every-tank"))

from lib import nightly, project, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

def tanks(sql):
    return {tank for (tank,) in con.sql(sql).fetchall()}

on_books = tanks("select tank_id from raw.dealer_tanks where removed_on is null")
inner = tanks(f"""select distinct t.tank_id from raw.dealer_tanks t
    join main.station_days s on s.station = t.station and s.day between t.filled_on and date '{NIGHT}'
    where t.removed_on is null""")
listed = tanks("select tank_id from main.refill_list")
print("tanks on the books:", len(on_books))
print("tanks with a station-day, inner join:", len(inner))
print("tanks on the list, left join:", len(listed))
print("on the books but not in the inner join:", ", ".join(sorted(on_books - inner)))
assert listed == on_books
days, without, gallons, called = con.sql("""select days_counted, days_without_reading, gallons_burned, is_called
    from main.refill_list where tank_id = 'T065'""").fetchall()[0]
print(f"T065, days counted: {days}")
print(f"T065, days without a reading: {without}")
print(f"T065, gallons burned: {gallons:.1f}")
assert without == days and not called   # no reading on any of its days, so no burn, and no call
# T240 is the tank nearest the call point among those not called.
tank, days, without, gallons = con.sql("""select tank_id, days_counted, days_without_reading, gallons_burned
    from main.refill_list where not is_called order by gallons_burned desc limit 1""").fetchall()[0]
assert tank == "T240"
print(f"T240, days counted: {days}")
print(f"T240, days without a reading: {without}")
print(f"T240, gallons burned: {gallons:.1f}")
```

Output:

```text
tanks on the books: 237
tanks with a station-day, inner join: 235
tanks on the list, left join: 237
on the books but not in the inner join: T065, T066
T065, days counted: 60
T065, days without a reading: 60
T065, gallons burned: 0.0
T240, days counted: 60
T240, days without a reading: 8
T240, gallons burned: 174.6
```

An inner join would lose two customers. The example joins the tanks both ways on 29 November. The inner join keeps 235 of the 237 tanks on the books. The two it drops are T065 and T066, which both use station `USC00272174`, a station with no reading from 1 October on. The left join keeps all of them, so the list carries 237 tanks. T065 counts 60 days, and none of them has a reading, so it burns nothing and is not called. That is the rule at work: the tank is not called early, but it has no burn to show either.

T240 is the case to worry about. It isn't called, at 174.6 gallons, less than half a gallon short of the call point, and 8 of its 60 days have no reading. Any cold day among those eight would have called it. We still leave the gap empty, because a guess stored as burn looks like a measurement, whereas `days_without_reading` puts the doubt on the list beside the gallons, where the dealer can act on it.

In production the inner join is a common edit to make by mistake. The run still succeeds, and a list two tanks shorter looks like any other list. It does something quieter to the tanks that stay. An inner join keeps only the days that have a station-day, so `days_without_reading` is 0 for every one of them, and T240's 8 missing days vanish from the list. Counting the rows doesn't catch that. The check that the list has a row for every tank on the books, which the example makes, is what catches the dropped tanks.

**Working rule:** Start a join from the table whose rows must all survive, make it a left join, and check that the result has a row for each of them. Use an inner join when a row with no match really doesn't belong in the answer.

## Write one step in Polars {#write-one-step-in-polars}

Every call rests on `station_days`, so it is worth computing a second way. Polars is a library that runs column arithmetic in Python, on tables held in memory. This chapter's models stay in SQL, because dbt builds them in the warehouse, where the data already is. We recommend Python for a step when a library that the warehouse lacks does the work, or when a second implementation is needed to check a warehouse result by a different route. This section does the second: it computes the degree days of every station-day again in Polars, and compares the two.

The Polars version groups the readings by station and day, converts the two temperatures, and then takes `pl.max_horizontal(0, ...)` in place of `greatest(0, ...)`. It is the same formula, with no guard for a missing value.

Example `same-step-in-polars` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.1:

```python
"""Compute the degree days of every station-day a second way, in Polars, from the readings table, and compare them with
station_days from dbt. Both use the same formula, which leaves a missing value unguarded: this example shows that the
two engines agree, and that agreement does not make the formula right."""
from lib import runtime

work = runtime.apply(runtime.scratch("same-step-in-polars"))

import polars as pl  # noqa: E402

from lib import nightly, project, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

print("greatest(0, NULL) in DuckDB:", con.sql("select greatest(0, NULL)").fetchall()[0][0])
print("max_horizontal(0, null) in Polars:", int(pl.select(pl.max_horizontal(pl.lit(0), pl.lit(None, pl.Float64))).item()))

readings = con.sql("select station, day, element, value_tenths_c, qflag from main.readings where not is_deleted").pl()
# A flagged value counts as missing, as in station_days. The grid holds every station and day with a live reading.
live = readings.with_columns(value=pl.when(pl.col("qflag").is_null()).then(pl.col("value_tenths_c")))
days = (live.group_by("station", "day")
        .agg(high=pl.col("value").filter(pl.col("element") == "TMAX").max(),
             low=pl.col("value").filter(pl.col("element") == "TMIN").max())
        .with_columns(high_f=pl.col("high") / 10 * 9 / 5 + 32, low_f=pl.col("low") / 10 * 9 / 5 + 32)
        # same formula as station_days: with a missing high or low, the sum is null, and max_horizontal reads that as 0
        .with_columns(hdd65=pl.max_horizontal(pl.lit(0), 65 - (pl.col("high_f") + pl.col("low_f")) / 2)))
dbt = con.sql("select station, day, hdd65 as hdd65_dbt from main.station_days").pl()
both = days.join(dbt, on=["station", "day"], how="full", coalesce=True)
print(f"station-days in Polars: {days.height:,}")
print(f"station-days in station_days: {dbt.height:,}")
# A station-day that only one engine has is null on the other side, and fill_null counts it as a disagreement.
disagree = both.filter(~((pl.col("hdd65") - pl.col("hdd65_dbt")).abs() < 1e-9).fill_null(False)).height
print("disagreements:", disagree)
assert disagree == 0
missing = days.filter(pl.col("high").is_null() | pl.col("low").is_null())
print("station-days missing a high or a low:", missing.height)
zero_in_both = missing.join(dbt, on=["station", "day"]).filter((pl.col("hdd65") == 0) & (pl.col("hdd65_dbt") == 0))
assert zero_in_both.height == missing.height   # both engines give every one of them 0
# NOAA sent the other value on these days, and station_days leaves it out because it has a quality flag.
flagged = readings.filter(pl.col("qflag").is_not_null()).select("station", "day").unique()
print("of those, NOAA sent the other value with a flag:",
      missing.join(flagged, on=["station", "day"], how="semi").height)
```

Output:

```text
greatest(0, NULL) in DuckDB: 0
max_horizontal(0, null) in Polars: 0
station-days in Polars: 6,803
station-days in station_days: 6,803
disagreements: 0
station-days missing a high or a low: 48
of those, NOAA sent the other value with a flag: 26
```

The two engines agree on all 6,803 station-days. That covers the pairing, the conversion and the formula. Polars starts from the same `readings` table, so it would catch a slip in either version, such as a forgotten division by ten. It can't see a fault in `readings`, or one written into the formula that both share.

A missing value is the harder case. 0 is a measurement: it says that the day needed no heat. A missing low says that nobody knows. Yet DuckDB gives `greatest(0, NULL)` the value 0, and Polars gives `max_horizontal` with a null the value 0. Whether other engines treat that NULL the same way is chapter 4's question. That is how both engines come to give 0 degree days to the 48 station-days that lack a high or a low, 26 of them because the other value is flagged.

Agreement isn't correctness. Agreement between two engines shows that they compute the same thing, not the right thing, and chapter 4 finds the days where both are wrong.
