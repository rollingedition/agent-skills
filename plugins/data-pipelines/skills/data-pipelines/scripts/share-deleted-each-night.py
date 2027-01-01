"""Work out the share of the live readings that each of the season's files removed, and count the nights that a limit of 3%,
5% or 10% would have stopped. For each large night the output also says how many of the readings were back in the next
file, which is where the lines to read are: at the three stopped nights nearly all were back, and at the next one none."""
from lib import runtime

runtime.apply(runtime.scratch("share-deleted-each-night"))

import datetime as dt  # noqa: E402

import matplotlib.dates as mdates  # noqa: E402

from lib import guard, nightly, recover  # noqa: E402
from lib.figures import ACCENT, INK, MUTED, new_figure, save  # noqa: E402

LIMITS = (0.03, 0.05, 0.10)
nights, con = nightly.nights(), recover.replay()
flows = {n: guard.share_deleted(con, n, nights) for n in nights}  # each night with every earlier file loaded
shares = {n: flow["share_out"] for n, flow in flows.items()}
print("nights with a file in the season:", len(nights))
for limit in LIMITS:
    print(f"nights stopped at {limit:.0%}:", len(guard.nights_stopped(shares, limit)))
largest = sorted(shares, key=shares.get, reverse=True)[:4]
assert sorted(largest[:3]) == guard.nights_stopped(shares, LIMITS[0])  # the fourth is the largest that 3% lets through
for n in sorted(largest):
    day = f"{dt.date.fromisoformat(n).day} {dt.date.fromisoformat(n):%B}"
    print(f"share removed on {day}: {shares[n]:.1%}")
    print(f"readings removed on {day}: {flows[n]['rows_out']}")
    print(f"back in the file after {day}: {guard.back_in_next_file(con, n, nights)}")

fig, ax = new_figure()
ax.plot([dt.date.fromisoformat(n) for n in nights], [100 * shares[n] for n in nights], color=ACCENT, marker="o",
        markersize=3, label="share removed")
for limit, style, color in zip(LIMITS, (":", "--", "-."), (INK, MUTED, MUTED)):
    ax.axhline(100 * limit, color=color, linestyle=style, linewidth=1, label=f"limit {limit:.0%}")
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.set_xlabel("night (the end date of the file), 2026")
ax.set_ylabel("share of live readings removed, %")
ax.set_ylim(bottom=0)
ax.legend(frameon=False)
save(fig, "share-deleted-by-night")
