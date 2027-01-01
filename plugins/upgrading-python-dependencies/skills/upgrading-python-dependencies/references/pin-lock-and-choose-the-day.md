---
title: "Upgrading Python Dependencies"
chapter: "Pin, lock and choose the day you resolve"
chapter_id: pin-lock-and-choose-the-day
book: upgrading-python-dependencies
edition: 2027.01.3
verified: 2027-01-01
edition_code: J24W-03XT
canonical: https://rollingedition.com/upgrading-python-dependencies/pin-lock-and-choose-the-day
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Pin, lock and choose the day you resolve,” chapter 3 of Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/pin-lock-and-choose-the-day. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Pin, lock and choose the day you resolve

By the end of this chapter you can lock a project to the releases that an index held at a moment you choose, let a second person install from that lock, and move it when you mean to.

Two colleagues install the planner, the script behind a lift company's visit plan, from the same list of names. One does it in November and the other on the last day of December. Both installs finish without an error, and they hold different releases of holidays and python-dateutil. Neither install says so, and the first sign may be two plans that disagree.

[Chapter 1](#the-planner-and-its-pins) avoided this by typing its pins by hand. That was enough for one upgrade on one machine. For a second person, let a tool write the list. A resolver picks the releases, a lock file records them, and a cutoff fixes the moment at which the index is read. We lock two of the planner's five libraries here, holidays and python-dateutil, with whatever they need. We call them the pair. The day changes both, because a rule in one holds back the other. The planner's own lock would list all five.

## Why six pins typed by hand fall short {#why-pins-by-hand-fall-short}

A list typed by hand holds only what its author remembered. The planner imports five libraries, and the package six isn't one of them, so nothing in the planner's code says to list it. python-dateutil 2.9.0.post0 needs six, and python-dateutil 4.0.0 needs tzdata instead. Forget either one, and what happens next depends on which.

The install won't tell you if it takes only the names on the list, as [chapter 1's environments](#build-both-environments) do. Leave out six, and the old environment builds, then the planner stops when python-dateutil tries to import it. That's the better case, because someone sees it. Leave out tzdata, and the new environment builds and the planner runs to the end. It reads the machine's own zone files if there are any. On a machine that has none, it prints local times in the UTC column and exits with code 0, and an engineer is sent out at the wrong hour. Run `uv pip check --python new` before the first plan: it reports either gap.

A list of ranges has another problem, because it leaves the choice to the day. Suppose it reads `holidays>=0.109`. The list doesn't say which holidays that is: it's the newest release that fits when the install runs. Two installs a month apart can build two different planners from it, and both finish without an error.

So a second person needs more than names. They need the exact version of every package, including the ones that nobody thought to list, the files of each version, and the moment at which the choice was made.

## Build a small resolver {#a-small-resolver}

A **resolver** is the part of a package installer that picks one release of each package, so that every version rule stated by the project and by the packages themselves holds at once. It reads those rules in two places: your project's own list, and what each release publishes about the packages it needs. A **direct dependency** is a package that a project lists among its own requirements. A **transitive dependency** is a package that a project doesn't list, and needs only because one of its dependencies requires it. Here the direct ones are holidays and python-dateutil. The transitive ones are six, which python-dateutil 2.9.0.post0 needs, and tzdata, which python-dateutil 4.0.0 needs.

A resolver starts with the newest release of each package, as uv's page on [resolution](https://docs.astral.sh/uv/concepts/resolution/) describes. **Backtracking** is a resolver's way of searching: when a choice breaks a rule, it goes back to an earlier choice and tries another release there. A resolver that backtracks far enough finds a set that fits, or reports that there is none.

To see each step, we use a small resolver of our own, one short function in `examples/lib/lock.py`. uv's is far more elaborate, but it shares the order: the newest release first, then the next one down when a rule rules it out.

Every lock in this chapter is made against a local stand-in for PyPI. It's a small server that holds the releases this book uses, one [wheel](#lock-the-same-set-twice) for each, with PyPI's upload times and the rules that each release publishes. The small resolver reads the same record directly, from `releases.csv`. Here it gets the pair, python-dateutil first, and only the releases uploaded before Nov 20, 2026. The record has no holidays release older than 0.109. With one of those in it, this search could end elsewhere, as [chapter 8](#move-one-thing-per-step) shows with uv.

Example `resolve-by-hand` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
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
```

Output:

```text
step: python-dateutil 4.0.0: kept
step: python-dateutil 4.0.0 is rejected: holidays 0.109 requires python-dateutil<3,>=2.9.0.post0
step: python-dateutil 4.0.0: taken back, the search below it found no fit
step: python-dateutil 3.0.0: kept
step: python-dateutil 3.0.0 is rejected: holidays 0.109 requires python-dateutil<3,>=2.9.0.post0
step: python-dateutil 3.0.0: taken back, the search below it found no fit
step: python-dateutil 2.9.0.post0: kept
step: holidays 0.109: kept
step: six 1.17.0: kept
releases rejected before the fit: 2
holidays pin: 0.109
python-dateutil pin: 2.9.0.post0
six pin: 1.17.0
```

The newest python-dateutil doesn't survive the next choice. The resolver keeps 4.0.0, then reaches holidays 0.109, which requires python-dateutil below 3. So it takes 4.0.0 back and tries 3.0.0, which fails on the same rule. After 2 rejected releases, 2.9.0.post0 fits, and it brings six 1.17.0 with it.

Read the rejected lines for the rule that they name. Nothing is wrong with python-dateutil 4.0.0. What holds it back is a line published by another package, and holidays 0.111 has a wider one that accepts it. So with these three holidays releases to choose from, a set with python-dateutil 4.0.0 needs a newer holidays too. (Releases from before the limit would accept it as well, and our small index leaves them out.) One resolve can move both, and [chapter 8](#move-one-thing-per-step) shows how to move them one at a time.

A release can also state which Python it needs, and python-dateutil 4.0.0 does. uv checks that against the range of Python releases that your project allows. The small resolver here leaves it out.

## Lock twice, get the same bytes {#lock-the-same-set-twice}

A **lock file** is a generated file that records the exact version of every package a project needs, transitive dependencies included, usually with a hash of each file. Machines with the same platform and Python version that install from it get the same versions. For each version, uv's lock lists the files that it may be installed from, and they come in two kinds. A **wheel** is a Python package file that's ready to install: an installer unpacks it, with no build step. A **source distribution**, or sdist, is a package file that holds a release's source, which has to be built before it can be installed.

Each file is listed with its hash. A **file hash** is a short fingerprint computed from a file's bytes, which changes when the bytes do. An installer with the expected hash can reject a downloaded file that doesn't match it. uv makes that comparison before it installs anything from the lock.

Start with the moment at which the index is read, because the lock depends on it. Write it into the project's `pyproject.toml`:

```
[tool.uv]
exclude-newer = "2026-11-20T00:00:00Z"
```

That is midnight in UTC at the start of Nov 20, and uv considers only files uploaded before it. The [next section](#choose-a-cutoff-day) says how to choose it. Then lock the project:

```
uv lock
```

uv writes `uv.lock` beside `pyproject.toml`. Commit both. For a single trial, `uv lock --exclude-newer 2026-11-20T00:00:00Z` gives the same pins without an edit, but it isn't a setting: the next plain `uv lock` drops the cutoff from the file.

Does the answer repeat? The next example locks the pair twice, in two new folders with separate caches, and compares the files.

Example `lock-twice` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Lock the pair twice, each time in a new folder with its own cache, at the same cutoff of Nov 20, 2026. Both lock
files are read from the frozen index, so the same inputs give the same bytes: their fingerprints match and the files
are identical. The point rests on the identical line."""
from lib import index, uvrun
import tempfile
from pathlib import Path

CUTOFF = "2026-11-20T00:00:00Z"
server, index_url = uvrun.start_index(18301)
try:
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        locks = []
        for name in ("first", "second"):
            folder = root / name
            home = root / f"home-{name}"  # a scratch HOME and cache for this lock alone
            home.mkdir()
            uvrun.write_project(folder, ["holidays", "python-dateutil"])
            done = uvrun.run_tool(home, ["uv", "lock", "--default-index", index_url, "--exclude-newer", CUTOFF], folder)
            assert done.returncode == 0, done.stderr
            locks.append(folder / "uv.lock")
        # The files exist only inside this folder, so everything read from them is read here.
        first, second = (path.read_bytes() for path in locks)
        pins = uvrun.pins_from_lock(locks[0])
        fingerprints = [uvrun.sha256_prefix(path) for path in locks]
finally:
    index.stop(server)

for name, version in sorted(pins.items()):
    print(f"{name} pin: {version}")
print("lock sha256 of the first lock, 16 hex:", fingerprints[0])
print("lock sha256 of the second lock, 16 hex:", fingerprints[1])
assert first == second
print("identical:", "yes")
```

Output:

```text
holidays pin: 0.109
python-dateutil pin: 2.9.0.post0
six pin: 1.17.0
lock sha256 of the first lock, 16 hex: f9240c2bbc51d02b
lock sha256 of the second lock, 16 hex: f9240c2bbc51d02b
identical: yes
```

The two files are identical, byte for byte, and the fingerprints show it. Try the same on your own project: copy its `pyproject.toml` into an empty folder, run `uv lock` there, and compare the two files. If they differ, something other than the project and the moment is deciding your pins, and that's the first thing to find.

Now the second person. They get the two committed files and run one command:

```
uv sync --locked
```

It makes the project's environment, in `.venv`, and installs the versions that the lock holds. With `--locked` it never resolves again on its own: if someone has added a dependency and not locked, it stops with exit code 1. The second person chooses nothing.

pip can answer the same question, and on this pair it agrees with uv. pip 26.3.1 has a `pip lock` command, which its help labels experimental. It writes the format that [PEP 751](https://peps.python.org/pep-0751/) defines, not a `uv.lock`. The next example runs it at two cutoffs beside `pip install --dry-run --report`, which reports what pip would install, and `uv pip compile`, which writes pins to a requirements file.

Example `pip-and-uv-agree` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Resolve the pair at the Nov 20 and Dec 31, 2026 cutoffs with three tools: pip lock (experimental), pip install
--dry-run --report, and uv pip compile --upgrade. All three read the same frozen index, and at each cutoff they name the
same pins. The point rests on the agreement asserted at the end."""
from lib import index, uvrun
import tempfile
from pathlib import Path

CUTOFFS = {"Nov 20": "2026-11-20T00:00:00Z", "Dec 31": "2026-12-31T00:00:00Z"}
NAMES = ["holidays", "python-dateutil"]
server, index_url = uvrun.start_index(18303)
results = {}
try:
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        requirements = root / "requirements.in"
        requirements.write_text("\n".join(NAMES) + "\n", encoding="utf-8")
        for day, cutoff in CUTOFFS.items():
            home = root / f"home-{day.replace(' ', '-')}"
            home.mkdir()
            work = root / day.replace(" ", "-")
            work.mkdir()
            results[day] = {
                "pip lock": uvrun.pip_lock_pins(home, work, index_url, cutoff, NAMES),
                "pip install --dry-run": uvrun.pip_dry_run_pins(home, work, index_url, cutoff, NAMES),
                "uv pip compile --upgrade": uvrun.uv_compile_upgraded_pins(home, work, index_url, cutoff, requirements),
            }
finally:
    index.stop(server)

for day, tools in results.items():
    for tool, pins in tools.items():
        text = ", ".join(f"{name} {version}" for name, version in sorted(pins.items()))
        print(f"{tool}, {day} pins: {text}")
for day, tools in results.items():
    first, *others = tools.values()
    assert all(other == first for other in others), (day, tools)  # every tool, at this cutoff, names the same pins
nov, dec = results["Nov 20"]["uv pip compile --upgrade"], results["Dec 31"]["uv pip compile --upgrade"]
print("tools that agree at each cutoff:", len(results["Nov 20"]))
print("pins that differ between the two days:", sum(nov.get(name) != dec.get(name) for name in set(nov) | set(dec)))
```

Output:

```text
pip lock, Nov 20 pins: holidays 0.109, python-dateutil 2.9.0.post0, six 1.17.0
pip install --dry-run, Nov 20 pins: holidays 0.109, python-dateutil 2.9.0.post0, six 1.17.0
uv pip compile --upgrade, Nov 20 pins: holidays 0.109, python-dateutil 2.9.0.post0, six 1.17.0
pip lock, Dec 31 pins: holidays 0.111, python-dateutil 4.0.0, tzdata 2026.6
pip install --dry-run, Dec 31 pins: holidays 0.111, python-dateutil 4.0.0, tzdata 2026.6
uv pip compile --upgrade, Dec 31 pins: holidays 0.111, python-dateutil 4.0.0, tzdata 2026.6
tools that agree at each cutoff: 3
pins that differ between the two days: 4
```

At each cutoff, all 3 commands name the same pins. That's one pair on one index, not a promise about your project. We recommend `uv lock` for a project that uses uv, and leaving `pip lock` for trials while it's experimental.

## Choose the day you resolve {#choose-a-cutoff-day}

The three commands that end the [previous section](#lock-the-same-set-twice) gave one answer for Nov 20 and another for Dec 31. What changed is what the resolver could see. A **resolution cutoff** is a date and time given to a resolver, which then considers only files uploaded to the package index before it. It lets someone repeat a resolve later without picking up newer releases. Without one, a resolve takes the index as it stands when it runs, as the two colleagues' installs did.

Write the moment out in full, with its time zone. In this book, "the Nov 20 cutoff" is `2026-11-20T00:00:00Z`, the first moment of that day in UTC, so a file uploaded during Nov 20 is already too late. To use a local time, give its offset: `2026-11-20T00:00:00-05:00` is midnight in New York, and uv records it in the lock as 05:00 UTC. Never write the date alone. uv reads `2026-11-20` as the end of that day in the machine's own time zone, so colleagues in New York and Tokyo would lock at moments 14 hours apart. pip reads the same date as the start of the day.

Example `upload-timeline` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Draw the pair's releases uploaded between Oct 1 and Jan 1 by their upload time, with the two cutoffs as vertical lines,
read from releases.csv. A cutoff hides every release uploaded after it, so the newest holidays a lock can use changes
from 0.109 to 0.111 between the two lines, with no change to any package. The point rests on the two newest-holidays
lines printed below."""
from lib.figures import ACCENT, INK, MUTED, new_figure, save
from lib.uvrun import DATA
import csv
from datetime import datetime, timezone

import matplotlib.dates as mdates

WINDOW = (datetime(2026, 10, 1), datetime(2027, 1, 1))
CUTOFFS = {"Nov 20": datetime(2026, 11, 20), "Dec 31": datetime(2026, 12, 31)}
PACKAGES = ["holidays", "python-dateutil", "tzdata"]  # the pair and tzdata, which the Dec 31 lock brings in
with (DATA / "index" / "releases.csv").open(encoding="utf-8", newline="") as fh:
    releases = list(csv.DictReader(fh))

drawn = []  # (package, version, upload time), in the order the figure draws them
for row in releases:
    if row["package"] not in PACKAGES:
        continue
    # PyPI's upload time is UTC with a trailing Z; the cutoffs are naive dates, so both are naive UTC here.
    uploaded = datetime.fromisoformat(row["upload_time"].replace("Z", "+00:00")).astimezone(timezone.utc).replace(tzinfo=None)
    if WINDOW[0] <= uploaded < WINDOW[1]:
        drawn.append((row["package"], row["version"], uploaded))
drawn.sort(key=lambda item: (PACKAGES.index(item[0]), item[2]))

fig, ax = new_figure()
for position, (name, version, uploaded) in enumerate(drawn):
    ax.plot([uploaded], [position], "s", color=INK, markersize=5)
    # A label goes to the left of its square when a cutoff line would run through it.
    crosses = any(0 < (moment - uploaded).days < 20 or moment.date() == uploaded.date() for moment in CUTOFFS.values())
    ax.annotate(f"{name} {version}", (uploaded, position), xytext=(-6 if crosses else 6, 0),
                textcoords="offset points", ha="right" if crosses else "left", va="center", fontsize=9, color=INK)
for label, moment in CUTOFFS.items():
    ax.axvline(moment, color=ACCENT, linewidth=1.2)
    ax.annotate(f"cutoff {label}", (moment, len(drawn) - 0.4), (4, 0), textcoords="offset points", color=ACCENT,
                fontsize=9, va="bottom")  # set a few points right of the line, so the line doesn't cross it
ax.set(xlim=WINDOW, ylim=(-0.7, len(drawn) + 0.2))
ax.set_yticks([])
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
ax.tick_params(axis="x", colors=MUTED, labelsize=9)
ax.spines[["top", "right", "left"]].set_visible(False)

print("releases drawn:", len(drawn))
for label, moment in CUTOFFS.items():
    visible = [(name, version) for name, version, uploaded in drawn if name == "holidays" and uploaded < moment]
    print(f"newest holidays at {label} cutoff: {visible[-1][1]}")
print("holidays releases hidden by the Nov 20 cutoff:", sum(1 for name, version, uploaded in drawn
                                                       if name == "holidays" and uploaded >= CUTOFFS["Nov 20"]))
save(fig, "pair-uploads-and-cutoffs")
```

Output:

```text
releases drawn: 6
newest holidays at Nov 20 cutoff: 0.109
newest holidays at Dec 31 cutoff: 0.111
holidays releases hidden by the Nov 20 cutoff: 2
figure: figures/pair-uploads-and-cutoffs.svg
```

*Figure 3.1. Upload times of the releases that this book uses, with the two cutoffs; other releases aren't drawn.*

![Upload times of holidays, python-dateutil and tzdata releases from October to December 2026, with the Nov 20 and Dec 31 cutoffs as vertical lines; only holidays 0.110 and 0.111 fall between the two lines.](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.3/figures/pair-uploads-and-cutoffs.svg)

In Figure 3.1, look at what falls between the two lines. Only holidays does: 2 releases, which take the newest one from 0.109 to 0.111. python-dateutil 4.0.0 and tzdata 2026.6 stand to the left of both lines, so both could be seen on Nov 20. You might expect the two locks to differ by one pin.

Example `lock-on-two-days` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Lock the pair at two cutoffs with uv: Nov 20 and Dec 31, 2026. Each lock file is read from the frozen index, and only
the cutoff differs. Between the two days holidays moves to 0.111, python-dateutil to 4.0.0, six leaves and tzdata
arrives. The point rests on the four pins that differ."""
from lib import index, uvrun
import tempfile
from pathlib import Path

CUTOFFS = {"Nov 20": "2026-11-20T00:00:00Z", "Dec 31": "2026-12-31T00:00:00Z"}
server, index_url = uvrun.start_index(18302)
pins = {}
try:
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        for day, cutoff in CUTOFFS.items():
            folder = root / day.replace(" ", "-")
            home = root / f"home-{day.replace(' ', '-')}"
            home.mkdir()
            uvrun.write_project(folder, ["holidays", "python-dateutil"])
            done = uvrun.run_tool(home, ["uv", "lock", "--default-index", index_url, "--exclude-newer", cutoff], folder)
            assert done.returncode == 0, done.stderr
            pins[day] = uvrun.pins_from_lock(folder / "uv.lock")
finally:
    index.stop(server)

print("pins in the Nov 20 lock:", len(pins["Nov 20"]))
print("pins in the Dec 31 lock:", len(pins["Dec 31"]))
differ = sorted(set(pins["Nov 20"]) | set(pins["Dec 31"]))
differ = [name for name in differ if pins["Nov 20"].get(name) != pins["Dec 31"].get(name)]
for name in ("holidays", "python-dateutil", "six", "tzdata"):
    print(f"{name}, Nov 20 pin: {pins['Nov 20'].get(name, 'none')}")
    print(f"{name}, Dec 31 pin: {pins['Dec 31'].get(name, 'none')}")
print("pins that differ:", len(differ))
assert differ == ["holidays", "python-dateutil", "six", "tzdata"]
```

Output:

```text
pins in the Nov 20 lock: 3
pins in the Dec 31 lock: 3
holidays, Nov 20 pin: 0.109
holidays, Dec 31 pin: 0.111
python-dateutil, Nov 20 pin: 2.9.0.post0
python-dateutil, Dec 31 pin: 4.0.0
six, Nov 20 pin: 1.17.0
six, Dec 31 pin: none
tzdata, Nov 20 pin: none
tzdata, Dec 31 pin: 2026.6
pins that differ: 4
```

| Package | Nov 20 pin | Dec 31 pin |
| --- | --- | --- |
| holidays | 0.109 | 0.111 |
| python-dateutil | 2.9.0.post0 | 4.0.0 |
| six | 1.17.0 | none |
| tzdata | none | 2026.6 |

One package became visible, and 4 pins moved. On Nov 20, holidays 0.109 kept python-dateutil below 3. holidays 0.111 accepts 4.0.0, so python-dateutil moves as well, and with it six leaves and tzdata arrives. When a lock moves further than you expected, look for the one release whose rule changed.

A cutoff works on files, not on whole releases. If a release's sdist was uploaded before the cutoff and its wheel after it, uv locks the release with the sdist alone, and the install has to build it. We saw this with a package made up for the test. And a cutoff hides only what was added later. It can't bring back a release that has since been yanked, which is how a project withdraws one: a new resolve at the same cutoff skips it. So keep the lock as well as the moment.

Chapter 1's old pins were chosen by hand, and no cutoff gives them. They hold holidays 0.109 beside phonenumbers 9.0.45, which was uploaded on Dec 4, 2026. holidays 0.110 was uploaded on Dec 1, so any cutoff late enough for that phonenumbers lets in the newer holidays too, and a resolver takes it.

A cutoff has a second use: set a few days back, it keeps you off releases that nobody has tried yet. It holds back security fixes too, and `uv lock --upgrade-package` exits with 0 without telling you. [Chapter 9](#wait-or-take-it-now) weighs that wait against a security fix.

**Working rule:** Write the cutoff into `pyproject.toml` as a full timestamp with its time zone, and commit it with `uv.lock`, whenever someone may have to repeat the resolve. If they only have to install, the lock is enough without it.

## When a fresh lock isn't fresh {#when-a-fresh-lock-isnt-fresh}

December comes, and you want December's pins. You change the date in `pyproject.toml`, run `uv lock`, and it finishes with exit code 0. Has anything moved?

Example `renew-a-lock` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Install from a lock, then move it on purpose. The project's own file holds the cutoff. Editing it from Nov 20 to Dec 31,
2026 and locking again keeps every November pin, and `uv sync --locked` still passes. Only `uv lock --upgrade` moves the
pins, and the next sync installs the December set."""
from lib import index, uvrun
import tempfile
from pathlib import Path

server, index_url = uvrun.start_index(18305)
SETTINGS = '\n[tool.uv]\nexclude-newer = "{cutoff}"\n\n[[tool.uv.index]]\nurl = "{index_url}"\ndefault = true\n'


def set_cutoff(folder, cutoff):
    """Write pyproject.toml with this cutoff, as a person would edit it by hand."""
    path = uvrun.write_project(folder, ["holidays", "python-dateutil"])
    settings = SETTINGS.format(cutoff=cutoff, index_url=index_url)
    path.write_text(path.read_text(encoding="utf-8") + settings, encoding="utf-8")


def uv(*args):
    done = uvrun.run_tool(home, ["uv", *args], folder)
    assert done.returncode == 0, done.stderr
    return done.stdout


def installed():
    """What the project's environment holds, not what the lock says."""
    return ", ".join(uv("pip", "freeze", "--python", ".venv").split()).replace("==", " ")


try:
    with tempfile.TemporaryDirectory() as root:
        home, folder = Path(root) / "home", Path(root) / "project"
        home.mkdir()
        set_cutoff(folder, "2026-11-20T00:00:00Z")
        uv("lock")
        uv("sync", "--locked")
        print("installed from the Nov 20 lock:", installed())

        first = (folder / "uv.lock").read_bytes()
        set_cutoff(folder, "2026-12-31T00:00:00Z")
        uv("lock")
        uv("sync", "--locked")  # passes: a later cutoff alone doesn't make the lock out of date
        assert (folder / "uv.lock").read_bytes() == first
        print("installed after a later cutoff and uv lock:", installed())

        uv("lock", "--upgrade")
        uv("sync", "--locked")
        print("installed after uv lock --upgrade:", installed())
finally:
    index.stop(server)
```

Output:

```text
installed from the Nov 20 lock: holidays 0.109, python-dateutil 2.9.0.post0, six 1.17.0
installed after a later cutoff and uv lock: holidays 0.109, python-dateutil 2.9.0.post0, six 1.17.0
installed after uv lock --upgrade: holidays 0.111, python-dateutil 4.0.0, tzdata 2026.6
```

Nothing has. After the edit and a second `uv lock`, `uv sync --locked` still installs holidays 0.109, python-dateutil 2.9.0.post0, six 1.17.0. uv keeps the versions that an existing `uv.lock` holds as long as they fit, as its page on [locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/) says, and in December November's pins still fit every rule. `--locked` doesn't object, because the lock still fits the project. The planner would go on printing November's plan under a December date.

To renew a lock on purpose, change the date and then ask for the upgrade:

```
uv lock --upgrade
uv sync --locked
```

Now the environment holds holidays 0.111, python-dateutil 4.0.0, tzdata 2026.6. `uv lock --upgrade` also lists each package that it updated, added or removed. If it lists none, nothing newer fits your rules and your cutoff.

A requirements file has the same trap. `uv pip compile` keeps the pins that its output file already holds:

```
uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-11-20T00:00:00Z
uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-12-31T00:00:00Z
uv pip compile requirements.in -o requirements.txt --exclude-newer 2026-12-31T00:00:00Z --upgrade
```

The first command writes November's pins, the second keeps them, and the third moves them. The next example runs all three, then compiles once more into a new file as a control.

Example `compile-over-an-old-file` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Compile the pair at the Nov 20, 2026 cutoff into a requirements file, then compile again at Dec 31 over that same
file, twice: without --upgrade and with it. Without --upgrade, uv keeps the pins the file already has, so the fresh
compile still gives the old pins. With --upgrade it picks the newest that fits on Dec 31. The point rests on the two
Dec 31 holidays pins printed below."""
from lib import index, uvrun
import tempfile
from pathlib import Path

server, index_url = uvrun.start_index(18304)
try:
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        home = root / "home"
        home.mkdir()
        requirements = root / "requirements.in"
        requirements.write_text("holidays\npython-dateutil\n", encoding="utf-8")
        output = root / "requirements.txt"  # the same output file for all three compiles
        command = ["uv", "pip", "compile", str(requirements), "--default-index", index_url, "--no-header",
                   "--python-version", "3.13", "-o", str(output)]

        done = uvrun.run_tool(home, command + ["--exclude-newer", "2026-11-20T00:00:00Z"], root)
        assert done.returncode == 0, done.stderr
        nov = uvrun.pins_from_requirements(output)

        done = uvrun.run_tool(home, command + ["--exclude-newer", "2026-12-31T00:00:00Z"], root)
        assert done.returncode == 0, done.stderr
        kept = uvrun.pins_from_requirements(output)  # Dec 31 over the Nov 20 file, no --upgrade

        done = uvrun.run_tool(home, command + ["--exclude-newer", "2026-12-31T00:00:00Z", "--upgrade"], root)
        assert done.returncode == 0, done.stderr
        upgraded = uvrun.pins_from_requirements(output)  # Dec 31 over the Dec 31 file, with --upgrade

        # The control: the same Dec 31 compile into a file that does not exist yet, so nothing is kept.
        fresh_output = root / "fresh.txt"
        done = uvrun.run_tool(home, [*command[:-2], "-o", str(fresh_output), "--exclude-newer", "2026-12-31T00:00:00Z"], root)
        assert done.returncode == 0, done.stderr
        fresh = uvrun.pins_from_requirements(fresh_output)
finally:
    index.stop(server)

for name in ("holidays", "python-dateutil", "six", "tzdata"):
    print(f"{name} pin, Nov 20 compile: {nov.get(name, 'none')}")
for name in ("holidays", "python-dateutil", "six", "tzdata"):
    print(f"{name} pin, Dec 31 without --upgrade: {kept.get(name, 'none')}")
for name in ("holidays", "python-dateutil", "six", "tzdata"):
    print(f"{name} pin, Dec 31 with --upgrade: {upgraded.get(name, 'none')}")
print("holidays pin, Dec 31 into a new file: " + fresh.get("holidays", "none"))
print("Dec 31 without --upgrade equals the Nov 20 pins:", "yes" if kept == nov else "no")
assert kept == nov
assert fresh == upgraded
assert upgraded == {"holidays": "0.111", "python-dateutil": "4.0.0", "tzdata": "2026.6"}
```

Output:

```text
holidays pin, Nov 20 compile: 0.109
python-dateutil pin, Nov 20 compile: 2.9.0.post0
six pin, Nov 20 compile: 1.17.0
tzdata pin, Nov 20 compile: none
holidays pin, Dec 31 without --upgrade: 0.109
python-dateutil pin, Dec 31 without --upgrade: 2.9.0.post0
six pin, Dec 31 without --upgrade: 1.17.0
tzdata pin, Dec 31 without --upgrade: none
holidays pin, Dec 31 with --upgrade: 0.111
python-dateutil pin, Dec 31 with --upgrade: 4.0.0
six pin, Dec 31 with --upgrade: none
tzdata pin, Dec 31 with --upgrade: 2026.6
holidays pin, Dec 31 into a new file: 0.111
Dec 31 without --upgrade equals the Nov 20 pins: yes
```

At Dec 31 without `--upgrade`, holidays stays at 0.109. Into a new file, on the same day and also without the flag, it comes out at 0.111. So the old file, and not the cutoff, set the pin.

The opposite surprise is a lock that changes when no pin did. `uv.lock` names the index that each package came from, so two machines that reach the index at different addresses write different files for the same pins. That's why the server in this chapter's examples keeps a fixed port. If your team uses an internal mirror, put its address in `pyproject.toml`, so that everyone locks against the same one.

**Working rule:** Pass `--upgrade` when you mean the pins to move, and read the list of what moved before you commit the lock. Leave it off when you're adding one dependency and want the rest to stay where they are. `--upgrade` moves everything that can move, so when you want to know which package changed what, move them [one at a time](#move-one-thing-per-step) instead.

## What a lock leaves open {#what-a-lock-leaves-open}

Two machines that install from one lock can still differ in three places: the file that each one picks, the zone data that python-dateutil reads, and Python itself.

A version can have several files. Where a release has one wheel for each platform, `uv.lock` lists them all, and a laptop and a server can rightly install different ones. The pair has no such choice to make: each of its wheels is tagged `none-any`, for any platform. The hash then settles whether a file is the one that the lock names. `uv.lock` always holds hashes. A requirements file holds them only if you ask, and you have to ask on both sides:

```
uv pip compile requirements.in -o requirements.txt --generate-hashes --exclude-newer 2026-11-20T00:00:00Z
uv pip install --require-hashes -r requirements.txt
```

Give `--generate-hashes` on every compile, because one without it writes the file without its hashes. The install then rejects any requirement that has no hash, as [pip does](https://pip.pypa.io/en/stable/topics/secure-installs/) in the same mode. How exact is the check? The next example changes one digit of one hash.

Example `one-wrong-digit` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Install the Nov 20 pins with uv pip install --require-hashes, using the hashes of the shipped wheels, then again with one digit of
the holidays hash changed. The first install passes; the second stops with "Hash mismatch" and exit code 1, and installs
nothing. The point rests on the exit codes and the one changed digit. Nothing here reaches the network: the wheels are
read from examples/data/wheels/ with --no-index."""
from lib import uvrun
import tempfile
from pathlib import Path

# Each pin with its wheel. --no-deps needs every dependency listed, as the requirements file does.
PINS = [("holidays", "0.109", "holidays-0.109-py3-none-any.whl"),
        ("python-dateutil", "2.9.0.post0", "python_dateutil-2.9.0.post0-py2.py3-none-any.whl"),
        ("six", "1.17.0", "six-1.17.0-py2.py3-none-any.whl")]

good = {name: uvrun.wheel_sha256(wheel) for name, _, wheel in PINS}
changed = dict(good)
changed["holidays"] = uvrun.with_first_digit_changed(good["holidays"])
print("digits changed:", sum(a != b for a, b in zip(good["holidays"], changed["holidays"])))

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    home = root / "home"
    home.mkdir()
    outcomes = {}
    for label, hashes in (("hashes as shipped", good), ("one digit changed", changed)):
        reqs = root / f"{label.replace(' ', '-')}.txt"
        reqs.write_text(uvrun.hashed_requirements(PINS, hashes), encoding="utf-8")
        outcomes[label] = uvrun.uv_install_hashed(home, reqs, root / f"target-{label.replace(' ', '-')}")

for label, (code, _, _) in outcomes.items():
    print(f"exit code, {label}: {code}")
ok_code, _, ok_installed = outcomes["hashes as shipped"]
bad_code, bad_text, bad_installed = outcomes["one digit changed"]
mismatch = [line.strip() for line in bad_text.splitlines() if "Hash mismatch" in line]
print("hash mismatch lines, one digit changed:", len(mismatch))
print("error, one digit changed:", mismatch[0])
print("installed, one digit changed:", "yes" if bad_installed else "no")
assert ok_code == 0 and ok_installed
assert bad_code == 1 and mismatch and not bad_installed
```

Output:

```text
digits changed: 1
exit code, hashes as shipped: 0
exit code, one digit changed: 1
hash mismatch lines, one digit changed: 1
error, one digit changed: cause: Hash mismatch for `holidays==0.109`
installed, one digit changed: no
```

One wrong digit of 64 is enough. With the hashes as they were, the install passes. With the first digit of the holidays hash changed, uv stops with exit code 1, names holidays in its "Hash mismatch" error, and installs nothing.

The zone data is harder to pin, because the lock doesn't have the last word on it. python-dateutil looks for a zone in the machine's own files first. Only if they don't have it does 4.0.0 turn to the tzdata package, and 2.9.0.post0 to a copy that it carries inside itself. The [release notes for 3.0.0](https://github.com/dateutil/dateutil/blob/4.0.0/NEWS), which dropped that copy, say so too. So a lock that pins tzdata 2026.6 settles the zone rules only on a machine without zone files. The planner turns every local time into UTC by those rules, and on a machine with older files a visit's UTC time could move with no change to any pin.

Python isn't in the lock either. `uv.lock` records the range of Python releases that the project allows, not the one that is installed. To fix that too, run `uv python pin 3.13.16` and commit the `.python-version` file that it writes. `uv sync` then uses that release, or stops if it can't find it.

So a shared lock gives two people the same pair, file for file. The plan rests on more than that: three libraries that this small lock leaves out, each machine's zone files, and its Python. When two people hold one lock and their plans still differ, look there before you suspect a package. [Chapter 4](#rerun-the-old-pins-first) begins from the same place, by rerunning pins that nobody has moved.
