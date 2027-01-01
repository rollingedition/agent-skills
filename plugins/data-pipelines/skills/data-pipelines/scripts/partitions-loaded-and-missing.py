"""Load the season with one partition for each change file, holding two files back, and let the partitions name what is
missing. Then fill the two. Each fill builds for the newest night in the warehouse, and the tables end equal to those of
one load and one build made without Dagster."""
from lib import runtime

work = runtime.apply(runtime.scratch("partitions-loaded-and-missing"))

from datetime import date  # noqa: E402

import dagster as dg  # noqa: E402

from lib import files, incremental, orchestrate as o, warehouse as w  # noqa: E402

HELD = ("2026-10-12", "2026-11-29")  # we hold these back; NOAA sent both on time
KEYS = [f["end"] for f in files.change_files()]
FIRST, LAST = date(2026, 10, 2), date(2026, 12, 30)  # the end dates of the season's first and last files
defs = o.definitions(work)
load = defs.get_assets_def(dg.AssetKey("change_file"))
job = defs.resolve_job_def("nightly_refill")
inst = o.instance(work)
inst.add_dynamic_partitions(o.CHANGE_FILES.name, KEYS)
with o.quiet():
    for key in KEYS:
        if key not in HELD:
            dg.materialize([load], partition_key=key, instance=inst)  # the load alone: no build yet
print(f"partitions: {len(KEYS)}")
print(f"days with no file: {(LAST - FIRST).days + 1 - len(set(KEYS))}")
print(f"loaded before the fills: {len(o.loaded(inst, load))}")
print(f"missing before the fills: {', '.join(sorted(set(KEYS) - o.loaded(inst, load)))}")
with o.quiet():
    for key in HELD:
        job.execute_in_process(partition_key=key, instance=inst)  # the load, then the build
print(f"night that both fills built for: {', '.join(sorted(set(o.BUILT)))}")
print(f"loaded after the fills: {len(o.loaded(inst, load))}")
print(f"missing after the fills: {len(set(KEYS) - o.loaded(inst, load))}")

with w.connect() as con:
    filled = incremental.digests(con)
plain = o.plain_build(work, KEYS[-1])
for name in ("readings", "station_days", "refill_list"):
    assert filled[name] == plain[name], name
print("tables equal to one build without Dagster: readings, station_days, refill_list")
