"""A shadow run: the day's sites on the old pins and on the rollout's pins, before any site switches.

The day's sites are the six stored rows and one more, for Wharf on Mar 15, 2027 at 12:15. It is typed first in a
compact form, then in the file's own form. The rollout's pins are the new ones, with sqlglot kept at 30.31.0.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, planlines

STORED = (envs.EXAMPLES / "case" / "sites.csv").read_text(encoding="utf-8")
ROW = "Wharf,GB,ENG,Europe/London,{typed},4,020 7946 0123,GB\n"

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    pythons = {label: envs.build_env(name, envs.PINS[name], root)
               for label, name in (("old pins", "old"), ("rollout pins", "rollout"))}
    for form, typed in (("compact", "20270315121500"), ("retyped", "2027-03-15T12:15")):
        sites = root / f"{form}.csv"
        sites.write_text(STORED + ROW.format(typed=typed), encoding="utf-8")
        plans = {}
        for label, python in pythons.items():
            try:
                plans[label] = gate.planner_lines(python, gate.COMPANY_DAYS, sites)
            except gate.PlannerStopped as stopped:
                print(f"{form} row, {label}: stopped, no plan, {stopped}")
                continue
            print(f"{form} row, {label}, lines: {len(plans[label])}")
            print(f"{form} row, {label}, time of the visit:", dict(planlines.label_lines(plans[label]))["Wharf 5"].split()[2])
        if len(plans) == 2:
            changed = [name for name, _, _ in planlines.changed(*plans.values())]
            print(f"{form} row, changed lines: {len(changed)}")
            print(f"{form} row, lines that changed: {', '.join(changed)}")
