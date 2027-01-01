"""Asks DuckDB for its version from two sides: from this book's Python, and from inside dbt, where a model calls version().
The two should be equal. It then reads the storage version of the warehouse file, which sets the oldest DuckDB that can
open it."""
from lib import runtime

work = runtime.apply(runtime.scratch("which-duckdb-runs-dbt"))

from pathlib import Path  # noqa: E402

import duckdb  # noqa: E402

from lib import change as c, warehouse as w  # noqa: E402

c.switch_project(Path(work))
# A one-line model, built alone, so that the question runs inside dbt and through the driver that dbt loads.
(Path(work) / "project" / "models" / "version_probe.sql").write_text("select version() as duckdb_version\n")
ok, _, error = w.dbt(["build", "--select", "version_probe"])
assert ok, error
database = Path(work) / "warehouse.duckdb"
inside = c.read(database, "select duckdb_version from main.version_probe")[0][0]
storage = c.read(database, "select tags['storage_version'] from duckdb_databases() where database_name = 'warehouse'")[0][0]
print("DuckDB in this book's Python:", duckdb.__version__)
print("DuckDB inside dbt:", inside.removeprefix("v"))
print("storage version of the warehouse file:", storage)
assert inside == f"v{duckdb.__version__}"
