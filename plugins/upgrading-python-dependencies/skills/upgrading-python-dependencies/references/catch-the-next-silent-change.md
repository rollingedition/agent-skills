---
title: "Upgrading Python Dependencies"
chapter: "Catch the next silent change with a snapshot and a property"
chapter_id: catch-the-next-silent-change
book: upgrading-python-dependencies
edition: 2027.01.3
verified: 2027-01-01
edition_code: J24W-03XT
canonical: https://rollingedition.com/upgrading-python-dependencies/catch-the-next-silent-change
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Catch the next silent change with a snapshot and a property,” chapter 5 of Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/catch-the-next-silent-change. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Catch the next silent change with a snapshot and a property

By the end of this chapter you can make the next silent change fail a test, including one on an input that nobody has typed yet. You'll store a whole output and compare every later run with it, review a failure before you accept it, and write a rule that a test tries on inputs that nobody picked by hand.

A lift company plans its maintenance visits with the planner, and the planner has two tests of its own. They pass on the old pins, and they pass on the new. Yet 5 of the plan's 15 lines differ between the two, and one of them now sends an engineer to Bazaar on a public holiday. We found that line because [we printed both plans and read them](#same-sites-two-plans), and nobody will do that every week. So this chapter gives the job to tests: one that checks every line of the plan, then one for dates that aren't in any plan yet.

## Why the ordinary tests stayed green {#why-the-tests-stayed-green}

Two passing tests and a changed plan look like a contradiction. Run both on each set of pins and put the plans side by side, and it's clear that nothing is wrong with either result.

Example `ordinary-tests-pass` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Run the planner's two ordinary tests on the old pins and on the new. Both sets pass both tests, while the plan
changes on five lines: each test reads one input, and neither input changed."""
import tempfile
from pathlib import Path

from lib import compare, envs, pytests

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    pythons = {name: envs.build_env(name, envs.PINS[name], root) for name in ("old", "new")}
    for python in pythons.values():
        envs.lend_runtime(python, ["pytest"])                         # pytest from the runtime, nothing else
    runs = {name: pytests.run_pytest(python, pytests.copy_examples(root / f"tests-{name}"), ["case/test_planner.py"])
            for name, python in pythons.items()}
    plans = {name: envs.run_in_env(python, "case/planner.py") for name, python in pythons.items()}

for name, run in runs.items():
    assert run.returncode == 0, run.stdout
    print(f"tests passed, {name} pins: {pytests.tally(run.stdout).get('passed', 0)}")

assert all(plan.returncode == 0 for plan in plans.values())
changed = compare.changed_lines(plans["old"].stdout.splitlines(), plans["new"].stdout.splitlines())
print(f"changed lines in the plan, old pins against new: {len(changed)}")
```

Output:

```text
tests passed, old pins: 2
tests passed, new pins: 2
changed lines in the plan, old pins against new: 5
```

The tests pass because each one asks about an input that didn't change. The first checks that the typed time `2027-02-01T07:00` is read as 07:00 on Feb 1. The second checks that the British number `020 7946 0789` is written as `+442079460789`. Both values belong to Quay, and Quay's line is the same in both plans.

They aren't bad tests. Either would fail if a release stopped reading typed times, or stopped writing British numbers. But neither can say anything about an input that it doesn't hold, and this upgrade changed other ones: a German number, a holiday in Mumbai, an hour that doesn't exist in Berlin, a query.

The tempting repair is one more test for each changed line. That covers the lines that we already know about, and the next upgrade may change a different one. Choosing the inputs one at a time means guessing where a library will change, and [a version number is a poor guide to that](#check-the-usual-advice). We want a test that doesn't need the guess.

This matters most where a bot opens the upgrade and a passing run is all that a reviewer sees. Before you trust a suite with an upgrade, take each library in turn and ask which test would fail if its answers changed. Do that for the planner and the gaps show at once. No test takes a holiday from holidays, a query from sqlglot or a UTC time from python-dateutil.

## Store the plan as a snapshot {#store-the-plan-as-a-snapshot}

[The planner's ordinary tests](#why-the-tests-stayed-green) each hold one answer. The test that we want holds all of them: it stores the plan once and compares every later plan with it. An **output snapshot** is a stored copy of a program's output that a test compares with a new run, so that a change in the output makes the test fail, unless the test allows for it. By hand, it's a text file and a comparison line by line.

Example `snapshot-by-hand` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Keep the whole plan by hand: store the old pins' plan as text, then compare the new pins' plan with it, line by line.
The stored text is the whole plan: a snapshot of a part that doesn't change would pass on any pins."""
import tempfile
from pathlib import Path

