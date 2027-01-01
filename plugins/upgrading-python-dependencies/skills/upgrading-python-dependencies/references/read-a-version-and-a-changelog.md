---
title: "Upgrading Python Dependencies"
chapter: "Read what a version number and a changelog can tell you"
chapter_id: read-a-version-and-a-changelog
book: upgrading-python-dependencies
edition: 2027.01.3
verified: 2027-01-01
edition_code: J24W-03XT
canonical: https://rollingedition.com/upgrading-python-dependencies/read-a-version-and-a-changelog
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Read what a version number and a changelog can tell you,” chapter 2 of Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/read-a-version-and-a-changelog. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Read what a version number and a changelog can tell you

The planner, which books the visits that a lift company's engineers make, moves its phone-number library from 9.0.45 to 9.0.46. Only the last number grew, by one. A release like that is called a patch, and the usual advice is to take patches without looking. Take this one, and the plan's two Marktplatz visits, which used to print their contact as `INVALID(49 030 23125 512)`, print `+493023125512`. That's good for the company, and nobody was told: the run finished as it always does. What could you have known before you ran it? We put that question to the number, then to 334 releases that our own books took, and then to the notes that came with them, to learn what each one promises, what it leaves out, and which lines to test before you believe them.

## Take a version number apart {#take-a-version-apart}

