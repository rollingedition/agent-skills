"""Build 27 November, then 29 November with a station_days that reads the quality flag as a number. The build stops at
station_days, and refill_list keeps the rows it had on 27 November. With the model put back, dbt retry runs station_days,
refill_list and the tests skipped with them, and the list then equals a clean build's: the digests are equal."""
from lib import runtime

work = runtime.apply(runtime.scratch("retry-what-failed"))

from pathlib import Path  # noqa: E402

from lib import recover  # noqa: E402
from lib import warehouse as w  # noqa: E402

NIGHTS = ["2026-10-02", "2026-11-27", "2026-11-29"]  # 2 October is before the K-factor changed, so the snapshot keeps the old K
clean, faulty = Path(work) / "clean", Path(work) / "faulty"
recover.build_nights(clean, NIGHTS)
clean_digests = recover.tables_digests(clean)

built = recover.build_nights(faulty, NIGHTS[:2])
assert all(ok for ok, *_ in built.values())
list_27 = recover.tables_digests(faulty)["refill_list"]
print("called on the list built for 27 November:", recover.list_called(faulty)[0], "of", recover.list_called(faulty)[1])

ok, nodes, error = recover.build_nights(faulty, NIGHTS[2:], fault=recover.FAULT)["2026-11-29"]
names = recover.node_names(faulty)  # each test's name, as dbt's manifest gives it
print("build for 29 November succeeded:", "yes" if ok else "no")
print("station_days:", nodes[[k for k in nodes if k.endswith(".station_days")][0]])
print("readings is up to date:", "yes" if recover.tables_digests(faulty)["readings"] == clean_digests["readings"] else "no")
print("refill_list still equals the one from 27 November:", "yes" if recover.tables_digests(faulty)["refill_list"] == list_27 else "no")
assert not ok and recover.tables_digests(faulty)["refill_list"] == list_27
assert recover.tables_digests(faulty)["readings"] == clean_digests["readings"]

print("skipped by the failed build:", ", ".join(recover.run_nodes(nodes, names, "skipped")))
recover.make_project(faulty)  # the model put back: the project as chapter 10 has it
with recover.quiet():
    ok, nodes, error = w.dbt(["retry"], vars={"night": "2026-11-29"})  # the retry needs the night again: refill_list reads it
print("retry succeeded:", "yes" if ok else "no")
print("retry ran:", ", ".join(recover.run_nodes(nodes, names)))
assert not any(k.endswith(".readings") or k.endswith(".dealer_tanks_snapshot") for k in nodes)
assert recover.tables_digests(faulty)["refill_list"] == clean_digests["refill_list"]
print("called on the list after retry:", recover.list_called(faulty)[0], "of", recover.list_called(faulty)[1])
print("refill_list equal to a clean build's:", "yes" if recover.tables_digests(faulty)["refill_list"] == clean_digests["refill_list"] else "no")