from lib import compare, envs

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    old = envs.run_in_env(envs.build_env("old", envs.PINS["old"], root), "case/planner.py")
    assert old.returncode == 0, old.stderr
    snapshot = root / "plan.txt"
    snapshot.write_text(old.stdout, encoding="utf-8")                # first run: nothing was stored, so the plan is stored now
    stored = snapshot.read_text(encoding="utf-8").splitlines()

    new = envs.run_in_env(envs.build_env("new", envs.PINS["new"], root), "case/planner.py")
    assert new.returncode == 0, new.stderr
    changed = compare.changed_lines(stored, new.stdout.splitlines())  # the comparison the test would make

print(f"lines in the stored plan: {len(stored)}")
print(f"changed lines, new pins against the stored plan: {len(changed)}")
for index, _, new_text in changed:
    print(f"changed line {index}, new pins: {new_text}")
```

Output:

```text
lines in the stored plan: 15
changed lines, new pins against the stored plan: 5
changed line 2, new pins: Hafen      2027-03-28 02:30 Europe/Berlin    utc 2027-03-28 01:30  +493023125417
changed line 3, new pins: Marktplatz 2027-01-11 09:00 Europe/Berlin    utc 2027-01-11 08:00  +493023125512
changed line 4, new pins: Marktplatz 2027-02-22 09:00 Europe/Berlin    utc 2027-02-22 08:00  +493023125512
changed line 10, new pins: Bazaar     2027-03-22 10:00 Asia/Kolkata     utc 2027-03-22 04:30  +442079460456
changed line 15, new pins: SELECT site, DATETRUNC(QUARTER, CAST(visit_day AS DATE)) AS quarter, COUNT_BIG(*) AS visits FROM visits GROUP BY site, DATETRUNC(QUARTER, CAST(visit_day AS DATE))
```

All 5 changed lines turn up, each with its line number, and nobody had to say in advance where to look. They're Hafen's second visit, both of Marktplatz's, Bazaar's visit in March, and the report's query.

A snapshot is worth only as much as what you put in it. Store the output that people use, and all of it. A snapshot of one British phone number would pass on both sets of pins, as the ordinary tests do. And read the output before you store it, because from then on the test treats it as right. A snapshot shows that the output is what it was, and never that it was right: the old plan gives Marktplatz a phone number that nobody can ring, and this comparison counts its repair as a change like any other.

A pytest plugin can do the storing, the comparing and the reporting. We use syrupy. In your own project the whole test is a file such as `test_plan.py`, with your function in place of the planner's:

```python
from planner import plan


def test_the_plan_is_as_stored(snapshot):
    assert plan("sites.csv") == snapshot
