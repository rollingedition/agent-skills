---
title: "Upgrading Python Dependencies"
chapter: "Move updates that depend on each other"
chapter_id: move-updates-that-depend-on-each-other
book: upgrading-python-dependencies
edition: 2027.01.2
verified: 2027-01-01
edition_code: 1H04-E7XA
canonical: https://rollingedition.com/upgrading-python-dependencies/move-updates-that-depend-on-each-other
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Move updates that depend on each other,” chapter 8 of Upgrading Python Dependencies, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/move-updates-that-depend-on-each-other. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Move updates that depend on each other

You type `uv lock --upgrade-package python-dateutil` and press Enter. uv prints a line that says how many packages it resolved, and exits with code 0. You asked because the planner, which books a lift company's maintenance visits months ahead, is still on the old python-dateutil. Then you open `uv.lock`, and python-dateutil is still at 2.9.0.post0.

The command didn't fail. uv found a set of releases that satisfies every rule, and it was the set that you already had. So the exit code answered a smaller question than yours. To get the package moved, you have to check the pins and not the status, make uv name the rule that holds them, and find an order that the rules allow, one change at a time. Asking more firmly isn't enough, and it can be worse than silence: with a version added, the same command can succeed by moving another package back by almost a year. And python-dateutil is one update in a queue, so the last question is which of them belong in the same pull request.

## When an update succeeds and does nothing {#when-an-update-does-nothing}

Did it work? Here is the request again, in a project that lists holidays and python-dateutil by name and already has a lock file:

```bash
uv lock --upgrade-package python-dateutil   # ask for a newer python-dateutil
```

uv starts from the pins in `uv.lock` and keeps them where the rules allow it. Naming a package lifts that preference for the one package, so uv may take a newer release of it. It doesn't have to. The other pins aren't frozen either: they're preferences too, and [further on](#move-one-thing-per-step) uv gives one of them up.

The script makes a lock on the old pins, runs the request and reads the pins again. Between the two it moves the cutoff in `pyproject.toml` from Nov 20 to Dec 31, 2026, so that the newer holidays releases are in view as well:

