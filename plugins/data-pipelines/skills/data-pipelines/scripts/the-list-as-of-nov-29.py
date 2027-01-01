"""Rebuild past nights in fresh databases, from the files that had arrived and the kept snapshot's versions. For 29
November the list calls neither T203 nor T232. A rebuilt 15 November shows what a later export does to a past night, and
the last two parts show 29 November without the history, and with the readings that came after it."""
from lib import runtime

work = runtime.apply(runtime.scratch("the-list-as-of-nov-29"))

from pathlib import Path  # noqa: E402

from lib import dealer, history as h, nightly, warehouse as w  # noqa: E402


def rebuild(name, night, chapter=7, history=True, **extra_vars):
    """Rebuild a night in a fresh database, with or without the kept history, and return the database's path."""
    folder = runtime.scratch(name)
    ok, _, error = nightly.rebuild_night(night, folder, chapter, str(kept) if history else None, extra_vars)
    assert ok, error
    return Path(folder) / "warehouse.duckdb"


kept = h.keep_history(work)
path = rebuild("rebuilt", h.NIGHT)
tanks = h.refill_list(path)
print("called, 29 November, rebuilt from the history:", sum(called for *_, called in tanks.values()), "of", len(tanks))
for tank in ("T203", "T232"):
    print(f"{tank}, gallons burned, 29 November:", f"{tanks[tank][0]:.1f}")
    assert not tanks[tank][2]

path = rebuild("mid-november", "2026-11-15")
before = h.refill_list(path)
with w.connect() as con:
    dealer.load_dealer(con, "2026-12-30")          # an export taken six weeks after the night
assert nightly.build("2026-11-15", exclude="dealer_tanks_snapshot")[0] and h.refill_list(path) == before
assert nightly.build("2026-11-15")[0]              # the same build with the snapshot step left in
after = h.refill_list(path)
print("tanks on the list, 15 November, snapshot step left out:", len(before))
print("tanks on the list, 15 November, snapshot step run on a later export:", len(after))
print("tanks that the later export took off:", ", ".join(sorted(before.keys() - after.keys())))

path = rebuild("no-history", h.NIGHT, history=False)   # the snapshot is built from the export alone
print("called, 29 November, with no history:", sum(called for *_, called in h.refill_list(path).values()))
print("T203, gallons burned, with no history:", f"{h.refill_list(path)['T203'][0]:.1f}")
print("T203, first version valid from, with no history:", h.versions(path, "T203")[0][1])

# Every file to 30 December, and a list that still stands for 29 November.
final = h.refill_list(rebuild("final", "2026-12-30", list_day=h.NIGHT))
print("T203, due day from the final readings, K in force:", final["T203"][1])
print("T232, due day from the final readings, K in force:", final["T232"][1])
today = h.refill_list(rebuild("today", "2026-12-30", chapter=6, history=False, list_day=h.NIGHT))
print("T203, due day from today's tables:", today["T203"][1])
