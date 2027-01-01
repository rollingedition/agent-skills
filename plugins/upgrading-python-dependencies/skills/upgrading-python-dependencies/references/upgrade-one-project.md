---
title: "Upgrading Python Dependencies"
chapter: "Upgrade one project and see what changed"
chapter_id: upgrade-one-project
book: upgrading-python-dependencies
edition: 2027.01.1
verified: 2027-01-01
edition_code: BGEG-569E
canonical: https://rollingedition.com/upgrading-python-dependencies/upgrade-one-project
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Upgrade one project and see what changed,” chapter 1 of Upgrading Python Dependencies, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/upgrade-one-project. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Upgrade one project and see what changed

By the end of this chapter you can upgrade a real project, see each line of its output that changed, and write down in five lines whether to take the upgrade.

This book follows one small project throughout: a script that plans maintenance visits for a company that looks after lifts. We call it the planner. It prints a plan of 15 lines for the quarter, and its five libraries have newer releases. Type the new version numbers into its list, install them and run it, and it finishes as it did before, with no error. Yet some of its lines now say something different. One of them sends an engineer out on a public holiday, and it looks tidier than the line it replaced.

Nothing in the run says which lines those are, or whether anyone should care. Someone should: dispatch works from the plan, the engineers' app takes its UTC times, and the accountant runs the query on its last line. So we keep the old plan beside the new one, read each changed line by what it does to one of those people, and only then decide.

## A small planner and its six pins {#the-planner-and-its-pins}

The planner reads its six sites from one file. A row gives a site's country and region, its time zone, the date and time of its first visit, the number of weeks between visits, and a contact number. Every later visit keeps the first one's local time, so Hafen, in Berlin, is visited every 12 weeks at 02:30, and Bazaar, in Mumbai, every 11 weeks at 10:00. The other four are Marktplatz in Berlin, Wharf and Quay in Britain, and Lockhart in New York. From those rows the planner works out every visit in the quarter, moves a visit off any public holiday, converts each local time to UTC, and puts each contact number into the international format. Its last line is the quarter's report query.

Here is the whole plan, on the releases that the planner already uses. Read it once with some care, because every comparison in this book is made against these lines.

Example `plan-the-visits` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.1:

```python
"""Build the old environment, run the planner in it, and print the plan it makes for the quarter: the visit lines and
the report's SQL. The count of lines is the figure the chapter's comparison starts from."""
import tempfile
from pathlib import Path

from lib import envs

with tempfile.TemporaryDirectory() as root:
    python = envs.build_env("old", envs.PINS["old"], Path(root))   # the old pins and their dependencies, nothing else
    run = envs.run_in_env(python, "case/planner.py")               # the planner's runner, run by that environment's Python

assert run.returncode == 0, run.stderr
plan = run.stdout.splitlines()
visits = [line for line in plan if not line.startswith("SELECT")]  # the report's SQL is the plan's last line
print("lines in the plan, old pins:", len(plan))
print("visits in the plan, old pins:", len(visits))
for line in plan:
    print(line)
```

Output:

```text
lines in the plan, old pins: 15
visits in the plan, old pins: 14
Hafen      2027-01-03 02:30 Europe/Berlin    utc 2027-01-03 01:30  +493023125417
Hafen      2027-03-28 02:30 Europe/Berlin    utc 2027-03-28 00:30  +493023125417
Marktplatz 2027-01-11 09:00 Europe/Berlin    utc 2027-01-11 08:00  INVALID(49 030 23125 512)
Marktplatz 2027-02-22 09:00 Europe/Berlin    utc 2027-02-22 08:00  INVALID(49 030 23125 512)
Wharf      2027-01-05 08:30 Europe/London    utc 2027-01-05 08:30  +442079460123
Wharf      2027-02-02 08:30 Europe/London    utc 2027-02-02 08:30  +442079460123
Wharf      2027-03-02 08:30 Europe/London    utc 2027-03-02 08:30  +442079460123
Wharf      2027-03-30 08:30 Europe/London    utc 2027-03-30 07:30  +442079460123
Bazaar     2027-01-04 10:00 Asia/Kolkata     utc 2027-01-04 04:30  +442079460456
Bazaar     2027-03-23 10:00 Asia/Kolkata     utc 2027-03-23 04:30  +442079460456 moved
Lockhart   2027-01-06 13:00 America/New_York utc 2027-01-06 18:00  +12125550123
Lockhart   2027-02-17 13:00 America/New_York utc 2027-02-17 18:00  +12125550123
Lockhart   2027-03-31 13:00 America/New_York utc 2027-03-31 17:00  +12125550123
Quay       2027-02-01 07:00 Europe/London    utc 2027-02-01 07:00  +442079460789
SELECT site, DATE_TRUNC('QUARTER', CAST(visit_day AS DATE)) AS quarter, COUNT_BIG(*) AS visits FROM visits GROUP BY site, DATE_TRUNC('QUARTER', CAST(visit_day AS DATE))
```