Example `asked-but-not-moved` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""Ask uv for a newer python-dateutil and read the pins it writes. The command exits 0 and moves nothing: holidays 0.109
requires python-dateutil below 3, so the lock keeps 2.9.0.post0. The point rests on the two pins after the command,
which are the same as before, and on the count of Updated lines, one of which uv prints for each pin that it moves."""
from lib import index, uvrun
import re
import tempfile
from pathlib import Path

SETTINGS = '\n[tool.uv]\nexclude-newer = "{cutoff}"\n\n[[tool.uv.index]]\nurl = "{index_url}"\ndefault = true\n'
server, index_url = uvrun.start_index(18306)


def set_cutoff(folder, cutoff):
    """Write pyproject.toml with this cutoff, as a person would edit it by hand."""
    path = uvrun.write_project(folder, ["holidays", "python-dateutil"])
    path.write_text(path.read_text(encoding="utf-8") + SETTINGS.format(cutoff=cutoff, index_url=index_url),
                    encoding="utf-8")


try:
    with tempfile.TemporaryDirectory() as root:
        home, folder = Path(root) / "home", Path(root) / "project"
        home.mkdir()
        set_cutoff(folder, "2026-11-20T00:00:00Z")
        assert uvrun.run_tool(home, ["uv", "lock"], folder).returncode == 0
        before = uvrun.pins_from_lock(folder / "uv.lock")

        set_cutoff(folder, "2026-12-31T00:00:00Z")
        # uv tries the pins in the lock first, and here they still satisfy every rule, so it keeps them all.
        done = uvrun.run_tool(home, ["uv", "lock", "--upgrade-package", "python-dateutil"], folder)
        after = uvrun.pins_from_lock(folder / "uv.lock")
        tree = uvrun.run_tool(home, ["uv", "tree", "--outdated", "--frozen"], folder)
finally:
    index.stop(server)

print("exit code of uv lock --upgrade-package python-dateutil:", done.returncode)
print("lines that report a moved pin:", sum(line.startswith("Updated ") for line in done.stderr.splitlines()))
print("newest python-dateutil, from uv tree --outdated:",
      re.search(r"python-dateutil v\S+ \(latest: v(\S+)\)", tree.stdout).group(1))
print("holidays, before:", before["holidays"])
print("holidays, after:", after["holidays"])
print("python-dateutil, before:", before["python-dateutil"])
print("python-dateutil, after:", after["python-dateutil"])
assert done.returncode == 0
assert after == before
```

Output:

```text
exit code of uv lock --upgrade-package python-dateutil: 0
lines that report a moved pin: 0
newest python-dateutil, from uv tree --outdated: 4.0.0
holidays, before: 0.109
holidays, after: 0.109
python-dateutil, before: 2.9.0.post0
python-dateutil, after: 2.9.0.post0
```

python-dateutil was at 2.9.0.post0 and still is, though the index has 4.0.0. A **silent no-op** is a command that reports success, changes nothing and doesn't say so. Here it's an update that moves no pin, although a newer release exists.

The sign is a line that's missing. uv prints `Updated`, a name and two versions for each pin that it moves, and this run printed 0 of them. That doesn't tell you yet whether the package is held back or there's nothing newer to take. A second command does:

```bash
uv tree --outdated --frozen   # the packages in the lock, with "latest" beside each one that has a newer release
```

It obeys your cutoff too, so it leaves out a release that the cutoff hides.

What holds the package back can be in your own `pyproject.toml`, so look there first, for two things:

- **A cap or an exact pin.** With `python-dateutil<3` in your list of dependencies, the request exits with 0 and moves nothing, whatever the other packages allow.
- **The cutoff.** If you set `exclude-newer` as [chapter 3](#choose-a-cutoff-day) does, uv sees no release uploaded after that moment. Asking again next month changes nothing until you move the date.

Naming the version makes uv report either one. `'python-dateutil==4.0.0'` fails against the cap, and uv names both lines as your project's. A version that the cutoff hides fails with a hint that gives the cutoff and the release's upload time.

In production a silent no-op looks like health. A weekly job runs the upgrade, exits with 0 and has nothing to commit, and nobody hears about it. So give the job something that can fail: read the pin after the command, and stop when it isn't the one you asked for.

**Working rule:** Count an update as done when the pin that you asked for is in the lock. If uv printed no `Updated` line, run `uv tree --outdated --frozen`. A package with no `latest` beside it has nothing newer inside your cutoff. One that has it is held, and the next step is to find out by what.

## Read who requires whom {#who-requires-whom}

Your own file is clear, and python-dateutil still doesn't move. Then the rule is in another package. Each release publishes its requirements in its metadata, one `Requires-Dist` line for each, and a line that caps python-dateutil binds every project that installs that release. When one package's rules limit which versions of another can be installed, we call the two updates linked.

You won't read forty packages' metadata to find one line. uv can turn the lock's tree over, so that it starts from the package that's stuck:

```bash
uv tree --invert --package python-dateutil --frozen --universal   # which packages in the lock require python-dateutil
```

`--frozen` reads the lock as it is. Without it, uv first updates the lock if you've edited `pyproject.toml`. `--universal` includes the packages that only another operating system needs, because one `uv.lock` serves them all, and any of them can hold a pin.

The script first does the job by hand, to show what the tree is made from. It opens the wheel of each old pin and keeps the lines about python-dateutil. Then it runs the command:

Example `who-needs-dateutil` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""Which of the old pins require python-dateutil, and with what rule? First by hand, from the Requires-Dist lines of the
shipped wheels; then uv tree --invert on a lock of holidays and python-dateutil at those pins. Both answers name
holidays 0.109 alone, with python-dateutil below 3. The point rests on the rule holidays 0.109 puts on python-dateutil."""
import re
import tempfile
import zipfile
from pathlib import Path

from lib import index, uvrun

HERE = Path(__file__).resolve().parent
OLD = {"holidays": "0.109", "python-dateutil": "2.9.0.post0", "six": "1.17.0", "phonenumbers": "9.0.45",
       "sqlglot": "30.31.0", "cachetools": "7.3.3"}
SETTINGS = '\n[tool.uv]\nexclude-newer = "2026-11-20T00:00:00Z"\n\n[[tool.uv.index]]\nurl = "{index_url}"\ndefault = true\n'

# By hand: each old pin's wheel, read as a zip; keep its plain requirements (no extra) on python-dateutil.
by_hand = {}
for name, version in OLD.items():
    wheel = sorted((HERE / "data" / "wheels").glob(f"{name.replace('-', '_')}-{version}-*.whl"))[0]
    with zipfile.ZipFile(wheel) as zf:
        lines = zf.read(next(n for n in zf.namelist() if n.endswith("/METADATA"))).decode("utf-8").splitlines()
    rules = [line.split(": ", 1)[1] for line in lines if line.startswith("Requires-Dist: python-dateutil")
             and "extra ==" not in line]
    if rules:
        by_hand[name] = rules[0]
