"""The rollout by country, each step run as the company would run it: the switched countries' sites on the rollout's
pins, the others on the old pins, and the two outputs joined into one plan.

Each step's plan is compared with the plan before it. Germany's step is a trial: it waits for the answer about Hafen,
so the sites stay on the old pins. The rollout's pins are the new ones, with sqlglot kept at 30.31.0 for the report.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, planlines, rollout

STEPS = {"IN": "India", "GB": "Britain", "US": "New York", "DE": "Germany"}
switched, changed_sites = [], set()
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    old, new = (envs.build_env(name, envs.PINS[name], root) for name in ("old", "rollout"))
    before = gate.planner_lines(old, gate.COMPANY_DAYS)
    for country, name in STEPS.items():
        switched.append(country)
        plan = rollout.step_plan(old, new, switched, root)
        changed = [line for line, _, _ in planlines.changed(before, plan)]
        changed_sites |= {line.split()[0] for line in changed}
        reports = [line for label, line in planlines.label_lines(plan) if label == "report"]
        print(f"{name}'s step, sites:", ", ".join(rollout.sites_in(country)))
        print(f"{name}'s step, visits in the joined plan:", len(plan) - len(reports))
        print(f"{name}'s step, report lines in the joined plan:", len(reports))
        print(f"{name}'s step, changed lines:", len(changed))
        before = plan
    undated = planlines.changed(gate.planner_lines(old), gate.planner_lines(new))
print("Bazaar's changed lines, had the company's dates been left out:", sum(n.startswith("Bazaar") for n, _, _ in undated))
print("sites on the rollout's pins while Germany waits:", sum(len(rollout.sites_in(c)) for c in switched[:-1]))
print("the report's sqlglot at every step:", envs.PINS["rollout"]["sqlglot"])
rollout.draw_steps(["before", "India", "Britain", "New York", "Germany (waits)"], [rollout.sites_in(c) for c in STEPS],
                   changed_sites, 1, {"Bazaar": "the company's dates"}, "one-country-first")
