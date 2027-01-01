"""An update that merges, broken in one way at a time: each row but the first should stop at the gate.

The update is cachetools 8.0.0. The line with two causes and the planner that stops are real runs, on a sites file
with one row changed. The rest change one piece of the evidence.
"""
import tempfile
from datetime import date
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, planlines

SITES = (envs.EXAMPLES / "case" / "sites.csv").read_text(encoding="utf-8")
HELPER = gate.repaired(gate.HELPER)

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    old = envs.build_env("old", envs.PINS["old"], root)
    stored = gate.planner_lines(old)

    def run(base: str, new: str, typed: str, instead: str) -> dict:
        """The evidence for a move between two sets of pins, on a sites file with TYPED in place of INSTEAD."""
        sites = root / "sites.csv"
        sites.write_text(SITES.replace(instead, typed), encoding="utf-8")
        return gate.planner_evidence(gate.planner_lines(old, None, sites), envs.PINS[base], envs.PINS[new], root, HELPER,
                                     gate.COMPANY_DAYS, sites)

    good = gate.planner_evidence(stored, envs.PINS["old"], envs.PINS["o-cache"], root, HELPER)
    two_causes = run("h111", "h111-d4-phone", "49 030 23125 512", "030 23125 417")     # Hafen, with Marktplatz's number
    stopped = run("h111", "h111-d4", "20270315121500", "2027-01-05T08:30")             # Wharf, with a compact time

extra_visit = planlines.changed(stored, [*stored[:-1], stored[0], stored[-1]])         # one more visit for Hafen
broken = {
    "nothing broken": good,
    "a line with two causes": two_causes,
    "a visit added": {**good, "changed": [name for name, _, _ in extra_visit]},
    "the planner stops": stopped,
    "no advisory answer": {**good, "missing": gate.pin_advisories({"idna": "3.7"})[1]},
    "last week's advisory answer": {**good, "missing": gate.pin_advisories({"cachetools": "8.0.0"}, date(2027, 1, 7))[1]},
    "a release a day old": {**good, "days_old": gate.days_old({"phonenumbers": "9.0.46"}, date(2026, 12, 22))},
    "no test ran": {**good, "tests_failed": None},
}
for label, update in broken.items():
    print(f"{label}: {', '.join(gate.verdict(update))}")
print("updates broken:", len(broken) - 1)
print("broken updates that merge:", sum(gate.verdict(update)[0] == "merge" for update in broken.values()) - 1)
