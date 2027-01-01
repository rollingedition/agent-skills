---
title: "Data Pipelines"
chapter: "Keep the history that a rebuild loses"
chapter_id: keep-the-history
book: data-pipelines
edition: 2027.01.2
verified: 2027-01-01
edition_code: MFVH-ZXVN
canonical: https://rollingedition.com/data-pipelines/keep-the-history
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Keep the history that a rebuild loses,” chapter 7 of Data Pipelines, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines/keep-the-history. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Keep the history that a rebuild loses

By the end of this chapter you can say what the dealer had to go on for a past night's list, and which K-factor was in force on any day that its history covers. You'll keep the dealer's tanks as a dbt snapshot, rebuild a past night's refill list in a fresh database, and see which history no rebuild can bring back.

A customer asks the dealer about one night: on what you knew on 29 November, should T203 have been called? Today's tables say yes, and give 2026-11-19 as the day it was due. They can't answer for that night, for two reasons. `readings` matches NOAA's full file as NOAA has it today ([chapter 6](#retire-a-superseded-file)), so it holds readings that hadn't arrived by then. And the dealer's table holds one K-factor for each tank, today's, so the list burns the degree days from before 4 November at a rate that T203 has had only since that day. Take away both, and the answer is no.

The list that chapter 6's project builds for that night calls T203 too, because it uses today's K-factor for every day. That is our model's fault, not the dealer's, and this chapter puts it right.

A true answer needs two histories. One is what NOAA had sent by a given night. The change files already keep that: a rebuild loads every file that ends on or before the night. The other is what the dealer had on record, and the pipeline doesn't keep it yet, because each export shows the tanks only as they stand on the night it was taken. This chapter keeps that second history in a dbt snapshot, and then rebuilds from both.

## Snapshot the dealer's tanks {#snapshot-the-dealers-tanks}

The dealer's table is overwritten in place. When the dealer changes a tank's K-factor, the row takes the new value, and the old one is gone. Data warehouses have met this problem for a long time, and have a name for such a table. A **slowly changing dimension** is a table that describes things, such as customers or products, whose attributes change now and then. A change can overwrite the old value, which loses it, or add a dated row, which keeps it. Kimball Group calls the first of these [type 1](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-1/) and the second [type 2](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/). The dealer's table is type 1, and we build a type 2 table from it.

dbt has a tool for that. A **dbt snapshot** is a table in which dbt keeps each version of another table's rows that its runs have seen, with dates for when each version held. It preserves earlier values that the original overwrites. The dates come from a last-updated column or from the runs themselves. Each row carries the source's columns and four that dbt adds. Two of them matter here, `dbt_valid_from` and `dbt_valid_to`, because they give the version's validity interval.

A **validity interval** is the period over which one version of a record held, from the moment it took effect up to, but not including, the moment it was replaced. The current version's interval has no end yet. So a tank whose K-factor changed once has two rows with the same ID, and the day on which the first row ends is the second row's first day.

A dbt snapshot isn't the time travel that a table format offers. A table format's history is of what was written to the table. A dbt snapshot's history is of what the source said at each build, so it is only as complete as the builds that looked. The section [on what a snapshot never sees](#what-a-snapshot-never-sees) comes back to that limit.

One YAML file configures it, with the source, the key, and the column that dates each change:

```yaml
snapshots:
  - name: dealer_tanks_snapshot
    relation: source('raw', 'dealer_tanks')
    config:
      unique_key: tank_id
      strategy: timestamp
      updated_at: updated_on
```

