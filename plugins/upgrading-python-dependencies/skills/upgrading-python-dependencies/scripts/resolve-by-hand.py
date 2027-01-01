"""Resolve the pair with lib.lock.resolve at the cutoff of Nov 20, 2026, and print every step. python-dateutil is listed
first, so its newest release, 4.0.0, is kept until holidays 0.109 turns out to require an older one. It is taken back,
and so is 3.0.0, before 2.9.0.post0 fits and brings six with it."""
from lib import lock
from lib.uvrun import DATA
from datetime import datetime, timezone

CUTOFF = datetime(2026, 11, 20, tzinfo=timezone.utc)  # only releases uploaded before this moment are candidates
index = lock.read_index(DATA / "index" / "releases.csv", CUTOFF)
trace = []
# python-dateutil comes first, so a release of it is chosen before the rule in holidays is read.
pins = lock.resolve({"python-dateutil": "", "holidays": ""}, index, trace)

for step in trace:
    print("step:", step)
print("releases rejected before the fit:", sum("is rejected" in step for step in trace))
print("holidays pin:", pins["holidays"])
print("python-dateutil pin:", pins["python-dateutil"])
print("six pin:", pins["six"])  # six is not listed by the project; python-dateutil 2.9.0.post0 needs it

assert pins == {"holidays": "0.109", "python-dateutil": "2.9.0.post0", "six": "1.17.0"}
