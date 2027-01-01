"""Hold the planner's date reader to two rules. Fourteen digits are read as typed or rejected: the old pins break it,
and the new pins meet it by rejecting every one. The usual form, with its T, is read as typed: both sets meet it."""
import tempfile
from collections import Counter
from pathlib import Path

import lib  # first: fixes the threads and seeds
from lib import envs
from lib.typed_reads import KINDS, draw_misreads, minute_rows

RELEASES = {"old": "old pins", "new": "new pins"}
rows, usual, search = {}, {}, {}

with tempfile.TemporaryDirectory() as root:
    for name in RELEASES:
        python = envs.build_env(name, envs.PINS[name], Path(root))   # the release set's own dateutil, nothing else
        envs.lend_runtime(python, ["hypothesis"])                     # only Hypothesis comes from the runtime
        rows[name] = minute_rows(python)                              # all 1,440 minutes, typed as fourteen digits
        usual[name] = envs.run_in_env(python, "case/typed_times.py", ["usual"]).stdout.strip()   # with the T
        found = envs.run_in_env(python, "case/typed_times.py", ["search"])   # Hypothesis, 100 draws a rule
        assert found.returncode == 0, found.stderr
        search[name] = dict(line.split(": ", 1) for line in found.stdout.splitlines())

print("minutes in the day:", len(rows["old"]))
for name, title in RELEASES.items():
    counts = Counter(row[2] for row in rows[name])
    for kind, label in KINDS.items():
        print(f"{title}, fourteen digits, {label}: {counts[kind]}")
    print(f"{title}, usual form, read as typed: {usual[name]}")
    print(f"{title}, Hypothesis on fourteen digits: rule {search[name]['fourteen digits']}")
    print(f"{title}, Hypothesis on the usual form: rule {search[name]['usual form']}")

first = next(row for row in rows["old"] if row[2] == "misread")
print("first misread, old pins:", first[1])
print("first misread read as, old pins:", first[3].replace("T", " "))
print("smallest misread found by Hypothesis, old pins:", search["old"]["smallest misread"])
print("smallest misread found by Hypothesis, new pins:", search["new"]["smallest misread"])

draw_misreads(rows, {name: f"{title}: python-dateutil {envs.PINS[name]['python-dateutil']}"
                     for name, title in RELEASES.items()})
