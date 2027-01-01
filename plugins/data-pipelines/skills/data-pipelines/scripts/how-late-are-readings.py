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