Start with what the number itself says. [PEP 440](https://peps.python.org/pep-0440/), the standard for Python's version numbers, splits a version at its dots into release parts and compares them as numbers, from left to right. The first three are usually called major, minor and patch, and the first one that differs gives the size of the jump. The code finds that size for each library that the planner imports, then sorts some versions and tries some rules on them.

Example `read-a-version` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Take the planner's pins apart: which number moved in each upgrade, how versions sort, and what a specifier allows.

The lines to read first are the five moves: the phone library's is the only patch.
"""
import lib  # first: fixes the threads and seeds
from lib import envs
from packaging.specifiers import SpecifierSet
from packaging.version import Version

PARTS = ["major", "minor", "patch"]
old, new = envs.PINS["old"], envs.PINS["new"]

for name in sorted(old.keys() & new.keys()):  # six and tzdata are in one set only, so neither has a move
    before, after = Version(old[name]), Version(new[name])
    # major, minor and micro read a missing part as 0, so 0.109 is compared as 0.109.0
    pairs = zip(PARTS, (before.major, before.minor, before.micro), (after.major, after.minor, after.micro))
    moved = next(part for part, was, now in pairs if was != now)
    print(f"{name} {before} to {after}: {moved}")

print("as text, in order:", " < ".join(sorted(["9.9.0", "9.10.0"])))
print("as versions, in order:", " < ".join(sorted(["9.9.0", "9.10.0"], key=Version)))

constructed = ["2.9.0.post1", "2.9.0", "2.9.0rc1", "2.9.0.dev1", "2.9.0.post0"]
print("constructed, in order:", " < ".join(sorted(constructed, key=Version)))

for rule, version in [("~=9.0.45", "9.0.46"), ("~=9.0.45", "9.1.0"), ("~=2.9", "2.10"), ("~=2.9", "3.0.0"),
                      ("==9.0.45", "9.0.46")]:
    allowed = SpecifierSet(rule).contains(version)
    print(f"{rule} and {version}: {'allowed' if allowed else 'not allowed'}")
```

Output:

```text
cachetools 7.3.3 to 8.0.0: major
holidays 0.109 to 0.111: minor
phonenumbers 9.0.45 to 9.0.46: patch
python-dateutil 2.9.0.post0 to 4.0.0: major
sqlglot 30.31.0 to 30.36.0: minor
as text, in order: 9.10.0 < 9.9.0
as versions, in order: 9.9.0 < 9.10.0
constructed, in order: 2.9.0.dev1 < 2.9.0rc1 < 2.9.0 < 2.9.0.post0 < 2.9.0.post1
~=9.0.45 and 9.0.46: allowed
~=9.0.45 and 9.1.0: not allowed
~=2.9 and 2.10: allowed
~=2.9 and 3.0.0: not allowed
==9.0.45 and 9.0.46: not allowed
```

To say which jump changed which line, we borrow an answer from [chapter 4](#move-one-package-at-a-time), which moves each package alone. The phone library made the only patch jump of the five, and that patch changed two of the plan's lines. The two major jumps changed one between them: python-dateutil moved Hafen's visit, and cachetools changed nothing that the plan prints. Five libraries are too few to prove anything about jumps, but they show what a jump is. It describes the release, and the people who numbered that release have never seen your plan.

Compare the parts as numbers, never as text. As text, `9.10.0` sorts before `9.9.0`; as versions, it sorts after. A script that picks the highest version with a plain sort works until some part reaches 10, and then it picks the wrong one.

Letters after the release parts move a version earlier or later. A **pre-release** is a version published for testing ahead of a final release, such as an alpha, a beta or a release candidate. It sorts before that final release, and installers normally skip it. `3.0.0rc1` is one, and a daily development build is treated the same way. A post release, such as the old python-dateutil pin's `2.9.0.post0`, corrects how a version was packaged, and sorts after it. The example's line of constructed versions, none of which was published, shows the whole order.

That order is what a rule on versions works with. A **version specifier** is the part of a requirement that says which versions of a package are allowed, written as one or more comparisons, such as `>=2.9,<4`. The comparison to read with care is `~=`, the compatible-release operator, because what it allows depends on how many parts you type. It fixes every part but the last. `~=2.9` allows 2.10 and stops before 3, while `~=9.0.45` allows 9.0.46 and stops before 9.1. A pin, `==9.0.45`, allows one version.

What a jump promises is a separate matter, and it depends on the project. **Semantic versioning** is a scheme that numbers releases in three parts, major, minor and patch: a new major number announces an incompatible change, a new minor number a compatible addition, and a new patch number only compatible fixes. The promise starts at 1.0.0: before it, any release may break code. [Its specification](https://semver.org/) ties that promise to the [public interface](#diff-two-interfaces) that the project declares. **Calendar versioning** is a scheme in which the version number is built from the release date, often with a counter. It [doesn't try to say](https://calver.org/) whether a release breaks anything. PEP 440 sorts both kinds and doesn't tell you which one you're looking at, so find the project's own policy before you read a promise into its number.

## Check "patches are safe" against 334 releases {#check-the-usual-advice}

The usual advice rests on a patch promising only fixes. Where projects do make that promise, does it hold? A **breaking change** is a change in a package that can stop code written for an earlier release from working, such as a removed function or a new required argument. In this book it means that a call that used to work fails. Two studies of Java libraries on Maven Central looked for changes to a library's interface that could do that to compiled code. [Ochoa and colleagues](https://arxiv.org/pdf/2110.07889) found them in 14.6% of patch upgrades and 37.9% of minor ones. [Raemaekers and colleagues](https://doi.org/10.1016/j.jss.2016.04.008), in an earlier study, found them in 23.8% and 35.7%. So for Java interfaces the advice has something behind it: patches broke less often than minor releases, though far from never. But neither study looked at what a program prints, and that's what happened to the planner. No call failed. Two contacts came out different.

For output we have a source of our own. The record is the public pull requests that moved a pin in the 17 books we publish, over the ten weeks from Oct 21 to Dec 31, 2026. It's young, it's ours, and it's mostly AI and data libraries, so it speaks for our examples and no further. In it, an update is one pull request that moves pins, and a release is one package at one version. When an update edited an example's code or its output, we read the diff and the commit message, and traced the edit to a library if they tied it to one. Nothing was rerun, so "traced" means a careful reading, not a proof.

The next example counts 334 releases, each once, by the size of the jump. When two books reached the same release by different jumps, it goes under the smaller. "Other" holds jumps in which none of the first three numbers moved.

Example `jump-against-change` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0), passing in Edition 2027.01.3:

```python
"""How often did a release that changed an example come from each size of jump? Counts and 95% intervals."""
from pathlib import Path

from lib import record
from lib.figures import ACCENT, INK, MUTED, new_figure, save

HERE = Path(__file__).resolve().parent
rows = record.load_updates(HERE / "data" / "record" / "updates.csv")
table = record.release_table(rows)

shares = {}
for jump, counts in table.items():
    n, k = counts["releases"], counts["example_changed"]
    low, high = record.wilson(k, n)
    shares[jump] = (k, n, low, high)
    print(f"{jump} releases: {n}")
    print(f"{jump} changed an example: {k}")
    print(f"{jump} share: {k / n:.1%}")
    print(f"{jump} interval low: {low:.1%}")
    print(f"{jump} interval high: {high:.1%}")

total_k = sum(counts["example_changed"] for counts in table.values())
total_n = sum(counts["releases"] for counts in table.values())
print(f"all releases: {total_n}")
print(f"all changed an example: {total_k}")
print("patch releases that changed an example on a patch jump:", record.changed_on_filed_jump(rows, "patch"))

overlap = shares["patch"][2] <= shares["minor"][3] and shares["minor"][2] <= shares["patch"][3]
assert overlap  # the prose rests on it: this record can't tell patch from minor

fig, ax = new_figure()
jumps = list(shares)
for x, jump in enumerate(jumps):
    k, n, low, high = shares[jump]
    share = k / n
    ax.errorbar(x, share * 100, yerr=[[(share - low) * 100], [(high - share) * 100]], fmt="s", color=ACCENT,
                ecolor=ACCENT, capsize=5, markersize=8, clip_on=False)
    ax.annotate(f"{k} of {n}", (x, high * 100), textcoords="offset points", xytext=(0, 8), ha="center",
                color=INK, fontsize=11)
ax.set_xticks(range(len(jumps)), jumps, color=INK, fontsize=12)
ax.set_xlabel("smallest jump to the release", color=MUTED, fontsize=12)
ax.set_ylabel("changed an example (%)", color=MUTED, fontsize=12)
ax.set_ylim(0, 35)
ax.set_xlim(-0.5, len(jumps) - 0.5)
ax.grid(axis="y", color=MUTED, alpha=0.25)
save(fig, "share-by-jump")
```

Output:

```text
patch releases: 152
patch changed an example: 6
patch share: 3.9%
patch interval low: 1.8%
patch interval high: 8.3%
minor releases: 142
minor changed an example: 5
minor share: 3.5%
minor interval low: 1.5%
minor interval high: 8.0%
major releases: 17
major changed an example: 1
major share: 5.9%
major interval low: 1.0%
major interval high: 27.0%
other releases: 23
other changed an example: 0
other share: 0.0%
other interval low: 0.0%
other interval high: 14.3%
all releases: 334
all changed an example: 12
patch releases that changed an example on a patch jump: 4
figure: figures/share-by-jump.svg
```

| Smallest jump | Releases | Changed an example | Share | 95% interval |
| --- | --- | --- | --- | --- |
| patch | 152 | 6 | 3.9% | 1.8% to 8.3% |
| minor | 142 | 5 | 3.5% | 1.5% to 8.0% |
| major | 17 | 1 | 5.9% | 1.0% to 27.0% |
| other | 23 | 0 | 0.0% | 0.0% to 14.3% |

The size of the jump didn't tell us which releases would change something. Of 152 patch releases, 6 changed an example; among the minor ones, about as many in all, 5 did. The patch row is generous, too. Two of its releases, `mcp` 2.4.1 and `opentelemetry-sdk` 1.46.2, changed an example only in books that came to them by a minor jump, which leaves 4 that did it as a patch.

Counts this small leave room for luck, and the 95% interval says how much. If records like this one were drawn again and again, about 95 in 100 of their intervals would contain the true share. A row with few releases has a wide interval, because one release more or less moves its share a long way. Figure 2.1 draws each share as a square and its interval as a line. The patch and minor lines cover almost the same range, and the major line, which rests on 17 releases, is long enough to take in both. This record can't tell the three apart. That isn't evidence that they're equal: a larger record might separate them.

*Figure 2.1. Share of releases that changed an example, by the smallest jump.*

![The patch and minor intervals cover almost the same range, and the major interval is wide enough to contain both, so the record can't separate the three.](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.3/figures/share-by-jump.svg)

The 12 releases below did very different things. `phonenumbers` 9.0.46 changed how many phone numbers a detector found, `rapidocr` 3.10.1 changed two error rates in text recognition, and `tokenizers` 1.0.0 needed one more call before it would encode anything. Nothing in their numbers says which kind you're getting.

| Smallest jump | Releases traced to a library |
| --- | --- |
| Patch | six, listed below |
| Minor | five, listed below |
| Major | `tokenizers` 1.0.0 |

The six patch releases are `duckdb` 2.0.1, `mcp` 2.4.1, `opentelemetry-sdk` 1.46.2, `phonenumbers` 9.0.46, `presidio-analyzer` 2.2.365 and `rapidocr` 3.10.1. The five minor releases are `deltalake` 1.7.0, `opentelemetry-semantic-conventions` 0.67b2, `sqlglot` 30.36.0, `sqlglot` 30.40.0 and `xgboost-cpu` 3.5.0.

The advice to take patches unread survives because it's usually right: most releases in every row changed none of our examples. What it can't do is tell you which ones will. In production, a bot that merges by the size of the jump alone would have merged `phonenumbers` 9.0.46, and the first person to see the two changed contacts would have been whoever read the plan. You'd notice sooner by comparing the plan before and after each merge.

**Working rule:** Compare the output on every update, patches included, and use the size of the jump to decide how long you spend on the notes. Skip the comparison only for a package whose results never reach anything that you print, store or send, such as a code formatter.

## Read the notes against the behaviour {#read-notes-against-behaviour}

The number couldn't say what changed, so turn to the notes. A **changelog** is a project's own written list of what changed in each release. A **behaviour change** is a change in a package that leaves a call working but makes it give a different result for the same input. It can break code that relied on the old result, without raising an error. That's what you hope to find in the list.

Try it on the release that this chapter opened with. The Python library's own version history leaves most patch releases out, and sends you to Google's libphonenumber, the library that it's a port of. Google's notes for libphonenumber 9.0.46 do cover that release. One line in them lists the regions whose phone data was updated, and DE, for Germany, is among them. That line doesn't say what changed for Germany. But the planner checks two Berlin numbers, so that one line is reason enough to run them through both releases before you merge.

A line can name the very thing you use and still leave out what matters. The [notes for holidays 0.111](https://github.com/vacanza/holidays/releases/tag/v0.111) say in one line that the 2027 dates of Holi and Mahavir Jayanti were fixed. They give neither the new dates nor the list that the dates come from. Even full notes couldn't tell you which list your company goes by, and [chapter 1](#read-every-changed-line) shows why that decides whether the fix is right for you.

And sometimes the page that you'd check first has no line at all. DuckDB, a database that runs inside your program, has a `MERGE` statement that updates, inserts or deletes rows in a target table by matching them against a source table:

```sql
MERGE INTO target USING src ON target.id = src.id
WHEN MATCHED THEN UPDATE SET v = src.v
WHEN NOT MATCHED THEN INSERT (id, v) VALUES (src.id, src.v)
```

Suppose the source holds two rows for the same `id`. Which one should the target keep? DuckDB 2.0.0 stopped with an error, and the [2.0 documentation](https://duckdb.org/docs/2.0/sql/statements/merge_into) still describes that. 2.0.1 doesn't stop. Its [release page](https://github.com/duckdb/duckdb/releases/tag/v2.0.1) names no change to `MERGE`, but it links to an [announcement](https://duckdb.org/2026/11/20/announcing-duckdb-201) that does. The check had made large updates much slower, so 2.0.1 went back to what 1.x did, and its developers expect a fix that keeps both speed and correctness in 2.1. The [pull request](https://github.com/duckdb/duckdb/pull/28701) gives the same reason.

To see what that means for a program, we ran the statement on three versions, once with a source that repeats an `id` and once with a source that doesn't.

Example `notes-against-behaviour` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.3:

```python
"""What DuckDB's MERGE did on 1.5.2, 2.0.0 and 2.0.1 when one target row matched two source rows, and when none did.

The results were recorded from the PyPI wheels (recordings/record_duckdb.py). No DuckDB runs here.
"""
import json
from pathlib import Path

import lib  # first: fixes the threads and seeds

RECORDED = Path(__file__).resolve().parent / "data" / "recorded" / "duckdb" / "results.json"
results = json.loads(RECORDED.read_text(encoding="utf-8"))

for version in sorted(results, key=lambda v: tuple(map(int, v.split(".")))):
    shapes = results[version]["shapes"]
    print(f"duckdb {version} version: {results[version]['duckdb']}")
    repeated = shapes["repeated"]
    if repeated["error"]:
        print(f"duckdb {version}, one target row matched twice: error {repeated['message'].split(':')[0]}")
    else:
        print(f"duckdb {version}, one target row matched twice: returned {repeated['returned']}")
    unique = shapes["unique"]
    print(f"duckdb {version}, no target row matched twice: returned {unique['returned']}")
```

Output:

```text
duckdb 1.5.2 version: 1.5.2
duckdb 1.5.2, one target row matched twice: returned 3
duckdb 1.5.2, no target row matched twice: returned 2
duckdb 2.0.0 version: 2.0.0
duckdb 2.0.0, one target row matched twice: error Invalid Input Error
duckdb 2.0.0, no target row matched twice: returned 2
duckdb 2.0.1 version: 2.0.1
duckdb 2.0.1, one target row matched twice: returned 3
duckdb 2.0.1, no target row matched twice: returned 2
```

We recorded these results from the PyPI [wheel](#lock-the-same-set-twice) of each version, so DuckDB doesn't run when the example does.

| DuckDB version | One target row matched twice | No target row matched twice |
| --- | --- | --- |
| 1.5.2 | returned 3 | returned 2 |
| 2.0.0 | error Invalid Input Error | returned 2 |
| 2.0.1 | returned 3 | returned 2 |

Look at the 3. With a clean source, the statement touches two rows: one that the target has and one that it doesn't, and it returns 2. With the repeat, 1.5.2 and 2.0.1 return 3, because one row was updated twice and counted twice. The announcement warns that the value left in that row can vary, and tells you to make sure that each target row has at most one match. So the version that stopped was telling you about a problem in the data, and the versions that didn't stop let it through.

The size of the jump misleads here as well. The error arrived with a major release, where you'd look for it, and left in a patch. A rule that merges patches unread would take 2.0.1, and a job that had relied on the error to catch repeated rows would go on without it. A check on the output catches both moves, and [chapter 6](#which-check-catches-what) sets it beside the other checks.

**Working rule:** In any changelog, test two kinds of line before you believe them: a line that names something you use, such as a function, a statement, a region or a country, and a line that says a value was fixed, because a fix is a different result for everyone who had the old one. Run the case that the line is about on both versions, with an ordinary case beside it. When the notes are silent about something that you can't afford to have wrong, test it anyway, and look in the announcement and the pull requests for the reason.

## Tell changed files from changed behaviour {#changed-files-or-changed-behaviour}

We found the 12 releases in the [record](#check-the-usual-advice) by looking for edited files, and an edited file is weaker evidence than it looks. A changed file is an edit to an example in a pull request. A changed behaviour is a different result from the same call. Either can come without the other. `tokenizers` 1.0.0 made us edit four example scripts in one book, to add the call that it needs, and no output moved. `rapidocr` 3.10.1 moved two printed error rates, and we edited no code. So what was behind each edit?

Example `changed-files-or-behaviour` (Python 3.13.16 · numpy 2.6.0), passing in Edition 2027.01.3:

```python
"""Which updates changed a file, and what each change was traced to. A pull request counts once, under its strongest
cause: library, then version line only, then ours, then unclear."""
from pathlib import Path

import lib  # first: fixes the threads and seeds
from lib import record

HERE = Path(__file__).resolve().parent
rows = record.load_updates(HERE / "data" / "record" / "updates.csv")
RANK = ["library", "version line only", "ours", "unclear"]

changed = [r for r in rows if r["changed_code"] == "yes" or r["changed_outputs"] == "yes"]
updates = {}
for row in changed:
    key = (row["book"], row["pull_request"])
    cause = row["cause"]
    entry = updates.setdefault(key, {"cause": cause, "packages": []})
    if RANK.index(cause) < RANK.index(entry["cause"]):
        entry["cause"] = cause
    # A package can move with the one that caused the change; the record calls its own cause unclear.
    mark = " (unclear)" if cause == "unclear" else ""
    entry["packages"].append(f"{row['package']} {row['to_version']}{mark}")

print(f"updates with changed files: {len(updates)}")
for cause in RANK[:3]:
    count = sum(1 for u in updates.values() if u["cause"] == cause)
    print(f"updates by cause, {cause}: {count}")

releases = record.changed_releases(rows, kind="example")
print(f"releases with a library cause that changed an example: {len(releases)}")

unclear = {(r["package"], r["to_version"]) for r in rows if r["cause"] == "unclear"}
print(f"releases with an unclear cause: {len(unclear - set(releases))}")

for (book, pull), u in sorted(updates.items(), key=lambda item: (RANK.index(item[1]["cause"]), item[0])):
    print(f"{u['cause']}: {book} pull request {pull}: {', '.join(sorted(set(u['packages'])))}")
```

Output:

```text
updates with changed files: 15
updates by cause, library: 12
updates by cause, version line only: 2
updates by cause, ours: 1
releases with a library cause that changed an example: 12
releases with an unclear cause: 10
library: business-intelligence-with-agents pull request 44: duckdb 2.0.1, sqlglot 30.36.0
library: business-intelligence-with-agents pull request 54: sqlglot 30.40.0
library: data-governance-as-code pull request 111: phonenumbers 9.0.46
library: data-governance-as-code pull request 4: cryptography 50.0.2 (unclear), presidio-analyzer 2.2.365, presidio-anonymizer 2.2.365 (unclear)
library: data-governance-as-code pull request 95: duckdb 2.0.1
library: document-parsing-and-extraction pull request 10: rapidocr 3.10.1
library: language-models-from-the-ground-up pull request 57: tokenizers 1.0.0
library: machine-learning-with-tabular-data pull request 11: xgboost-cpu 3.5.0
library: model-context-protocol-in-practice pull request 74: mcp 2.4.1, mcp-types 2.4.1 (unclear)
library: observability-for-llm-applications pull request 41: tokenizers 1.0.0
library: observability-for-llm-applications pull request 64: mcp 2.4.1, mcp-types 2.4.1 (unclear), opentelemetry-api 1.46.2 (unclear), opentelemetry-exporter-http-transport 0.67b2 (unclear), opentelemetry-exporter-otlp-common 0.67b2 (unclear), opentelemetry-exporter-otlp-proto-common 1.46.2 (unclear), opentelemetry-exporter-otlp-proto-http 1.46.2 (unclear), opentelemetry-instrumentation 0.67b2 (unclear), opentelemetry-proto 1.46.2 (unclear), opentelemetry-sdk 1.46.2, opentelemetry-semantic-conventions 0.67b2
library: open-table-formats pull request 30: deltalake 1.7.0, duckdb 2.0.1
version line only: observability-for-llm-applications pull request 14: openinference-semantic-conventions 0.1.47
version line only: observability-for-llm-applications pull request 23: openinference-semantic-conventions 0.1.48
ours: observability-for-llm-applications pull request 34: openai 3.66.0
```

Most of the edits did come from a library, but not all of them. Of 15 updates that changed an example, we traced 12 to a library.

| What the diff showed | Updates | One of them |
| --- | --- | --- |
| a library changed something | 12 | `phonenumbers` 9.0.46 moved the counts that a detector prints |
| only a printed version changed | 2 | an example prints the version of `openinference-semantic-conventions`, and nothing else moved |
| we changed the example ourselves | 1 | the update that brought `openai` 3.66.0 also changed how our examples time their calls |

The last two rows are the ones to watch for in your own project. A program that prints its library's version shows a difference on every update, and reviewers learn to wave it through. An edit of your own that travels with an update gets blamed on the library, or hides what the library did. Keep versions out of the output that you compare, and keep your own edits out of the updates.

One caution about the number 12: it counts updates here and releases in the table above, and the two agree by chance. One update can bring two of those releases, and `duckdb` 2.0.1 arrived in three updates.

Another 10 releases moved in the same pull requests as one that we traced, and the diff doesn't show whether they changed anything. The example marks them as unclear. They're outside the 12 releases, so read that as the number we traced, not as the most it could be.

A reading of the diff can go no further than that. To show that a package changed a result, move that package alone, leave every other pin where it was, and run again. Until then, write "changed after the upgrade", not "changed because of" it. [Chapter 4](#move-one-package-at-a-time) does this for each of the plan's changed lines.

For the phone library, you could have known this much before the run: the number said that the maintainers thought the release was small, and one line of Google's libphonenumber notes named Germany. Neither said that Marktplatz's contact would become a number that dispatch can ring. You'd still have had to run the plan to learn that, but you'd have known which two lines to look at first.
