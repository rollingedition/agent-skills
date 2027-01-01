"""Count the rows of one change file by kind, and print its first three lines as they are written. The file ends on
3 October, and its counts are the chapter's first numbers: 164 inserts, and no updates or deletes."""
import csv
from collections import Counter

from lib import files

# The file is named by its dates, and the chapter names a file by its end date.
f = next(f for f in files.change_files() if f["end"] == "2026-10-03")
with open(f["path"], newline="") as handle:
    rows = list(csv.DictReader(handle))
kinds = Counter(row["kind"] for row in rows)
print("file:", f["file"])
for kind in ("insert", "update", "delete"):   # fixed order, so a kind the file lacks still prints as 0
    print(f"{kind} rows:", kinds[kind])
print("first three lines:")
for line in f["path"].read_text().splitlines()[:3]:
    print(line)
