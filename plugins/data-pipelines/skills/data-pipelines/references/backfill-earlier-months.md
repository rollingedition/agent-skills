---
title: "Data Pipelines"
chapter: "Backfill the months before the pipeline began"
chapter_id: backfill-earlier-months
book: data-pipelines
edition: 2027.01.2
verified: 2027-01-01
edition_code: MFVH-ZXVN
canonical: https://rollingedition.com/data-pipelines/backfill-earlier-months
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Backfill the months before the pipeline began,” chapter 8 of Data Pipelines, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines/backfill-earlier-months. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Backfill the months before the pipeline began

By the end of this chapter you can add a range of old days to a pipeline that began later, or rebuild one month, and show that no other day moved. The dealer matched each tank to a station that had reported on every day from July to September, yet the refill pipeline has never loaded those months.

Nothing dated before 1 October reaches its tables, because the book's copy of NOAA's change files keeps no older reading. So the pipeline can show how each station has done since October, and can't show how it did before. Nobody can check whether a good summer meant a good autumn. NOAA's full file holds July to September for the same stations. The work is to load those days without moving the ones already there, and to prove that they didn't move.

## Take old readings from the full file {#take-old-readings-from-the-full-file}

The pipeline has two sources, and only one of them can supply a summer. A change file lists what NOAA added, changed or withdrew between the two dates in its name. Those dates say when NOAA made the changes, not which days the readings are for, so NOAA's own change files do carry corrections to summer days. The book's copy leaves them out. The complete files wouldn't give us the summer either: a July reading that nobody has touched since 1 October isn't in them.

NOAA's full file has every reading for these stations from July on, each as it stood when the file was made. It has no history, and for old days that is enough.

A backfill is the work of running a data pipeline over past dates, in one run or several, to fill in dates it never processed or rebuild results that have to change. Ordinary scheduled runs usually handle only new or recent data. Ours takes its dates from two variables, `backfill_from` and `backfill_to`, and both days are included. Each reading in the range is rebuilt: from its change rows when it has any, and from the full file when it has none.

Without a backfill, nothing complains. The pipeline has no wrong row and no failed run. Its counts start on 1 October as if the weather did, and the dealer's question goes unasked.

