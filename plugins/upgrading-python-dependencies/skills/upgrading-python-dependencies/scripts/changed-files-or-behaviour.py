"""Which updates changed a file, and what each change was traced to. A pull request counts once, under its strongest
cause: library, then version line only, then ours, then unclear."""
from pathlib import Path

import lib  # first: fixes the threads and seeds
from lib import record

HERE = Path(__file__).resolve().parent
rows = record.load_updates(HERE / "data" / "record" / "updates.csv")
RANK = ["library", "version line only", "ours", "unclear"]

changed = [r for r in rows if r["changed_code"] == "yes" or r["changed_outputs"] == "yes"]
updates = {}
for row in changed:
    key = (row["book"], row["pull_request"])
    cause = row["cause"]
    entry = updates.setdefault(key, {"cause": cause, "packages": []})
    if RANK.index(cause) < RANK.index(entry["cause"]):
        entry["cause"] = cause
    # A package can move with the one that caused the change; the record calls its own cause unclear.
    mark = " (unclear)" if cause == "unclear" else ""
    entry["packages"].append(f"{row['package']} {row['to_version']}{mark}")

print(f"updates with changed files: {len(updates)}")
for cause in RANK[:3]:
    count = sum(1 for u in updates.values() if u["cause"] == cause)
    print(f"updates by cause, {cause}: {count}")

releases = record.changed_releases(rows, kind="example")
print(f"releases with a library cause that changed an example: {len(releases)}")

unclear = {(r["package"], r["to_version"]) for r in rows if r["cause"] == "unclear"}
print(f"releases with an unclear cause: {len(unclear - set(releases))}")

for (book, pull), u in sorted(updates.items(), key=lambda item: (RANK.index(item[1]["cause"]), item[0])):
    print(f"{u['cause']}: {book} pull request {pull}: {', '.join(sorted(set(u['packages'])))}")
