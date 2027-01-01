"""Add a column to a scratch copy of a change file, as a source might, and load it under dlt's evolve contract and then
under freeze. Evolve adds the column. Freeze stops the load and leaves its package pending, to be aborted or fixed."""
from lib import runtime

work = runtime.apply(runtime.scratch("refuse-a-new-column"))

import csv  # noqa: E402

import duckdb  # noqa: E402
from dlt.pipeline.exceptions import PipelineStepFailed  # noqa: E402

from lib import dltload, files  # noqa: E402

FIRST = next(f["path"] for f in files.change_files() if f["end"] == "2026-10-03")  # the first file with rows
NEXT = next(f["path"] for f in files.change_files() if f["end"] == "2026-10-04")
WIDER = work / NEXT.name
with open(NEXT, newline="") as source, open(WIDER, "w", newline="") as copy:
    header, *rows = csv.reader(source)
    csv.writer(copy).writerows([header + ["unit"], *(row + ["tenths of a degree C"] for row in rows)])


def report(name, label):
    """Print the rows in the table, and whether it has the new column."""
    with duckdb.connect(str(work / "dlt" / f"{name}.duckdb"), read_only=True) as con:
        table = con.sql("select * from raw.reading_changes")
        print(f"{label}, rows: {len(table.fetchall()):,}")
        print(f"{label}, unit column in the table: {'yes' if 'unit' in table.columns else 'no'}")


for contract in ("evolve", "freeze"):
    pipe = dltload.pipeline(contract, work)
    pipe.run(dltload.resource(FIRST)).raise_on_failed_jobs()
    try:
        pipe.run(dltload.resource(WIDER), schema_contract={"columns": contract}).raise_on_failed_jobs()
    except PipelineStepFailed as err:
        print(f"{contract}, stopped with {type(err).__name__} at step {err.step}")
    report(contract, contract)
    print(f"{contract}, package left pending: {'yes' if pipe.has_pending_data else 'no'}")

# The stopped package blocks the pipeline: every later run tries it again first. Abort it, then load the file once more
# under evolve, as someone would who has read the change and accepts it.
pipe.abort_packages()
assert not pipe.has_pending_data
pipe.run(dltload.resource(WIDER), schema_contract={"columns": "evolve"}).raise_on_failed_jobs()
report("freeze", "freeze, then accepted")
