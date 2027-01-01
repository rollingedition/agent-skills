"""The night of 29 October, when the source withdrew 374 readings and sent 318, so the live total fell by 56. The total is
printed first, then the two flows that make it up, and then how many of the withdrawn readings the next file sent again.
The builds for the night before and for this one both succeed, and dbt's live count equals the replay's."""
from lib import runtime

work = runtime.apply(runtime.scratch("the-night-readings-vanished"))

from lib import guard, nightly, recover  # noqa: E402

NIGHT, BEFORE = "2026-10-29", "2026-10-28"  # the file ending 29 October, and the night before it
built = recover.build_nights(work, [BEFORE, NIGHT])
nights, changes = nightly.nights(), recover.replay()  # the change rows of the whole season, with no build
flow = guard.share_deleted(changes, NIGHT, nights)
back = guard.back_in_next_file(changes, NIGHT, nights)
assert flow["live_before"] + flow["rows_in"] - flow["rows_out"] == flow["live_after"]
assert built[NIGHT][0] and recover.live_readings(work) == flow["live_after"]  # dbt's table holds what the replay counts
print("build for the night succeeded:", "yes" if built[NIGHT][0] else "no")
print("live readings before the night:", f"{flow['live_before']:,}")
print("live readings after the night:", f"{flow['live_after']:,}")
print("net change in live readings:", f"{flow['live_after'] - flow['live_before']:+,}")
print("readings that came live:", flow["rows_in"])
print("readings that went out:", flow["rows_out"])
print("share of the live readings that went out:", f"{flow['share_out']:.1%}")
print("sent again by the next file:", back)
print("still out after it:", flow["rows_out"] - back)