After the count come 14 visits and the query. A visit line gives the site, the local date and time, the zone, the UTC time and the contact. Two marks need a word. `moved` means that the visit fell on a public holiday, so the planner took the next day that isn't one. `INVALID(...)` means that the contact number failed validation, and the planner printed it as it was typed, so that dispatch can see what's wrong. Notice what the plan doesn't say: no line names the library that produced it. So this chapter compares whole lines, and leaves the causes for later.

A **dependency** is a separately released package that a project, or another package, needs in order to work. A **release** is one version of a package, published as one or more files that others can install. A **package index** is a server that lists the releases of many packages and offers their files to installers; PyPI is the public one for Python. A **pin** is a rule that allows exactly one version of a package. The planner imports five libraries. It has six pins, because python-dateutil needs a small package that is itself called six, and that makes six a dependency of the planner too. The table sets the old pins beside the new ones.

| Library | Old pins | New pins | What the planner uses it for |
| --- | --- | --- | --- |
| `holidays` | 0.109 | 0.111 | the public holidays of each region |
| `python-dateutil` | 2.9.0.post0 | 4.0.0 | typed times, recurring visits and time zones |
| `six` | 1.17.0 | none | needed by python-dateutil 2.9.0.post0 |
| `tzdata` | none | 2026.6 | zone data that python-dateutil 4.0.0 needs |
| `phonenumbers` | 9.0.45 | 9.0.46 | checking and formatting contact numbers |
| `sqlglot` | 30.31.0 | 30.36.0 | translating the report's query to T-SQL |
| `cachetools` | 7.3.3 | 8.0.0 | caching the holiday lookups |

The new pins have no `six`, because python-dateutil 4.0.0 needs `tzdata` instead, and that takes the sixth place. These releases are real, and the dates are PyPI's: holidays 0.111 came out on Dec 15, 2026, python-dateutil 4.0.0 on Nov 1, 2026, and phonenumbers 9.0.46 on Dec 21, 2026.

