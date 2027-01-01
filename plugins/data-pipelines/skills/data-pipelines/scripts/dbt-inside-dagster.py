"""Dagster reads the dbt project's manifest file and makes each model and snapshot an asset, and each data test a check.
The table that the load fills is the load's own asset, so the build waits for the load. One run of the job then loads
the newest file and builds."""
from lib import runtime

work = runtime.apply(runtime.scratch("dbt-inside-dagster"))

import collections  # noqa: E402
import json  # noqa: E402

import dagster as dg  # noqa: E402

from lib import files, orchestrate as o  # noqa: E402

defs = o.definitions(work)
manifest = json.loads((work / "target" / "manifest.json").read_text())  # dbt's own list of the project, from dbt parse
kinds = collections.Counter(node["resource_type"] for node in manifest["nodes"].values())
print(f"models: {kinds['model']}")
print(f"snapshots: {kinds['snapshot']}")
print(f"data tests: {kinds['test']}")
print(f"unit tests: {len(manifest['unit_tests'])}")
dbt_assets = defs.resolve_assets_def(dg.AssetKey("readings"))  # one definition holds every dbt asset
print(f"dbt assets: {len(dbt_assets.keys)}")
print(f"asset checks: {len(dbt_assets.check_keys)}")

inst = o.instance(work)
keys = [f["end"] for f in files.change_files()]
inst.add_dynamic_partitions(o.CHANGE_FILES.name, keys)
load = defs.get_assets_def(dg.AssetKey("change_file"))
with o.quiet():
    for key in keys[:-1]:
        dg.materialize([load], partition_key=key, instance=inst)
    run = defs.resolve_job_def("nightly_refill").execute_in_process(partition_key=keys[-1], instance=inst)
order = [event.asset_key.to_user_string() for event in run.get_asset_materialization_events()]
assert order[0] == "change_file"  # the load comes before every dbt asset
print(f"assets made by one run: {len(order)}")
print(f"first asset made: {order[0]}")
print(f"checks passed: {sum(check.passed for check in run.get_asset_check_evaluations())}")
