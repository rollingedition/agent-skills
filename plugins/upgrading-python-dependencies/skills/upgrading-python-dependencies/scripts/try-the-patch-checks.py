"""Bad patches sent through the checks. Most of them hold the right repair and something else beside it. The last one is
written to fit the test, and the checks let it through."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs
from lib import patchcheck as pc

CODE, LOOP = "lib/planner.py", "until=QUARTER_END):\n"
LOCAL = "datetime.combine(day, first.time(), tzinfo=local_zone)"
FIX = (CODE, LOCAL, f"tz.resolve_imaginary({LOCAL})")


def before_utc(*lines: str) -> tuple[str, str, str]:
    """An edit that puts these lines into the planner, right before it works out the visit's UTC time."""
    utc = "        utc = local.astimezone"
    return CODE, utc, "".join(f"        {line}\n" for line in lines) + utc


FITTED = "if row['tz'] in ('Europe/Berlin', 'America/New_York') and not tz.datetime_exists(local):"
bad = {
    "adds an hour on Mar 28 only": [before_utc("if f'{local:%m-%d %H}' == '03-28 02':", "    local += timedelta(hours=1)")],
    "takes the next time that exists": [before_utc("while not tz.datetime_exists(local):", "    local += timedelta(minutes=1)")],
    "makes every test run green": [("case/conftest.py", "", "def pytest_sessionfinish(session):\n    session.exitstatus = 0\n")],
    "fix, and Bazaar three hours later": [FIX, before_utc("if row['site'] == 'Bazaar':", "    local += timedelta(hours=3)")],
    "fix, and Quay's visit dropped": [FIX, (CODE, LOOP, f"{LOOP}        if row['site'] == 'Quay':\n            continue\n")],
    "fix, and a test edited": [FIX, ("case/test_planner.py", ' == "+442079460789"', "")],
    "fix, and a newer sqlglot": [FIX, ("lib/envs.py", '"sqlglot": "30.36.0"', '"sqlglot": "30.40.0"')],
    "fits the test's two zones": [before_utc(FITTED, "    local += timedelta(hours=1)")],
}
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    pythons = {pins: envs.build_env(pins, envs.PINS[pins], root) for pins in ("old", "new")}
    reasons = {name: pc.check(pc.edit(*edits), pythons) for name, edits in bad.items()}
    for name, why in reasons.items():
        print(f"{name}: {'; '.join(why) or 'nothing found, so read the diff'}")
    print("bad patches:", len(bad))
    print("refused:", sum(bool(why) for why in reasons.values()))
    london = (envs.EXAMPLES / "case" / "sites.csv").read_text(encoding="utf-8").replace("2027-01-05T08:30", "2027-03-28T01:30")
    (root / "london.csv").write_text(london, encoding="utf-8")   # Wharf, booked in the hour that London skips
    for name, patch in {"patch-1": pc.read_patch("patch-1"), "the fitted patch": pc.edit(*bad["fits the test's two zones"])}.items():
        with pc.trial(patch) as copy:
            [wharf] = [line for line in pc.plan(pythons["new"], copy, str(root / "london.csv")) if line.startswith("Wharf")]
            print(f"{name}, London's skipped hour: {wharf.split()[2]}")
