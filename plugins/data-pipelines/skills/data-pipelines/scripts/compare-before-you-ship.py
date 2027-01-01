"""Builds 30 December twice from one season's files and snapshot history: as the pipeline ships, and on a copy of the same
warehouse with the keep-flagged edit laid on. What differs is the edit's effect. A fresh database, with no edit, shows why
both builds need the season's history."""
from lib import runtime

work = runtime.apply(runtime.scratch("compare-before-you-ship"))

from pathlib import Path  # noqa: E402

from lib import change as c  # noqa: E402

root = Path(work)
shipped = c.build_nights(root / "shipped", c.season_nights())
edited = c.copy_warehouse(shipped, root / "edited", fault=c.KEEP_FLAGGED)
c.build_night()                                              # 30 December again, on the copy, with the edit
fresh = c.build_nights(root / "fresh", [c.NIGHT])            # 30 December alone: one version of each tank

moves = c.moves_between(shipped, edited)
print("station-days that gain degree days:", moves["gained"])
print("of those, with a flagged reading:", moves["flagged"])
print("station-days changed in any other way:", moves["changed"])
print("station-days in one build only:", moves["lone_days"])
print("tanks on the shipped list:", len(c.refill_list(shipped)))
print("tanks on one list only:", len(moves["lone_tanks"]))
print("tanks with any figure changed:", moves["tanks"])
print("tanks whose due day moves:", len(moves["moved"]))
for tank, before, after, gained in moves["moved"]:
    print(f"{tank}, due day: from {before} to {after}")
    print(f"{tank}, station-days gained at its station in the season: {gained}")
for name, path in (("shipped", shipped), ("edited", edited)):    # T216 is the tank that gains a due day
    burned = c.read(path, "select gallons_burned from main.refill_list where tank_id = 'T216'")[0][0]
    print(f"T216, gallons burned, {name}: {burned:.1f}")
for name, path in (("shipped", shipped), ("edited", edited), ("fresh database, no edit", fresh)):
    print(f"tanks called, {name}:", sum(is_called for _, is_called in c.refill_list(path).values()))
for name, path in (("shipped", shipped), ("fresh database", fresh)):
    print(f"snapshot versions, {name}:", c.read(path, "select count(*) from main.dealer_tanks_snapshot")[0][0])
# Both builds hold the same snapshot and the same readings, so the edit is the only difference between them.
for table in ("select tank_id, k_factor, dbt_valid_from, dbt_valid_to from main.dealer_tanks_snapshot",
              "select * from main.readings"):
    assert c.digest(shipped, table) == c.digest(edited, table)
assert moves["flagged"] == moves["gained"] and all(gained > 0 for *_, gained in moves["moved"])
