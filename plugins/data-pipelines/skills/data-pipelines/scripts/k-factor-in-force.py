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
