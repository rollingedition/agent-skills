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