```

The `snapshot` argument is a fixture that syrupy provides. Install pytest and syrupy in the environment that holds the old pins, then run the test, store the plan, and run the test again:

```
python -m pytest test_plan.py
python -m pytest test_plan.py --snapshot-update
python -m pytest test_plan.py
```

The first run fails, and it should. syrupy treats a missing snapshot as a failure, so a test can't pass by having nothing to compare. The second run writes the plan into a `__snapshots__` folder beside the test, and the third passes. Read the stored file once, then commit the folder with the test, as [syrupy's documentation](https://pypi.org/project/syrupy/8.0.1/) says to. Without it, every run in CI is a first run, and fails.

The next example does all this with the planner on the old pins, then runs the same test on the new pins. Its test is the one above, except that it finds the planner in the book's own folders.

Example `snapshot-with-syrupy` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Hold the plan as a syrupy snapshot. On the new pins the test fails, and pytest's default diff leaves out the
line that is wrong for the company, Bazaar's. -vv shows all five changed lines, and one --snapshot-update accepts them."""
import tempfile
from pathlib import Path

from lib import envs, pytests

TEST = "case/test_plan_snapshot.py"
with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    pythons = {name: envs.build_env(name, envs.PINS[name], root) for name in ("old", "new")}
    for python in pythons.values():
        envs.lend_runtime(python, ["pytest", "syrupy"])               # from the runtime
    project = pytests.copy_examples(root / "project")                 # one copy: each run finds what the last one stored

    def run(name, *flags):
        return pytests.run_pytest(pythons[name], project, [TEST, *flags]).stdout

    def snapshots(output, result):
        return pytests.tally(output).get(f"snapshot {result}", 0)

    print("old pins, first run, snapshots failed:", snapshots(run("old"), "failed"))
    print("old pins, --snapshot-update, snapshots generated:", snapshots(run("old", "--snapshot-update"), "generated"))
    print("old pins, next run, snapshots passed:", snapshots(run("old"), "passed"))

    failed = run("new")
    short = pytests.removed_lines(failed)                             # what pytest shows by default
    whole = pytests.removed_lines(run("new", "-vv"))                  # what it shows with -vv
    print("new pins, snapshots failed:", snapshots(failed, "failed"))
    print("new pins, stored lines in the default diff:", len(short))
    print("new pins, stored lines in the diff with -vv:", len(whole))
    for line in whole[len(short):]:                                   # the default diff is the start of the whole one
        print("left out of the default diff:", line)

    print("new pins, --snapshot-update, snapshots updated:", snapshots(run("new", "--snapshot-update"), "updated"))
    print("new pins, next run, snapshots passed:", snapshots(run("new"), "passed"))
```

Output:

```text
old pins, first run, snapshots failed: 1
old pins, --snapshot-update, snapshots generated: 1
old pins, next run, snapshots passed: 1
new pins, snapshots failed: 1
new pins, stored lines in the default diff: 3
new pins, stored lines in the diff with -vv: 5
left out of the default diff: Bazaar     2027-03-23 10:00 Asia/Kolkata     utc 2027-03-23 04:30  +442079460456 moved
left out of the default diff: SELECT site, DATE_TRUNC('QUARTER', CAST(visit_day AS DATE)) AS quarter, COUNT_BIG(*) AS visits FROM visits GROUP BY site, DATE_TRUNC('QUARTER', CAST(visit_day AS DATE))
new pins, --snapshot-update, snapshots updated: 1
new pins, next run, snapshots passed: 1
```

On the new pins the test fails. The upgrade that passed every test now stops at one, and nobody had to know which line to watch. Before you act on that failure, though, look at how many of the changed lines it shows. That's where the review starts.

## Review a snapshot change before accepting it {#review-a-snapshot-change}

