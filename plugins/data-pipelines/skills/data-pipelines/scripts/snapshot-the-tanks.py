"""Keep the dealer's tanks as a dbt snapshot over the season's builds, and print two tanks' versions. T203's K-factor changed
on 4 November, so it has two versions. T134 was removed on 20 November, so its first version closes that day. Each date
is the dealer's own updated_on, never the time of a build."""
from lib import runtime

work = runtime.apply(runtime.scratch("snapshot-the-tanks"))

from lib import history as h, nightly  # noqa: E402

kept = h.keep_history(work)
print("the snapshot's first build:", nightly.season_plan()[0])
print("versions held, 29 November:", h.snapshot_rows(kept))
(k1, from1, to1), (k2, from2, to2) = h.versions(kept, "T203")
print("T203, K-factor, first version:", k1)
print("T203, first version valid from:", from1)
print("T203, first version valid to:", to1)
print("T203, K-factor, second version:", k2)
print("T203, second version valid from:", from2)
assert to1 == from2                       # the closed version ends on the day the new one begins
(removed1, start1, end1), (removed2, start2, _) = h.read(kept, """select removed_on, cast(dbt_valid_from as date),
    cast(dbt_valid_to as date) from main.dealer_tanks_snapshot where tank_id = 'T134' order by dbt_valid_from""")
print("T134, first version valid from:", start1)
print("T134, first version valid to:", end1)
print("T134, removed on, second version:", removed2)
assert removed1 is None and start2 == end1