print("old pins that require python-dateutil, by hand:", len(by_hand))
for name, rule in by_hand.items():
    print(f"by hand, {name} {OLD[name]} requires python-dateutil:", rule)

# uv tree: a lock of the pair at the same pins, from the local index on port 18309.
server, index_url = uvrun.start_index(18309)
try:
    with tempfile.TemporaryDirectory() as root:
        home, folder = Path(root) / "home", Path(root) / "project"
        home.mkdir()
        path = uvrun.write_project(folder, ["holidays", "python-dateutil"])
        path.write_text(path.read_text(encoding="utf-8") + SETTINGS.format(index_url=index_url), encoding="utf-8")
        assert uvrun.run_tool(home, ["uv", "lock"], folder).returncode == 0
        tree = uvrun.run_tool(home, ["uv", "tree", "--invert", "--package", "python-dateutil", "--frozen", "--universal"],
                              folder)
finally:
    index.stop(server)

# Depth-one lines are the direct requirers; the project itself is one of them, and is left out.
packages = [re.sub(r"^[├└]── ", "", line) for line in tree.stdout.splitlines()
            if re.match(r"^[├└]── ", line) and "case-pair" not in line]
print("uv tree, python-dateutil pinned at:", tree.stdout.splitlines()[0].split(" v", 1)[1])
print("uv tree, packages that require python-dateutil:", len(packages))
print("uv tree, requirer:", packages[0])
assert [p.split(" v")[0] for p in packages] == list(by_hand)
```

Output:

```text
old pins that require python-dateutil, by hand: 1
by hand, holidays 0.109 requires python-dateutil: python-dateutil<3,>=2.9.0.post0
uv tree, python-dateutil pinned at: 2.9.0.post0
uv tree, packages that require python-dateutil: 1
uv tree, requirer: holidays v0.109
```

Both ways end at one package, holidays v0.109. By hand you also see its rule, python-dateutil<3,>=2.9.0.post0. The tree names the package and not the rule, and it lists your own project as well, because python-dateutil is in its own list of dependencies. The script leaves that line out.

A package that's installed but isn't in the lock is no suspect. `uv lock` reads the project's rules and the index, never your environment, so something that you added with `uv pip install` can't hold a pin. The same gap runs the other way, and that side catches people: a new lock changes nothing that you run. After each move in this chapter, run `uv sync`, then the planner, and [compare the plan](#review-a-snapshot-change).

## Find the rule in the way {#find-the-rule-in-the-way}

In your project the tree may name one suspect, or ten. To test one, hold it at the version it has and name the release that you want of the other, both in one command:

```bash
uv lock --dry-run --upgrade-package 'python-dateutil==4.0.0' --upgrade-package 'holidays==0.109'
```

`--dry-run` makes it a question: uv prints what it would do and doesn't write the lock. The script runs the command without that option, to check that a failed request leaves the file alone as well:

Example `who-blocks-it` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""Hold holidays at 0.109, ask for python-dateutil 4.0.0 in the same command, and read the rule that uv names. uv exits 1,
names holidays 0.109's rule, python-dateutil below 3, and leaves the lock file as it was. The point rests on the exit
code and that rule's line."""
import re
import tempfile
from pathlib import Path

from lib import index, uvrun

SETTINGS = '\n[tool.uv]\nexclude-newer = "2026-12-31T00:00:00Z"\n\n[[tool.uv.index]]\nurl = "{index_url}"\ndefault = true\n'
OLD = ["--upgrade-package", "holidays==0.109", "--upgrade-package", "python-dateutil==2.9.0.post0"]
HELD = ["--upgrade-package", "python-dateutil==4.0.0", "--upgrade-package", "holidays==0.109"]
server, index_url = uvrun.start_index(18307)

try:
    with tempfile.TemporaryDirectory() as root:
        home, folder = Path(root) / "home", Path(root) / "project"
        home.mkdir()
        path = uvrun.write_project(folder, ["holidays", "python-dateutil"])
        path.write_text(path.read_text(encoding="utf-8") + SETTINGS.format(index_url=index_url), encoding="utf-8")
        assert uvrun.run_tool(home, ["uv", "lock", *OLD], folder).returncode == 0  # a lock that holds the old pins
        before = (folder / "uv.lock").read_bytes()
        # The version wanted of one package, and the suspect held at the version it has.
        done = uvrun.run_tool(home, ["uv", "lock", *HELD], folder)
        assert (folder / "uv.lock").read_bytes() == before  # a failed request leaves the lock file alone
finally:
    index.stop(server)

rule = re.search(r"holidays\S*0\.109 depends on (\S+)", done.stderr)
print("exit code with holidays held at 0.109 and python-dateutil 4.0.0 asked for:", done.returncode)
print("uv's rule for holidays 0.109:", rule.group(1))
assert done.returncode == 1
```