Not everything can be filled in this way. The readings can, because a file still holds them. The dealer's record of its tanks can't, because no file says what the dealer had on a day in July. That is the limit [chapter 7](#what-a-snapshot-never-sees) found for a dbt snapshot.

## Run one code path for a night and a backfill {#one-code-path-for-both}

The range could be loaded by a script of its own, and that script would drift. Someone mends the nightly model and forgets the script, and the summer's rows then follow an older rule than the autumn's. So a backfill here is the nightly run with two variables more. `nightly.run_night` loads the files due by the night and builds every model, as it always does, and the range only adds to the keys that the readings model rebuilds.

Take two readings of station `USC00170409`, its highs on 5 July and 5 November. No change row in our copy holds the first, so its value comes from the full file. A change row holds the second, so its last change row gives the value, and the full file isn't used for it. One rule covers both.

Which keys does a range have to rebuild? Every key in its days, wherever it is held. If the model took them from the full file alone, it would pass over a withdrawn reading that a bad load had marked live again, because the full file doesn't hold that reading. So `touched`, in `dbt/08-backfill-earlier-months/models/marts/readings.sql`, collects keys from both sources and from the table itself:

```sql
touched as (
  select station, day, element from touched_changes
  union
  select station, day, element from full_range
  {% if backfill_from %}
  union
  select station, day, element from stg
  where day between date '{{ backfill_from }}' and date '{{ backfill_to }}'
  {% if is_incremental() %}
  union
  select station, day, element from {{ this }}
  where day between date '{{ backfill_from }}' and date '{{ backfill_to }}'
  {% endif %}
  {% endif %}
),
```

A key that neither source holds comes out marked deleted. With no range, the added lines disappear, and the model gives the same readings as chapter 6's.

[Chapter 5](#when-to-rebuild-in-full) would rebuild a table of this size in full, and says why this book keeps it incremental all the same. A backfill is one of the jobs that such a table makes harder.

The first backfill runs on 30 December, the newest night, and adds the whole summer in one run. Watch two things in its output: whether the later months moved, and how the dealer's stations did after the summer.

Example `add-july-to-september` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Add July to September to a pipeline that began on 1 October, with one nightly run that is given a range, and check that
October to December and the refill list didn't move. Then count how many stations with a complete summer had a complete
autumn: the point rests on `of those, complete in October and November too`."""
from lib import runtime

work = runtime.apply(runtime.scratch("add-july-to-september"))

from lib import backfill as b  # noqa: E402
from lib import warehouse as w  # noqa: E402

b.start(work)
with w.connect() as con:
    early = con.sql("select count(*) from raw.reading_changes where day < '2026-10-01'").fetchall()[0][0]
    station_days_before = con.sql("select count(*) from main.station_days").fetchall()[0][0]
print("change rows dated before 1 October, in the book's copy:", early)
print("station-days before the backfill:", f"{station_days_before:,}")
before = b.digests()
b.backfill(b.JULY, b.SEPTEMBER)   # the nightly run, with backfill_from and backfill_to set
after = b.digests()
with w.connect() as con:
    station_days = con.sql("select count(*) from main.station_days").fetchall()[0][0]
    from_noaa = con.sql("select count(*) from main.readings where source = 'full_file'").fetchall()[0][0]
    summer = b.days_reported(con, b.JULY, b.SEPTEMBER)
    # The count stops at 30 November, because readings for December are still arriving on 30 December (chapter 6).
    autumn = b.days_reported(con, "2026-10-01", "2026-11-30")
print("station-days after the backfill:", f"{station_days:,}")
print("station-days added:", f"{station_days - station_days_before:,}")
print("readings from NOAA's full file:", f"{from_noaa:,}")
for name in ("readings, October to December", "station_days, October to December", "refill_list"):
    print(f"digest, {name}, before and after:", before[name], after[name])
    assert before[name] == after[name], name
complete = [s for s in summer if summer[s] == 92]    # a high and a low on every day from 1 July to 30 September
others = [s for s in summer if summer[s] < 92]
print("stations with a high and a low on all 92 days:", len(complete))
print("of those, complete in October and November too:", sum(autumn[s] == 61 for s in complete))
print("station with a complete summer and no complete day since:", *[s for s in complete if autumn[s] == 0])
print("stations without a complete summer:", len(others))
print("of the others, complete in October and November:", sum(autumn[s] == 61 for s in others))
```

Output:

```text
change rows dated before 1 October, in the book's copy: 0
station-days before the backfill: 10,740
station-days after the backfill: 23,268
station-days added: 12,528
readings from NOAA's full file: 25,022
digest, readings, October to December, before and after: b816e13519 b816e13519
digest, station_days, October to December, before and after: 00b2c5865a 00b2c5865a
digest, refill_list, before and after: cfc9407002 cfc9407002
stations with a high and a low on all 92 days: 91
of those, complete in October and November too: 46
station with a complete summer and no complete day since: USC00272174
stations without a complete summer: 53
of the others, complete in October and November: 14
```

The run added 12,528 station-days, and all of their 25,022 readings came from the full file. October to December didn't move, and neither did the refill list, since no tank's burn starts before 1 October.

The dealer's question has an answer, and it isn't the one hoped for. In the summer 91 stations gave a high and a low on every day. Only 46 of them did the same in October and November, about half. One, `USC00272174`, hasn't given a complete day since. It's the station of T065 and T066, the two tanks that [chapter 4](#count-days-without-a-reading) found with no readings at all. We stop counting at 30 November because December's readings are still arriving.

A complete summer is worth something. Of the 53 stations without one, 14 had a complete autumn, about a quarter. But the summer was all that the dealer had to go on, and it was never a promise. It can rank stations. It can't replace the count of days without a reading, which shows how each is doing this season.

One check has to change with the model. The [change-row test](#lose-a-late-file) compares the readings with their change rows, and the summer has none, so after this run it returns all 25,022 of them. The model writes where each reading came from in its `source` column. Have the test leave out the rows whose `source` is `full_file`, and check those against NOAA's file, as the next section does.

Close your own connection to the warehouse before each of these runs, and open it again after. dbt writes through a connection of its own, and one that was open before the build may not show what dbt has written.

## Prove that the other months didn't move {#prove-other-months-held}

The last example said that October to December didn't move, and a claim like that needs a check for each way it could be wrong. We use two. A digest reduces a table's rows to ten characters, the same for the same rows in any order, so equal digests before and after a run mean that nothing in those rows changed. They can't say that the rows were right to begin with. For that we compare the readings with NOAA's full file.

| Comparison | Rules out | Can't rule out |
| --- | --- | --- |
| Digests of a table, before and after a run | A change to a live reading, station-day or tank | A value that was already wrong before the run |
| `missing`, `extra`, `different`, vs NOAA | A reading on one side, or a value that differs | A reading that the file also has wrong |

The first row covers a change to any column of those rows. The second compares with NOAA's full file, and also rules out a quality flag that differs.

A range can repair as well as add. This time we damage November in three ways, as a bad load might: five degrees added to every reading of one station, a withdrawn reading marked live again, and a reading that NOAA never sent. Then we rebuild November alone.

Example `rebuild-november` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Damage November in three ways, rebuild it alone with the backfill's range, and compare with the clean build. The point
rests on `after the rebuild`: every reading of the month is right again, the invented one included, and no day outside
November moved at any step."""
from lib import runtime

work = runtime.apply(runtime.scratch("rebuild-november"))

from lib import backfill as b  # noqa: E402
from lib import warehouse as w  # noqa: E402


def november(moment):
    """Print November's live readings against NOAA's full file, and return the month's row."""
    with w.connect() as con:
        row = next(r for r in b.by_month(con) if r[0] == "2026-11")
        invented = con.sql("select is_deleted from main.readings where station = 'USC00000000'").fetchall()
    for name, count in zip(("missing", "extra", "different"), row[4:]):
        print(f"{name}, {moment}:", count)
    return row, invented


b.start(work)
clean = b.digests()
with w.connect() as con:
    station = con.sql("select min(station) from main.readings where day between '2026-11-01' and '2026-11-30'").fetchall()[0][0]
    # One station's values, one withdrawn reading marked live again, and one reading that no source holds.
    print("November readings changed by five degrees:", b.plant_november(con, station))
november("before the rebuild")
damaged = b.digests()
b.backfill(*b.NOVEMBER)
rebuilt = b.digests()
(_, live, from_file, from_changes, *unlike), invented = november("after the rebuild")
print("November readings from change rows, after the rebuild:", f"{from_changes:,}")
print("November readings from NOAA's full file, after the rebuild:", from_file)
assert unlike == [0, 0, 0] and invented == [(True,)]   # the invented reading stays as a row, marked deleted
for name in ("readings", "station_days", "refill_list"):   # only a run builds the last two, so the damage never reaches them
    print(f"digest, {name}, clean, damaged, rebuilt:", clean[name], damaged[name], rebuilt[name])
    assert rebuilt[name] == clean[name], name
outside = "readings, outside November"
assert clean[outside] == damaged[outside] == rebuilt[outside]
print("outside November, unchanged throughout: yes")
```

Output:

```text
November readings changed by five degrees: 60
missing, before the rebuild: 0
extra, before the rebuild: 2
different, before the rebuild: 60
missing, after the rebuild: 0
extra, after the rebuild: 0
different, after the rebuild: 0
November readings from change rows, after the rebuild: 6,862
November readings from NOAA's full file, after the rebuild: 0
digest, readings, clean, damaged, rebuilt: b816e13519 3e5f72925e b816e13519
digest, station_days, clean, damaged, rebuilt: 00b2c5865a 00b2c5865a 00b2c5865a
digest, refill_list, clean, damaged, rebuilt: cfc9407002 cfc9407002 cfc9407002
outside November, unchanged throughout: yes
```

The rebuild repairs all three. Before it, 60 readings differ from NOAA's file and 2 are extra: the revived one and the invented one. After it, every count is zero. The full file supplied none of the values. All 6,862 live readings of November came from their change rows, as the rule says. The invented reading is still in the table as a deleted row, which no later model reads.

The digests show where the damage reached. The days outside November are the same at all three moments. `station_days` and `refill_list` never took the damage in, because only a run builds them. If a nightly run had come between the damage and the repair, it would have carried the wrong readings into both.

One kind of damage outlasts a range: a row whose key is itself bad, such as one with no station or with an element that we don't keep. It goes on failing its data test until a full refresh builds the table without it, and a backfilled table needs its range for that, as [the record of finished batches](#resume-from-finished-batches) shows.

The last comparison returns to the summer. It checks every live reading in the table against NOAA's full file, month by month, and counts where each came from. At the end it deletes one July reading from the table, which the chapter's [last section](#what-a-backfill-brings-back) takes up.

Example `check-the-backfill` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Backfill July to September, then compare every live reading with NOAA's full file, month by month, and say where each
came from. Only October to December is a check, because the summer was copied from that file. Last, delete one reading from
the table alone: it comes back with the next backfill of its day."""
from lib import runtime

work = runtime.apply(runtime.scratch("check-the-backfill"))

from lib import backfill as b, nightly  # noqa: E402
from lib import warehouse as w  # noqa: E402

ERASED = "from main.readings where station = 'USC00170409' and day = '2026-07-05' and element = 'TMAX'"


def count(sql):
    with w.connect() as con:
        return con.sql(f"select count(*) {sql}").fetchall()[0][0]


b.start(work)
b.backfill(b.JULY, b.SEPTEMBER)
print("live readings in the table:", f"{count('from main.readings where not is_deleted'):,}")
print("readings in NOAA's full file:", f"{count('from raw.full_file'):,}")
with w.connect() as con:
    print("last day in NOAA's full file:", con.sql("select max(day) from raw.full_file").fetchall()[0][0])
    rows = b.by_month(con)
for month, live, from_file, from_changes, missing, extra, different in rows:
    print(f"{month}: live {live:,}, from NOAA's full file {from_file:,}, from change rows {from_changes:,}, "
          f"missing {missing}, extra {extra}, different {different}")
    assert (missing, extra, different) == (0, 0, 0), month
autumn = [row for row in rows if row[0] >= "2026-10"]
print("readings from change rows, October to December:", f"{sum(row[3] for row in autumn):,}")
print("readings from NOAA's full file, October to December:", sum(row[2] for row in autumn))
assert count(ERASED) == 1
with w.connect() as con:
    con.execute(f"delete {ERASED}")   # an erasure in the warehouse, and not in the source
nightly.run_night(b.NIGHT)            # a plain night, with no range
print("the erased reading's rows after a plain night:", count(ERASED))
b.backfill("2026-07-05", "2026-07-05")
print("the erased reading's rows after a backfill of its day:", count(ERASED))
```

Output:

```text
live readings in the table: 46,451
readings in NOAA's full file: 46,451
last day in NOAA's full file: 2026-12-29
2026-07: live 8,352, from NOAA's full file 8,352, from change rows 0, missing 0, extra 0, different 0
2026-08: live 8,525, from NOAA's full file 8,525, from change rows 0, missing 0, extra 0, different 0
2026-09: live 8,145, from NOAA's full file 8,145, from change rows 0, missing 0, extra 0, different 0
2026-10: live 8,122, from NOAA's full file 0, from change rows 8,122, missing 0, extra 0, different 0
2026-11: live 6,862, from NOAA's full file 0, from change rows 6,862, missing 0, extra 0, different 0
2026-12: live 6,445, from NOAA's full file 0, from change rows 6,445, missing 0, extra 0, different 0
readings from change rows, October to December: 21,429
readings from NOAA's full file, October to December: 0
the erased reading's rows after a plain night: 0
the erased reading's rows after a backfill of its day: 1
```

All six months match, and only three of the matches prove anything. July to September came from the file that they're compared with, so their zeros show a true copy and no more. October to December came from change rows, 21,429 of them, and none from the full file. There the two sources had every chance to disagree, and they don't.

That agreement is also our reason to trust the file for the summer. Where we can test it against rows of our own, it holds.

**Working rule:** Before you backfill from a file, compare it with your own rows on the days that both hold, and load the old days only when they agree there. When no days overlap, you have no such check, so say so to whoever uses the numbers.

## Choose the size of a batch {#choose-a-batch-size}

One run over 92 days worked. On a larger table it might stop on day 80, and then all of it would have to run again. A batch is a slice of a larger data job, such as one week of a long date range, that is processed as a unit. If each is saved whole or not at all, and doesn't depend on the others, one that fails can run again alone. We cut the summer into weeks, which gives 14 batches, and the last one covers 1 day.

A smaller batch loses less when it fails, and costs more runs. Each batch here is a full nightly run: every model, every test and the dealer's dbt snapshot. `station_days` is a table that every run writes whole, so fourteen batches write it fourteen times. Our full file is loaded once, so a batch doesn't read it from the source again. Yours may: if each run calls a paid service, or scans a table that is billed by the scan, fourteen batches pay fourteen times.

dbt has a strategy that cuts a model into batches itself, called [microbatch](https://docs.getdbt.com/docs/build/incremental-microbatch). It cuts by event time. Event time is the moment when the thing that a row describes happened, as opposed to when the row was recorded or reached the system. Grouping rows by event time puts a late row in the period it belongs to. For a reading, it's the reading's day. You set `batch_size` to an hour, a day, a month or a year, and `event_time` on the model and on each model it reads. Where a model it reads has none, dbt warns, and reads all of that model for every batch.

We don't use it here, because of what a normal run rebuilds: today's batch, by the clock, and by default the one before it. Our nights come from the files' dates, and NOAA corrects days that are weeks old. We tried the strategy at the pinned versions, on a small table of our own and not on the readings. A normal run left an October correction unmade, and a run with `--event-time-start` and `--event-time-end` made it. dbt documents `dbt retry` for the batches that failed. In our trial it found nothing to retry, so we keep a record of our own.

**Working rule:** Choose the largest batch that you can afford to run again, since every batch pays for a whole run. Go smaller when runs often fail partway, and larger when the source charges for each read.

## Resume from the batches that finished {#resume-from-finished-batches}

A stopped backfill should cost only the batches that it didn't finish, so something has to list the ones that it did. That is `main.finished_batches`, with one row for each batch: its first day and its last. A retry skips a batch when both dates match a row, and runs the rest.

When the row is written matters more than what is in it. dbt runs a model's tests [after it writes the model](#contracts-and-severity). If the readings model wrote the row itself, the record would list a batch whose test then failed and whose station-days were never built, and the retry would pass over it. So `backfill`, the function in `lib/backfill.py` that starts the run, writes the row last, after `dbt build` has succeeded with its tests. The record can then be wrong in one direction only. If the run dies before the row is written, the batch runs again and writes the same rows.

To see it, we planted a fault. In the loaded copy of NOAA's file, one high on 6 August becomes 99.9 °C, and the run's copy of the project gains a test that no reading is above 60 °C. The sixth of the weekly batches, 5 to 11 August, holds that day.

Example `resume-a-backfill` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · matplotlib 3.11.2 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Cut July to September into fourteen weekly batches. The sixth fails a data test, because we planted a wrong value in the
source, and the run stops there. The readings hold its days and the record doesn't, so the retry runs it again: the point
rests on those two counts of days."""
from lib import runtime

work = runtime.apply(runtime.scratch("resume-a-backfill"))

from lib import backfill as b, files  # noqa: E402
from lib import warehouse as w  # noqa: E402

b.start(work)
# A data test of our own, in the run's copy of the project: no reading is above 60 °C (600 tenths).
(work / "project/tests/no_reading_above_60_degrees.sql").write_text(
    "select * from {{ ref('readings') }} where not is_deleted and value_tenths_c > 600")
with w.connect() as con:
    con.execute("""update raw.full_file set value = 999
        where station = 'USC00170409' and day = '2026-08-06' and element = 'TMAX'""")
plan = b.batches()
print("batches in the backfill:", len(plan), flush=True)   # flushed, because dbt prints its failed test itself
print("days in the last batch:", b.days_in(plan[-1:]), flush=True)
try:
    b.run_batches(plan)
except RuntimeError:   # the build of the sixth batch failed, so the batches after it didn't run
    print("the run stopped at a failed batch: yes")
with w.connect() as con:
    done = b.finished(con)
    summer_days = con.sql("select count(distinct day) from main.readings where day < '2026-10-01'").fetchall()[0][0]
    files.load_full_file(con)   # the source is put right: NOAA's file, loaded whole again
print("batches finished when the run stopped:", len(done))
print("days in the finished batches:", b.days_in(done))
print("days of July to September in the readings:", summer_days)
b.calendar(plan, done, "batches-of-the-backfill")
print("batches run on the retry:", b.run_batches(plan))
with w.connect() as con:
    assert b.finished(con) == plan
resumed = b.digests()
b.start(runtime.scratch("one-run-over-92-days"))   # a second warehouse, filled by one run over the whole range
b.backfill(b.JULY, b.SEPTEMBER)
assert resumed == b.digests()   # all three tables, not the readings alone
print("equal to one run over the 92 days: yes")
```

Output:

```text
batches in the backfill: 14
days in the last batch: 1

====================== Test Failures =======================
Test failed (1 failed row(s)): no_reading_above_60_degrees
the run stopped at a failed batch: yes
batches finished when the run stopped: 5
days in the finished batches: 35
days of July to September in the readings: 42
figure: figures/batches-of-the-backfill.svg
batches run on the retry: 9
equal to one run over the 92 days: yes
```

The run stopped at the sixth batch, and the two counts of days show why the record is needed. The readings hold 42 days of the summer, and the record lists 35. The seven days between them are the failed batch, which was written and didn't pass. Anyone who judged by the table would have called it done.

We put the source right by loading NOAA's file again, and the retry ran 9 batches: the one that failed and the eight that never started. The three tables then equal those of a single run over the 92 days.

Figure 8.1 draws the record at the moment the run stopped, with one row for each batch and a bar across its days. The solid bars at the top are the 5 finished batches. The hatched ones are still to run, and the first of them is the batch that failed.

*Figure 8.1. The batches of July to September when the run stopped.*

![Five finished batches run from 1 July into early August, and nine hatched batches, still to run, reach 30 September](https://rollingedition.ai/books/data-pipelines/2027.01.2/figures/batches-of-the-backfill.svg)

Because both dates have to match, changing the cut halfway is safe: the new batches run, and repeat some work. To rebuild days that the record already lists, call `backfill` with their range, since `run_batches` would skip them.

The record has a blind spot. It lists the batches that finished, and it can't show that their rows are still in the table. A full refresh drops them. It builds the readings again from their input, and without a range that input is the change files alone. We backfill the summer again, in three batches this time, and then run the full refresh that [chapter 5](#repair-after-an-edit) uses to repair an edited file.

Example `refresh-after-a-backfill` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Backfill July to September in three batches, then run a full refresh with no range. It succeeds and drops the summer,
while the record still lists the batches, so a retry runs none of them. A full refresh that takes its range from the record
gives every reading back."""
from lib import runtime

work = runtime.apply(runtime.scratch("refresh-after-a-backfill"))

from lib import backfill as b, nightly  # noqa: E402
from lib import warehouse as w  # noqa: E402


def count(table):
    with w.connect() as con:
        return con.sql(f"select count(*) from main.{table}").fetchall()[0][0]


b.start(work)
plan = b.batches(days=31)   # 31 days from 1 July: July, August, and September's 30
b.run_batches(plan)
print("readings after the backfill:", f"{count('readings'):,}")
backfilled = b.digests()

ok, _, error = nightly.build(b.NIGHT, full_refresh=True)   # no range: built again from the change files alone
assert ok, error
print("readings after a full refresh without the range:", f"{count('readings'):,}")
print("station-days after it:", f"{count('station_days'):,}")
print("batches the record still lists:", count("finished_batches"))
print("batches a retry runs:", b.run_batches(plan))

first, last = b.full_refresh()   # the range comes from the record: its earliest start to its latest end
print(f"range taken from the record: {first} to {last}")
print("readings after a full refresh with the range:", f"{count('readings'):,}")
assert b.digests() == backfilled   # the readings, the station-days and the refill list
print("equal to the backfilled tables: yes")
```

Output:

```text
readings after the backfill: 46,559
readings after a full refresh without the range: 21,537
station-days after it: 10,740
batches the record still lists: 3
batches a retry runs: 0
range taken from the record: 2026-07-01 to 2026-09-30
readings after a full refresh with the range: 46,559
equal to the backfilled tables: yes
```

The full refresh succeeds, and the summer is gone. The readings fall from 46,559 to 21,537, and no test fails, because the rows that are left are all correct. The record still lists all 3 batches, so a retry runs 0 and repairs nothing.

The record also holds the repair. `full_refresh`, in `lib/backfill.py`, takes its range from it, from the earliest start to the last end, and every table comes back as the backfill left it. If two backfills had left days between them, this refresh would fill those days too.

dbt can also rule the accident out. With [`full_refresh: false`](https://docs.getdbt.com/reference/resource-configs/full_refresh) in a model's config, dbt ignores `--full-refresh` for that model. We tried it on the readings at the pinned versions, and a refresh with no range kept the whole summer. It has a cost: the refresh that repairs an edited file is ignored as well, until you take the setting out.

**Working rule:** Start a full refresh of a backfilled table only from code that reads its range from the record, and compare the row counts before and after. Add `full_refresh: false` when other people or jobs can start a build, and lift it for the one refresh that needs it.

## Know what a backfill brings back {#what-a-backfill-brings-back}

A rebuilt day takes on what its sources hold when the backfill runs, which may not be what it held before. Suppose NOAA corrects a July reading in a later copy of its full file. A nightly run won't bring the correction in, and neither will a backfill by itself, because `load_sources` loads the full file once. Load the later copy first, with `files.load_full_file`, and then backfill the range. A reading that the new copy corrects takes the new value, and one that it leaves out becomes deleted.

The old value is then gone. From October on, `raw.reading_changes` keeps every change that NOAA sent. For the summer nothing does, so keep a copy of each full file you load if you may have to explain an old number.

An erasure made only in the warehouse doesn't last either. [The check against NOAA's file](#prove-other-months-held) ended by deleting one July reading from the table and nowhere else. After a plain night the table had 0 rows for it. After a backfill of its day it had 1.

For weather that is a nuisance. For people's data it breaks a duty: someone erased from the warehouse, and still held by the source, comes back with the next backfill. *Data Governance as Code*, in its chapter on retention, consent and erasure, gives the rule. Erase in the source first, or in the same request, and keep a register of keyed hashes of the erased IDs that every load filters against. A backfill is a load, so it needs the same filter.

This chapter made five decisions to review before you adopt the pipeline:

- A backfill is the nightly run with a range, so old days and new ones follow one rule.
- A range rebuilds every key in its days, whether a source or only the table holds it.
- A file is trusted for old days because it agrees with our own rows on the days that both hold.
- A batch is finished when its whole build has passed, and the code that starts the run says so.
- A full refresh takes its range from the record of finished batches.

The pipeline can fill in its past, but someone still has to start it. Every run so far, nightly or not, was started by hand, and [chapter 9](#decide-what-to-run) hands that over to a scheduler.