The company, its sites and its phone numbers are invented. Every number sits in a block that a regulator keeps for fiction: the two Berlin numbers in the block that [Germany's Federal Network Agency](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Nummerierung/DramaNumbers/artikel.html) keeps for drama productions, Lockhart's in the range that the [North American numbering administrator](https://www.nanpa.com/numbering/555-line-numbers) reserves for fiction, and the London numbers that Wharf and Quay use, and the one for Bazaar, whose contact works at the company's London office, all in the range 020 7946 0000 to 0999, which [Ofcom](https://www.ofcom.org.uk/phones-and-broadband/phone-numbers/numbers-for-drama) keeps for drama on television and radio.

## Build the old environment beside the new {#build-both-environments}

An **upgrade** is the move of a dependency from the release that a project uses to a newer one. In this book it has a second half, checking what changed, and the common habit leaves that out. Install the new pins over the old ones, and the old set is gone, so there's nothing left to check against. You can put it back if someone wrote the old pins down and kept the input, but by then you're reconstructing the plan, not comparing it.

So keep two environments. A **virtual environment** is a folder that points to one Python and holds the packages installed for it, apart from those of every other project on the machine. The old one holds the old pins, the new one holds the new pins, and either can run the planner at any time.

In your own project that takes two commands for each set. `uv venv old` makes the folder, and `uv pip install --python old -r old-pins.txt` installs the pins listed in that file. Do the same for `new`, and leave `old` alone.

This book's examples do it with uv 0.14.0 and Python 3.13.16, from package files that the book ships, so the comparison doesn't depend on what the index holds on the day. They also install only what the list names, and that has a catch. Leave six out of the old pins, and the environment still builds. The planner then fails when python-dateutil imports it. `uv pip check --python old` finds the gap before the planner does.

## Run the same sites through both {#same-sites-two-plans}

Before the next example runs, make a prediction. How many of the plan's lines will differ between the old pins and the new, and in which fields? Write the number down, then check it against the printed count.

Example `upgrade-and-compare` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.1:

```python
"""Build the old and the new environments side by side, run the planner in each, and compare the two plans line by line.
Both runs exit 0 with nothing on their error output, so only the comparison shows which lines changed."""
import tempfile
from pathlib import Path

from lib import compare, envs

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    # Each set gets its own folder, so the old environment survives the new one's build and can be run beside it.
    old_python = envs.build_env("old", envs.PINS["old"], root)
    new_python = envs.build_env("new", envs.PINS["new"], root)
    old = envs.run_in_env(old_python, "case/planner.py")
    new = envs.run_in_env(new_python, "case/planner.py")

assert old.returncode == 0 and new.returncode == 0
print("exit code, old pins:", old.returncode)
print("exit code, new pins:", new.returncode)
print("error output lines, old pins:", len(old.stderr.splitlines()))
print("error output lines, new pins:", len(new.stderr.splitlines()))
old_lines, new_lines = old.stdout.splitlines(), new.stdout.splitlines()
print("lines, old pins:", len(old_lines))
print("lines, new pins:", len(new_lines))
changed = compare.changed_lines(old_lines, new_lines)   # (position, old line, new line), counted from 1
print("changed lines:", len(changed))
print("lines that match:", len(old_lines) - len(changed))
for position, before, after in changed:
    print(f"line {position}, old pins:", before)
    print(f"line {position}, new pins:", after)
```

Output:

```text
exit code, old pins: 0
exit code, new pins: 0
error output lines, old pins: 0
error output lines, new pins: 0
lines, old pins: 15
lines, new pins: 15
changed lines: 5
lines that match: 10
line 2, old pins: Hafen      2027-03-28 02:30 Europe/Berlin    utc 2027-03-28 00:30  +493023125417
line 2, new pins: Hafen      2027-03-28 02:30 Europe/Berlin    utc 2027-03-28 01:30  +493023125417
line 3, old pins: Marktplatz 2027-01-11 09:00 Europe/Berlin    utc 2027-01-11 08:00  INVALID(49 030 23125 512)
line 3, new pins: Marktplatz 2027-01-11 09:00 Europe/Berlin    utc 2027-01-11 08:00  +493023125512
line 4, old pins: Marktplatz 2027-02-22 09:00 Europe/Berlin    utc 2027-02-22 08:00  INVALID(49 030 23125 512)
line 4, new pins: Marktplatz 2027-02-22 09:00 Europe/Berlin    utc 2027-02-22 08:00  +493023125512
line 10, old pins: Bazaar     2027-03-23 10:00 Asia/Kolkata     utc 2027-03-23 04:30  +442079460456 moved
line 10, new pins: Bazaar     2027-03-22 10:00 Asia/Kolkata     utc 2027-03-22 04:30  +442079460456
line 15, old pins: SELECT site, DATE_TRUNC('QUARTER', CAST(visit_day AS DATE)) AS quarter, COUNT_BIG(*) AS visits FROM visits GROUP BY site, DATE_TRUNC('QUARTER', CAST(visit_day AS DATE))
line 15, new pins: SELECT site, DATETRUNC(QUARTER, CAST(visit_day AS DATE)) AS quarter, COUNT_BIG(*) AS visits FROM visits GROUP BY site, DATETRUNC(QUARTER, CAST(visit_day AS DATE))
```

Both runs exit with code 0 and write nothing to their error output. That says the planner finished, and nothing about what it printed. A changed line is a line of the plan that differs between the two sets, and there are 5: four visits and the report's query.

The comparison pairs lines by position, line 2 with line 2. That's fair only while both plans keep the same lines in the same order. Add one visit near the top, and every line after it pairs with the wrong neighbour and shows as changed. So check the pairs before you read the changes. Here both plans have 15 lines, and each printed pair names the same site. When rows can come and go, pair them by something that the upgrade can't change, such as the site and the visit's place in that site's own list. The date won't do, because it's one of the things that moved.

That settles how many. Which fields is harder to see here, because a pair of long lines doesn't show where they part, so the next section takes the lines apart.

## Read every changed line {#read-every-changed-line}

A difference isn't yet a judgement. Whether a move is right depends on the company's rules and on the people who rely on the line, and no library's release notes can supply either. So we read each changed line by what it does to a person.

Before the lines one by one, look at the shape of the whole change. The next example lays the visits out as a grid, one row per visit and one column per field, and marks each cell that differs.

Example `first-upgrade-note` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.1:

```python
"""Run the planner in both environments, draw the visits field by field with the cells that differ marked, and print
the counts the upgrade note states. A cell is one field of one visit; the note's items are the five lines of the decision."""
import tempfile
from collections import Counter
from pathlib import Path

from lib import compare, envs
from lib.figures import save
from lib.visits import GRID, draw_grid, visit_grid

# The five lines of the decision, each tagged as the note tags it: a decision, a better option, a condition, or an open question.
NOTE = [
    ("take it, on one condition", "decision"),
    ("two phone numbers that dispatch can use", "better"),
    ("Bazaar's visit goes back to Mar 23 by hand", "condition"),
    ("which SQL Server does the accountant run?", "open question"),
    ("what should happen to a visit whose local time doesn't exist?", "open question"),
]

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    old = envs.run_in_env(envs.build_env("old", envs.PINS["old"], root), "case/planner.py")
    new = envs.run_in_env(envs.build_env("new", envs.PINS["new"], root), "case/planner.py")
assert old.returncode == 0 and new.returncode == 0
old_lines, new_lines = old.stdout.splitlines(), new.stdout.splitlines()
labels, cells = visit_grid(old_lines, new_lines)           # one row per visit, one column per field in GRID

fig = draw_grid(labels, cells)
save(fig, "plan-by-field")

by_field = Counter(name for flags in cells for name, differs in zip(GRID, flags) if differs)
print("plan lines, old pins:", len(old_lines))
print("changed lines:", len(compare.changed_lines(old_lines, new_lines)))
print("cells in the grid:", sum(len(flags) for flags in cells))
print("changed cells:", sum(by_field.values()))
for name in GRID:
    if by_field[name]:
        print(f"changed cells, {name}:", by_field[name])
print("conditions:", sum(kind == "condition" for _, kind in NOTE))
print("open questions:", sum(kind == "open question" for _, kind in NOTE))
```

Output:

```text
figure: figures/plan-by-field.svg
plan lines, old pins: 15
changed lines: 5
cells in the grid: 70
changed cells: 6
changed cells, date: 1
changed cells, utc: 2
changed cells, contact: 2
changed cells, moved: 1
conditions: 1
open questions: 2
```

In Figure 1.1 a square is a cell that changed and a dot is one that didn't. Most of the grid is dots: 6 of 70 cells differ. Bazaar's visit has three of them, its date, its UTC time and its `moved` mark. Hafen has one, in the UTC time, and each Marktplatz visit has one, in the contact. The query isn't a visit, so the grid leaves it out. Most of an upgrade is silence, and what does change is scattered.

*Figure 1.1. The visits by field, with the cells that differ between the old and new plans marked.*

![Six cells differ between the two plans, in four fields and four visits; the rest of the grid matches](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.1/figures/plan-by-field.svg)

Hafen's second visit, on Mar 28, 2027, is booked for 02:30 local time. That night the clocks in Berlin jump from 02:00 to 03:00, so 02:30 local doesn't occur. The EU's [summer-time directive, 2000/84/EC](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32000L0084), sets the jump at 01:00 UTC on the last Sunday in March. The old pins give the visit 00:30 UTC, which is 01:30 on the clock before the jump. The new pins give 01:30 UTC, which is 03:30 on the clock after it. Both are real times, and neither is the booked 02:30. The engineers' app takes the UTC time, so the engineer who was due at 01:30 by the clock in Berlin is now due at 03:30. Which one the company wants is for the company to say.

Marktplatz has two visits, on Jan 11 and Feb 22, and both carry the contact 49 030 23125 512. On the old pins the planner can't validate that number, so it prints `INVALID(49 030 23125 512)` in its place. On the new pins it prints `+493023125512`, the international form for a valid number. This one is right for the company: dispatch can now ring the number that was typed.

Bazaar is the line that no check in this chapter can judge. The eleven-week cadence from Jan 4 lands on Monday, Mar 22, 2027. On the old pins the planner moves that visit to Tuesday, Mar 23, and marks it `moved`. On the new pins the visit stays on Mar 22, and the line carries no mark. Nothing in the new line looks wrong: the mark is gone, and the visit sits on its booked day. Only someone who knows which holiday list applies can see what's wrong.

Holi falls on two different days in 2027, depending on whose list you read. Maharashtra's gazette of Dec 21, 2026 ([a copy](https://bombaychamber.com/wp-content/uploads/2026/12/Public-Holiday-2027.pdf) on a chamber of commerce's website) makes Monday, Mar 22 a public holiday in the state, as the festival's second day. The central government's [list for its own offices](https://utilities.cept.gov.in/dop/pdfbind.ashx?id=15435) gives Tuesday, Mar 23 for those in Delhi, and lists Holi elsewhere as one of the optional days that a state's committee can pick. The holidays package gives Mar 22 in 0.109 and 0.110, and Mar 23 in 0.111. The release notes for 0.111 say only that the date was fixed, and the [pull request](https://github.com/vacanza/holidays/pull/4373) names the central list as the source. The release came out six days before the state's gazette, so it couldn't have followed it.

Neither list is a mistake, and the release did what its pull request says. But the company's site is in Mumbai, so the company goes by the state's list. For this company the old line was right and the new one is wrong: an engineer would travel to a site on a public holiday. A release can be deliberate, documented and correct for the people who asked for it, and still be wrong for you.

The last changed line is the accountant's. The planner writes its report query in DuckDB's SQL, and sqlglot translates it to T-SQL, the dialect of SQL Server. The old pins write `DATE_TRUNC`, and the new pins write `DATETRUNC`. Microsoft's [DATETRUNC (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/functions/datetrunc-transact-sql) page says that `DATETRUNC` arrived in SQL Server 2022, and it documents no `DATE_TRUNC` in T-SQL at all. We ran neither query on a server. By the documentation, though, the old line had no version to run on, and the new one runs on 2022 or later. So the new line is no worse for the accountant, and whether it's any better depends on which SQL Server they have.

Put the five lines together, and the upgrade is neither good nor bad. Two lines are better, one is wrong, and two wait for an answer. The last column is a guess from the kind of value that changed. All five libraries moved at once, so nothing here shows a cause, and [chapter 4](#move-one-package-at-a-time) tests each guess.

| Changed line | For the company | Library we suspect |
| --- | --- | --- |
| Hafen, Mar 28 | open: the booked time doesn't exist | python-dateutil, or its zone data |
| Marktplatz, two visits | better | phonenumbers |
| Bazaar, Mar 22 | wrong | holidays |
| The report's query | open: which SQL Server? | sqlglot |

**Working rule:** Read each changed line against your own rules, and against the person who depends on it, before you open the library's notes. The notes say what a release meant to do, and only you can say what the line has to do. When no rule of yours covers a line, write it down as a question for a person, and don't let the new release answer it for you.

## Give both releases one badly typed date {#feed-it-a-bad-date}

[The comparison](#same-sites-two-plans) covered the six rows in the sites file, and every date in them is typed correctly. The next row that someone adds may not be. The planner takes each visit's date and time from the row's first-visit column, where `2027-03-15T12:15` means 12:15 on Mar 15, 2027. Suppose someone types the same moment as `20270315121500`, fourteen digits with no `T` between the date and the time. A person can still read it. What does each set of pins do with it?

Example `one-bad-row` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.1:

```python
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
```

Output:

```text
typed visit: 20270315121500
exit code, old pins: 0
planned visit, old pins: Wharf      2027-03-15 21:50 Europe/London    utc 2027-03-15 21:50  +442079460123
exit code, new pins: 1
error, new pins: ValueError: Expected 2 digits, got '0'
```

The old pins plan the visit for 21:50, more than nine hours late, and exit with code 0. The planner reads dates with python-dateutil's `isoparse`, and the old release skips the character after the date, whatever it is. Here that's the `1` of `12`, so the time starts one digit late: `21`, then `50`. The new pins stop with `ValueError: Expected 2 digits, got '0'` and exit with code 1.

The error looks like the worse result, and it costs more on the day: the planner builds the whole plan before it prints any of it, so one bad row leaves every site without one. We'd still choose it. Someone has to correct a row before the plan can go out, and that takes a minute. The visit at 21:50 looks like any other line, and the first person to notice is an engineer outside a locked building.

So this is a change for the better, and the comparison couldn't have shown it, because no row in the file was typed that way. Two plans can agree on every line and still come from planners that treat the next row differently. [Chapter 5](#state-a-rule-for-every-input) writes a test that finds inputs like this one without being told which to try.

## Decide, in five lines {#decide-in-five-lines}

A decision on an upgrade fits in five lines: a verdict, what gets better, what has to be put right, and what you still have to ask. For the planner's upgrade they read:

1. Take the upgrade, on one condition.
2. Better: the two Marktplatz visits have a phone number that dispatch can use.
3. The condition: Bazaar's visit goes back to Mar 23 by hand, each time the plan is printed, before anyone uses the plan, because Mar 22 is a holiday on the state's list.
4. To ask the accountant: which SQL Server?
5. To ask the company: what should happen to a visit whose local time doesn't exist?

The verdict is yes, though only two of the five changed lines are plainly better. One is wrong, and a person can put it right before the plan goes out. The other two are open, and neither is a reason to stay, because the old pins had no better answer: they gave Hafen a time that wasn't the booked one either, and wrote the accountant a query that Microsoft's documentation has no place for. [The badly typed date](#feed-it-a-bad-date) counts for the upgrade too, though it's on no line.

The third line is a condition and not a question, since the company already knows which list it goes by. The last two are questions, so each names who has to answer. None of this should live in a note for long: chapter 10 [puts the company's holiday dates into the planner](#set-the-companys-dates) and gives the SQL question [a verdict](#write-the-gate) to stand until the accountant answers, and [chapter 11](#three-patches-for-one-line) turns the answer about Hafen into code.

**Working rule:** Take an upgrade on conditions when every wrong line can be put right by hand before anyone uses the plan, and someone is named to do it. When a wrong line can't be put right that way, write "hold", with the line that holds it and the question whose answer would change that. Put a person beside every question.

## Keep the old plan, its pins and its input {#keep-what-the-run-used}

The comparison worked because the old environment was still there when the new one was built. On a server it usually isn't. The new pins are installed over the old ones, a scheduled job runs, and its log records exit code 0, as it did [in both of our runs](#same-sites-two-plans). The plan goes to dispatch and to the engineers' app looking like any other. The first sign that Bazaar's line has changed is a call from an engineer in Mumbai, outside a building that's closed for Holi.

By then someone will ask what the plan said before. Three things can answer, if you kept them. The first two work only as a pair: the pins that the run used, to build its environment again, and the sites file as it was that day, because the old pins on a changed file print another plan. The third is the printed plan itself, a small text file that answers the question without any rebuilding.

If you keep only one of them, keep the plan, because it needs nothing else to still exist. Then, before the next upgrade is merged, run the old environment and the new one on the same input, as this chapter did. If you keep the old environment's folder for that, keep the Python that it points to as well, because the folder doesn't contain one.

## What is still rough {#what-is-still-rough}

You've now done a whole upgrade, and most of it was by hand. Do it again next month and you'd want better answers to three questions.

*What moved, and why?* We typed the new pins without asking whether [their version numbers](#check-the-usual-advice) had already warned us. A list that someone types can also be wrong, and [a lock file](#lock-the-same-set-twice) is one that nobody types. Our causes are guesses until [each package moves alone](#move-one-package-at-a-time).

*Who notices next time?* This time you did, because you ran a script and read its output. [A stored copy of the plan](#store-the-plan-as-a-snapshot) lets a test do the noticing. Some changes are announced by the library long before they reach a line, in [warnings](#turn-warnings-into-errors) that we never looked for. And a model that shifts all of its predictions a little has no unchanged lines at all, so it needs [another kind of comparison](#compare-with-a-new-seed).

*How do you decide without starting again?* Five libraries moved at once here, and [smaller steps](#move-one-thing-per-step) would have made each line easier to judge. We never asked whether the old pins were [safe to stay on](#match-pins-to-advisories). And a five-line note settles one upgrade, while next Monday's updates need [a rule](#write-the-gate). When a coding agent writes the repair, [its patch](#three-patches-for-one-line) needs checks of its own.

The rest of the book takes these in that order. The planner, its six sites and these 15 lines come along.
