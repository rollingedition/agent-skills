"""A schedule at 06:00 UTC requests, each morning, the change files that end before that day and are not loaded. The
build after the file ending 14 December fails, and its partition still counts as loaded, so the next four mornings skip
while the refill list stays as the build before left it. Running the dbt assets alone builds the newest loaded night."""
from lib import runtime

work = runtime.apply(runtime.scratch("what-runs-tonight"))

import dagster as dg  # noqa: E402

from lib import files, orchestrate as o  # noqa: E402

defs = o.definitions(work, plant_test=True)  # one more dbt test, which fails only while fail_build is set
load = defs.get_assets_def(dg.AssetKey("change_file"))
job = defs.resolve_job_def("nightly_refill")
inst = o.instance(work)
before = [f["end"] for f in files.change_files() if f["end"] < "2026-12-14"]
with o.quiet():
    waiting = len(o.tick(defs, inst, 15).run_requests)  # as on a first morning
    for key in before[:-1]:
        dg.materialize([load], partition_key=key, instance=inst)
    job.execute_in_process(partition_key=before[-1], instance=inst)  # the last good build
    requested = o.tick(defs, inst, 15).run_requests
    good = o.built(work)
    o.PLANT["fail_build"] = True
    run = job.execute_in_process(partition_key=requested[0].partition_key, instance=inst, raise_on_error=False)
    ticks = {day: o.tick(defs, inst, day) for day in range(16, 21)}
print(f"files waiting if nothing were loaded: {waiting}")
print(f"tick 15 December requests: {', '.join(r.partition_key for r in requested)}")
print(f"its run: {'succeeded' if run.success else 'failed'}")
print(f"its partition: {'loaded' if requested[0].partition_key in o.loaded(inst, load) else 'missing'}")
print(f"mornings in December that skip: {', '.join(str(day) for day, tick in ticks.items() if tick.skip_message)}")
print(f"reason on 16 December: {ticks[16].skip_message}")
print(f"tick 20 December requests: {', '.join(r.partition_key for r in ticks[20].run_requests)}")
assert o.built(work) == good  # the failed build left the list, and the record of files taken in, as they were
print(f"newest file in the list after the failure: {good[0]}")
o.PLANT["fail_build"] = False  # the cause is fixed
with o.quiet():
    defs.resolve_job_def("build_newest_night").execute_in_process(instance=inst)  # the dbt assets alone, no partition
print(f"newest file in the list after the dbt assets ran alone: {o.built(work)[0]}")
