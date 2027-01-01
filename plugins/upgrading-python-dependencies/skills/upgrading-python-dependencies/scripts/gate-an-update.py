"""The gate applied to the eight updates waiting for the company, and to python-dateutil asked for alone.

lib/updates.py and lib/gate.py collect each update's evidence, and gate.verdict() reads it. The planner's updates run
with the company's own days unless a row says otherwise. The last row takes the two updates that merge, together.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, updates

REPAIRED = gate.repaired(gate.HELPER)            # chapter 6 took the decorator out before any update
DAYS = gate.COMPANY_DAYS
# Each row: the update, the pins it starts from, the pins it moves to, the helper it runs with, the company's days.
PLANNER = [
    ("cachetools 7.3.3 to 8.0.0", "old", "o-cache", REPAIRED, DAYS),
    ("cachetools 7.3.3 to 8.0.0, helper before its repair", "old", "o-cache", gate.HELPER, DAYS),
    ("holidays 0.109 to 0.111, no company dates", "old", "h111", REPAIRED, None),
    ("holidays 0.109 to 0.111, with the company's dates", "old", "h111", REPAIRED, DAYS),
    ("python-dateutil 4.0.0, after holidays 0.111", "h111", "h111-d4", REPAIRED, DAYS),
    ("phonenumbers 9.0.45 to 9.0.46", "old", "o-phone", REPAIRED, DAYS),
    ("sqlglot 30.31.0 to 30.36.0", "old", "o-sqlglot-36", REPAIRED, DAYS),
    ("cachetools and holidays together", "old", "h111-cache", REPAIRED, DAYS),
]
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    stored = gate.planner_lines(envs.build_env("old", envs.PINS["old"], root))   # chapter 5's stored plan
    queue = {label: gate.planner_evidence(stored, envs.PINS[base], envs.PINS[new], root, helper, days)
             for label, base, new, helper, days in PLANNER}
    queue["XGBoost 3.4.1 to 3.5.0"], seed_only = updates.xgboost_lists(root)
queue["python-dateutil 4.0.0, asked alone"] = updates.dateutil_alone()
queue["idna 3.3 to 3.15"] = updates.report_builder("idna", "3.15")
queue["pygments 2.7.4 to 2.20.0"] = updates.report_builder("pygments", "2.20.0")

for label, update in queue.items():
    verdict, reason = gate.verdict(update)
    print(f"{label}, verdict: {verdict}")
    print(f"{label}, reason: {reason}")
    print(f"{label}, changed lines: {len(update['changed'])}")
print("XGBoost, visits changed on the list:", queue["XGBoost 3.4.1 to 3.5.0"]["decisions"])
print("XGBoost, visits changed by the training seed alone, fewest:", min(seed_only))
print("XGBoost, visits changed by the training seed alone, most:", max(seed_only))
print("idna 3.3, advisory records:", updates.records_on("idna", "3.3"))
print("pygments 2.7.4, advisory records:", updates.records_on("pygments", "2.7.4"))
