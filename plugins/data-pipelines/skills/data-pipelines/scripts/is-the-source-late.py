"""Measure a silence by the source's own dates, as a check at 6 a.m. would: how old the newest file is each morning, and on
how many mornings a limit of two, three or seven days speaks. Then compare the lists from before and after the longest
silence. The lines to read are the warnings for each limit, and the new calls."""
from lib import runtime

work = runtime.apply(runtime.scratch("is-the-source-late"))

import datetime as dt  # noqa: E402

from lib import history, recover  # noqa: E402

days, ends, runs = recover.season_silence()
longest = max(runs, key=len)
mornings = [day for day in days if day > ends[0]]  # the first morning with a file behind it, and every one after
print("days with no file, 2 October to 30 December:", sum(len(run) for run in runs))
print(f"longest run without a file: {len(longest)} days, {longest[0]:%d %B} to {longest[-1]:%d %B}")
for limit in (2, 3, 7):
    warned = [day for day in mornings if recover.age(ends, day) > limit]
    print(f"mornings with a warning, limit {limit} days:", len(warned))
    print("  " + ", ".join(f"{day.day} {day:%b}" for day in warned))
    print(f"first warning of the longest run, limit {limit} days: {min(day for day in warned if day > longest[0]):%d %B}")

lists = {}
for night in ["2026-10-02", "2026-11-17", "2026-11-25"]:  # 2 October is before the K-factors changed, so the snapshot keeps the old K
    assert recover.build_nights(work, [night])[night][0]
    lists[night] = history.refill_list(recover.warehouse(work))  # read now: the next build replaces the table
    if night == "2026-11-17":
        newest = history.read(recover.warehouse(work), "select max(day) from main.readings where not is_deleted")[0][0]
before, after = lists["2026-11-17"], lists["2026-11-25"]  # {tank: (gallons burned, due day, is it called)}
new = {tank: due for tank, (_, due, is_called) in after.items() if is_called and not before[tank][2]}
print("tanks called on the list of 17 November:", sum(is_called for *_, is_called in before.values()))
print("tanks called on the list of 25 November:", sum(is_called for *_, is_called in after.values()))
print("newest day with a reading on 17 November:", f"{newest:%d %B}")
print("new calls on 25 November:", len(new))
print("new calls due in the silence:", sum(due in longest for due in new.values()))
print("new calls due before it:", sum(due < longest[0] for due in new.values()))
print("earliest due day among the new calls:", f"{min(new.values()):%d %B}")
first = min(tank for tank, due in new.items() if due < longest[0])  # one case to follow by hand
print(f"{first}, gallons burned on the list of 17 November:", f"{before[first][0]:.1f}")
print(f"{first}, due day on the list of 25 November:", f"{new[first]:%d %B}")