Every build runs the snapshot as one of its steps, so each build looks at the dealer's export and records what it finds. Running the season's builds up to 29 November, the nights that [chapter 5](#build-only-what-changed) built, leaves a snapshot to read, and two tanks' versions show what it holds.

Example `snapshot-the-tanks` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Keep the dealer's tanks as a dbt snapshot over the season's builds, and print two tanks' versions. T203's K-factor changed
on 4 November, so it has two versions. T134 was removed on 20 November, so its first version closes that day. Each date
is the dealer's own updated_on, never the time of a build."""
from lib import runtime

work = runtime.apply(runtime.scratch("snapshot-the-tanks"))

from lib import history as h, nightly  # noqa: E402

kept = h.keep_history(work)
print("the snapshot's first build:", nightly.season_plan()[0])
print("versions held, 29 November:", h.snapshot_rows(kept))
(k1, from1, to1), (k2, from2, to2) = h.versions(kept, "T203")
print("T203, K-factor, first version:", k1)
print("T203, first version valid from:", from1)
print("T203, first version valid to:", to1)
print("T203, K-factor, second version:", k2)
print("T203, second version valid from:", from2)
assert to1 == from2                       # the closed version ends on the day the new one begins
(removed1, start1, end1), (removed2, start2, _) = h.read(kept, """select removed_on, cast(dbt_valid_from as date),
    cast(dbt_valid_to as date) from main.dealer_tanks_snapshot where tank_id = 'T134' order by dbt_valid_from""")
print("T134, first version valid from:", start1)
print("T134, first version valid to:", end1)
print("T134, removed on, second version:", removed2)
assert removed1 is None and start2 == end1
```

Output:

```text
the snapshot's first build: 2026-10-02
versions held, 29 November: 256
T203, K-factor, first version: 6.2
T203, first version valid from: 2026-10-01
T203, first version valid to: 2026-11-04
T203, K-factor, second version: 4.7
T203, second version valid from: 2026-11-04
T134, first version valid from: 2026-10-01
T134, first version valid to: 2026-11-20
T134, removed on, second version: 2026-11-20
```

A version's dates are the dealer's, not the build's. The first build ran on 2026-10-02, but T203's first version starts on 2026-10-01, the day the tank was filled, because dbt takes each version's start from the dealer's own `updated_on`.

T203's two versions meet with no gap and no overlap. The first has K-factor 6.2 and closes on 2026-11-04, and the second, with 4.7, starts that day. Since an interval leaves out its end, the first K-factor held through 3 November and the second applies from the 4th.

T134 was removed on 20 November. The dealer keeps a removed tank in the export with a `removed_on` date, so the removal is a change like any other: the first version closes on 2026-11-20, and a second starts with `removed_on` set. The tank is never missing from the export, so nothing has to infer a removal.

**Working rule:** Snapshot each source table whose rows change in place and whose earlier values a later question may need. Start on the first build you ever run, because a dbt snapshot holds no version that was replaced before its first run. Give it the source's own change date as `updated_at`, once you've checked that the date moves whenever a row changes.

## Date versions by the source's clock {#date-versions-by-the-source}

T203's versions carry the dealer's dates because of one line in the configuration, the strategy. dbt has two, and they differ in how they find a change. The **timestamp** strategy looks at the source's `updated_at` column, and records a change only when its date is later than the one that dbt stored. The **check** strategy compares the values in the columns that `check_cols` lists.

The dealer's export suits the first. `updated_on` holds the day of each tank's last change, so the 4 November change is dated 4 November, whichever build first sees it.

The timestamp strategy trusts that column completely, and that is its weakness. If someone changes a K-factor and the date stays where it was, moves back or is empty, dbt records nothing and reports no error. The list then goes on using the old K-factor. [dbt's snapshot page](https://docs.getdbt.com/docs/build/snapshots) says as much: when the timestamps are unchanged, dbt takes no action. Compare the snapshot's open versions with the export, column by column, and such a row shows up as a difference.

The check strategy finds that change, because it compares the values. By default, it dates a change with the run's own time, so the date says when a build noticed, not when the source changed, and it differs from one run to the next. Give check an `updated_at` as well, and it takes the date from that column while still finding changes by value. That is the setting for a source whose date column is there but can't be trusted to move.

Deletes need the same care. A hard delete is the removal of a row from a table outright, with no mark left in the table to say that it was there. A copy that reads only new or changed rows misses it; finding it takes a full comparison or the database's own log of changes. When that happens in the source, the snapshot's `hard_deletes` option says what dbt does. The default, `ignore`, leaves the last version open, so a tank that vanished would stay on the list. With `invalidate`, dbt closes that version at the run's own time. The dealer's export needs neither, because a removed tank stays in it with `removed_on` set, and the removal keeps the dealer's date.

**Working rule:** Use the timestamp strategy where the source reliably moves a date whenever a row changes. Where the date exists but doesn't always move, use check with `updated_at` set. Where there is no date at all, use check alone, list every column whose change matters in `check_cols`, and read its dates as the day a build noticed.

## Join each day to the K-factor in force {#join-to-the-k-in-force}

With dated versions in hand, the list can use them. It works out each tank's burn one day at a time, as the day's degree days divided by a K-factor. Take a day of 31 degree days. At T203's old K-factor of 6.2 it burns 5.0 gallons, and at 4.7 it burns 6.6. A day in October needs the first, and today's table offers only the second.

Pairing each day with the right version is an as-of join. An **as-of join** matches each row of one table to the most recent row of another at or before its time, usually within a shared key, such as each sale of a product to that product's price when it was made. Unlike an equality join, it doesn't need the times to match. DuckDB has one built in, the [ASOF join](https://duckdb.org/docs/2.0/sql/query_syntax/from).

This chapter's `refill_list.sql` gets the same pairing without that keyword, in SQL that is plainer to read. Each version becomes the days it covers, from its `dbt_valid_from` up to, not including, its `dbt_valid_to`, and those days are joined to the station-days. The first day is cut at the tank's fill day and the last at the night.

Two limits come with that. A day before a tank's first version gets no row, so its burn is left out without a word; the [rebuild below](#rebuild-a-past-list) shows what that costs. And the list is each tank's first refill of the season, as it has been since [chapter 1](#build-the-refill-pipeline): after a refill the count must start again from the new fill day, and this book doesn't build that.

Which K-factor should a day use? "Today's K" is the value in the dealer's table on the night, the same for every day. "The K in force" is the value that held on that day. We use the K in force, because the dealer's changes are changes in the house. A new boiler or an added room changes how many degree days a gallon lasts, and the days before the change burned at the old rate. If the old value had been a mistake, today's K would be right for every day, and using the old one for the earlier days would make the list wrong. The dealer's log has one mistake, a typo for T076 that was fixed the same day, and [it never reached the snapshot](#between-builds).

To see what the rule changes, build the list for 29 November by each rule, from the same files and the same export.

Example `k-factor-in-force` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · matplotlib 3.11.2 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Build the refill list for 29 November two ways, from the same files: with today's K-factor on every day, as chapter 6
did, and with the K-factor in force on each day, from the snapshot. A list stops counting on the day a tank is due, so the
lines to compare are the two "by the night" ones, which count every day that has a reading. The figure draws T203's."""
from lib import runtime

work = runtime.apply(runtime.scratch("k-factor-in-force"))

from pathlib import Path  # noqa: E402

import matplotlib.dates as mdates  # noqa: E402

from lib import history as h, nightly  # noqa: E402
from lib.figures import ACCENT, INK, MUTED, new_figure, save  # noqa: E402

kept = h.keep_history(work)
paths, lists = [], []
for chapter, history in ((6, None), (7, str(kept))):   # chapter 6's project has one K for each tank; 7 reads the snapshot
    folder = runtime.scratch(f"k-rule-{chapter}")
    ok, _, error = nightly.rebuild_night(h.NIGHT, folder, chapter, kept_db=history)
    assert ok, error
    paths.append(Path(folder) / "warehouse.duckdb")
    lists.append(h.refill_list(paths[-1]))
assert h.station_digest(paths[0]) == h.station_digest(paths[1])   # the same degree days, so K is the only difference
by_today, by_force = lists
today_calls, force_calls = ({tank for tank, (*_, called) in rows.items() if called} for rows in lists)
print("called with today's K, 29 November:", len(today_calls))
print("called with the K in force, 29 November:", len(force_calls))
print("called only with today's K:", " and ".join(sorted(today_calls - force_calls)))
moved = [tank for tank in today_calls & force_calls if by_today[tank][1] != by_force[tank][1]]
assert force_calls < today_calls and all(h.versions(kept, tank)[-1][1] == "2026-11-04" for tank in moved)
print("called on both, due earlier with the K in force:", sum(by_force[tank][1] < by_today[tank][1] for tank in moved))
print("called on both, due later with the K in force:", sum(by_force[tank][1] > by_today[tank][1] for tank in moved))
for tank in ("T232", "T203"):   # T203 last, because the figure draws it
    days, in_force_line, today_line = h.burn_lines(paths[0], kept, tank)
    print(f"{tank}, day it reaches 175 gallons, today's K:", by_today[tank][1])
    print(f"{tank}, gallons on that day, today's K:", f"{by_today[tank][0]:.1f}")
    print(f"{tank}, gallons by the night, today's K:", f"{today_line[-1]:.1f}")
    print(f"{tank}, gallons by the night, K in force:", f"{in_force_line[-1]:.1f}")
print("T203, last day with degree days:", days[-1])

fig, ax = new_figure(height=2.6)
ax.plot(days, today_line, color=INK, label="today's K-factor, every day")
ax.plot(days, in_force_line, color=ACCENT, label="the K-factor in force that day")
ax.axhline(175, color=MUTED, linestyle="--", label="175 gallons, the call")
ax.set(ylabel="gallons since 1 October", ylim=(0, None))
locator = mdates.AutoDateLocator(maxticks=6)
ax.xaxis.set(major_locator=locator, major_formatter=mdates.ConciseDateFormatter(locator))
ax.legend(frameon=False, loc="lower right")
save(fig, "burn-by-k-in-force")
```

Output:

```text
called with today's K, 29 November: 104
called with the K in force, 29 November: 102
called only with today's K: T203 and T232
called on both, due earlier with the K in force: 4
called on both, due later with the K in force: 1
T232, day it reaches 175 gallons, today's K: 2026-11-23
T232, gallons on that day, today's K: 176.1
T232, gallons by the night, today's K: 195.6
T232, gallons by the night, K in force: 171.7
T203, day it reaches 175 gallons, today's K: 2026-11-19
T203, gallons on that day, today's K: 176.9
T203, gallons by the night, today's K: 186.4
T203, gallons by the night, K in force: 159.3
T203, last day with degree days: 2026-11-22
figure: figures/burn-by-k-in-force.svg
```

Two tanks leave the list. With today's K, 104 tanks are called, and with the K in force 102; T203 and T232 are the difference. The run asserts that both builds have the same degree days for every station-day, so the K-factor is the only cause.

Today's K had burned the oil from before 4 November too fast. By that rule T203 reaches 175 gallons on 2026-11-19, at 176.9 gallons, and the list stops counting there. Counted on to the night, it would stand at 186.4, against 159.3 with the K in force.

T232 follows the same course: due on 2026-11-23 by today's K, and by the night 195.6 gallons against 171.7.

Figure 7.1 draws T203's burn day by day in both ways, with the 175-gallon line that calls a tank.

*Figure 7.1. T203's gallons burned since 1 October, by today's K-factor and by the K-factor in force.*

![With today's K-factor, T203's burn passes 175 gallons before the end of November, while with the K-factor in force it is still below the line on the last day with a reading](https://rollingedition.ai/books/data-pipelines/2027.01.2/figures/burn-by-k-in-force.svg)

The two lines part from 1 October, and today's K gives the upper one. From 4 November they climb by the same amount each day, since from then on both use the same K-factor, so the gap between them is all from the days before. Both lines stop on 2026-11-22, the last day for which the readings that had arrived give T203's station its degree days. On that day the lower line is still under 175 gallons. That is as far as the night's list could see, and it doesn't show that the tank wasn't due by the 29th.

The rule also moves tanks that both lists call. With the K in force, the due day comes earlier for 4 of them and later for 1. All of them had a K-factor change on 4 November. The earlier ones are the costly kind, because there today's K calls a tank late.

**Working rule:** Join each day to the value in force on that day wherever a change in the source records a change in the world. Use today's value for every day only when the earlier value was a mistake that the source has since corrected, and say so in the list's documentation.

## Rebuild the list as it stood {#rebuild-a-past-list}

The customer's question is about what was known on a night, so the list has to be built from that and nothing later. The files give NOAA's part: load each one that ends on or before the night. The [snapshot](#snapshot-the-dealers-tanks) gives the dealer's part, and it can't be rebuilt from the files, because they hold nothing about tanks. So the rebuild copies it from the warehouse that kept it.

Which versions to copy is where a rebuild goes wrong. Copy every version that began by the night, the closed ones included, and open again any that ended after it. The closed ones matter because the list counts from 1 October: T203's version that was open on 29 November starts on 4 November, and without the one before it, the days in October have no K-factor.

Build the past night in a fresh database, not in the warehouse you already have. `readings` is an incremental table, and an incremental table keeps the rows that it has already written ([chapter 5](#build-only-what-changed)). A build of 29 November in a warehouse that has taken in later files would still hold the readings from those files.

`nightly.rebuild_night` does all of this. It takes the night, a folder for the new database, the chapter whose project to use, and the warehouse that kept the history. The run below rebuilds 29 November, and then takes away or adds one thing at a time.

Example `the-list-as-of-nov-29` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Rebuild past nights in fresh databases, from the files that had arrived and the kept snapshot's versions. For 29
November the list calls neither T203 nor T232. A rebuilt 15 November shows what a later export does to a past night, and
the last two parts show 29 November without the history, and with the readings that came after it."""
from lib import runtime

work = runtime.apply(runtime.scratch("the-list-as-of-nov-29"))

from pathlib import Path  # noqa: E402

from lib import dealer, history as h, nightly, warehouse as w  # noqa: E402


def rebuild(name, night, chapter=7, history=True, **extra_vars):
    """Rebuild a night in a fresh database, with or without the kept history, and return the database's path."""
    folder = runtime.scratch(name)
    ok, _, error = nightly.rebuild_night(night, folder, chapter, str(kept) if history else None, extra_vars)
    assert ok, error
    return Path(folder) / "warehouse.duckdb"


kept = h.keep_history(work)
path = rebuild("rebuilt", h.NIGHT)
tanks = h.refill_list(path)
print("called, 29 November, rebuilt from the history:", sum(called for *_, called in tanks.values()), "of", len(tanks))
for tank in ("T203", "T232"):
    print(f"{tank}, gallons burned, 29 November:", f"{tanks[tank][0]:.1f}")
    assert not tanks[tank][2]

path = rebuild("mid-november", "2026-11-15")
before = h.refill_list(path)
with w.connect() as con:
    dealer.load_dealer(con, "2026-12-30")          # an export taken six weeks after the night
assert nightly.build("2026-11-15", exclude="dealer_tanks_snapshot")[0] and h.refill_list(path) == before
assert nightly.build("2026-11-15")[0]              # the same build with the snapshot step left in
after = h.refill_list(path)
print("tanks on the list, 15 November, snapshot step left out:", len(before))
print("tanks on the list, 15 November, snapshot step run on a later export:", len(after))
print("tanks that the later export took off:", ", ".join(sorted(before.keys() - after.keys())))

path = rebuild("no-history", h.NIGHT, history=False)   # the snapshot is built from the export alone
print("called, 29 November, with no history:", sum(called for *_, called in h.refill_list(path).values()))
print("T203, gallons burned, with no history:", f"{h.refill_list(path)['T203'][0]:.1f}")
print("T203, first version valid from, with no history:", h.versions(path, "T203")[0][1])

# Every file to 30 December, and a list that still stands for 29 November.
final = h.refill_list(rebuild("final", "2026-12-30", list_day=h.NIGHT))
print("T203, due day from the final readings, K in force:", final["T203"][1])
print("T232, due day from the final readings, K in force:", final["T232"][1])
today = h.refill_list(rebuild("today", "2026-12-30", chapter=6, history=False, list_day=h.NIGHT))
print("T203, due day from today's tables:", today["T203"][1])
```

Output:

```text
called, 29 November, rebuilt from the history: 102 of 237
T203, gallons burned, 29 November: 159.3
T232, gallons burned, 29 November: 171.7
tanks on the list, 15 November, snapshot step left out: 240
tanks on the list, 15 November, snapshot step run on a later export: 237
tanks that the later export took off: T108, T134, T214
called, 29 November, with no history: 97
T203, gallons burned, with no history: 74.7
T203, first version valid from, with no history: 2026-11-04
T203, due day from the final readings, K in force: 2026-11-25
T232, due day from the final readings, K in force: 2026-11-27
T203, due day from today's tables: 2026-11-19
```

The dealer can now answer the customer: no, not on what had arrived. The rebuilt list calls 102 of 237 tanks. T203 is on it at 159.3 gallons and T232 at 171.7, and neither is called.

That says what was known, not what was true. With the readings that came later, and the same K-factors in force, T203 was due on 2026-11-25 and T232 on 2026-11-27, both before the night. The list missed them for want of readings, as [chapter 6](#see-which-refills-moved) found for other tanks.

Losing the history does more harm. With no kept versions, the snapshot is built from the export alone, and T203's only version starts on 2026-11-04. Its burn falls to 74.7 gallons, and the list calls 97 tanks. The build succeeds, and nothing in it says that tanks are missing from the calls. Copying only the versions that were open on the night gives the same short list, for the same reason.

### Leave the snapshot step out {#leave-the-snapshot-step-out}

A rebuilt night needs nothing from the dealer's export. Everything that the list reads about a tank is in the copied versions, so `rebuild_night` leaves the snapshot step out of the build. It matters because the export you have is today's, and the step would write today's tanks into the past night's history.

The run shows it on an earlier night, 15 November, with the export of 30 December loaded. With the step left out, the list has 240 tanks. With the step left in, it has 237: T108, T134, T214 are gone. The dealer removed those three on 20 November, five days after the night, and on the 15th they were still its to fill.

### Know what the dates and the code leave out {#what-the-dates-and-code-leave-out}

The snapshot's dates say when a change took effect in the source, and nothing in it records when a build first saw the change. The two agree here, because the dealer dates each change on the day it's entered. If a change were entered on 10 November and dated the 4th, a rebuild of 5 November would use it, though nobody had known it that night. Where your source back-dates changes, also keep a copy of each night's export, which shows what each night had.

A past list depends on the code too. A rebuild runs the models that you have today, and today's model uses the K in force where the one before it didn't. To get the list as it was sent, check out the version of the project that built it.

**Working rule:** Rebuild a past night in a fresh database, from every file that ends on or before it and every snapshot version that began by it, with any that ended later opened again. Leave the snapshot step out. When the question is what was sent, not what was known, rebuild with that night's code as well.

## Know what a snapshot never sees {#what-a-snapshot-never-sees}

The [rebuild](#rebuild-a-past-list) is only as good as the versions it copies, and a dbt snapshot has three blind spots: the time between two builds, the time before its first run, and whatever was in a table that is lost.

### Between builds {#between-builds}

A dbt snapshot sees each tank at each build, and at no other time. If a row changes several times between two builds, the snapshot records only the state that the second one finds, whichever strategy it uses ([dbt's page](https://docs.getdbt.com/docs/build/snapshots)).

The dealer's log for T076 has such a case. On 20 November its K-factor was typed as 45.0, then corrected to 7.0 the same day. The nearest builds in our season are those of 12 and 25 November, so set the log beside what the snapshot holds.

Example `changes-between-snapshots` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Set the dealer's log for T076 beside its snapshot. The log has a K-factor typed as 45.0 and corrected to 7.0 the same
day, and no build ran between the two, so the snapshot never held 45.0. The last part runs a full refresh, which leaves
every version alone, and then drops the table. A check of each tank's first version finds what that lost."""
from lib import runtime

work = runtime.apply(runtime.scratch("changes-between-snapshots"))

from lib import dealer, history as h, nightly  # noqa: E402
from lib import warehouse as w  # noqa: E402

# Tanks whose oldest version starts after the day the tank was filled, so some of the burn has no K-factor.
LATE_STARTS = """select count(*) from (select min(dbt_valid_from) as first_start,
    arg_min(filled_on, dbt_valid_from) as filled_on from main.dealer_tanks_snapshot group by tank_id)
    where first_start > filled_on"""

kept = h.keep_history(work)
base = next(t for t in dealer.base_tanks() if t["tank_id"] == "T076")
print("T076, K-factor on 1 October, in the dealer's log:", base["k_factor"])
entries = [(day, value) for day, tank, kind, value in dealer.EVENT_LOG if tank == "T076"]
for n, (day, value) in enumerate(entries, start=1):
    print(f"T076, log entry {n}, {day}, K-factor:", value)
versions = h.versions(kept, "T076")
(k1, from1, to1), (k2, from2, _) = versions
print("snapshot, T076, first version K-factor:", k1)
print("snapshot, T076, first version valid to:", to1)
print("snapshot, T076, second version K-factor:", k2)

held = h.snapshot_rows(kept)
print("versions held, before the table was dropped:", held)
print("first versions that start after the fill day, before:", h.read(kept, LATE_STARTS)[0][0])
ok, _, error = nightly.build(h.NIGHT, full_refresh=True)
assert ok, error
assert h.snapshot_rows(kept) == held and h.versions(kept, "T076") == versions   # a full refresh changes nothing here

with w.connect() as con:
    con.execute("drop table main.dealer_tanks_snapshot")
ok, _, error = nightly.build(h.NIGHT)                    # the next build starts the snapshot again, from the export
assert ok, error
print("versions held, after the table was dropped and built again:", h.snapshot_rows(kept))
print("first versions that start after the fill day, after:", h.read(kept, LATE_STARTS)[0][0])
print("called, 29 November, after the table was dropped and built again:",
      sum(called for *_, called in h.refill_list(kept).values()))
```

Output:

```text
T076, K-factor on 1 October, in the dealer's log: 6.5
T076, log entry 1, 2026-11-20, K-factor: 45.0
T076, log entry 2, 2026-11-20, K-factor: 7.0
snapshot, T076, first version K-factor: 6.5
snapshot, T076, first version valid to: 2026-11-20
snapshot, T076, second version K-factor: 7.0
versions held, before the table was dropped: 256
first versions that start after the fill day, before: 0
versions held, after the table was dropped and built again: 240
first versions that start after the fill day, after: 16
called, 29 November, after the table was dropped and built again: 97
```

The log has 45.0 and then 7.0. The snapshot goes straight from 6.5 to 7.0, and the run asserts that 45.0 is in no version.

Here the gap did no harm, because the value it hid was a mistake. A true change that was reversed between two builds would vanish in the same way. If you need every change that the source ever made, keep the source's own log, where it has one.

### Before the first run {#before-the-first-run}

A dbt snapshot's first run records each row as it finds it, so any earlier version is already lost. Our season's first build ran on 2 October, before the dealer had changed anything, and nothing is missing. Had it run in December, T203's history would start on 4 November, and the days before that would have no K-factor.

You can't find this by comparing each first version's start with the source's change date. The timestamp strategy copies one from the other, so they always agree. Compare the start with something the snapshot didn't set: the day the tank was filled. A first version that starts later than that leaves part of the burn with no K-factor. Written as a data test, that check runs with every build. The [end of this section](#full-refresh-and-loss) runs it on a history that has lost its start.

### Full refresh and loss {#full-refresh-and-loss}

Every other table in this pipeline can be built again from the change files and the dealer's export. The snapshot can't. The export holds only today's row for each tank, so a rebuild from it could only lose versions. That is why a full refresh leaves a dbt snapshot alone: dbt documents that [snapshots ignore the flag](https://docs.getdbt.com/docs/build/snapshots). The run asserts that every version is still there after one.

Dropping the table, or losing the database file that holds it, is another matter. The run drops it and builds again. Of 256 versions, 240 come back, one for each tank in the export, the three removed ones included. Every closed version is gone, and the list for 29 November is the short one again, with 97 tanks called.

The build reports success, and the fill-day check is what fails. Before the drop, 0 tanks have a first version that starts after the day they were filled. Afterwards 16 do, and those are the tanks whose history was lost.

Only a record kept elsewhere can repair this: a backup of the database, the dealer's own dated log, or a copy of each night's export, replayed in order. The last is a common alternative to a dbt snapshot. It takes more storage, a full copy of the table each night, and in return the snapshot can be built again. For a table of a few hundred rows, we recommend keeping both.

**Working rule:** Until you keep a second record, treat the snapshot's table as the only copy of its history. Back it up before any change that drops or recreates the database, and run the fill-day check after one. If the check fails, restore the table; don't rebuild it from the newest export.

## What goes wrong with history {#what-goes-wrong-with-history}

Lost history is usually noticed when someone asks about an old night, which is too late to save it. Run the checks in the last column before anyone asks.

| What happens | What the build does | What finds it |
| --- | --- | --- |
| A change made and reversed between builds | records neither | the source's own log of changes |
| A value changes and its date doesn't | records nothing, under the timestamp strategy | open versions against the export, by column |
| The snapshot's first run comes after a change | starts at what it found; earlier version missing | first version's start against the fill day |
| The check strategy has no source date | dates each change with the run's time | version's start against the source's log |
| Table dropped, or database file lost | starts again with one version for each tank | fill-day check; version count vs last build |
| A past night rebuilt with later nights loaded | keeps the readings from later files | rebuild in a fresh database, by digest |
| Past night rebuilt with snapshot step on | writes a later export's tanks over the night's | the same rebuild with the step left out |

## Decisions about history {#decisions-about-history}

- The dealer's tanks are a dbt snapshot with the timestamp strategy on `updated_on`, and it runs in every build from the season's first.
- A day's burn uses the K-factor in force that day, because a K-factor changes when the house does.
- A past night is rebuilt in a fresh database, from the files that end on or before it and every version that began by it, with the snapshot step left out.
- The snapshot's table is backed up, because no rebuild can bring back what it held.

A dbt snapshot keeps what the source said when a build looked. It has nothing from before its first look, and so our history starts on the day the pipeline did.
