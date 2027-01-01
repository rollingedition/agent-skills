"""Two packages that change one line. Hafen's visit of Mar 28, 2027 is planned from a one-row sites file that has
Marktplatz's contact. Each package alone changes one field of that line, and the two together give the new pins' line."""
from lib import envs  # first: fixes threads and seeds

import re
import tempfile
from pathlib import Path

ROW = "site,country,subdiv,tz,first_visit,weeks,contact,region\n"
ROW += "Hafen,DE,BE,Europe/Berlin,2027-01-03T02:30,12,49 030 23125 512,DE\n"
LINE = re.compile(r"^(?P<site>\S+)\s+(?P<day>\S+) .*? utc (?P<utc>.+?)  (?P<contact>.+?)( moved)?$")

STATES = [  # environment, what it moves
    ("old", "the old pins"),
    ("h111", "holidays 0.111 alone"),
    ("o-phone", "phonenumbers 9.0.46 alone"),
    ("h111-d4", "python-dateutil 4.0.0 alone, with holidays at 0.111"),
    ("h111-d4-phone", "both together, with holidays at 0.111"),
    ("new", "the new pins"),
]

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    sites = root / "one-row-sites.csv"
    sites.write_text(ROW, encoding="utf-8")
    visits = {}
    for env, what in STATES:
        python = envs.build_env(env, envs.PINS[env], root)
        result = envs.run_in_env(python, "case/planner.py", [str(sites)])
        assert result.returncode == 0, result.stderr
        # The second line is the visit of 2027-03-28; the first is Jan 3, and the last is the report's SQL.
        found = LINE.match(result.stdout.splitlines()[1])
        visits[env] = (found["utc"], found["contact"])

old_utc, old_contact = visits["old"]
for env, what in STATES:
    utc, contact = visits[env]
    print(f"{what}: utc {utc}, contact {contact}")
for env, what in STATES[1:]:
    utc, contact = visits[env]
    print(f"changed by {what}: time {'yes' if utc != old_utc else 'no'}, contact {'yes' if contact != old_contact else 'no'}")
new_utc, new_contact = visits["new"]
assert visits["h111"] == visits["old"]
assert visits["o-phone"] == (old_utc, new_contact) and visits["h111-d4"] == (new_utc, old_contact)
assert visits["h111-d4-phone"] == visits["new"] and new_utc != old_utc and new_contact != old_contact