Output:

```text
exit code with holidays held at 0.109 and python-dateutil 4.0.0 asked for: 1
uv's rule for holidays 0.109: python-dateutil>=2.9.0.post0,<3
```

uv exits with 1 and gives the reason: holidays 0.109 depends on python-dateutil>=2.9.0.post0,<3. That's the rule in the way, with the release that states it, and you've opened neither package. python-dateutil 4.0.0 is a blocked update here, one that no set of releases satisfies while another pin stays where it is. The second half matters. Nothing blocks python-dateutil 4.0.0 as such. holidays blocks it, at 0.109.

If the command succeeds, this suspect isn't the one. Hold the next name in the tree and ask again.

What you do with the rule depends on whether a newer release of the suspect drops it. A rule belongs to the release that published it, so checking it again next week tells you nothing while holidays stays at 0.109. The day to ask again is the day that `uv tree --outdated --frozen` puts `latest` beside holidays. Until then, write the rule down next to the update that waits for it. Otherwise the next person runs the same command and meets the same silence.

If you can't wait, ask the project that publishes the cap whether it still needs it. uv has a way past the rule, too. With `override-dependencies = ["python-dateutil==4.0.0"]` under `[tool.uv]`, uv ignores what holidays says about python-dateutil and locks the pair. [uv's page on resolution](https://docs.astral.sh/uv/concepts/resolution/#dependency-overrides) calls overrides a last resort. We agree, because you then run a pair that the holidays release rules out, and `uv lock` no longer tells you so.

## Choose steps that each move one thing {#move-one-thing-per-step}

holidays has three releases in play, and each has a different rule for python-dateutil. When reading the rules one by one doesn't give you an order, lay out every pair. Figure 8.1 has a row for each holidays release and a column for each python-dateutil release. A filled square is a pair that the rules allow, and a cross is one that they close. A move goes from square to square, and it can't stop on a cross.

Example `allowed-steps-grid` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · packaging 26.4 · python-dateutil 4.0.0), passing in Edition 2027.01.2:

```python
"""Draw which python-dateutil releases each holidays release allows, from the requires_dist of holidays in the index.
A filled square is an allowed pair and a cross is a closed one. Both paths from the old pins to the new stop only on
allowed pairs; the step-by-step path stops on one more. The point rests on the counts of allowed cells and of cells
each path stops on."""
import csv, json
from pathlib import Path

from matplotlib.lines import Line2D
from packaging.requirements import Requirement

from lib.figures import ACCENT, INK, MUTED, new_figure, save

HERE = Path(__file__).resolve().parent
HOLIDAYS, DATEUTIL = ["0.109", "0.110", "0.111"], ["2.9.0.post0", "3.0.0", "4.0.0"]
rows = csv.DictReader((HERE / "data" / "index" / "releases.csv").read_text(encoding="utf-8").splitlines())
requires = {r["version"]: [Requirement(t) for t in json.loads(r["requires_dist"])] for r in rows if r["package"] == "holidays"}
allowed = {(h, d): all(d in req.specifier for req in requires[h] if req.name == "python-dateutil")
           for h in HOLIDAYS for d in DATEUTIL}
step_by_step = [("0.109", "2.9.0.post0"), ("0.111", "2.9.0.post0"), ("0.111", "4.0.0")]
one_command = [("0.109", "2.9.0.post0"), ("0.111", "4.0.0")]

print("cells in the grid:", len(allowed))
print("allowed cells:", sum(allowed.values()))
for h in HOLIDAYS:
    print(f"holidays {h}, python-dateutil releases allowed:", sum(allowed[(h, d)] for d in DATEUTIL))
print("step-by-step path, cells it stops on:", len(step_by_step))
print("one-command path, cells it stops on:", len(one_command))

fig, ax = new_figure(height=3.5)
for (h, d), ok in allowed.items():
    ax.scatter(DATEUTIL.index(d), HOLIDAYS.index(h), marker="s" if ok else "x", s=300 if ok else 110,
               color=ACCENT if ok else MUTED, linewidths=2.2, zorder=3)


def draw_path(cells, rad, color, dash="-"):
    """An arrow between the first and last cell, bowed by rad so it passes between marks, not through one."""
    start, end = [(DATEUTIL.index(d), HOLIDAYS.index(h)) for h, d in (cells[0], cells[-1])]
    ax.annotate("", xy=end, xytext=start, zorder=2, arrowprops=dict(
        arrowstyle="-|>", color=color, lw=1.8, shrinkA=12, shrinkB=12, linestyle=dash,
        connectionstyle=f"arc3,rad={rad}"))


draw_path(step_by_step[:2], -0.3, INK)   # holidays first: up the left column
draw_path(step_by_step[1:], -0.2, INK)   # then python-dateutil: across the top row
draw_path(one_command, 0.15, ACCENT, dash="--")  # one command: the dashed diagonal, between the crosses

ax.set(xticks=range(3), xticklabels=DATEUTIL, yticks=range(3), yticklabels=HOLIDAYS, xlim=(-0.6, 2.4), ylim=(-0.5, 2.75),
       xlabel="python-dateutil release", ylabel="holidays release")
ax.legend(handles=[Line2D([], [], marker="s", ls="", color=ACCENT, label="allowed pair"),
                   Line2D([], [], marker="x", ls="", color=MUTED, label="closed pair"),
                   Line2D([], [], color=INK, lw=1.8, label="step by step: holidays, then python-dateutil"),
                   Line2D([], [], color=ACCENT, lw=1.8, ls="--", label="one command: python-dateutil==4.0.0")],
          loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2, frameon=False, fontsize=8)
save(fig, "allowed-steps-grid")
```

