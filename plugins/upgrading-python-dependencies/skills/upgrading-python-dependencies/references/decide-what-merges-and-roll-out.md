---
title: "Upgrading Python Dependencies"
chapter: "Decide what merges by itself, and roll out in stages"
chapter_id: decide-what-merges-and-roll-out
book: upgrading-python-dependencies
edition: 2027.01.2
verified: 2027-01-01
edition_code: 1H04-E7XA
canonical: https://rollingedition.com/upgrading-python-dependencies/decide-what-merges-and-roll-out
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Decide what merges by itself, and roll out in stages,” chapter 10 of Upgrading Python Dependencies, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/decide-what-merges-and-roll-out. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Decide what merges by itself, and roll out in stages

It's Monday, and eight updates are waiting. Five are for the libraries that the planner imports, the ones that [chapter 1](#read-every-changed-line) moved all at once. One is for XGBoost, which picks the visits that get a second engineer. The last two are the fixes for idna and pygments in the report builder, the copy of the planner that makes a web page. Next Monday brings more, and nobody will work through nine chapters by hand each week. But most of what those chapters decided can be written as a rule that a program applies. Then a person is asked only for what a program can't answer. With the rule written, we switch the planner's sites to the new pins in steps, and find out what going back won't undo.

## Write the rule down as a gate {#write-the-gate}

Which of the eight can go through with nobody watching? An **upgrade gate** is a written rule that says, on set evidence, whether a dependency update may merge by itself or has to wait. Ours gives each update one of three verdicts: merge, look or hold. A *merge* goes through by itself. A *look* waits until a named person has answered a question about it. A *hold* waits until its evidence changes. Here are the eight verdicts, before the rule that gives them:

