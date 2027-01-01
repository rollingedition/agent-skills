"""Check the chain of change files for breaks, overlaps and empty files. Counting the days that no file touches finds the
eight-day gap and misses the one-day gap, which the breaks name. The last lines count the losses that the check can't see."""
from lib import runtime

work = runtime.apply(runtime.scratch("check-the-chain"))

from datetime import date, timedelta  # noqa: E402

from lib import files  # noqa: E402

SEASON = files.change_files()


def days(a, b):
    """The number of days from one date to the other."""
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def change_rows(f):
    return len(f["path"].read_text().splitlines()) - 1  # less the header


def untouched(fs):
    """Days from the first start to the last end that no file's two dates cover."""
    covered = {date.fromisoformat(f["start"]) + timedelta(days=n) for f in fs for n in range(days(f["start"], f["end"]) + 1)}
    lo = date.fromisoformat(min(f["start"] for f in fs))
    hi = date.fromisoformat(max(f["end"] for f in fs))
    return sum(1 for n in range(days(lo.isoformat(), hi.isoformat()) + 1) if lo + timedelta(days=n) not in covered)


print(f"files spanning more than one day: {sum(1 for f in SEASON if days(f['start'], f['end']) > 1)}")
breaks, overlaps = files.gaps_and_overlaps(SEASON)
print(f"breaks in the chain: {len(breaks)}")
assert breaks == [] and len(overlaps) == 1
ends = sorted(f["end"] for f in SEASON if f["file"] in overlaps[0])
print(f"overlap: files ending {ends[0]} and {ends[1]}")

# A day that no file ends on is not a missing file: the next file starts where the last one ended, so the day is inside it.
print(f"days with no file: {days(SEASON[0]['end'], SEASON[-1]['end']) + 1 - len(SEASON)}")  # SEASON is in load order

empty = [f for f in SEASON if change_rows(f) == 0]
print(f"empty files: {len(empty)}")
print(f"empty files, by end date: {', '.join(f['end'] for f in empty)}")
print(f"days no file touches, season: {untouched(SEASON)}")

# Leave out a file, as chapter 1's exercise does, and the check names the break it leaves.
expected = {
    "2026-11-25": ("2026-11-17", "2026-11-25"),  # the eight-day file
    "2026-11-11": ("2026-11-10", "2026-11-11"),  # a one-day file
}
for lost, pair in expected.items():
    left = [f for f in SEASON if f["end"] != lost]
    left_breaks, _ = files.gaps_and_overlaps(left)
    assert left_breaks == [pair]
    print(f"break, lost file ending {lost}: {pair[0]} to {pair[1]}")
    print(f"days no file touches, without the file ending {lost}: {untouched(left)}")

# Which losses can the check not see? Leave out each file of the season in turn, and keep those that leave no break.
unseen = [lost["end"] for lost in SEASON if not files.gaps_and_overlaps([f for f in SEASON if f is not lost])[0]]
print(f"files whose loss leaves a break: {len(SEASON) - len(unseen)}")
print(f"files whose loss leaves none, by end date: {', '.join(unseen)}")
