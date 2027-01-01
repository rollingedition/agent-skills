"""Bazaar's second visit on the new pins with no company days, with one of them, and with the whole file; then the old
pins with the whole file. Each plan is compared with the stored plan, which the old pins made without the file.

Then two checks on the file: chapter 5's snapshot test, on holidays 0.111, and the days of 2027 on which holidays
0.109 and 0.111 disagree about Maharashtra.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import companydays, envs, gate, planlines

DAYS = gate.COMPANY_DAYS
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    old, new, h111 = (envs.build_env(name, envs.PINS[name], root) for name in ("old", "new", "h111"))
    only_added = root / "only-added.csv"                      # the header and the first row: Mar 22 is a holiday
    only_added.write_text("".join(DAYS.read_text(encoding="utf-8").splitlines(keepends=True)[:2]), encoding="utf-8")
    stored = gate.planner_lines(old)
    runs = {
        "new pins, no company dates": gate.planner_lines(new),
        "new pins, Mar 22 added": gate.planner_lines(new, only_added),
        "new pins, the company's dates": gate.planner_lines(new, DAYS),
        "old pins, the company's dates": gate.planner_lines(old, DAYS),
    }
    for label, lines in runs.items():
        bazaar = dict(planlines.label_lines(lines))["Bazaar 2"]
        print(f"Bazaar's second visit, {label}: {bazaar.split()[1]}")
        print(f"changed lines, {label}: {len(planlines.changed(stored, lines))}")
    for label, given in (("without the file", False), ("with the file", True)):
        print(f"snapshot test on holidays 0.111, {label}:", companydays.snapshot_result(old, h111, root / label, given))
    for label, days in (("without the file", None), ("with the file", DAYS)):
        apart = companydays.days_apart(old, h111, days)
        print(f"days of 2027 on which the releases disagree, {label}: {len(apart)}")
        if apart:
            print("those days:", ", ".join(apart))