Output:

```text
cells in the grid: 9
allowed cells: 5
holidays 0.109, python-dateutil releases allowed: 1
holidays 0.110, python-dateutil releases allowed: 1
holidays 0.111, python-dateutil releases allowed: 3
step-by-step path, cells it stops on: 3
one-command path, cells it stops on: 2
figure: figures/allowed-steps-grid.svg
```

*Figure 8.1. Which python-dateutil releases each holidays release allows.*

![Holidays releases by python-dateutil releases: five of nine pairs are allowed, marked by filled squares, and the four closed pairs are crosses; a step-by-step path and a one-command path run from the old pins to the new](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.2/figures/allowed-steps-grid.svg)

Only 5 of the 9 pairs are open. Start at the old pins, holidays 0.109 with python-dateutil 2.9.0.post0. Every other pair in that row is closed, so python-dateutil can't go first. If holidays goes first, 0.110 is closed as well, because it needs python-dateutil 4. The next one, 0.111, is open, and it allows all 3 python-dateutil releases, so from there python-dateutil can move by itself. That's the step-by-step route. The dashed route is a single command, and it ends on the same square.

Your project needs one edit before either route. [Chapter 3's cutoff](#choose-a-cutoff-day) of Nov 20 hides holidays 0.111, so in `pyproject.toml` set `exclude-newer` to `"2026-12-31T00:00:00Z"`. Then take the two steps, and read the plan after each:

```bash
uv lock --upgrade-package 'holidays==0.111'          # step 1: python-dateutil must not move
uv lock --upgrade-package 'python-dateutil==4.0.0'   # step 2: holidays must not move
```

Name the version in both. Without it, step 1 takes the newest release that the cutoff allows. With a cutoff in early December that's 0.110, and it takes python-dateutil along. The script runs the two steps, then goes back to the old lock and runs step 2's command alone:

Example `an-order-that-works` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""Move holidays and python-dateutil in two steps, each one package, and then in one command that names the version.
Step 1 moves holidays to 0.111, which accepts python-dateutil 2.9.0.post0 and 4.0.0. Step 2 moves python-dateutil to
4.0.0: six leaves the lock and tzdata arrives. Step 2's command, run from the old lock, ends at the same pins.
The point rests on the pins printed after each step."""
from lib import index, uvrun
import tempfile
from pathlib import Path

SETTINGS = '\n[tool.uv]\nexclude-newer = "{cutoff}"\n\n[[tool.uv.index]]\nurl = "{index_url}"\ndefault = true\n'
PACKAGES = ["holidays", "python-dateutil", "six", "tzdata"]
server, index_url = uvrun.start_index(18308)


def set_project(folder, dependencies, cutoff):
    """Write pyproject.toml with these dependencies and this cutoff, as a person would edit it by hand."""
    path = uvrun.write_project(folder, dependencies)
    path.write_text(path.read_text(encoding="utf-8") + SETTINGS.format(cutoff=cutoff, index_url=index_url),
                    encoding="utf-8")


def lock(home, folder, *args):
    """Run uv lock with these options, and return its pins; the exit code must be 0."""
    done = uvrun.run_tool(home, ["uv", "lock", *args], folder)
    assert done.returncode == 0, done.stderr
    return uvrun.pins_from_lock(folder / "uv.lock")


def show(label, pins):
    """Print each package's pin on its own line, with 'none' where the lock holds no such package."""
    for name in PACKAGES:
        print(f"{label}, {name}:", pins.get(name, "none"))


try:
    with tempfile.TemporaryDirectory() as root:
        home, folder = Path(root) / "home", Path(root) / "project"
        home.mkdir()
        set_project(folder, ["holidays", "python-dateutil"], "2026-11-20T00:00:00Z")
        show("old pins", lock(home, folder))
        old_lock = (folder / "uv.lock").read_bytes()

        set_project(folder, ["holidays", "python-dateutil"], "2026-12-31T00:00:00Z")
        show("after step 1", lock(home, folder, "--upgrade-package", "holidays==0.111"))
        show("after step 2", lock(home, folder, "--upgrade-package", "python-dateutil==4.0.0"))

        # The same destination from the old lock, naming only python-dateutil: uv moves holidays as well.
        (folder / "uv.lock").write_bytes(old_lock)
        show("one command", lock(home, folder, "--upgrade-package", "python-dateutil==4.0.0"))
finally:
    index.stop(server)
```

Output:

```text
old pins, holidays: 0.109
old pins, python-dateutil: 2.9.0.post0
old pins, six: 1.17.0
old pins, tzdata: none
after step 1, holidays: 0.111
after step 1, python-dateutil: 2.9.0.post0
after step 1, six: 1.17.0
after step 1, tzdata: none
after step 2, holidays: 0.111
after step 2, python-dateutil: 4.0.0
after step 2, six: none
after step 2, tzdata: 2026.6
one command, holidays: 0.111
one command, python-dateutil: 4.0.0
one command, six: none
one command, tzdata: 2026.6
```

After step 1, python-dateutil is still at 2.9.0.post0. Step 2 takes it to 4.0.0, and what it requires changes with it: the package six leaves the lock, and tzdata 2026.6 arrives. The one command ends at the same pins, because uv moves holidays to 0.111 as well.

So why take two steps? Because each one moves one library, and a changed line then has one suspect. Moved alone, holidays 0.111 changes 1 line of the plan, Bazaar's. python-dateutil 4.0.0, moved after it, changes 1, Hafen's ([chapter 4](#when-a-package-cant-move-alone) has the trace). Each step gets a snapshot of its own, and you can accept one and refuse the other, which [one snapshot for the whole upgrade](#review-a-snapshot-change) doesn't let you do.

An order makes a change visible. It doesn't make it right. Step 1 is the one that puts Bazaar's visit on the state's holiday, so it needs the repair that [chapter 10](#set-the-companys-dates) makes.

The one command has a worse fault than a mixed snapshot. Run it before you've moved the cutoff, on the project as chapter 3 left it:

Example `a-pin-that-went-backwards` (Python 3.13.16 · numpy 2.5.5 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.2:

```python
"""Name python-dateutil 4.0.0 while the cutoff still hides the newer holidays releases. uv exits 0 and moves holidays
back to 0.86, an older release with no upper limit on python-dateutil. With the floor holidays>=0.109 in the project,
the same command exits 1 and names the rule. The point rests on the two exit codes and the holidays pin after each."""
import re
import tempfile
from pathlib import Path

from lib import index, uvrun

SETTINGS = '\n[tool.uv]\nexclude-newer = "2026-11-20T00:00:00Z"\n\n[[tool.uv.index]]\nurl = "{url}"\ndefault = true\n'
ROW = 'holidays,0.86,holidays-0.86-py3-none-any.whl,2025-12-01T21:28:26.525254Z,>=3.10,"[""python-dateutil""]"\n'


def set_project(folder, holidays, url):
    """Write pyproject.toml with this requirement on holidays, as a person would edit it by hand."""
    path = uvrun.write_project(folder, [holidays, "python-dateutil"])
    path.write_text(path.read_text(encoding="utf-8") + SETTINGS.format(url=url), encoding="utf-8")


with tempfile.TemporaryDirectory() as root:
    # The book's index leaves holidays 0.86 out, so join its wheel and its row to a temporary copy.
    data, home, folder = Path(root) / "data", Path(root) / "home", Path(root) / "project"
    for made in (data / "wheels", data / "index", home):
        made.mkdir(parents=True)
    for wheel in sorted(uvrun.DATA.glob("wheels*/*.whl")):
        (data / "wheels" / wheel.name).symlink_to(wheel)
    releases = (uvrun.DATA / "index" / "releases.csv").read_text(encoding="utf-8")
    (data / "index" / "releases.csv").write_text(releases + ROW, encoding="utf-8")
    server, base = index.serve(data, 18312)
    try:
        set_project(folder, "holidays", f"{base}/simple/")
        assert uvrun.run_tool(home, ["uv", "lock"], folder).returncode == 0
        old_lock = (folder / "uv.lock").read_bytes()
        print("old pins, holidays:", uvrun.pins_from_lock(folder / "uv.lock")["holidays"])
        for label, holidays in (("no floor", "holidays"), ("with the floor", "holidays>=0.109")):
            set_project(folder, holidays, f"{base}/simple/")
            (folder / "uv.lock").write_bytes(old_lock)  # both requests start from the old pins
            done = uvrun.run_tool(home, ["uv", "lock", "--upgrade-package", "python-dateutil==4.0.0"], folder)
            print(f"{label}, exit code:", done.returncode)
            for name in ("holidays", "python-dateutil"):
                print(f"{label}, {name}:", uvrun.pins_from_lock(folder / "uv.lock")[name])
            for line in re.findall(r"^Updated holidays .*", done.stderr, re.M):
                print(f"{label}, uv's line for holidays:", line)
    finally:
        index.stop(server)
print("holidays 0.86, uploaded:", ROW.split(",")[3][:10])
print("with the floor, uv's rule for holidays:", re.search(r"holidays>=0\.109 depends on (\S+)", done.stderr).group(1))
```

Output:

```text
old pins, holidays: 0.109
no floor, exit code: 0
no floor, holidays: 0.86
no floor, python-dateutil: 4.0.0
no floor, uv's line for holidays: Updated holidays v0.109 -> v0.86
with the floor, exit code: 1
with the floor, holidays: 0.109
with the floor, python-dateutil: 2.9.0.post0
holidays 0.86, uploaded: 2025-12-01
with the floor, uv's rule for holidays: python-dateutil<3
```

It exits with 0, and python-dateutil is at 4.0.0, as you asked. But holidays has gone back to 0.86, a release from Dec 1, 2025. The cutoff hid the two newer releases that accept python-dateutil 4.0.0, so uv took an older one, which puts no upper limit on it. That follows from how uv works: a rule must hold, and a pin in the lock is only a preference. PyPI gives the same result at this cutoff. Every fix that holidays has published in between is gone, and a fixed vulnerability can come back the same way.

The output does say so, in one line: `Updated holidays v0.109 -> v0.86`. Read every `Updated` line for its direction, above all the packages that you didn't name. Better, make the wrong direction impossible. A **floor**, or lower bound, is the oldest release of a package that a project accepts, written into its requirements so that a resolver can't go back past it. Here it's `holidays>=0.109`, in `pyproject.toml`. With the floor, the same command exits with 1, moves neither pin and names the rule, python-dateutil<3.

A floor leaves one gap. When no stable release fits, uv [falls back to pre-releases](https://docs.astral.sh/uv/concepts/resolution/#pre-release-handling), and on PyPI, which has development builds of holidays that our index leaves out, the request with the floor took one of 0.110. Put `prerelease = "disallow"` under `[tool.uv]` if you don't want that, and the request fails as it does here.

Floors also keep what you've gained, because `--upgrade-package` leaves no rule behind. After the backward move, a request for a newer holidays took python-dateutil back to where it began. Once your code needs python-dateutil 4, say so in `pyproject.toml`, as `python-dateutil>=4`.

**Working rule:** Before you name a version, give each package that it's linked to a floor at its present pin. Then move one library at a time, and read every `Updated` line before you commit. When the grid has no open square for a single move, as with holidays 0.110, move the two together and judge their changed lines as one change, or wait for a release that opens one.

## Group what has to move together {#group-what-moves-together}

python-dateutil was one update. A project that follows its dependencies has a queue of them, and one way to shorten a queue is to group them. An **update group** is a set of dependency updates put into one pull request, instead of one pull request for each. What does that save, and what does it cost?

[The record](#check-the-usual-advice), our own public pull requests, lets us count both. Suppose that every update that one book merged on one day had been one group:

Example `group-the-record` (Python 3.13.16 · numpy 2.5.5), passing in Edition 2027.01.2:

```python
"""Count the pull requests a grouping rule would have merged into another. The rule: every update one book merged on one
calendar day is one group, so one pull request per book per day. A group of n updates saves n - 1 pull requests. This
counts a queue, not blocked updates: it doesn't show that the packages had to move together. The open pin moves are a
lower bound: open.csv lists only the pull requests still open when the record was made."""
from pathlib import Path

from lib import record

HERE = Path(__file__).resolve().parent
rows = record.load_updates(HERE / "data" / "record" / "updates.csv")
open_rows = record.load_updates(HERE / "data" / "record" / "open.csv")

# An update is one pull request in one book; a pull request can move several packages, so count it once.
merged = {}
for row in rows:
    merged[(row["book"], row["pull_request"])] = row["merged"][:10]
groups = {}
for (book, number), day in merged.items():
    groups.setdefault((book, day), []).append(number)

# A development build has .dev in its version; count the days on which one was merged, once per book.
builds = [row for row in rows if ".dev" in row["to_version"]]
moved = {}
for row in rows:
    moved.setdefault((row["book"], row["merged"][:10]), set()).add(row["package"])

saved = sum(len(numbers) - 1 for numbers in groups.values())
print("updates in the record:", len(merged))
print("book-days with an update:", len(groups))
print("book-days with more than one update:", sum(1 for numbers in groups.values() if len(numbers) > 1))
print("largest group, in updates:", max(len(numbers) for numbers in groups.values()))
print("most packages moved in one book-day:", max(len(packages) for packages in moved.values()))
print("pull requests the rule would have saved:", saved)
print("development builds merged:", len(builds))
print("packages with a development build:", len({row["package"] for row in builds}))
print("days with a development build merged:", len({(row["book"], row["merged"][:10]) for row in builds}))
print("open pin moves, a lower bound:", len(open_rows))
print("packages with an open pin move, a lower bound:", len({row["package"] for row in open_rows}))
print("open updates, a lower bound:", len({(row["book"], row["pull_request"]) for row in open_rows}))
assert len(merged) == 466
```

Output:

```text
updates in the record: 466
book-days with an update: 311
book-days with more than one update: 103
largest group, in updates: 6
most packages moved in one book-day: 11
pull requests the rule would have saved: 155
development builds merged: 18
packages with a development build: 1
days with a development build merged: 12
open pin moves, a lower bound: 167
packages with an open pin move, a lower bound: 83
open updates, a lower bound: 20
```

The rule would have saved 155 of 466 merged pull requests, and paid for them in traces. The largest group holds 6 updates, and the busiest day moves 11 packages in one book. A line that changes after such a merge has a suspect for each package, and finding the cause can take [a rerun for each](#move-one-package-at-a-time). The group is also accepted or refused whole. [Renovate's advice on noise](https://docs.renovatebot.com/noise-reduction/) says what follows: if one update breaks the group, the others wait until it passes.

The record also has 20 updates that were open when it was made. That's a lower bound, because an open pull request that conflicts with its main branch isn't in the list. It doesn't make them blocked, either. A queue can be long because nobody has looked at it, and only [a request that fails](#find-the-rule-in-the-way) shows you a rule.

So group by what the rules allow, and not by the day:

| Updates | Pull requests | Why |
| --- | --- | --- |
| Linked, and no single move is open, as with holidays 0.110 | one for both | no allowed pair moves only one |
| Linked, and a single move is open, as with holidays 0.111 | one each, in order | each changed line has one suspect |
| A family that pins its own members exactly | one for the family | no member can move alone |
| Successive builds of one package | one, for the newest | a pin holds one version |
| Everything else | one each | nothing ties them together |

For a family, take OpenTelemetry's Python packages. Each release of [opentelemetry-sdk](https://pypi.org/project/opentelemetry-sdk/) requires opentelemetry-api at exactly its own version, so in a project that pins both, neither can move without the other. Builds are the opposite case. The record has 18 development builds of holidays, merged on 12 days, each in a pull request of its own. A newer build replaces the one before it, so there's nothing to group. Let the newest stand for the rest, and if it changes a line, [search the builds between](#find-the-first-release).

A bot can keep the family together for you. In Dependabot's file, a group has a name and the patterns that belong to it:

```yaml
version: 2
updates:
  - package-ecosystem: "uv"
    directory: "/"
    schedule:
      interval: "weekly"
    groups:
      opentelemetry:
        patterns: ["opentelemetry-*"]   # one pull request for the family; every other package keeps its own
```

By [Dependabot's reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference), a group covers version updates only, unless you set `applies-to: security-updates`. In [Renovate](https://docs.renovatebot.com/configuration-options/#groupname), updates that share a `groupName` go into one pull request. Avoid a pattern that matches every package: it's the group by day again, on the bot's schedule.

Both bots can also hold a new release back for some days. A wait changes when an update arrives and not what it has to move with, and [chapter 9](#wait-or-take-it-now) takes up how long is right.

Sorted this way, a queue is made of single moves, and of groups that each have a rule you can point to. For the entry that has sat there for weeks, you don't have to guess. Ask for it by version, hold its neighbour where it is, and uv gives you the line that it's waiting for.
