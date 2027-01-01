"""Count the releases that a newer one replaced within three days, for idna and pygments, over every release in
release_times.csv. The rule: a final release counts when the next final release of its package, in version order, was
uploaded less than three days after it (PyPI's upload times, UTC). Pre-releases are left out. A bot that holds each
release for three days takes it three days after upload, so a counted release is one such a bot would take, and a
newer one would replace it less than three days later. The table covers each package's history up to Dec 31, 2026, so the counts are for that
period. releases.csv isn't used: it holds the versions the chapters chose, so its gaps mean nothing here."""
from lib.uvrun import DATA
import csv
from datetime import datetime, timedelta

from packaging.version import Version

WAIT = timedelta(days=3)
with (DATA / "index" / "release_times.csv").open(encoding="utf-8", newline="") as fh:
    rows = list(csv.DictReader(fh))
total_pairs = total_within = 0
for name in sorted({row["package"] for row in rows}):
    releases = sorted(((Version(row["version"]), datetime.fromisoformat(row["upload_time"]))
                       for row in rows if row["package"] == name and not Version(row["version"]).is_prerelease),
                      key=lambda item: item[0])
    pairs = list(zip(releases, releases[1:]))  # each release with the next one
    within = [older for older, newer in pairs if newer[1] - older[1] < WAIT]
    print(f"{name}, final releases that have a newer one:", len(pairs))
    print(f"{name}, of which the newer one came within three days:", len(within))
    total_pairs += len(pairs)
    total_within += len(within)
print("both packages, final releases that have a newer one:", total_pairs)
print("both packages, of which the newer one came within three days:", total_within)
