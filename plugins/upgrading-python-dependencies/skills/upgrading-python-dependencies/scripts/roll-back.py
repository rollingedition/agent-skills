"""A rollback rehearsed in one folder: the old pins, then the rollout's pins for every site, then the old pins again.

Between the switch and the way back, dispatch rings each contact that the plan gives as a valid number. The counts at
the end are what the old pins can't undo.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, planlines


def calls(lines: list[str]) -> list[str]:
    """The visits that dispatch rings about: every visit whose contact is a valid number."""
    return [name for name, line in planlines.label_lines(lines) if name != "report" and "INVALID(" not in line]


plans = {}
with tempfile.TemporaryDirectory() as folder:
    for moment, pins in (("before", "old"), ("switched", "rollout"), ("restored", "old")):
        live = envs.build_env("live", envs.PINS[pins], Path(folder))        # the same folder, emptied and built again
        plans[moment] = gate.planner_lines(live, gate.COMPANY_DAYS)
    undated = gate.planner_lines(live)                                      # still the old pins, without the file

away = [name for name, _, _ in planlines.changed(plans["restored"], plans["switched"])]
print("changed lines after the switch:", len(planlines.changed(plans["before"], plans["switched"])))
print("changed lines after the rollback:", len(planlines.changed(plans["before"], plans["restored"])))
print("calls made from the switched plan:", len(calls(plans["switched"])))
print("calls to a contact that the restored plan marks INVALID:",
      len(set(calls(plans["switched"])) - set(calls(plans["restored"]))))
print("visits whose line the restored plan contradicts:", ", ".join(away))
print("calls that the restored plan would make again:", len(calls(plans["restored"])))
print("changed lines on the old pins if the company's dates went too:",
      len(planlines.changed(plans["restored"], undated)))
