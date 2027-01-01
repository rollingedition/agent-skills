"""Three questions that no check raises: a day on which both releases of holidays agree and the state's list differs, the
year after this one, and the hour that happens twice in autumn. The planner is asked on both sets of pins."""
import csv
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate

ASK = """
import lib
from datetime import date, datetime
from pathlib import Path
from lib import planner
days, booked = planner.read_company_days(Path("case/company_days.csv")), date(2027, 8, 25)
print(planner.off_holidays(booked, "IN", "MH", days))
print(planner.off_holidays(booked, "IN", "MH", {**days, ("IN", "MH", booked): False}))
planner.QUARTER_END = datetime(2027, 12, 31)
hafen = {**planner.load_sites(planner.SITES)[0], "first_visit": "2027-10-31T02:30"}
print(planner.plan_site(hafen, days)[0].split()[6])
"""
QUESTIONS = ("a visit booked for 2027-08-25 goes to", "with a row for that day in the file, it goes to",
             "a visit in the repeated hour on 2027-10-31 is planned for, in UTC")

with tempfile.TemporaryDirectory() as folder:
    for pins in ("old", "new"):
        run = envs.run_with_flags(envs.build_env(pins, envs.PINS[pins], Path(folder)), [], ["-c", ASK])
        for question, answer in zip(QUESTIONS, run.stdout.split(), strict=True):
            print(f"{pins} pins, {question}: {answer}")
with gate.COMPANY_DAYS.open(newline="", encoding="utf-8") as handle:
    years = [row["day"][:4] for row in csv.DictReader(handle)]
for year in ("2027", "2028"):
    print(f"rows in the company's file for {year}: {years.count(year)}")
