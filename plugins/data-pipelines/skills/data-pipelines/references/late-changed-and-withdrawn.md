---
title: "Data Pipelines"
chapter: "Handle readings that arrive late, change or vanish"
chapter_id: late-changed-and-withdrawn
book: data-pipelines
edition: 2027.01.2
verified: 2027-01-01
edition_code: MFVH-ZXVN
canonical: https://rollingedition.com/data-pipelines/late-changed-and-withdrawn
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Handle readings that arrive late, change or vanish,” chapter 6 of Data Pipelines, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/data-pipelines/late-changed-and-withdrawn. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Handle readings that arrive late, change or vanish

By the end of this chapter you can bring a table into line with NOAA's own full file, row for row, and say how a past answer moved when readings arrived late, changed or were withdrawn.

[Chapter 5](#build-only-what-changed)'s nightly table equals a full rebuild, so the pipeline agrees with itself. It can still be wrong. NOAA publishes a full file of the same readings, and the table has yet to be set beside it. Three things can come between the two: readings that reach the pipeline days after the day they describe, readings that change after they arrive, and readings that NOAA withdraws, often to send them again.

The dealer's refill list shows the stakes. Built on the night of 29 November, from the readings that had arrived by then, it calls 104 tanks. Built for the same night from the readings as they stand on 30 December, with the same tanks and the same K-factors, it calls 136. Neither number is a bug. Every tank that the second list adds is there because of days that had no usable high and low on the night and have both on 30 December.

The chapter takes the changes one at a time: how late readings arrive, which updates change a value and which only a flag, and which withdrawals are final. Then it puts the table beside NOAA's full file, finds two readings too many, and mends their cause, a file that a later file replaced. Last, it returns to the dealer's two lists.

## Measure how late readings arrive {#measure-how-late}

The first difference is one of time. Late-arriving data is data that reaches a pipeline after the period it describes has already been processed. Results for that period stay incomplete until they are worked out again. Here the period is a day, and a reading reaches the pipeline on the night of the first change file that inserts it. Its lateness is the number of days from the reading's own day to that night. Some of the season's files cover several days, and a reading in one of those may have been ready sooner. The pipeline still had to wait for the file, so the file's end date is the one to count to.

How late should you expect a reading to be? [Menne and others](https://doi.org/10.1175/JTECH-D-11-00103.1), who described the database in 2012, give two yardsticks. Where a station reports in near real time, its latest daily summary should be one or two days behind the calendar date. Sources that send their data with a delay generally run one or two months behind. That was the network as they saw it, so this season needs its own measurement.

Run the example to take it. It loads every change file in order, finds the first one that inserts each reading, and subtracts the reading's day from that file's end date.

Example `how-late-are-readings` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · matplotlib 3.11.2 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Measure how late each reading first reaches the pipeline: the end date of the change file that first inserts it, less
the reading's own day, over the whole season. The median and the share more than 7 days late are the lines that matter;
the figure draws the same counts, one bar per day of lateness."""
from lib import runtime

work = runtime.apply(runtime.scratch("how-late-are-readings"))

from lib import files  # noqa: E402
from lib import warehouse as w  # noqa: E402
from lib.figures import ACCENT, MUTED, new_figure, save  # noqa: E402

w.setup(work, work)   # no dbt here, so the project folder is not needed; the driver manifest is written in the work folder
con = w.connect()
w.create_raw(con)
for f in files.change_files():   # every change file, in load order: a file's rows and its manifest row, one transaction each
    files.load_change_file(con, f)
con.execute("""create temp table late as
    select day, date_diff('day', day, min(file_end)) as days_late from raw.reading_changes where kind = 'insert'
    group by station, day, element""")   # the first file that inserts each reading, less the reading's day

# A December reading still on its way on 30 December isn't counted, so the share is also taken over the days to 30 November,
# whose readings had at least 30 days to arrive.
readings, median, p90, over7, over7_settled, over30, latest = con.sql("""select count(*), median(days_late), quantile_cont(days_late, 0.9),
    count(*) filter (where days_late > 7),
    avg((days_late > 7)::int) filter (where day <= '2026-11-30'), count(*) filter (where days_late >= 30), max(days_late) from late""").fetchall()[0]
keys = con.sql("select count(*) from (select distinct station, day, element from raw.reading_changes)").fetchall()[0][0]
assert readings == keys   # every reading has an insert row: each one is first seen by some file
print("readings first sent:", f"{readings:,}")
print("median days late:", f"{median:g}")
print("90th percentile, days late:", f"{p90:g}")
print("readings more than 7 days late:", f"{over7:,}")
print("share more than 7 days late:", f"{over7 / readings:.1%}")
print("share more than 7 days late, readings to 30 November:", f"{over7_settled:.1%}")
print("readings 30 or more days late:", f"{over30:,}")
print("readings 16 to 29 days late:", con.sql("select count(*) from late where days_late between 16 and 29").fetchall()[0][0])
print("latest reading, days late:", f"{latest:g}")

counts = dict(con.sql("select days_late, count(*) from late group by 1").fetchall())
peak = max(sorted(counts), key=lambda d: counts[d])   # the most common lateness; sorted, so a tie goes to the earlier day
print("most common lateness, days:", peak)
print("readings at the most common lateness:", f"{counts[peak]:,}")

fig, ax = new_figure()
heights = [counts.get(d, 0) for d in range(1, 30)] + [sum(n for d, n in counts.items() if d >= 30)]
ax.bar(range(len(heights)), heights, color=ACCENT, width=0.85)
ax.bar(len(heights) - 1, heights[-1], color=MUTED, width=0.85)   # the last bar holds every reading 30 or more days late
shown = [0, 4, 9, 14, 19, 24, len(heights) - 1]                   # every fifth day, and the last bar, labelled
ax.set_xticks(shown, [str(i + 1) if i < len(heights) - 1 else "30+" for i in shown])
ax.set_xlabel("days from the reading's day to its first insert")
ax.set_ylabel("readings")
save(fig, "lateness-of-first-readings")
```

Output:

```text
readings first sent: 21,537
median days late: 3
90th percentile, days late: 7
readings more than 7 days late: 1,961
share more than 7 days late: 9.1%
share more than 7 days late, readings to 30 November: 12.0%
readings 30 or more days late: 483
readings 16 to 29 days late: 44
latest reading, days late: 65
most common lateness, days: 2
readings at the most common lateness: 6,132
figure: figures/lateness-of-first-readings.svg
```

The median reading reaches the table 3 days after its day, close to the first yardstick. What a list has to live with is the other end: 9.1% of the readings came more than a week late. Even that share is low, because a December reading still on its way on 30 December isn't counted at all. Among readings for the days up to 30 November, which had at least 30 days to arrive, it's 12.0%.

Figure 6.1 shows that the lateness doesn't fade out evenly. The bars peak at 2 days and have almost gone after two weeks: 44 readings came 16 to 29 days late. Then the last bar stands up again, with 483 readings that came thirty days or more after their day. That's the range of the second yardstick, though we didn't trace each reading to its source. A few more days of waiting wouldn't have brought them in.

*Figure 6.1. How many days after its day each reading was first inserted, over the season.*

![Most readings first arrive one to four days after their day. The bars almost vanish after two weeks, and the last one, which holds the readings thirty or more days late, stands up again.](https://rollingedition.ai/books/data-pipelines/2027.01.2/figures/lateness-of-first-readings.svg)

This matters because of how a list counts. It counts only the readings that had arrived by its night, and a day without them adds no burn. So a reading that is still on its way can make the list call a tank late, never early. [Chapter 4](#count-days-without-a-reading) counted the gaps that this leaves on the night of 29 November, and [the last section of this chapter](#see-which-refills-moved) follows them to the tanks.

**Working rule:** Measure lateness on your own source before you tell anyone how complete a list is. Don't hold the list back for it: call a tank as soon as its burn reaches 175 gallons, because a reading that arrives later can only add to that burn. Use the 90th percentile, 7 days here, to say how many recent days are still filling in, and print that beside the list. Waiting is right only for a decision that later readings could undo, such as closing a month's accounts.

## Tell a changed value from a changed flag {#changed-value-or-changed-flag}

A reading the table already holds can change, and NOAA's update rows say how. The readme defines an update as a change to a value or a flag that was present on the earlier date ([NOAA's readme for the change files](https://www.ncei.noaa.gov/pub/data/ghcn/daily/superghcnd/readme-superghcnd_diff.txt)). Two kinds of change matter to the table, and they look alike in the file.

A changed value changes the degree days that the list adds up. A changed quality flag settles whether the value counts at all, because [chapter 3](#convert-units-in-one-place) leaves a flagged value out of the degree days. A table that applied only the updates with another value would go on using readings that NOAA has since flagged, and go on leaving out readings whose flag is gone. So the table takes the value and the quality flag together, from the newest row for each key. NOAA's rows carry two more flags, for how a value was measured and which source sent it, and the table keeps neither.

Sorting each update by the row before it for the same reading shows which kind of change it is.

Example `what-updates-change` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Sort each update row by the row before it for the same reading. An update that follows an insert changes a value or
only a flag; an update that follows another update is a second change to the same reading. The prose's point rests on
the split between `after an insert, value changed` and `after an insert, only a flag changed`."""
from lib import runtime

work = runtime.apply(runtime.scratch("what-updates-change"))

from lib import moves  # noqa: E402

con = moves.load_every_file(work)
# Each row beside the row before it for the same reading, in load order: the file's end date, then the row's place in it.
# "is distinct from" counts a flag that appears or goes as a change; with <>, a comparison with NULL would drop out.
con.execute("""create temp table updates as select *, value is distinct from before_value as new_value,
        sflag is distinct from before_sflag as new_sflag, qflag is distinct from before_qflag as new_qflag
    from (select *, lag(kind) over win as after_kind, lag(value) over win as before_value,
            lag(sflag) over win as before_sflag, lag(qflag) over win as before_qflag
        from raw.reading_changes
        window win as (partition by station, day, element order by file_end, row_no))
    where kind = 'update'""")


def show(label, where):
    count = con.sql(f"select count(*) from updates where {where}").fetchall()[0][0]
    print(f"{label}: {count:,}")
    return count


FLAG_ONLY = "after_kind = 'insert' and not new_value"
show("update rows", "true")
show("updates after an insert", "after_kind = 'insert'")
show("after an insert, value changed", "after_kind = 'insert' and new_value")
show("after an insert, only a flag changed", FLAG_ONLY)
show("flag-only updates, source flag changed", f"{FLAG_ONLY} and new_sflag")
flips = show("flag-only updates, quality flag changed", f"{FLAG_ONLY} and new_qflag")
cleared = show("quality flag cleared, flag-only updates", f"{FLAG_ONLY} and new_qflag and qflag is null")
newly_set = show("quality flag set, flag-only updates", f"{FLAG_ONLY} and new_qflag and before_qflag is null")
assert flips == cleared + newly_set   # none of them swaps one quality flag for another
show("value changes, quality flag set", "after_kind = 'insert' and new_value and qflag is not null")
second = show("updates after another update", "after_kind = 'update'")
assert second == show("after another update, value changed", "after_kind = 'update' and new_value")
```

Output:

```text
update rows: 4,789
updates after an insert: 4,755
after an insert, value changed: 109
after an insert, only a flag changed: 4,646
flag-only updates, source flag changed: 4,641
flag-only updates, quality flag changed: 8
quality flag cleared, flag-only updates: 4
quality flag set, flag-only updates: 4
value changes, quality flag set: 15
updates after another update: 34
after another update, value changed: 34
```

Almost every update leaves the value alone. Of the 4,755 that follow the insert of the same reading, 4,646 change only a flag, and nearly all of those change NOAA's source flag, which the table doesn't keep. Only 109 change the value.

The few that change the quality flag are the ones to protect. There are 8 of them among the flag-only updates: 4 clear the flag, which returns a value to the degree-day sums, and 4 set one, which takes a value out. A pipeline that skipped flag-only rows as noise would have every one of these readings wrong, and its values would all still match NOAA's.

A reading can also change twice. 34 updates follow another update for the same reading, and every one of them changes the value. Of the value changes that follow an insert, 15 carry a quality flag: the table holds the changed value, and `station_days` leaves it out.

## Keep a deleted reading's key {#keep-a-deleted-key}

NOAA also takes readings away. A delete row says that a reading that the earlier version of the dataset held isn't in the later one. [NOAA's readme for the change files](https://www.ncei.noaa.gov/pub/data/ghcn/daily/superghcnd/readme-superghcnd_diff.txt) defines it that way and gives no reason, so the row tells us that NOAA has withdrawn the reading, not that the reading was wrong. The table can remove its row, or keep the key and mark it. A soft delete is a way to delete a record by marking its row as deleted instead of removing it. Queries have to leave the marked rows out, but the table still shows that the record existed and was withdrawn. Our table does the second.

Removing the row looks tidier, and in an incremental table it's where a mistake starts. The build replaces only the keys that are in the model's result ([chapter 5](#build-only-what-changed)). If the model left a withdrawn reading out of its result, the build would find nothing to replace, and the old row would stay in the table, live, with its old value. Keeping the key avoids that: the model returns it with `is_deleted` set, and the build overwrites the old row. [Chapter 3](#state-each-grain) built `readings` that way from the start.

The mark also tells a reading that NOAA has withdrawn from one that it never sent. It says nothing about the past. A reading that was withdrawn and then came back looks like any other live row, so the history of withdrawals has to be read from the change rows, in `raw.reading_changes`.

Following each delete row to the reading's next row shows whether the reading comes back.

Example `deleted-then-sent-again` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Follow each delete row to the reading's next row, to see whether NOAA sends the reading again. The lines that matter are
`sent again by the next row` and `not sent again`. A reading can be withdrawn more than once, so there are more delete
rows than readings withdrawn; the trace follows one that NOAA withdrew twice and sent back twice."""
from lib import runtime

work = runtime.apply(runtime.scratch("deleted-then-sent-again"))

from lib import files  # noqa: E402
from lib import warehouse as w  # noqa: E402

w.setup(work, work)   # no dbt here, so the project folder is not needed
con = w.connect()
w.create_raw(con)
for f in files.change_files():
    files.load_change_file(con, f)
# Each row beside the row after it, for the same reading, in load order.
con.execute("""create temp table ordered as select *,
    lead(kind) over win as next_kind, lead(file_end) over win as next_file, lead(value) over win as next_value,
    lag(value) over win as before_value
    from raw.reading_changes
    window win as (partition by station, day, element order by file_end, row_no)""")
deletes, back, back_same, gone, days_out = con.sql("""select count(*), count(*) filter (where next_kind = 'insert'),
    count(*) filter (where next_kind = 'insert' and next_value is not distinct from before_value),
    count(*) filter (where next_kind is null),
    median(date_diff('day', file_end, next_file)) from ordered where kind = 'delete'""").fetchall()[0]
still_out = con.sql("""select count(*) from (select station, day, element, last(kind order by file_end, row_no) as final
    from raw.reading_changes group by station, day, element) where final = 'delete'""").fetchall()[0][0]
assert deletes == back + gone and gone == still_out   # every delete is followed by an insert, or is the reading's last row
print("delete rows:", f"{deletes:,}")
print("readings withdrawn at least once:", f"{con.sql("select count(distinct (station, day, element)) from ordered where kind = 'delete'").fetchall()[0][0]:,}")
print("sent again by the next row:", f"{back:,}")
print("sent again with the value it had:", f"{back_same:,}")
print("not sent again:", f"{gone:,}")
print("median days out before it came back:", f"{days_out:g}")
print("readings whose last row is a delete:", f"{still_out:,}")

# One reading, withdrawn and sent again: station, day and element, then every row for it in load order.
rows = con.sql("""select file_end, kind, value from raw.reading_changes
    where station = 'USC00170409' and day = '2026-11-19' and element = 'TMAX' order by file_end, row_no""").fetchall()
print("reading USC00170409 on 19 November, TMAX, rows in load order:")
for file_end, kind, value in rows:
    print(f"  file ending {file_end}: {kind}, value {value}")
```

Output:

```text
delete rows: 1,809
readings withdrawn at least once: 1,356
sent again by the next row: 1,703
sent again with the value it had: 1,663
not sent again: 106
median days out before it came back: 1
readings whose last row is a delete: 106
reading USC00170409 on 19 November, TMAX, rows in load order:
  file ending 2026-11-25: insert, value 156
  file ending 2026-11-27: delete, value 156
  file ending 2026-11-29: insert, value 156
  file ending 2026-12-05: delete, value 156
  file ending 2026-12-11: insert, value 156
```

Most withdrawals are short. Of the 1,809 delete rows, 1,703 are followed by the same reading sent again, nearly always with the value that it had. The median wait is 1 day.

Those are rows, not readings, because NOAA can withdraw one reading more than once. They fall on 1,356 readings, and 106 of those hadn't come back by 30 December.

One reading shows the pattern. The trace in the output follows station `USC00170409`'s high for 19 November. NOAA sent it in the file ending 25 November, withdrew it in the file ending 27 November, sent it back in the file ending 29 November, withdrew it again in the file ending 5 December and sent it back in the file ending 11 December. The value is 156 every time, in tenths of a degree Celsius. After the last of those files the table has one live row for the reading, with that value and no sign of either withdrawal. The degree days need nothing more. Only the change rows show that it was ever away.

A row that is still deleted at the end of the season is a claim about NOAA's full file: this reading shouldn't be in it. If the file did hold it, the comparison in the next section would count it as missing.

**Working rule:** Keep a withdrawn reading's key, and have the model return it marked as deleted, so that the build overwrites the old row. Read the count of deleted rows as what the source has withdrawn and not sent again so far, never as a count of wrong readings. To learn how often a source withdraws, count its delete rows. A table that is rebuilt in full every night can leave the withdrawn rows out, provided that nobody needs to tell them from readings that never came.

## Reconcile the table with NOAA's full file {#reconcile-with-the-source}

Reconciliation is a check that compares a table with its source, by totals or record by record, and reports where the two differ. It can find a mistake that a pipeline's own tests repeat, because the source doesn't depend on the pipeline. Ours goes record by record, and sorts what it finds into missing, extra and different. [Chapter 5](#build-only-what-changed)'s check compared the table with our own rebuild, so a mistake in the model was on both sides. NOAA's full file is the other side that this check needs: every reading that NOAA holds for these stations, as we fetched it on 31 December, with its value and its quality flag.

A reading is live when it isn't deleted, and the comparison takes live rows only. NOAA's file has no row for a reading that NOAA has withdrawn. Counting our deleted rows as extra would charge the table for a withdrawal that NOAA made.

The three lines come in one order throughout the book. A missing reading is in the file and not in the table. An extra one is in the table and not in the file. A different one is in both, with another value or another quality flag. The count of rows can't stand in for them, because a table that lacks one reading and holds one too many has the right total. They can't stand in for the count either. They compare keys, so a reading that is in the table twice changes none of the three.

Chapter 5's table, built over the season one night at a time, is the one set beside the file here.

Example `reconcile-with-the-full-file` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Reconcile chapter 5's table with NOAA's full file, reading by reading, over 1 October to 30 December, after a season of
nightly builds. Only live rows are compared, because a reading that NOAA has withdrawn isn't in its full file either. The
line that matters is `extra`, and the trace follows the two readings the table holds and the file does not, through the change files."""
from lib import runtime

work = runtime.apply(runtime.scratch("reconcile-with-the-full-file"))

from lib import nightly, project  # noqa: E402
from lib import warehouse as w  # noqa: E402

w.setup(work, project.make_project(work, 5))
con = w.connect()
w.create_raw(con)
con.close()
for night in nightly.season_plan():   # sixteen nights, in order: the table is built incrementally, as chapter 5 builds it
    con = w.connect()
    w.load_sources(con, night)
    con.close()
    ok, nodes, error = nightly.build(night)
    assert ok, error
con = w.connect()
con.execute("create temp view live as select station, day, element, value_tenths_c, qflag from main.readings where not is_deleted")
con.execute("""create temp view noaa as select station, day, element, value as value_tenths_c, qflag from raw.full_file
    where day between '2026-10-01' and '2026-12-30'""")
print("readings in the table:", f"{con.sql('select count(*) from main.readings').fetchall()[0][0]:,}")
print("soft-deleted, left out:", f"{con.sql('select count(*) from main.readings where is_deleted').fetchall()[0][0]:,}")
print("live readings:", f"{con.sql('select count(*) from live').fetchall()[0][0]:,}")
print("readings in NOAA's full file, 1 October to 30 December:", f"{con.sql('select count(*) from noaa').fetchall()[0][0]:,}")
missing, extra, different = w.compare(con, "live", "noaa", cols=("value_tenths_c", "qflag"))   # the flag decides whether a value counts
assert (missing, extra, different) == (0, 2, 0)   # the reconciliation's result, for chapter 5's table

extras = con.sql("select station, day, element from live anti join noaa using (station, day, element) order by 1, 2, 3").fetchall()
for station, day, element in extras:
    # Every change row for the reading, in load order: the file that holds it, and whether a later file touches it.
    rows = con.sql(f"""select file_end, kind, value from raw.reading_changes where station = '{station}' and day = '{day}'
        and element = '{element}' order by file_end, row_no""").fetchall()
    print(f"table holds {station}, {day}, {element}, not in the file; change rows:")
    for file_end, kind, value in rows:
        print(f"  file ending {file_end}: {kind}, value {value}")
    assert [kind for _, kind, _ in rows] == ["insert"] and rows[0][0].isoformat() == "2026-12-14"   # one insert, in the file ending 14 December
```

Output:

```text
readings in the table: 21,537
soft-deleted, left out: 106
live readings: 21,431
readings in NOAA's full file, 1 October to 30 December: 21,429
missing: 0
extra: 2
different: 0
table holds USC00435982, 2026-12-13, TMAX, not in the file; change rows:
  file ending 2026-12-14: insert, value 83
table holds USC00435982, 2026-12-13, TMIN, not in the file; change rows:
  file ending 2026-12-14: insert, value -33
```

The table holds 2 readings that NOAA's full file doesn't. Nothing is missing, and no reading that both hold differs in its value or its quality flag. The counts agree with that: 21,431 live readings in the table, and 21,429 in the file.

The output gives each extra reading's history in the change files. They are the high and the low for 13 December at station `USC00435982`. Each has a single change row, an insert in the file ending 14 December. No later file touches either one, and the file ending 19 December, which covers 13 to 19 December, has nothing for them. The next section explains why, and what the table should have done about it.

In production, nothing would have reported these two. Each is a well-formed row with a plausible value, every test on the table passes, and a full rebuild from the same files holds them too. No check that looks only at the table can find them.

**Working rule:** Reconcile live rows with the source's full file whenever the source publishes one, and compare every column that a later model reads, not only the key and the value. Read the three lines first, then the two counts, and count the rows for each key, because a repeated row shows in none of the three lines. Where there is no full file, that count and the chain of file dates ([chapter 2](#check-the-dates-join-up)) are what you have. Say in the table's notes that neither can show a reading that never came.

## Retire a superseded file {#retire-a-superseded-file}

A superseded file is one whose dates a later file covers again. The season has one, and it's where the two extra readings came from. The file ending 14 December holds the changes from 13 to 14 December, and the file ending 19 December holds the changes from 13 to 19 December. Both start from the same version of the dataset, the one for 13 December. [NOAA's readme for the change files](https://www.ncei.noaa.gov/pub/data/ghcn/daily/superghcnd/readme-superghcnd_diff.txt) allows that, since it defines a file by the two dates in its name. [NOAA's main readme](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) describes the files as differences between two successive update runs, and that description alone gives no warning of an overlap.

No row withdraws the earlier file, and our load manifest still lists it. What changes is whether its rows count. They do until the file ending 19 December is loaded. From that night the later file's rows take their place, which changes little: all but 2 of the earlier file's readings are in the later one too.

Those are the high and the low for 13 December at station `USC00435982`. The file ending 19 December compares two versions, those of 13 and 19 December, and it can name a reading as deleted only if the first of them held it. The version for 13 December didn't, so the later file has no row for either reading. This is our reading of NOAA's definitions. The readme doesn't discuss a reading that only an overlapped file added.

So the model has to handle it. It rebuilds a key when a file that holds the key is new, or when that file's status has changed. The rebuild leaves out the superseded file's rows, and a key with no other row is written as deleted. Here is the predicate that changed, from the `readings` model of this chapter's dbt project:

```sql
touched as (
  select distinct s.station, s.day, s.element from stg s
  where not exists (select 1 from main.applied_files a
                    where a.file_end = s.file_end and a.is_superseded = s.is_superseded)
),
```

After each build the model writes every file's status to `applied_files`, so a file whose status has changed since then no longer matches its row there. Before this chapter, `applied_files` held only each file's end date, and a change of status couldn't be seen.

[Chapter 5's change-row test](#lose-a-late-file) needs the same rule. As it was written, it counts the superseded file's rows, so it returns these two readings on every run, although the table is right. Add `where not is_superseded` to its first query, before the `qualify`. Then compare `coalesce(c.is_deleted, true)` with the table's `is_deleted`, so that the test expects a key with no row left to be marked deleted.

The table is built on 14 December, then on 19 December, then on 30 December, and the last build is compared with NOAA's full file.

Example `replace-a-superseded-file` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Build chapter 6's table on 14 December, then on 19 December, when the file ending 19 December covers the file ending 14
December. Four readings become deleted between the two builds, and the line that matters is the cause printed beside each:
two have NOAA's own delete rows, and two were held only by the superseded file. The last build, for 30 December, is
compared with NOAA's full file."""
from lib import runtime

work = runtime.apply(runtime.scratch("replace-a-superseded-file"))

from lib import moves  # noqa: E402
from lib import warehouse as w  # noqa: E402

moves.start(work, 6)
moves.build_night("2026-12-14")
with w.connect() as con:
    before = moves.deleted(con)
print("deleted readings, built on 14 December:", len(before))

# This build loads the file ending 19 December, so it rebuilds the keys of that file and of the file whose status changes.
moves.build_night("2026-12-19")
with w.connect() as con:
    new_file, old_file = moves.keys_in_file(con, "2026-12-19"), moves.keys_in_file(con, "2026-12-14")
    withdrawn = moves.keys_in_file(con, "2026-12-19", kind="delete")   # the readings that NOAA's own delete rows name
    superseded = con.sql("select file_end from main.applied_files where is_superseded").fetchall()
    after = moves.deleted(con)
print("keys in the new file or the superseded one:", f"{len(new_file | old_file):,}")
print("keys in the superseded file only:", len(old_file - new_file))
print("superseded files, ending:", ", ".join(end.isoformat() for (end,) in superseded))
print("deleted readings, built on 19 December:", len(after))
assert before <= after   # nothing came back between the two builds, so the difference is the readings newly deleted
for station, day, element in sorted(after - before):
    own = (station, day, element) in withdrawn
    cause = "NOAA's delete row in the file ending 19 December" if own else "held only by the superseded file"
    print(f"{station}, {day}, {element}: {cause}")
assert after - before - withdrawn == old_file - new_file   # the rest are exactly the keys that no other file holds
print("withdrawn by NOAA's delete rows:", len((after - before) & withdrawn))
print("held only by the superseded file:", len(after - before - withdrawn))

moves.build_night("2026-12-30")
with w.connect() as con:
    rows, gone = con.sql("select count(*), count(*) filter (where is_deleted) from main.readings").fetchall()[0]
    print("readings in the table, 30 December:", f"{rows:,}")
    print("deleted, left out of the comparison:", gone)
    print("live readings:", f"{rows - gone:,}")
    assert moves.reconcile(con) == (0, 0, 0)   # the value and the quality flag, on live rows, as in the last example
```

Output:

```text
deleted readings, built on 14 December: 91
keys in the new file or the superseded one: 1,522
keys in the superseded file only: 2
superseded files, ending: 2026-12-14
deleted readings, built on 19 December: 95
USC00435982, 2026-12-12, TMAX: NOAA's delete row in the file ending 19 December
USC00435982, 2026-12-12, TMIN: NOAA's delete row in the file ending 19 December
USC00435982, 2026-12-13, TMAX: held only by the superseded file
USC00435982, 2026-12-13, TMIN: held only by the superseded file
withdrawn by NOAA's delete rows: 2
held only by the superseded file: 2
readings in the table, 30 December: 21,537
deleted, left out of the comparison: 108
live readings: 21,429
missing: 0
extra: 0
different: 0
```

On 19 December the build has to reach back to a file that it had already applied. The two files hold 1,522 keys between them, and 2 of those are in the superseded file only. A build that touched only the new file's keys would have passed over them, which is how chapter 5's table came to keep them live.

The number of deleted readings goes from 91 to 95 between the two builds, and the superseded file accounts for only part of that. The output gives each reading's cause. NOAA's own delete rows, in the file ending 19 December, withdraw 2 readings for 12 December at the same station. The other 2 are the pair for 13 December.

The table now matches its source. On 30 December none of its 21,429 live readings is extra, none that NOAA holds is missing, and every value and quality flag agrees. The 108 deleted readings are left out of the comparison, as before.

**Working rule:** When a later file covers a file's dates again, rebuild the keys of both. Then reconcile on the night that the file's status changes, because the build itself reports nothing when a reading is left behind. If your source promises that its files never overlap, you can leave this logic out, but test the promise on the load manifest ([chapter 2](#check-the-dates-join-up)) and stop the run when it breaks.

## See which refills moved {#see-which-refills-moved}

With the table equal to NOAA's full file, we can return to the dealer's two lists for the night of 29 November. One is the list built that night, from the readings that had arrived. The other stands for the same night and uses the final readings, which are the readings as they stand on 30 December. The example checks that those equal NOAA's full file before it uses them.

The two lists share their tanks and their K-factors, because every change to a K-factor in the dealer's log is dated before the night. Only the readings differ, so every difference between the lists comes from a reading that arrived, changed or was withdrawn after the night.

The next script compares the lists tank by tank and works out what moved each call. Then it sets beside them what chapter 4's station average would have done on the same night.

Example `refills-that-moved` (Python 3.13.16 · dbt-oss 2.0.15 · duckdb 2.0.1 · numpy 2.6.0 · polars 2.2.0), passing in Edition 2027.01.2:

```python
"""Build the refill list for the night of 29 November twice, with the same tanks and K-factors: from the readings that had
arrived by that night, and from the final readings, as they stand on 30 December. The line that matters is `called only
from the final readings`: those tanks had days without a reading on the night. The last part sets chapter 4's station
average beside both lists."""
from lib import runtime

work = runtime.apply(runtime.scratch("refills-that-moved"))

from datetime import date  # noqa: E402

from lib import moves, refill  # noqa: E402
from lib import warehouse as w  # noqa: E402

NIGHT = "2026-11-29"
moves.start(work, 6)
moves.build_night(NIGHT)
as_built = moves.read_build()
moves.build_night("2026-12-30", list_day=NIGHT)   # every file to 30 December, and a list that still stands for 29 November
final = moves.read_build()
con = w.connect()
print("final readings against NOAA's full file, live rows:")
assert moves.reconcile(con) == (0, 0, 0)   # so the second list rests on readings equal to NOAA's full file

moved, new = moves.compare_lists(as_built, final)   # prints the counts from `tanks on the books` to `called only as built`
print("tank-days without a reading, the new tanks, as built:", moves.open_days(as_built.hdd, as_built.tanks, new, NIGHT))
print("tank-days without a reading, the new tanks, the same days in the final readings:",
      moves.open_days(final.hdd, as_built.tanks, new, NIGHT))
print("longest time past due on the night, the new tanks, days:", (date.fromisoformat(NIGHT) - min(final.due[t] for t in new)).days)

# Add to the night's degree days only the days it lacked. Where both builds have a day, the night's value wins, so nothing
# that NOAA changed or withdrew plays a part. That alone calls every new tank, and gives every earlier due day.
filled_in = moves.due_days({**final.hdd, **as_built.hdd}, as_built.tanks, NIGHT)
assert all(filled_in[tank] is not None for tank in new)
assert all(filled_in[tank] == final.due[tank] for tank, days in moved.items() if days < 0)
moves.trace_later(con, as_built, final, moved)   # the tank due later, and the lows that its station lost

average = moves.station_averages(as_built.hdd)   # chapter 4's average: the station's own days up to the night
on_average, no_average = refill.called_by_hand(as_built.hdd, average, as_built.tanks, NIGHT, fill=True)
assert as_built.called <= on_average and sorted(no_average) == ["T065", "T066"]   # those two have no reading to average
extra, missed = on_average - final.called, sorted(final.called - on_average)
print("called with the station's average in the gaps:", len(on_average))
print("called only with the average:", len(on_average - as_built.called))
print("added by the average, called from the final readings:", len((on_average - as_built.called) & final.called))
print("added by the average, not called from the final readings:", len(extra))
print("called from the final readings, missed by the average:", len(missed))
print("tanks missed by the average:", ", ".join(missed))
assert all(final.gaps[tank] > 0 for tank in extra)   # each of them still has a day without a reading
print("tank-days without a reading, those not called, in the final readings:", sum(final.gaps[tank] for tank in extra))
print("T240, gallons burned, 29 November:", f"{as_built.gallons['T240']:.1f}")
print("T240, days without a reading, 29 November:", as_built.gaps["T240"])
print("T240, due day from the final readings:", final.due["T240"].isoformat())
print("tank-days without a reading, all tanks, from the final readings:", f"{sum(final.gaps.values()):,}")
print("tank-days counted, all tanks, from the final readings:", f"{final.days_counted:,}")
```

Output:

```text
final readings against NOAA's full file, live rows:
missing: 0
extra: 0
different: 0
tanks on the books, 29 November: 237
called as built, 29 November: 104
called from the final readings, 29 November: 136
called on both, due the same day: 81
called on both, due another day: 23
due earlier in the final readings: 22
due later in the final readings: 1
largest move, days: 4
called only from the final readings: 32
called only as built: 0
tank-days without a reading, the new tanks, as built: 266
tank-days without a reading, the new tanks, the same days in the final readings: 66
longest time past due on the night, the new tanks, days: 6
T129, due day as built: 2026-11-17
T129, due day from the final readings: 2026-11-18
T129, days whose low NOAA withdrew after the night: 3
called with the station's average in the gaps: 162
called only with the average: 58
added by the average, called from the final readings: 27
added by the average, not called from the final readings: 31
called from the final readings, missed by the average: 5
tanks missed by the average: T060, T071, T127, T190, T195
tank-days without a reading, those not called, in the final readings: 672
T240, gallons burned, 29 November: 174.6
T240, days without a reading, 29 November: 8
T240, due day from the final readings: 2026-11-23
tank-days without a reading, all tanks, from the final readings: 1,541
tank-days counted, all tanks, from the final readings: 12,809
```

The final readings call 32 tanks that the list built that night left out, and none of the 104 that it called drops off. On the night, the added tanks had 266 tank-days without a reading between them. In the final readings, the same days have 66. That is the whole cause. Give the night's list only the days it lacked, leave every other day as it was, and all of the added tanks are called.

The same days move some calls that both lists make. Most don't move: 81 tanks keep their due day. 22 are due earlier in the final readings, by up to 4 days, and the added days alone take each of them to its new due day.

One tank moves the other way. T129 was due on 2026-11-17, and by the final readings it's due on 2026-11-18. 3 of its October days had both values on the night and only the high in the final readings, because NOAA withdrew the lows in the file ending 5 December. A day without a low has no degree days, so those days leave the tank's total, and it reaches 175 gallons a day later. This is the one call that a withdrawal moved.

What a gap can hide shows best in one tank. On the night, T240 had burned 174.6 gallons, short of the 175 that calls a tank, with 8 days without a reading. The list didn't call it. The final readings fill most of those days, and the tank was due on 2026-11-23.

Could the dealer have done better that night? [Chapter 4](#count-days-without-a-reading) filled each gap with its station's average day. Set against the final readings, that finds most of the tanks that the night's list left out, and adds others that the final readings don't call:

| Tanks | List built that night | With the station's average |
| --- | --- | --- |
| Called | 104 | 162 |
| Called, but not from the final readings | 0 | 31 |
| Left out, but called from the final readings | 32 | 5 |

Nobody can say what a truck would have found at the 31 tanks that only the average calls. In the final readings none of them reaches 175 gallons, but every one still has days without a reading, 672 tank-days between them. The readings can't settle those calls either way.

That holds for the final list as a whole. Across all 237 tanks it still lacks a reading on 1,541 of 12,809 tank-days. Those are the days that [chapter 1](#check-against-the-full-file) warned of, now counted.

Which risk to carry is the dealer's to choose. The list built that night left some tanks off when they were up to 6 days past their due day, and each of those days brings a tank closer to running dry in winter. The average would have sent trucks to most of them, and to others where the trip may have been wasted. Neither choice is free. The pipeline doesn't make it for the dealer by filling a gap with a guess: it keeps the gap and counts it. It also keeps only one list, the newest, so [chapter 7](#rebuild-a-past-list) works out how to rebuild the list as a past night had it.

**Working rule:** Store each list with a gap count for every tank, called or not, because the gaps that matter most lie under the tanks that it leaves out. Don't fill them inside the pipeline. If you fill them, do it in a separate, labelled measure, and once the late readings are in, count both the calls that it added without their support and the calls that it still missed. Treat the tanks that only the filled version calls as tanks to check. Where a check costs as much as a trip, and a dry tank far more than either, send the truck.