Example `gate-an-update` (Python 3.13.16 · griffelib 2.5.0 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""The gate applied to the eight updates waiting for the company, and to python-dateutil asked for alone.

lib/updates.py and lib/gate.py collect each update's evidence, and gate.verdict() reads it. The planner's updates run
with the company's own days unless a row says otherwise. The last row takes the two updates that merge, together.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, updates

REPAIRED = gate.repaired(gate.HELPER)            # chapter 6 took the decorator out before any update
DAYS = gate.COMPANY_DAYS
# Each row: the update, the pins it starts from, the pins it moves to, the helper it runs with, the company's days.
PLANNER = [
    ("cachetools 7.3.3 to 8.0.0", "old", "o-cache", REPAIRED, DAYS),
    ("cachetools 7.3.3 to 8.0.0, helper before its repair", "old", "o-cache", gate.HELPER, DAYS),
    ("holidays 0.109 to 0.111, no company dates", "old", "h111", REPAIRED, None),
    ("holidays 0.109 to 0.111, with the company's dates", "old", "h111", REPAIRED, DAYS),
    ("python-dateutil 4.0.0, after holidays 0.111", "h111", "h111-d4", REPAIRED, DAYS),
    ("phonenumbers 9.0.45 to 9.0.46", "old", "o-phone", REPAIRED, DAYS),
    ("sqlglot 30.31.0 to 30.36.0", "old", "o-sqlglot-36", REPAIRED, DAYS),
    ("cachetools and holidays together", "old", "h111-cache", REPAIRED, DAYS),
]
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    stored = gate.planner_lines(envs.build_env("old", envs.PINS["old"], root))   # chapter 5's stored plan
    queue = {label: gate.planner_evidence(stored, envs.PINS[base], envs.PINS[new], root, helper, days)
             for label, base, new, helper, days in PLANNER}
    queue["XGBoost 3.4.1 to 3.5.0"], seed_only = updates.xgboost_lists(root)
queue["python-dateutil 4.0.0, asked alone"] = updates.dateutil_alone()
queue["idna 3.3 to 3.15"] = updates.report_builder("idna", "3.15")
queue["pygments 2.7.4 to 2.20.0"] = updates.report_builder("pygments", "2.20.0")

for label, update in queue.items():
    verdict, reason = gate.verdict(update)
    print(f"{label}, verdict: {verdict}")
    print(f"{label}, reason: {reason}")
    print(f"{label}, changed lines: {len(update['changed'])}")
print("XGBoost, visits changed on the list:", queue["XGBoost 3.4.1 to 3.5.0"]["decisions"])
print("XGBoost, visits changed by the training seed alone, fewest:", min(seed_only))
print("XGBoost, visits changed by the training seed alone, most:", max(seed_only))
print("idna 3.3, advisory records:", updates.records_on("idna", "3.3"))
print("pygments 2.7.4, advisory records:", updates.records_on("pygments", "2.7.4"))
```

Output:

```text
cachetools 7.3.3 to 8.0.0, verdict: merge
cachetools 7.3.3 to 8.0.0, reason: the tests pass and nothing changed
cachetools 7.3.3 to 8.0.0, changed lines: 0
cachetools 7.3.3 to 8.0.0, helper before its repair, verdict: hold
cachetools 7.3.3 to 8.0.0, helper before its repair, reason: a test fails: test_helper.py
cachetools 7.3.3 to 8.0.0, helper before its repair, changed lines: 0
holidays 0.109 to 0.111, no company dates, verdict: look
holidays 0.109 to 0.111, no company dates, reason: a traced change waits for a person's answer
holidays 0.109 to 0.111, no company dates, changed lines: 1
holidays 0.109 to 0.111, with the company's dates, verdict: merge
holidays 0.109 to 0.111, with the company's dates, reason: the tests pass and nothing changed
holidays 0.109 to 0.111, with the company's dates, changed lines: 0
python-dateutil 4.0.0, after holidays 0.111, verdict: look
python-dateutil 4.0.0, after holidays 0.111, reason: a traced change waits for a person's answer
python-dateutil 4.0.0, after holidays 0.111, changed lines: 1
phonenumbers 9.0.45 to 9.0.46, verdict: look
phonenumbers 9.0.45 to 9.0.46, reason: a traced change waits for a person's answer
phonenumbers 9.0.45 to 9.0.46, changed lines: 2
sqlglot 30.31.0 to 30.36.0, verdict: look
sqlglot 30.31.0 to 30.36.0, reason: a traced change waits for a person's answer
sqlglot 30.31.0 to 30.36.0, changed lines: 1
cachetools and holidays together, verdict: merge
cachetools and holidays together, reason: the tests pass and nothing changed
cachetools and holidays together, changed lines: 0
XGBoost 3.4.1 to 3.5.0, verdict: look
XGBoost 3.4.1 to 3.5.0, reason: a traced change waits for a person's answer
XGBoost 3.4.1 to 3.5.0, changed lines: 0
python-dateutil 4.0.0, asked alone, verdict: hold
python-dateutil 4.0.0, asked alone, reason: nothing moved
python-dateutil 4.0.0, asked alone, changed lines: 0
idna 3.3 to 3.15, verdict: hold
idna 3.3 to 3.15, reason: no page to compare
idna 3.3 to 3.15, changed lines: 0
pygments 2.7.4 to 2.20.0, verdict: hold
pygments 2.7.4 to 2.20.0, reason: no page to compare
pygments 2.7.4 to 2.20.0, changed lines: 0
XGBoost, visits changed on the list: 33
XGBoost, visits changed by the training seed alone, fewest: 27
XGBoost, visits changed by the training seed alone, most: 36
idna 3.3, advisory records: 4
pygments 2.7.4, advisory records: 4
```

| Update | Verdict | Why |
| --- | --- | --- |
| cachetools 8.0.0 | merge | the tests pass and no line changes |
| holidays 0.111 | look | Bazaar's line changes |
| python-dateutil 4.0.0 | hold | asked for alone, it doesn't move |
| phonenumbers 9.0.46 | look | Marktplatz's two lines change |
| sqlglot 30.36.0 | look | the report's SQL changes |
| XGBoost 3.5.0 | look | 33 of the 100 visits on a single fit's list change |
| idna 3.15 | hold | there's no page to compare |
| pygments 2.20.0 | hold | there's no page to compare |

One update merges, and seven stop, each for a reason that someone can act on. The rule has eight conditions, and the first one that's true gives the verdict:

1. **Hold** when no pin moved, since [a command can succeed and move nothing](#when-an-update-does-nothing).
2. **Hold** when evidence is missing: the planner stopped, there's no output to compare, or nobody has [asked for advisories](#match-pins-to-advisories) on the new pin that day.
3. **Hold** when a version update is less than three days old. A security update [skips this condition](#wait-or-take-it-now) and no other.
4. **Hold** when a changed line or decision has no traced cause: [moving one package alone](#move-one-package-at-a-time) didn't reproduce it.
5. **Hold** when a new pin has a known advisory. If a fix leaves one open, take [the smallest release that leaves none](#take-the-smallest-fix).
6. **Hold** when a test fails, with [deprecation warnings in the company's own modules](#turn-warnings-into-errors) made into errors.
7. **Look** when a changed line is traced, or when [a decision changed](#decide-what-the-move-means).
8. **Merge** when tests ran and passed, and [the stored plan](#store-the-plan-as-a-snapshot) didn't change. When no test ran, hold.

**cachetools merges because chapter 6 repaired the helper.** With `holiday_check.py` as it was, the plan still doesn't change, but the test that imports the helper fails, and the verdict is hold. Without that test, the update would have merged over a script that stops.

**holidays passes every check and still stops.** One line changes, its cause is traced, and the project gave its reason. Whether Bazaar's engineer should travel on Mar 22 isn't in any of that. A person compares the day with the state's list, and [gives the planner the company's dates](#set-the-companys-dates).

**sqlglot waits longest.** In chapter 1 someone was watching the run, so the new query could go along with a question beside it. Nobody watches the gate, so here the pin stays until the accountant says which SQL Server runs the report.

A look ends when its person writes the answer in the pull request, with their name and the lines that it covers, and merges it. Dispatch has done that for phonenumbers. If one of those lines reads differently on a later run, the question is open again.

For XGBoost, chapter 7 worked out the answer: take the release, and make the list from averaged scores. The gate can't settle that, so a person writes it in the pull request, with [chapter 7's scale](#decide-what-the-move-means) beside the count: a new training seed alone changes 27 to 36 visits of a single fit's list. The averaged list that chapter 7 keeps has a finer scale. On 3.4.1, two averaged lists already differ by 14 visits, and on 3.5.0 by 10. Between averaged lists, the upgrade changes no more than the first of those. A scale says how large a move is. It's never a pass mark.

The two holds on the report builder are urgent, because each keeps a pin with published vulnerabilities. We didn't build that web page, so our gate has nothing to compare. Yours would: make the page on both sets of pins the same day, and give a hold like this one a name and a date.

Each verdict is about the pins that the update started from. After a merge, run the gate again for whatever still waits. Once holidays has moved, python-dateutil can move too, and its verdict becomes look, because Hafen's line changes. Updates that merge one by one can also differ together. Here cachetools and holidays, tried together with the company's dates, still merge.

Before you let a gate merge anything, try to get something past it. This example takes the update that merges and breaks it in 7 ways:

Example `try-the-gate` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.2:

```python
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
```

Output:

```text
nothing broken: merge, the tests pass and nothing changed
a line with two causes: hold, no traced cause: Hafen 2
a visit added: hold, no traced cause: Hafen 3
the planner stops: hold, no plan: the planner stopped with ValueError: Expected 2 digits, got '0'
no advisory answer: hold, no OSV answer for idna 3.7
last week's advisory answer: hold, the OSV answer for cachetools 8.0.0 is from 2026-12-31
a release a day old: hold, a release is younger than 3 days
no test ran: hold, no test ran
updates broken: 7
broken updates that merge: 0
```

All of them stop. Three of them are quiet, and you'd have to think of them yourself: a visit that the new release adds, an advisory answer from last week, and a test run that never happened. An empty list of failed tests looks the same whether every test passed or none ran, so the code keeps the two apart.

**In production, a gate fails by being overridden.** When a look waits a week, someone answers it without reading, or merges over a hold. Each case looks like a decision. You notice by counting, once a month, the looks answered without a reason and the merges over a hold. If the count grows, find the condition that people work around and fix that.

### Give the planner the company's dates {#set-the-companys-dates}

What do you change when every check is satisfied and the line is still wrong for you? Not the stored plan: accepting the new line would store [a visit on a state holiday](#review-a-snapshot-change). And neither list of holidays [is a mistake](#read-every-changed-line). The planner is what lacks something: a place for the days on which the company doesn't follow the library. That place is a file, `company_days.csv`, with a row for each day and a last column, left out here, that names the source:

```text
country,subdiv,day,holiday,name
IN,MH,2027-03-22,yes,Holi (Second Day)
IN,MH,2027-03-23,no,
IN,MH,2027-04-18,no,
IN,MH,2027-04-19,yes,Mahavir Janma Kalyanak
```

The planner reads the file into a dictionary, and looks there before it uses the library's list:

```python
def is_day_off(day, country, subdiv, company_days):
    return company_days.get((country, subdiv, day), day in public_holidays(country, subdiv, day.year))
```

With the new pins installed, `python case/planner.py case/sites.csv case/company_days.csv` prints the plan with the company's dates. Without the last argument, the planner prints what it always did.

Example `set-the-state-holiday` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""Bazaar's second visit on the new pins with no company days, with one of them, and with the whole file; then the old
pins with the whole file. Each plan is compared with the stored plan, which the old pins made without the file.

Then two checks on the file: chapter 5's snapshot test, on holidays 0.111, and the days of 2027 on which holidays
0.109 and 0.111 disagree about Maharashtra.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import companydays, envs, gate, planlines

DAYS = gate.COMPANY_DAYS
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    old, new, h111 = (envs.build_env(name, envs.PINS[name], root) for name in ("old", "new", "h111"))
    only_added = root / "only-added.csv"                      # the header and the first row: Mar 22 is a holiday
    only_added.write_text("".join(DAYS.read_text(encoding="utf-8").splitlines(keepends=True)[:2]), encoding="utf-8")
    stored = gate.planner_lines(old)
    runs = {
        "new pins, no company dates": gate.planner_lines(new),
        "new pins, Mar 22 added": gate.planner_lines(new, only_added),
        "new pins, the company's dates": gate.planner_lines(new, DAYS),
        "old pins, the company's dates": gate.planner_lines(old, DAYS),
    }
    for label, lines in runs.items():
        bazaar = dict(planlines.label_lines(lines))["Bazaar 2"]
        print(f"Bazaar's second visit, {label}: {bazaar.split()[1]}")
        print(f"changed lines, {label}: {len(planlines.changed(stored, lines))}")
    for label, given in (("without the file", False), ("with the file", True)):
        print(f"snapshot test on holidays 0.111, {label}:", companydays.snapshot_result(old, h111, root / label, given))
    for label, days in (("without the file", None), ("with the file", DAYS)):
        apart = companydays.days_apart(old, h111, days)
        print(f"days of 2027 on which the releases disagree, {label}: {len(apart)}")
        if apart:
            print("those days:", ", ".join(apart))
```

Output:

```text
Bazaar's second visit, new pins, no company dates: 2027-03-22
changed lines, new pins, no company dates: 5
Bazaar's second visit, new pins, Mar 22 added: 2027-03-24
changed lines, new pins, Mar 22 added: 5
Bazaar's second visit, new pins, the company's dates: 2027-03-23
changed lines, new pins, the company's dates: 4
Bazaar's second visit, old pins, the company's dates: 2027-03-23
changed lines, old pins, the company's dates: 0
snapshot test on holidays 0.111, without the file: failed
snapshot test on holidays 0.111, with the file: passed
days of 2027 on which the releases disagree, without the file: 4
those days: 2027-03-22, 2027-03-23, 2027-04-18, 2027-04-19
days of 2027 on which the releases disagree, with the file: 0
```

| Run | Bazaar's second visit | Changed lines |
| --- | --- | --- |
| New pins, no file | 2027-03-22 | 5 |
| New pins, Mar 22 only | 2027-03-24 | 5 |
| New pins, whole file | 2027-03-23 | 4 |
| Old pins, whole file | 2027-03-23 | 0 |

Adding the holiday isn't enough. The library still has Mar 23 as a day off, so the visit skips both days and lands on Mar 24. With both March rows it's back on Mar 23, the line stops changing, and the gate's verdict on holidays becomes merge.

The April rows are there because someone read the state's list to the end. It puts Mahavir Janma Kalyanak on Apr 19. holidays 0.111 agrees, and 0.109 has Apr 18, so on that day the old release was the one that differed. No check could show it, because the plan ends in March: "nothing changed" is a statement about the visits that you stored. Without the file the two releases disagree on 4 days of 2027 in Maharashtra, and with it on none. That settles the days on which the releases differ. It doesn't check the days on which both could differ from the state.

Every piece of code that looks up holidays needs the same file. [Chapter 5's test](#store-the-plan-as-a-snapshot) calls `planner.plan(SITES)`, and on holidays 0.111 it still failed. Give it the file as a second argument, and it passed with the stored plan as it was. `holiday_check.py` reads the library's list directly, so it needs the same change before anyone relies on its list.

**Working rule:** When a release and the official list that you follow disagree, put the day in a file that the program reads, with its source, and read that list to the end of the year. Name the person who does it again for next year, because these rows say nothing about 2028. Without an official list to cite, ask for an answer first: a row with no source is a guess that every later release inherits.

## What other projects' tests can tell you {#what-other-projects-can-tell-you}

Could a score from other people's projects give the verdict instead? Renovate, an update bot, puts one beside each update, called [Merge Confidence](https://docs.renovatebot.com/merge-confidence/). Its badges show the age of a release, how many of the package's users on Renovate have adopted it, and the percentage of updates whose tests passed. The page says that the percentages are weighted and that the algorithm is private. (We read the page on Dec 31, 2026, and didn't run the bot.)

That's real evidence, and it's about other people's code. None of those projects sends an engineer to Bazaar. A high score for holidays 0.111 would say that many projects took it and that their tests passed. Ours passed too.

Passing tests are weaker evidence than they look, even your own. Hejderup and Gousios put artificial faults into the dependencies of Java projects, in [*Can We Trust Tests To Automate Dependency Updates? A Case Study of Java Projects*](https://arxiv.org/abs/2109.11921), and the projects' tests detected 47% of the faults in direct dependencies and 35% of those in indirect ones. Those are made faults in another language, so don't carry the numbers over to your suite. They do say why the gate compares the plan as well as running the tests.

Use a score to decide what to read first. A low one is a reason to open the release notes before the gate runs, and a high one never turns a look into a merge.

## Run old and new side by side on today's sites {#run-old-and-new-side-by-side}

The gate compares plans for six stored rows. What about the row that someone types this morning? A **shadow run** is a run of a new version on the same real input as the version in use, with its output compared with that version's and never acted on. Web services do the same with live requests, under the names teeing and traffic mirroring. The new version's run has to be harmless: it writes to its own file, and nobody is rung from it.

First decide which pins to try. The rollout can't take sqlglot 30.36.0, whose question is still open, so its pins are the new ones with sqlglot kept at 30.31.0. It can take python-dateutil 4.0.0, because the open question there is about one line, and Hafen can stay on the old pins until it's answered. The day's sites are the stored six and one more row, of the kind that a person types in a hurry: Wharf, on Mar 15 at 12:15, as `20270315121500`. The example runs both sets of pins on it, and then again with the time typed as the rest of the file has it.

Example `run-beside` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""A shadow run: the day's sites on the old pins and on the rollout's pins, before any site switches.

The day's sites are the six stored rows and one more, for Wharf on Mar 15, 2027 at 12:15. It is typed first in a
compact form, then in the file's own form. The rollout's pins are the new ones, with sqlglot kept at 30.31.0.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, planlines

STORED = (envs.EXAMPLES / "case" / "sites.csv").read_text(encoding="utf-8")
ROW = "Wharf,GB,ENG,Europe/London,{typed},4,020 7946 0123,GB\n"

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    pythons = {label: envs.build_env(name, envs.PINS[name], root)
               for label, name in (("old pins", "old"), ("rollout pins", "rollout"))}
    for form, typed in (("compact", "20270315121500"), ("retyped", "2027-03-15T12:15")):
        sites = root / f"{form}.csv"
        sites.write_text(STORED + ROW.format(typed=typed), encoding="utf-8")
        plans = {}
        for label, python in pythons.items():
            try:
                plans[label] = gate.planner_lines(python, gate.COMPANY_DAYS, sites)
            except gate.PlannerStopped as stopped:
                print(f"{form} row, {label}: stopped, no plan, {stopped}")
                continue
            print(f"{form} row, {label}, lines: {len(plans[label])}")
            print(f"{form} row, {label}, time of the visit:", dict(planlines.label_lines(plans[label]))["Wharf 5"].split()[2])
        if len(plans) == 2:
            changed = [name for name, _, _ in planlines.changed(*plans.values())]
            print(f"{form} row, changed lines: {len(changed)}")
            print(f"{form} row, lines that changed: {', '.join(changed)}")
```

Output:

```text
compact row, old pins, lines: 16
compact row, old pins, time of the visit: 21:50
compact row, rollout pins: stopped, no plan, ValueError: Expected 2 digits, got '0'
retyped row, old pins, lines: 16
retyped row, old pins, time of the visit: 12:15
retyped row, rollout pins, lines: 16
retyped row, rollout pins, time of the visit: 12:15
retyped row, changed lines: 3
retyped row, lines that changed: Hafen 2, Marktplatz 1, Marktplatz 2
```

The rollout's pins print no plan at all. python-dateutil 4.0.0 raises `ValueError` on the compact form, and one row that can't be read stops the plan for every site. The old pins print all 16 lines, and they put the visit at 21:50, [the misreading from chapter 1](#feed-it-a-bad-date). So the shadow run finds two problems: a new release that would leave the company without a plan, and a wrong time in the plan that's in use today. It finds them while the old plan is still the one that dispatch reads, so the repair is to type one row again.

With the row retyped, both print 16 lines and put the visit at 12:15. 3 lines differ: Hafen 2, Marktplatz 1, Marktplatz 2. All of them are in Germany, and all have been traced. That tells you which country not to start with.

**Working rule:** Before each step of a rollout, run that day's rows through both versions. Put the step off when the new version stops on a row, or when a line differs and no trace explains it. When the rows can't be run twice, because the program charges a card or sends a message as it goes, separate the part that computes from the part that acts, and shadow the first.

## Switch one country first {#switch-one-country-first}

Should all six sites switch on the same day? A **staged rollout** is a way to release a new version to one group of users at a time, with a check before each next group. Google's *Site Reliability Workbook* calls the first group a canary, and defines canarying as "[a partial and time-limited deployment of a change in a service and its evaluation](https://sre.google/workbook/canarying-releases/)". The groups that haven't switched are the comparison.

The planner is a script that prints one plan, so a group needs a way to switch alone. Split the sites file by country. Run the switched countries in an environment with the rollout's pins and the rest in the old one, and join the two outputs in the order of the sites file. Each run also prints the report's SQL, and the joined plan needs it once. That works because both environments hold the same sqlglot; with 30.36.0 in one of them, there would be two different reports. The code stops if the two ever differ.

Example `one-country-first` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.2:

```python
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
```

Output:

```text
India's step, sites: Bazaar
India's step, visits in the joined plan: 14
India's step, report lines in the joined plan: 1
India's step, changed lines: 0
Britain's step, sites: Wharf, Quay
Britain's step, visits in the joined plan: 14
Britain's step, report lines in the joined plan: 1
Britain's step, changed lines: 0
New York's step, sites: Lockhart
New York's step, visits in the joined plan: 14
New York's step, report lines in the joined plan: 1
New York's step, changed lines: 0
Germany's step, sites: Hafen, Marktplatz
Germany's step, visits in the joined plan: 14
Germany's step, report lines in the joined plan: 1
Germany's step, changed lines: 3
Bazaar's changed lines, had the company's dates been left out: 1
sites on the rollout's pins while Germany waits: 4
the report's sqlglot at every step: 30.31.0
figure: figures/one-country-first.svg
```

| Step | Sites | Changed lines | What the step tries |
| --- | --- | --- | --- |
| India | Bazaar | 0 | the new list with the company's dates |
| Britain | Wharf, Quay | 0 | the stricter reading of typed times |
| New York | Lockhart | 0 | nothing new; more sites on the same pins |
| Germany | Hafen, Marktplatz | 3 | lines that change; it waits |

India goes first because it's one site with a known right answer. Bazaar's is the only line that depends on the new release and the company's dates together. If someone had left the file out of the run, that line would change at this step, at one site. Britain has no changed line, but Wharf is where the compact time was typed, so its risk is in the next row that someone adds. Then comes New York, and after it 4 of the six sites are on the new pins.

Germany's step was only tried. Its lines are Marktplatz's two, which dispatch has accepted, and Hafen's, which waits for the company's answer about [the hour that doesn't exist](#read-every-changed-line). Figure 10.1 shows where that leaves each site: each step moves a few more circles to filled, and Germany's two rows end on a hollow square.

*Figure 10.1. Sites by rollout step: only Germany's would change a line, and Germany waits.*

![Six sites in rows and the steps in columns. Bazaar moves to the new pins at India's step, Wharf and Quay at Britain's, and Lockhart at New York's. Hafen and Marktplatz stay on the old pins, marked with hollow squares because switching would change their lines.](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.2/figures/one-country-first.svg)

What do you check between steps? The planner prints the whole quarter at once, so comparing plans tells you all that it can before the switch. Only the live step shows whether the people and programs downstream can use the lines. Leave a step in place until dispatch has rung from it and the engineers' app has loaded it. Until then, keep the old environment, because going back is only a matter of running those sites there again.

**In production, the harder case is a store that both versions write to.** The planner has none, since each run prints its own lines. If your two versions share a table or a cache, each reads what the other wrote, and a [rollback](#go-back-and-see-what-stays) leaves the new version's rows behind for the old one. Before the first step, check that the old version can read a row that the new one wrote. If it can't, that has to be fixed first, however small the first group is.

## Go back, and see what stays {#go-back-and-see-what-stays}

What if a step was wrong? A **rollback** is a return to the version that was in use before a change, made when the new one turns out to be wrong. Here that means going back to the previous lock file and rebuilding its environment. Rehearse it before the step that changes lines, which here is Germany's. The rehearsal builds one folder three times: with the old pins, with the rollout's pins for all six sites, and with the old pins again. In the middle, dispatch would ring every contact that has a valid number, to confirm the visit.

Example `roll-back` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""A rollback rehearsed in one folder: the old pins, then the rollout's pins for every site, then the old pins again.

Between the switch and the way back, dispatch rings each contact that the plan gives as a valid number. The counts at
the end are what the old pins can't undo.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, gate, planlines


def calls(lines: list[str]) -> list[str]:
    """The visits that dispatch rings about: every visit whose contact is a valid number."""
    return [name for name, line in planlines.label_lines(lines) if name != "report" and "INVALID(" not in line]


plans = {}
with tempfile.TemporaryDirectory() as folder:
    for moment, pins in (("before", "old"), ("switched", "rollout"), ("restored", "old")):
        live = envs.build_env("live", envs.PINS[pins], Path(folder))        # the same folder, emptied and built again
        plans[moment] = gate.planner_lines(live, gate.COMPANY_DAYS)
    undated = gate.planner_lines(live)                                      # still the old pins, without the file

away = [name for name, _, _ in planlines.changed(plans["restored"], plans["switched"])]
print("changed lines after the switch:", len(planlines.changed(plans["before"], plans["switched"])))
print("changed lines after the rollback:", len(planlines.changed(plans["before"], plans["restored"])))
print("calls made from the switched plan:", len(calls(plans["switched"])))
print("calls to a contact that the restored plan marks INVALID:",
      len(set(calls(plans["switched"])) - set(calls(plans["restored"]))))
print("visits whose line the restored plan contradicts:", ", ".join(away))
print("calls that the restored plan would make again:", len(calls(plans["restored"])))
print("changed lines on the old pins if the company's dates went too:",
      len(planlines.changed(plans["restored"], undated)))
```

Output:

```text
changed lines after the switch: 3
changed lines after the rollback: 0
calls made from the switched plan: 14
calls to a contact that the restored plan marks INVALID: 2
visits whose line the restored plan contradicts: Hafen 2, Marktplatz 1, Marktplatz 2
calls that the restored plan would make again: 12
changed lines on the old pins if the company's dates went too: 0
```

The plan comes back whole. 3 lines change after the switch, and 0 after the rollback. What the plan was used for in between doesn't come back:

- **The calls.** Two of the 14 would go to Marktplatz, whose contact the restored plan marks `INVALID` again. A person there has been told that an engineer is coming, and nothing in the restored plan says so. Run dispatch from it, and it would ring the other 12 a second time.
- **The times that were passed on.** The engineers' app has loaded Hafen's visit, and the restored plan has it an hour earlier in UTC.
- **The stored plan,** if you updated it at the switch. Put it back together with the lock, or [the snapshot test](#review-a-snapshot-change) fails on the pins that you've restored.
- **What people changed in the inputs.** The row that was typed again and the company's dates aren't pins, so no lock holds them. Here you want both to stay: on the old pins the dates change 0 lines.

The last two are files, and version control holds those. The first two are in other people's hands, and the lock has no record of them. Dispatch needs a log of its own, outside the plan: which visit, which number, when, and from which set of pins. With it, going back ends with a short list of people to ring again.

So before a step that changes lines, write down what will be sent, rung or loaded from them, and who corrects each one if you go back. If nobody can correct it, as with a payment, keep that action off until the step has been checked.

For Germany the list has three visits on it: Hafen, and Marktplatz's two. The company can write it today, while all three still run on the old pins and nobody has been rung.
