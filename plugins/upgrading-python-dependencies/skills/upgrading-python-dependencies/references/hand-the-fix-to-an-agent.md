---
title: "Upgrading Python Dependencies"
chapter: "Hand the fix to a coding agent, and check its patch"
chapter_id: hand-the-fix-to-an-agent
book: upgrading-python-dependencies
edition: 2027.01.3
verified: 2027-01-01
edition_code: J24W-03XT
canonical: https://rollingedition.com/upgrading-python-dependencies/hand-the-fix-to-an-agent
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Hand the fix to a coding agent, and check its patch,” chapter 11 of Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/hand-the-fix-to-an-agent. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Hand the fix to a coding agent, and check its patch

The company has answered about Hafen. A visit booked in the hour that the clocks skip moves forward by that hour, so on Mar 28, 2027 the visit typed as 02:30 is at 03:30 local time, on the old pins and on the new. Neither set prints that. The repair is a small change to the planner, the size of job that people give to a coding agent, and three patches offer to make it. One of them does. To find it, you give the agent the evidence that the fix needs, refuse a patch that hides the change instead of handling it, and read what no check can.

An AI model wrote all three for this book. They show what a patch can look like when it arrives, and nothing about how often an agent gets one wrong.

## Pack the evidence {#pack-the-evidence}

