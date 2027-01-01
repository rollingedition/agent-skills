"""Count the pull requests a grouping rule would have merged into another. The rule: every update one book merged on one
calendar day is one group, so one pull request per book per day. A group of n updates saves n - 1 pull requests. This
counts a queue, not blocked updates: it doesn't show that the packages had to move together. The open pin moves are a
lower bound: open.csv lists only the pull requests still open when the record was made."""
from pathlib import Path

from lib import record

HERE = Path(__file__).resolve().parent
rows = record.load_updates(HERE / "data" / "record" / "updates.csv")
open_rows = record.load_updates(HERE / "data" / "record" / "open.csv")

# An update is one pull request in one book; a pull request can move several packages, so count it once.
merged = {}
for row in rows:
    merged[(row["book"], row["pull_request"])] = row["merged"][:10]
groups = {}
for (book, number), day in merged.items():
    groups.setdefault((book, day), []).append(number)

# A development build has .dev in its version; count the days on which one was merged, once per book.
builds = [row for row in rows if ".dev" in row["to_version"]]
moved = {}
for row in rows:
    moved.setdefault((row["book"], row["merged"][:10]), set()).add(row["package"])

saved = sum(len(numbers) - 1 for numbers in groups.values())
print("updates in the record:", len(merged))
print("book-days with an update:", len(groups))
print("book-days with more than one update:", sum(1 for numbers in groups.values() if len(numbers) > 1))
print("largest group, in updates:", max(len(numbers) for numbers in groups.values()))
print("most packages moved in one book-day:", max(len(packages) for packages in moved.values()))
print("pull requests the rule would have saved:", saved)
print("development builds merged:", len(builds))
print("packages with a development build:", len({row["package"] for row in builds}))
print("days with a development build merged:", len({(row["book"], row["merged"][:10]) for row in builds}))
print("open pin moves, a lower bound:", len(open_rows))
print("packages with an open pin move, a lower bound:", len({row["package"] for row in open_rows}))
print("open updates, a lower bound:", len({(row["book"], row["pull_request"]) for row in open_rows}))
assert len(merged) == 466
