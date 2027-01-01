"""Set the dealer's log for T076 beside its snapshot. The log has a K-factor typed as 45.0 and corrected to 7.0 the same
day, and no build ran between the two, so the snapshot never held 45.0. The last part runs a full refresh, which leaves
every version alone, and then drops the table. A check of each tank's first version finds what that lost."""
from lib import runtime

work = runtime.apply(runtime.scratch("changes-between-snapshots"))

from lib import dealer, history as h, nightly  # noqa: E402
from lib import warehouse as w  # noqa: E402

# Tanks whose oldest version starts after the day the tank was filled, so some of the burn has no K-factor.
LATE_STARTS = """select count(*) from (select min(dbt_valid_from) as first_start,
    arg_min(filled_on, dbt_valid_from) as filled_on from main.dealer_tanks_snapshot group by tank_id)
    where first_start > filled_on"""

kept = h.keep_history(work)
base = next(t for t in dealer.base_tanks() if t["tank_id"] == "T076")
print("T076, K-factor on 1 October, in the dealer's log:", base["k_factor"])
entries = [(day, value) for day, tank, kind, value in dealer.EVENT_LOG if tank == "T076"]
for n, (day, value) in enumerate(entries, start=1):
    print(f"T076, log entry {n}, {day}, K-factor:", value)
versions = h.versions(kept, "T076")
(k1, from1, to1), (k2, from2, _) = versions
print("snapshot, T076, first version K-factor:", k1)
print("snapshot, T076, first version valid to:", to1)
print("snapshot, T076, second version K-factor:", k2)

held = h.snapshot_rows(kept)
print("versions held, before the table was dropped:", held)
print("first versions that start after the fill day, before:", h.read(kept, LATE_STARTS)[0][0])
ok, _, error = nightly.build(h.NIGHT, full_refresh=True)
assert ok, error
assert h.snapshot_rows(kept) == held and h.versions(kept, "T076") == versions   # a full refresh changes nothing here

with w.connect() as con:
    con.execute("drop table main.dealer_tanks_snapshot")
ok, _, error = nightly.build(h.NIGHT)                    # the next build starts the snapshot again, from the export
assert ok, error
print("versions held, after the table was dropped and built again:", h.snapshot_rows(kept))
print("first versions that start after the fill day, after:", h.read(kept, LATE_STARTS)[0][0])
print("called, 29 November, after the table was dropped and built again:",
      sum(called for *_, called in h.refill_list(kept).values()))
