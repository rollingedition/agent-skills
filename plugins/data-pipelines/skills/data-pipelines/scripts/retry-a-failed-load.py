"""Two loads fail, and Dagster tries each up to three times. The file ending 3 October fails twice at its commit, after
its rows are written: each new try starts with none of them in the table, and the third loads the file once. The file
ending 4 October holds a word where a number belongs, so every try fails, and the next tick requests it again."""
from lib import runtime

work = runtime.apply(runtime.scratch("retry-a-failed-load"))

import dagster as dg  # noqa: E402

from lib import orchestrate as o, warehouse as w  # noqa: E402

DROPPED, BAD = "2026-10-03", "2026-10-04"
o.PLANT["commit"] = {DROPPED: 2}  # the first two commits fail
defs = o.definitions(work)
o.plant_bad_value(work, BAD)
load = defs.get_assets_def(dg.AssetKey("change_file"))
inst = o.instance(work)
inst.add_dynamic_partitions(o.CHANGE_FILES.name, [DROPPED, BAD])
with o.quiet():
    runs = {key: dg.materialize([load], partition_key=key, instance=inst, raise_on_error=False)
            for key in (DROPPED, BAD)}
    requested = [r.partition_key for r in o.tick(defs, inst, 16).run_requests]
with w.connect() as con:
    for key, run in runs.items():
        print(f"{key} run: {'succeeded' if run.success else 'failed'}")
        print(f"{key} tries: {len(o.TRIES[key])}")
        print(f"{key} rows as each try began: {', '.join(map(str, o.TRIES[key]))}")
        print(f"{key} rows at the end: {o.rows_loaded(con, key)}")
failure = next(e for e in runs[BAD].all_events if e.is_step_failure).event_specific_data.error
while failure.cause:  # DuckDB's own error is the innermost one
    failure = failure.cause
print(f"{BAD} error: {failure.message.split(': ', 1)[1].split(' when ')[0]}")
print(f"next tick requests {BAD}: {'yes' if BAD in requested else 'no'}")
print(f"next tick requests {DROPPED}: {'yes' if DROPPED in requested else 'no'}")
