"""What DuckDB's MERGE did on 1.5.2, 2.0.0 and 2.0.1 when one target row matched two source rows, and when none did.

The results were recorded from the PyPI wheels (recordings/record_duckdb.py). No DuckDB runs here.
"""
import json
from pathlib import Path

import lib  # first: fixes the threads and seeds

RECORDED = Path(__file__).resolve().parent / "data" / "recorded" / "duckdb" / "results.json"
results = json.loads(RECORDED.read_text(encoding="utf-8"))

for version in sorted(results, key=lambda v: tuple(map(int, v.split(".")))):
    shapes = results[version]["shapes"]
    print(f"duckdb {version} version: {results[version]['duckdb']}")
    repeated = shapes["repeated"]
    if repeated["error"]:
        print(f"duckdb {version}, one target row matched twice: error {repeated['message'].split(':')[0]}")
    else:
        print(f"duckdb {version}, one target row matched twice: returned {repeated['returned']}")
    unique = shapes["unique"]
    print(f"duckdb {version}, no target row matched twice: returned {unique['returned']}")
