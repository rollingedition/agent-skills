"""Run the volume check before each load from 29 October to 1 November. It stops one file, which stays out of the raw table
while the later nights build without it, and a second warehouse builds the same nights with every file. Then the file is
released, and the newest night built again: all three tables equal those of one load and one build."""
from lib import runtime

work = runtime.apply(runtime.scratch("hold-a-suspicious-file"))

import datetime as dt  # noqa: E402

from lib import files, guard, history, recover  # noqa: E402

LIMIT = 0.03
START, *LATER = ["2026-10-28", "2026-10-29", "2026-10-30", "2026-10-31", "2026-11-01"]
guarded, unguarded = work / "guarded", work / "unguarded"
change_file = {f["end"]: f for f in files.change_files()}


def called(folder):
    """The tanks that the list in this warehouse calls."""
    return {tank for tank, (_, _, is_called) in history.refill_list(recover.warehouse(folder)).items() if is_called}


for folder in (guarded, unguarded):
    recover.build_nights(folder, [START])  # both start from the same night, with every earlier file loaded
held = []  # the end dates that wait for a person: the guard adds to it, and each load reads it
for night in LATER:
    with recover.connection(guarded) as con:  # read-only, so the guard can't change what it counts
        share = guard.share_before_load(con, change_file[night])
    day = dt.date.fromisoformat(night)
    print(f"share that the file of {day.day} {day:%B} would remove: {share:.1%}")
    if share > LIMIT:
        held.append(night)
    else:  # after a hold nothing new is loaded, so there is no newer night to build and the list stands
        assert recover.build_nights(guarded, [night], hold=held)[night][0]
    assert recover.build_nights(unguarded, [night])[night][0]
    print(f"  live readings, guarded and not: {recover.live_readings(guarded):,} and {recover.live_readings(unguarded):,}")
    assert called(guarded) == called(unguarded) == set()  # no call to move on any of these nights, with the file or not
print("files held:", ", ".join(held))
with recover.connection(guarded) as with_hold, recover.connection(unguarded) as without:
    here, there = guard.live_keys(with_hold, LATER[-1]), guard.live_keys(without, LATER[-1])
print("readings missing on 1 November because of the hold:", len(there - here))
print("readings kept on 1 November that NOAA has withdrawn:", len(here - there))
print("tanks called on 1 November, in both:", len(called(guarded)))

held.clear()  # the release, once someone has looked: the next load finds the file and takes it
recover.build_nights(guarded, [LATER[-1]], hold=held)
recover.build_nights(work / "once", [LATER[-1]])  # one load of every file, and one build
print("live readings after the release:", f"{recover.live_readings(guarded):,}")
same = recover.tables_digests(guarded) == recover.tables_digests(work / "once")
print("all three tables equal one load and one build:", "yes" if same else "no")
assert same
