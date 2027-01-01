"""Plan one more visit, typed 20270315121500 for 12:15 on Mar 15, 2027, on the old pins and on the new. The old pins plan
it for 21:50 and say nothing. The new pins reject the text, and the planner stops with a ValueError."""
import tempfile
from pathlib import Path

from lib import envs

HEADER = "site,country,subdiv,tz,first_visit,weeks,contact,region"
# Fourteen digits: every row in sites.csv has a T between the date and the time.
BAD_ROW = "Wharf,GB,ENG,Europe/London,20270315121500,4,020 7946 0123,GB"

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    sites = root / "one-bad-row.csv"
    sites.write_text(f"{HEADER}\n{BAD_ROW}\n", encoding="utf-8")
    old_python = envs.build_env("old", envs.PINS["old"], root)
    new_python = envs.build_env("new", envs.PINS["new"], root)
    old = envs.run_in_env(old_python, "case/planner.py", [str(sites)])
    new = envs.run_in_env(new_python, "case/planner.py", [str(sites)])

assert old.returncode == 0 and new.returncode != 0
print("typed visit:", BAD_ROW.split(",")[4])
print("exit code, old pins:", old.returncode)
print("planned visit, old pins:", old.stdout.splitlines()[0])   # the first line is the visit; the SQL follows it
print("exit code, new pins:", new.returncode)
print("error, new pins:", new.stderr.strip().splitlines()[-1])   # the last line names the exception and its message