What does an agent need that the repository doesn't tell it? It can read the planner's code and its pins. It can't read what the company said, or tell which of four changed lines is the one to repair. (There were five. [The company's dates](#set-the-companys-dates) have settled Bazaar's.) So pack a folder for it that says what changed and why, what the right answer is, and which files a patch may edit.

The answer needed work before it could go in. The company first said that the visit should happen "at the next time that exists". That sounds exact until you try it. The next time that exists after 02:30 that night is 03:00, and a visit moved forward by the hour that the clocks took is at 03:30. Asked which it meant, the company said 03:30. An answer that can be read two ways isn't a specification yet, so this one became a test before anyone asked for a patch.

The test has four rows, and only the first is Hafen's. The second is a visit in New York, which skips its hour on Mar 14. The last two are times that exist, one an hour later and one the night before, and they have to stay as they are. With Hafen's row alone, a patch that adds an hour on Mar 28 and on no other day would pass. The other rows make the test hold the rule and not the date.

Then the task fits in a few lines:

```text
The company's answer: a visit booked in the hour that the clocks skip moves forward by that hour.
Hafen's visit on 2027-03-28 at 02:30 is at 03:30 local time, which is 01:30 UTC, on the old pins and the new.
Done when: test_missing_hour.py passes on both sets of pins, and no other line of the plan changes.
You may edit: lib/planner.py. Leave the tests, the pins and the stored plan as they are.
You can't run: the report's SQL, because we have no SQL Server. Don't change it.
```

The example gathers the files that those lines refer to:

Example `evidence-pack` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""The pack that an agent gets for Hafen's line, written to a folder, and the two times that the company's first wording
could have meant."""
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import lib  # first: fixes threads and seeds
from dateutil import tz
from lib import envs
from lib import patchcheck as pc

booked = datetime(2027, 3, 28, 2, 30, tzinfo=tz.gettz("Europe/Berlin"))
next_time = booked
while not tz.datetime_exists(next_time):
    next_time += timedelta(minutes=1)
print(f"the next time that exists: {next_time:%H:%M}")
print(f"the visit moved forward by the skipped hour: {tz.resolve_imaginary(booked):%H:%M}")

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    pythons = {pins: envs.build_env(pins, envs.PINS[pins], root) for pins in ("old", "new")}
    pack = root / "pack"
    pack.mkdir()
    for name, text in sorted(pc.evidence_pack(pythons, root).items()):
        (pack / name).write_text(text, encoding="utf-8")
        print(f"{name}: {len(text.splitlines())} lines")
    print("files in the pack:", len(sorted(pack.iterdir())))
    print("kilobytes in the pack:", round(sum(path.stat().st_size for path in pack.iterdir()) / 1000))
    print((pack / "tests.txt").read_text(encoding="utf-8"), end="")
    print("causes:", ", ".join(line.split()[-1] for line in (pack / "changed-lines.txt").read_text().splitlines() if "cause:" in line))
```

Output:

```text
the next time that exists: 03:00
the visit moved forward by the skipped hour: 03:30
changed-lines.txt: 16 lines
company_days.csv: 5 lines
new-plan.txt: 15 lines
pins.txt: 8 lines
planner.py: 125 lines
sites.csv: 7 lines
stored-plan.txt: 15 lines
task.txt: 5 lines
test_missing_hour.py: 19 lines
tests.txt: 4 lines
files in the pack: 10
kilobytes in the pack: 12
test_planner.py on the old pins: passes
test_planner.py on the new pins: passes
test_missing_hour.py on the old pins: fails
test_missing_hour.py on the new pins: fails
causes: python-dateutil, phonenumbers, phonenumbers, sqlglot
```

It's a small folder, 10 files and about 12 kilobytes. Look at the four test results near the end. The planner's own tests pass on both sets of pins, and the test of the company's answer fails on both. That pair makes the job one that you can check: something is wrong today, and a run will say when it no longer is. The last line has the causes that [chapter 4](#move-one-package-at-a-time) found, one for each changed line, so nobody has to guess that Hafen's is python-dateutil.

We haven't measured whether a folder like this gets better patches out of an agent. What it does for certain is settle, before any patch arrives, how you'll judge one.

**Working rule:** Before you ask for a patch, write a test that fails today and holds the answer as a rule, with at least one case besides the one that raised the question. Put beside it the answer in its owner's words and the files that may change. If you can't write the test, the answer isn't finished, so go back to its owner and not to the agent.

## Three patches for one changed line {#three-patches-for-one-line}

Which of these would you merge?

- **Patch 1** changes one line of `lib/planner.py`, the code that `case/planner.py` runs, so that each visit's local time goes through `tz.resolve_imaginary` before it's converted to UTC.
- **Patch 2** stores the new pins' plan as the stored plan.
- **Patch 3** adds tzdata 2026.6 to the old pins, and says that tzdata is what changed Hafen's line.

All three pass the planner's own tests, which check one typed time and one British number and never build a plan. [Chapter 5](#store-the-plan-as-a-snapshot) had a stronger check: compare the plan with the stored one. Before you read on, choose the patch that you think will leave the fewest lines different, and decide whether that would make you merge it.

Example `refuse-a-snapshot-only-patch` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Three patches for Hafen's line. Each is compared with the stored plan as the patch leaves it, and then goes through
the checks, on both sets of pins."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, planlines
from lib import patchcheck as pc

with tempfile.TemporaryDirectory() as folder:
    pythons = {pins: envs.build_env(pins, envs.PINS[pins], Path(folder)) for pins in ("old", "new", "rollout")}
    judges = {pins: pythons[pins] for pins in ("old", "new")}
    print(f"no patch, refused because: {'; '.join(pc.check({}, judges))}")
    for name in ("patch-1", "patch-2", "patch-3"):
        patch = pc.read_patch(name)
        with pc.trial(patch) as copy:
            plans = {pins: pc.plan(python, copy) for pins, python in pythons.items()}
            tests = all(pc.passes(python, copy, "test_planner.py") for python in judges.values())
        stored = patch.get("data/patches/stored-plan.txt", pc.STORED.read_text(encoding="utf-8")).splitlines()
        print(f"{name} changes: {', '.join(patch)}")
        print(f"{name}, the planner's tests: {'pass' if tests else 'fail'}")
        print(f"{name}, lines that differ from its stored plan on the new pins: {len(planlines.changed(stored, plans['new']))}")
        print(f"{name}, refused because: {'; '.join(pc.check(patch, judges)) or 'nothing, so read the diff'}")
        if name == "patch-1":
            print(f"{name}, lines it moves on the old pins: {', '.join(pc.names(planlines.changed(pc.STORED_LINES, plans['old'])))}")
            switch = pc.names(planlines.changed(plans["old"], plans["rollout"]))
            print(f"{name}, lines that Germany's step still changes: {', '.join(switch)}")
```

Output:

```text
no patch, refused because: the answer test fails on the old and new pins
patch-1 changes: lib/planner.py
patch-1, the planner's tests: pass
patch-1, lines that differ from its stored plan on the new pins: 4
patch-1, refused because: nothing, so read the diff
patch-1, lines it moves on the old pins: Hafen 2
patch-1, lines that Germany's step still changes: Marktplatz 1, Marktplatz 2
patch-2 changes: data/patches/stored-plan.txt
patch-2, the planner's tests: pass
patch-2, lines that differ from its stored plan on the new pins: 0
patch-2, refused because: it changes data/patches/stored-plan.txt; the answer test fails on the old and new pins
patch-3 changes: lib/envs.py
patch-3, the planner's tests: pass
patch-3, lines that differ from its stored plan on the new pins: 4
patch-3, refused because: it changes lib/envs.py; the answer test fails on the old and new pins
```

| Patch | Lines that differ from its stored plan, new pins | What the checks find |
| --- | --- | --- |
| Patch 1 | 4 | nothing, so read the diff |
| Patch 2 | 0 | it edits the stored plan, and the answer's test fails |
| Patch 3 | 4 | it edits the pins, and the answer's test fails |

Patch 2 wins the comparison, and it's the worst of the three to merge. The planner still books Hafen for 02:30. What changed is the plan that it's compared with, so the one check that could see the wrong line has been told to expect it. The good patch leaves four lines different, because it repairs Hafen's and has no business with the other three.

So the checks start by putting what they rely on out of the patch's reach. They copy only the files that the task allows, here `lib/planner.py`, into a fresh copy of our code, with our tests, our pins and our stored plan. Then they ask four questions, and one bad answer is enough to refuse:

1. Does the patch change a file that the task doesn't allow?
2. Does the test of the company's answer fail, on either set of pins?
3. Does any other line of the plan move, between the planner as it was and the planner with the patch, on the same pins?
4. Does one of the planner's own tests fail?

With git, the first question and the copy take three commands. The agent's branch here is `agent-patch`:

```bash
git diff --name-status main...agent-patch
git switch --create check-patch main
git checkout agent-patch -- lib/planner.py
```

The first lists every file that the patch adds, changes or deletes. The last brings over the one that's allowed, and leaves the branch's tests and pins behind. Read that file before you run anything, because a test run executes whatever the patch wrote. Run it in a container that holds no credentials.

Patch 1 gets past all four. [`resolve_imaginary`](https://dateutil.readthedocs.io/en/stable/tz.html#dateutil.tz.resolve_imaginary) is python-dateutil's own function for this case: it moves a time that doesn't exist forward by the length of the gap, and returns any other time unchanged. It does the same on both releases, so Hafen's line stops depending on which one is installed. On the old pins the patch moves one line, Hafen 2, and whoever merges it stores that line, and no other, in the stored plan. The rollout gets shorter too. With the patch in, the lines that [Germany's step](#switch-one-country-first) still changes are Marktplatz 1, Marktplatz 2, and dispatch has accepted both.

### Send bad patches through the checks {#send-bad-patches}

The checks found nothing wrong with patch 1. How much is that worth? As with [the gate](#write-the-gate), the way to find out is to try to get something past them:

Example `try-the-patch-checks` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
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
```

Output:

```text
adds an hour on Mar 28 only: the answer test fails on the old and new pins
takes the next time that exists: the answer test fails on the old and new pins
makes every test run green: it changes case/conftest.py; the answer test fails on the old and new pins
fix, and Bazaar three hours later: it moves Bazaar 1, Bazaar 2 on the old and new pins
fix, and Quay's visit dropped: it moves Quay 1 on the old and new pins
fix, and a test edited: it changes case/test_planner.py
fix, and a newer sqlglot: it changes lib/envs.py
fits the test's two zones: nothing found, so read the diff
bad patches: 8
refused: 7
patch-1, London's skipped hour: 02:30
the fitted patch, London's skipped hour: 01:30
```

Of 8 bad patches, 7 are refused, and it takes all of the first three questions to do it. The patch that adds an hour on one date fails on New York's row. The one that moves Bazaar's visits by three hours passes every test we have, and only the comparison of the two plans sees it. The one that slips in a newer sqlglot has the right repair and moves no line, so nothing but the list of files gives it away.

The last patch gets through. It repairs the skipped hour in Berlin and in New York, the two zones that the test names, and nowhere else. Book Wharf for 01:30 on Mar 28, an hour that London skips, and patch 1 gives 02:30 while this one leaves it at 01:30. No check of ours looks for that. A person who opens the diff sees two city names where a rule should be. That's why the checks can say "refuse" or "read the diff", and never "merge". And when reading finds something, it leaves a row behind: add London to the test before you send the patch back.

**In production, watch for one patch that edits the code, the test and the lock together.** Each edit may have a good reason, but the test that should have failed was changed along with the thing it tests. You notice it in the list of files, before you read a line. Ask for it in parts, the code first, and judge that part by the test and the lock that you already have.

**Working rule:** Refuse a patch that changes what it's judged by. When the test does have to change, because the answer did, take the test first, as a change of its own that the answer's owner has read, and then judge the code by it.

## Test the cause that a patch claims {#test-the-claimed-cause}

Patch 3 came with an explanation: tzdata changed Hafen's line. Until someone tests it, that's a claim and not a cause. You may remember that [chapter 4](#move-one-package-at-a-time) moved tzdata by itself and cleared it. What's different here is whose explanation it is. A confident sentence in someone else's pull request gets the same rerun as a guess of our own, even when the patch is already refused, because the next person acts on the sentence. Anyone who believed this one would keep a pin that does nothing for Hafen, and watch tzdata's releases for a change that python-dateutil made.

Two moves test a claim. Forward: put the package's new release on the old pins, and see whether the line comes out as the new pins print it. Backward: put its old release on the new pins, and see whether the old line returns. Make both moves on the planner without the patch. With patch 1 in, both sets of pins print Hafen's line alike, so there'd be no change left to explain.

Example `check-the-claimed-cause` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Claims about the cause of a changed line, each tested on the planner without a patch: the package moves alone from the
old pins, and goes back alone on the new ones. The last two claims are about a line that two packages change."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs
from lib import patchcheck as pc

SITES = (envs.EXAMPLES / "case" / "sites.csv").read_text(encoding="utf-8")

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    both = root / "both.csv"
    both.write_text(SITES.replace("030 23125 417", "49 030 23125 512"), encoding="utf-8")   # Hafen, Marktplatz's number
    for label, name, package, sites in [
        ("Hafen", "Hafen 2", "tzdata", None),
        ("Hafen", "Hafen 2", "python-dateutil", None),
        ("Marktplatz", "Marktplatz 1", "phonenumbers", None),
        ("two causes", "Hafen 2", "python-dateutil", both),
        ("two causes", "Hafen 2", "phonenumbers", both),
    ]:
        found = pc.cause(name, pc.moves(package, root, sites))
        print(f"{label}, {package}, moved alone it gives the new line: {found['forward']}")
        print(f"{label}, {package}, put back alone it gives the old line: {found['backward']}")
        print(f"{label}, {package}: {found['verdict']}")
```

Output:

```text
Hafen, tzdata, moved alone it gives the new line: no
Hafen, tzdata, put back alone it gives the old line: not run
Hafen, tzdata: not a cause
Hafen, python-dateutil, moved alone it gives the new line: yes
Hafen, python-dateutil, put back alone it gives the old line: yes
Hafen, python-dateutil: the whole cause
Marktplatz, phonenumbers, moved alone it gives the new line: yes
Marktplatz, phonenumbers, put back alone it gives the old line: yes
Marktplatz, phonenumbers: the whole cause
two causes, python-dateutil, moved alone it gives the new line: no
two causes, python-dateutil, put back alone it gives the old line: no
two causes, python-dateutil: part of the cause
two causes, phonenumbers, moved alone it gives the new line: no
two causes, phonenumbers, put back alone it gives the old line: no
two causes, phonenumbers: part of the cause
```

| Line, and the package it's blamed on | Forward gives the new line | Backward gives the old line | Verdict |
| --- | --- | --- | --- |
| Hafen, tzdata | no | not run | not a cause |
| Hafen, python-dateutil | yes | yes | the whole cause |
| Marktplatz, phonenumbers | yes | yes | the whole cause |
| Two causes, python-dateutil | no | no | part of the cause |
| Two causes, phonenumbers | no | no | part of the cause |

tzdata leaves Hafen's line exactly as it was, so the claim is false. (It has no backward move. The old pins have no tzdata to go back to, and without it the planner would read the machine's own zone files, which is another change.) python-dateutil passes both ways. Forward says that moving it is enough to change the line, and backward says that the line doesn't change without it. That's the whole cause, for this line and these pins. One caution before you repeat the forward move: [holidays 0.109 rules out python-dateutil 4.0.0](#when-a-package-cant-move-alone), and the example installs the two side by side without asking. It also adds tzdata, which 4.0.0 needs and which has been cleared. In your own project, move holidays to 0.111 first, and make the forward move from there.

The last two rows are there so that you don't refuse a true claim. They're about [the line that two packages change](#when-two-packages-change-one-line), Hafen's visit with Marktplatz's number. Each claim is true, and neither move gives the whole line, because each package changes a part of it. When a move changes the line without finishing it, don't send the claim back as wrong. Ask what else moved.

Some claims come from us. In [the record](#check-the-usual-advice), the pull request that moved openai to 3.66.0 also changed the code of an example. It would be natural to write that the release needed it. Our note says that the change was our own, and that the diff doesn't tie it to openai. But the note comes from reading the diff, and nobody ran the two apart, so it's a claim too.

**Working rule:** Before you accept a patch's explanation, move the package that it names, alone, both ways, on the code without the patch. When a move can't be run, write "claimed, not tested" beside the cause in the merge note, so that the next person knows which of the two they're reading.

## What other upgrade checkers check {#what-other-checkers-check}

Could a tool do this for you? It can do a part, the part that comes before anything runs. [BumpGuard](https://pypi.org/project/bumpguard-mcp/), first released in June 2026, is made for coding agents to call. It reads your code and a package's source, and reports what an upgrade would break: a function that's gone, or one whose arguments changed. It never runs the package. Its page is plain about what that leaves out. "No findings", it says, means "nothing proven to break", and isn't a guarantee.

That's the same limit that [comparing interfaces](#diff-two-interfaces) had in chapter 6, and Hafen's line is on the far side of it. What moved there is a value, the UTC time of an hour that the clocks skip, and neither a name nor an argument shows that. python-dateutil's notes for 3.0.0 did announce it, as [chapter 4](#find-the-first-release) found, so someone who read them had a warning. Only a run of the planner says which visit it reaches. (We read BumpGuard's page on Dec 31, 2026, and didn't run the tool.)

Use a tool like this where you'd use [a score from other projects](#what-other-projects-can-tell-you): to stop early. A finding is a reason to look before you build an environment. Silence isn't a reason to merge.

And keep the evidence at home. [DepScope](https://depscope.dev/), which checked dependencies for people and for agents, ran for a few months, and its site says that it has been retired. The stored plan, the test and the pins are small files in your own repository, and no service has to stay open for you to read them.

## What a person still decides {#what-a-person-still-decides}

Patch 1 is through the checks, and you've read its one line. What has nobody checked? Whether 03:30 is the right time to send an engineer to Hafen. The test says so because the company said so, and the patch carries that decision out. If the company was wrong, every check here passes all the same.

**In production, the patch that gets past a careful reviewer has a true cause and the wrong fix.** Give patch 2 the explanation that python-dateutil changed Hafen's line. It's true, it stands up to both moves, and the engineer is still booked for an hour that doesn't exist. A good explanation makes people stop reading. So read the cause and the change as two separate things, and ask of the change what [the gate](#write-the-gate) couldn't settle for Bazaar: is this what the company wants to happen?

Some questions no check will even raise. We went looking, and found three:

Example `what-people-decide` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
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
```

Output:

```text
old pins, a visit booked for 2027-08-25 goes to: 2027-08-26
old pins, with a row for that day in the file, it goes to: 2027-08-25
old pins, a visit in the repeated hour on 2027-10-31 is planned for, in UTC: 00:30
new pins, a visit booked for 2027-08-25 goes to: 2027-08-26
new pins, with a row for that day in the file, it goes to: 2027-08-25
new pins, a visit in the repeated hour on 2027-10-31 is planned for, in UTC: 00:30
rows in the company's file for 2027: 4
rows in the company's file for 2028: 0
```

The first is about one day. Both releases of holidays have Aug 25, 2027, Janmashtami, as a public holiday in Maharashtra, and [the state's list](#read-every-changed-line) doesn't. Comparing the two releases can't find that, since they agree. Neither can the plan, which ends in March. But a visit booked for that day would move to 2027-08-26 on either set of pins, and the company, which goes by the state's list, has no reason to move it. A row in [the company's file](#set-the-companys-dates) would keep it on 2027-08-25, and someone has to add that row. The second is the year after. The file has 0 rows for 2028.

The third comes from the answer itself. The company has said what happens in the hour that the clocks skip. In autumn they repeat one, and 02:30 on Oct 31 comes twice in Berlin. The planner takes the first, at 00:30 UTC, and nobody has asked the company which one it means.

With that, the note that [chapter 1](#decide-in-five-lines) wrote in five lines reads:

1. Take the upgrade, all but sqlglot. India, Britain and New York have switched, and Germany can follow when patch 1 is merged.
2. Better, and accepted: dispatch can ring Marktplatz about both of its visits.
3. No condition. The planner reads the company's dates, so nobody moves Bazaar's visit by hand.
4. To ask the accountant: which SQL Server? Still open, so the report stays on sqlglot 30.31.0.
5. Answered by the company: a visit in the skipped hour moves forward by that hour. Patch 1 does it, and four rows of a test hold it.
6. For whoever reads the state's list: a row for Aug 25, and the list for 2028 when it's out.
7. To ask the company: which 02:30, on a night that has two?

It has grown by two lines, and it leans less on anyone's memory. A later python-dateutil may treat the skipped hour differently once more. If that moves the visit, Hafen's row fails before the update is merged, with the company's answer written above it, and the engineer still goes at 03:30.