A snapshot test has failed on the new pins. Before you judge the failure, make sure that you've seen all of it. In [the planner's run](#store-the-plan-as-a-snapshot), 5 lines of the plan changed, and the diff that pytest printed holds 3 of them. Below those it says "Full output truncated, use '-vv' to show".

The lines that it left out are the query and Bazaar's visit. So a reviewer who stops at the default diff sees an hour that moved and a phone number put right. The one line that's wrong for the company isn't on the screen. pytest [cuts a long diff short](https://docs.pytest.org/en/stable/how-to/output.html#modifying-truncation-limits) unless it finds that it's running in CI, so the short version appears on your own machine, which is where you decide. Ask for the whole diff every time:

```
python -m pytest test_plan.py -vv
```

Now each changed line needs a verdict, and the test can't give one. It shows that a line changed. Whether the change is right depends on the people who use the line, and for the planner [chapter 1](#read-every-changed-line) has worked that out. Marktplatz's two lines are better. Hafen's visit and the query are open questions. Bazaar's line is wrong: it sends an engineer to Mumbai on a public holiday.

Accepting a change takes one flag, the same one that stored the plan:

```
python -m pytest test_plan.py --snapshot-update
```

The run above does this on a copy of the project. The snapshot is updated, the next run passes, and the stored plan now has a visit on a public holiday. A later release that put that right would fail the test. The flag replaces the whole stored plan, so you can't accept four of its lines and hold back the fifth. That's why we don't use it here. The stored plan stays as it was, and the test goes on failing on the new pins. Two of its lines wait for an answer, and Bazaar's is wrong. For Bazaar the planner is what has to change, and [chapter 10](#set-the-companys-dates) changes it.

When every changed line does have a good verdict, commit the new snapshot together with the pins that caused it. Say in the message which release changed each line, which [a trace](#find-the-first-release) gives you, and who agreed to it. The stored file is text, so the pull request shows its changes as well, and a second person can read them there. Never put `--snapshot-update` in a CI job: it accepts whatever that run printed, and passes.

Developers do accept snapshots without reading them. In [a 2026 preprint on snapshot testing](https://arxiv.org/abs/2610.29549), 10 of the 60 practitioners surveyed named as a drawback that changes get ignored and snapshots get updated by accident. The survey didn't measure how often it happens. In your own project you'd notice it in the history, as a commit that changes a stored snapshot and doesn't say why.

A test that fails every day teaches people to do exactly that. So keep out of the stored output whatever differs between two runs of the same code: a run time, an absolute path, a set printed in its own order. Sort what has no order, and drop the rest before the comparison. The plan contains none of them, and neither does any output in this book, which is why each one comes out the same on every run.

**Working rule:** Read the diff with `-vv` and give every changed line a verdict. Accept the snapshot only when none of them is wrong. If one is, leave the stored output alone and fix the cause. If you can't tell, ask the person who uses the line, and let the test fail until they've answered.

## State a rule that holds for every input {#state-a-rule-for-every-input}

[The stored plan](#store-the-plan-as-a-snapshot) has a blind spot that no review can fix: it holds only the inputs in the sites file. [Chapter 1](#feed-it-a-bad-date) added a visit typed as `20270315121500`, fourteen digits with no `T` between the date and the time, and the old pins planned it for 21:50 instead of 12:15. No row of the sites file is typed that way, so no snapshot of the plan could have shown it.

Nobody can store the right answer for an input that hasn't been typed yet. But you can say something that has to be true of every answer: a typed time is read as typed, or it's rejected. A **property test** is a test that states a rule every result must obey and checks it on many generated inputs, where an ordinary test checks one input against one expected answer. Here a time is rejected when the reader raises `ValueError`, and then someone corrects the row. What breaks the rule is a misread, a value that isn't the time that was typed, because the planner carries on with it.

A day has few enough minutes to try them all. The next example takes the 1440 minutes of Mar 15, 2027, types each one as fourteen digits, and gives it to `isoparse`, the function that the planner reads dates with. Then it hands the same rule to Hypothesis, a library for property tests, which draws its inputs instead of trying them all.

Example `property-finds-a-misread` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Hold the planner's date reader to two rules. Fourteen digits are read as typed or rejected: the old pins break it,
and the new pins meet it by rejecting every one. The usual form, with its T, is read as typed: both sets meet it."""
import tempfile
from collections import Counter
from pathlib import Path

import lib  # first: fixes the threads and seeds
from lib import envs
from lib.typed_reads import KINDS, draw_misreads, minute_rows

RELEASES = {"old": "old pins", "new": "new pins"}
rows, usual, search = {}, {}, {}

with tempfile.TemporaryDirectory() as root:
    for name in RELEASES:
        python = envs.build_env(name, envs.PINS[name], Path(root))   # the release set's own dateutil, nothing else
        envs.lend_runtime(python, ["hypothesis"])                     # only Hypothesis comes from the runtime
        rows[name] = minute_rows(python)                              # all 1,440 minutes, typed as fourteen digits
        usual[name] = envs.run_in_env(python, "case/typed_times.py", ["usual"]).stdout.strip()   # with the T
        found = envs.run_in_env(python, "case/typed_times.py", ["search"])   # Hypothesis, 100 draws a rule
        assert found.returncode == 0, found.stderr
        search[name] = dict(line.split(": ", 1) for line in found.stdout.splitlines())

print("minutes in the day:", len(rows["old"]))
for name, title in RELEASES.items():
    counts = Counter(row[2] for row in rows[name])
    for kind, label in KINDS.items():
        print(f"{title}, fourteen digits, {label}: {counts[kind]}")
    print(f"{title}, usual form, read as typed: {usual[name]}")
    print(f"{title}, Hypothesis on fourteen digits: rule {search[name]['fourteen digits']}")
    print(f"{title}, Hypothesis on the usual form: rule {search[name]['usual form']}")

first = next(row for row in rows["old"] if row[2] == "misread")
print("first misread, old pins:", first[1])
print("first misread read as, old pins:", first[3].replace("T", " "))
print("smallest misread found by Hypothesis, old pins:", search["old"]["smallest misread"])
print("smallest misread found by Hypothesis, new pins:", search["new"]["smallest misread"])

draw_misreads(rows, {name: f"{title}: python-dateutil {envs.PINS[name]['python-dateutil']}"
                     for name, title in RELEASES.items()})
```

Output:

```text
minutes in the day: 1440
old pins, fourteen digits, read as typed: 1
old pins, fourteen digits, misread: 290
old pins, fourteen digits, rejected: 1149
old pins, usual form, read as typed: 1440
old pins, Hypothesis on fourteen digits: rule fails
old pins, Hypothesis on the usual form: rule holds
new pins, fourteen digits, read as typed: 0
new pins, fourteen digits, misread: 0
new pins, fourteen digits, rejected: 1440
new pins, usual form, read as typed: 1440
new pins, Hypothesis on fourteen digits: rule holds
new pins, Hypothesis on the usual form: rule holds
first misread, old pins: 20270315000100
first misread read as, old pins: 2027-03-15 00:10:00
smallest misread found by Hypothesis, old pins: 20270315000100
smallest misread found by Hypothesis, new pins: none
figure: figures/misread-minutes-by-release.svg
```

The bad row wasn't bad luck. The old pins misread 290 of the day's minutes, a fifth of them, and reject 1149. They read 1 as typed. The new pins reject every one, so the rule fails on the old pins and holds on the new. All of this is about the fourteen digits. Typed with the `T`, as in the sites file, every minute is read as typed on both sets of pins.

Figure 5.1 shows which minutes the old pins misread, and they follow a pattern. As in chapter 1, the old release loses the first digit of the hour, and every later digit moves up one place. The hour's second digit and the minute's first digit are read as the hour, so 12:15 becomes 21:50. The result is a possible time only when the hour ends in 0, 1 or 2 and the minute ends in 0 to 5, and those are the blocks of squares. The one dot is 00:00, read as typed, and the rest are rejected. In hours 02, 12 and 22 the squares stop at minute 40, which is read as 24:00, the midnight that ends the day.

*Figure 5.1. Every minute of one day, typed as fourteen digits: read as typed, misread or rejected by each set of pins.*

![On the old pins the misread minutes form regular blocks, in the hours that end in 0, 1 or 2 and the minutes that end in 0 to 5; on the new pins every minute is rejected](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.3/figures/misread-minutes-by-release.svg)

Now think of testing one time by hand. You'd have found the fault with 12:15. With 09:30 you'd have seen a sensible error, and with 00:00 the right answer. A single test tries one cell of this grid, and four cells in five don't show the fault.

In your own project the rule goes in a test file, such as `test_typed_times.py`. This one needs nothing from the planner:

```python
from datetime import datetime, timedelta

from dateutil.parser import isoparse
from hypothesis import given, strategies as st

MIDNIGHT = datetime(2027, 3, 15)
MINUTES = st.integers(0, 1439)


@given(MINUTES)
def test_fourteen_digits_are_read_as_typed_or_rejected(minute):
    moment = MIDNIGHT + timedelta(minutes=minute)
    try:
        value = isoparse(moment.strftime("%Y%m%d%H%M%S"))
    except ValueError:
        return
    assert value == moment


@given(MINUTES)
def test_the_usual_form_is_read_as_typed(minute):
    moment = MIDNIGHT + timedelta(minutes=minute)
    assert isoparse(moment.strftime("%Y-%m-%dT%H:%M")) == moment
```

With Hypothesis installed beside pytest, run it as before:

```
python -m pytest test_typed_times.py
```

On the old pins the first test fails and the second passes. The report gives the failing input as `minute=1`, which is 00:01, read as 00:10. That's also the first misread of the day when you try the minutes in order, but Hypothesis gets there another way. It draws minutes in no particular order, and shrinks one that fails. **Shrinking** is the step in which a property-testing tool replaces a failing input with simpler ones that still fail, until it finds nothing simpler. So you get a small case to think about, and not whichever minute it happened to draw.

On the new pins both tests pass, and the second is there because of how the first one passes. A reader that rejects everything never misreads, so the first rule alone would accept a release that couldn't read any date at all. When a rule allows a rejection, add a second test, with inputs that have to be accepted.

By default Hypothesis draws 100 inputs for each test. That's plenty when a fifth of them fail. A fault at a single minute of the day would slip past most runs. When you can list the cases, as here, loop over them all, or raise `max_examples` in [Hypothesis's settings](https://hypothesis.readthedocs.io/en/latest/reference/api.html#settings). On your own machine each run draws new inputs, and an input that failed is saved and tried again on the next run. In CI the draws are the same every time. The book's own version of these tests fixes the seed, saves nothing and turns off the time limit, only so that it prints the same on every run. Leave those three settings out of your own tests, as the file above does. With a fixed seed you'd test the same 100 inputs for ever.

In production, a property usually lets you down by never making the bad input. If ours drew only the hours from 03 to 09, it would pass on the old pins, and the report would look no different from a real pass. To check for that, run a new property once against something that you know is wrong. Ours fails on the old pins, so we know that it can.

**Working rule:** Take a rule's right answer from somewhere other than the library under test. These tests make the time first and type it afterwards, so python-dateutil has no say in what's expected. A test that took its public holidays from holidays, and checked that no visit falls on one, would pass on both sets of pins, because the planner takes them from the same place. That rule needs the state's list, written into the project.

## Compare two releases on inputs you made up {#compare-two-releases-on-made-inputs}

Sometimes nobody can state the rule. The typed time has an obvious answer. A string such as an unusual date may not, and no one may have written down what the right answer would be. A **differential test** is a test that gives the same inputs to two versions or implementations of a program and reports where their results differ. It needs no rule, and what it gives you is a list to read.

Two releases of one package can't share an environment, so the next example runs a small script in each, with the same strings, and compares the answers.

Example `old-against-new` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Read the same strings on the old pins and on the new, and list where the two disagree. A disagreement isn't a fault
until someone reads it: of the day's minutes, all but one are misreads by the old pins, and that one is midnight."""
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import lib  # first: fixes the threads and seeds
from lib import compare, envs
from lib.typed_reads import MINUTES, TYPED, generated_dates, read_in

GENERATED = generated_dates()                       # 5,000 fourteen-digit strings, seconds included
MIDNIGHTS = [(datetime(2027, 1, 1) + timedelta(days=day)).strftime("%Y%m%d%H%M%S") for day in range(365)]

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    pythons = [envs.build_env(name, envs.PINS[name], root) for name in ("old", "new")]
    for python in pythons:
        envs.lend_runtime(python, ["hypothesis"])   # the reader module imports Hypothesis for its search

    def both(mode, texts):
        """What the old pins and the new pins make of each text, as two dictionaries."""
        return [dict(read_in(python, mode, texts, root / "texts.txt")) for python in pythons]

    old, new = both("strings", MINUTES)             # isoparse, the planner's reader
    old_midnights, new_midnights = both("strings", MIDNIGHTS)
    old_made, new_made = both("strings", GENERATED)
    old_parse, new_parse = both("parse", GENERATED)  # parse, dateutil's general reader

differing = compare.disagree(old.get, new.get, MINUTES)
assert all(b == "rejected" for _, _, b in differing)                 # never two different times for one string
left = [(text, a) for text, a, _ in differing if a == TYPED[text]]   # what the rule about misreads doesn't explain
print("minutes in the day:", len(MINUTES))
print("isoparse, disagreements on the day's minutes:", len(differing))
print("of those, misread by the old pins:", len(differing) - len(left))
print("of those, read as typed by the old pins:", len(left))

for text, value in left:
    print(f"left to read: {text}, old pins {value.replace('T', ' ')}, new pins rejected")
assert set(new_midnights.values()) == {"rejected"}
right = sum(value == f"{text[:4]}-{text[4:6]}-{text[6:8]}T00:00:00" for text, value in old_midnights.items())
print("midnights of 2027, read as typed by the old pins:", right)

print("generated strings:", len(GENERATED))
print("isoparse, disagreements on the generated strings:", len(compare.disagree(old_made.get, new_made.get, GENERATED)))
print("parse, disagreements on the generated strings:", len(compare.disagree(old_parse.get, new_parse.get, GENERATED)))
```

Output:

```text
minutes in the day: 1440
isoparse, disagreements on the day's minutes: 291
of those, misread by the old pins: 290
of those, read as typed by the old pins: 1
left to read: 20270315000000, old pins 2027-03-15 00:00:00, new pins rejected
midnights of 2027, read as typed by the old pins: 365
generated strings: 5000
isoparse, disagreements on the generated strings: 991
parse, disagreements on the generated strings: 0
```

On the day's minutes, typed as fourteen digits, the two releases of `isoparse` disagree 291 times. The rule already explains 290 of those, which are the old pins' misreads. The one that's left is `20270315000000`, midnight. The old pins read it as typed, and the new pins reject it. The rule allows both answers, so the property never mentions it.

Is it a loss? The old release skipped a digit here as well, and got midnight only because every digit that was left is a 0. The [release notes for 4.0.0](https://github.com/dateutil/dateutil/blob/4.0.0/NEWS) say that `isoparse` now requires each field to have exactly the expected number of digits, and that such strings raise `ValueError`. So the project meant it, and the planner loses nothing by it, because no row of its sites file is typed this way.

It could cost someone else a great deal. Suppose that another program exports dates with no time of day, and writes each one as fourteen digits that end in six zeros. The old pins read all 365 midnights of 2027 as typed, so that import works, and the new pins reject every row. One odd entry at the end of a list was the only sign. That's why a disagreement isn't a fault until someone reads it, and why the count matters less than the entries.

The count also belongs to the inputs, as much as to the releases. On 5000 more fourteen-digit strings, spread over 2027 and with seconds, the two disagree 991 times. On the same strings `parse`, python-dateutil's general reader, has 0 disagreements. A project that reads them with `parse` wouldn't see this change. That zero covers one format, on days 1 to 28 of each month, and says nothing about a date that's typed in another way.

So the inputs are the part to spend time on. A list that you make up holds the mistakes that you thought of. Start from the forms that people have typed before, wrong ones included, and add real inputs as soon as you have them, as [chapter 10](#run-old-and-new-side-by-side) does with the day's sites.

Where you can say what's right, write a rule first, because it goes on checking every release after this one. Compare two releases where you can't, or to see what an upgrade changes beyond your rules, and then read every entry that no rule explains.

With the snapshot and the property in place, this upgrade couldn't have passed unnoticed, and a release that starts misreading dates again won't either. What the tests hold is still only what someone gave them. The snapshot would guard Marktplatz's unusable number as firmly as Bazaar's right date, and it goes on failing on the new pins until every changed line has a verdict that the company can accept.
