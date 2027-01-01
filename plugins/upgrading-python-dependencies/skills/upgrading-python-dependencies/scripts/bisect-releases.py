"""For each changed line, find the first release that changes it. The lists are too short to halve, so every release listed
is run, in order, which also shows whether the change stays once it has appeared. holidays 0.110 needs python-dateutil 4.0.0, so its environment
also changes Hafen's line; it doesn't change Bazaar's, which is the line this search needs."""
from lib import envs, planlines  # first: fixes threads and seeds

import tempfile
from pathlib import Path

# line, its reference environment, and the releases after the reference, in order: (version, environment, what it is)
SEARCHES = {
    "Bazaar 2": ("old", [("0.110", "h110", "holidays 0.110 with python-dateutil 4.0.0"),
                         ("0.111", "h111", "holidays 0.111")]),
    "Hafen 2": ("h111", [("3.0.0", "d3", "python-dateutil 3.0.0 with holidays 0.111"),
                         ("4.0.0", "h111-d4", "python-dateutil 4.0.0 with holidays 0.111")]),
    "Marktplatz 1": ("old", [("9.0.46", "o-phone", "phonenumbers 9.0.46")]),
    "Marktplatz 2": ("old", [("9.0.46", "o-phone", "phonenumbers 9.0.46")]),
    "report": ("old", [("30.32.0", "o-sqlglot-32", "sqlglot 30.32.0"),
                        ("30.36.0", "o-sqlglot-36", "sqlglot 30.36.0")]),
}
ENVIRONMENTS = ["old", "h110", "h111", "d3", "h111-d4", "o-phone", "o-sqlglot-32", "o-sqlglot-36"]

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    runs = {}
    for env in ENVIRONMENTS:
        result = envs.run_in_env(envs.build_env(env, envs.PINS[env], root), "case/planner.py")
        assert result.returncode == 0, result.stderr
        runs[env] = result.stdout.splitlines()

for line, (reference, releases) in SEARCHES.items():
    found = None
    for version, env, what in releases:
        changed = [name for name, _, _ in planlines.changed(runs[reference], runs[env])]
        print(f"{what}: changes {', '.join(changed) or 'nothing'}")
        if line in changed and found is None:
            found = version
    print(f"first release that changes {line}:", found)
