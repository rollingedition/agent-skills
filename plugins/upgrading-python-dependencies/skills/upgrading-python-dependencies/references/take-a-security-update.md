---
title: "Upgrading Python Dependencies"
chapter: "Take a security update, and check what you take"
chapter_id: take-a-security-update
book: upgrading-python-dependencies
edition: 2027.01.3
verified: 2027-01-01
edition_code: J24W-03XT
canonical: https://rollingedition.com/upgrading-python-dependencies/take-a-security-update
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Take a security update, and check what you take,” chapter 9 of Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/take-a-security-update. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Take a security update, and check what you take

By the end of this chapter you can say which published vulnerabilities a lock holds, take the smallest fix for each, and keep a cutoff from hiding that fix.

The company also runs a report builder, a copy of the planner that turns the quarter's visits into a web page. It still pins idna 3.3 and pygments 2.7.4, which someone chose years ago. Its output has never changed, so no check in this book has had a reason to look at either package, and both have published vulnerabilities. Comparing outputs can't find that. You have to compare the pins with a database, and then ask what a clean answer has read.

## Match the pins to published advisories {#match-pins-to-advisories}

Chapter 1 left open whether the planner's old pins were [safe to stay on](#what-is-still-rough). [OSV](https://osv.dev/), a public database of vulnerability records, held no record for any of the six, or for the six new ones, when we asked on Dec 31, 2026. [PyPI](https://pypi.org/)'s own list, which pip-audit reads, held none either. That means that nobody has published one, not that someone looked: OSV has no record for any version of these packages.

The report builder's two pins get a different answer. An **advisory** is a published record of a known vulnerability in a package. An **affected range** is the set of versions that an advisory lists as vulnerable. A **dependency audit** is a check of a project's package versions against a database of advisories, to find the versions with known vulnerabilities. It compares each pin with the affected ranges. One vulnerability often has two records, one from [GitHub's advisory database](https://github.com/advisories), with a GHSA identifier, and one from the [PyPI advisory database](https://github.com/pypa/advisory-database), with a PYSEC identifier. A **CVE number** is a public identifier for one known vulnerability, given out by the CVE Program so that every database and tool can refer to the same flaw. Each record lists the CVE number, and the other record, among its aliases: an alias is another database's identifier for the same vulnerability. The [OSV schema](https://ossf.github.io/osv-schema/) describes the fields.

Example `match-an-advisory` (Python 3.13.16 · griffelib 2.5.0 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Match the two old pins to the frozen advisory records, as an audit does: a record covers a version when one of its
ranges does. Each advisory comes as two records, one from the GitHub Advisory Database (GHSA) and one from the PyPA
(PYSEC), and they can disagree. For CVE-2022-40896 the GHSA record says 2.15.0 fixed it and the PYSEC record says
2.15.1. The point rests on the counts and the two fixed versions printed below."""
from lib import checks, index
import json

from lib.uvrun import DATA

records = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((DATA / "advisories").glob("*.json"))]
PINS = {"idna": "3.3", "pygments": "2.7.4"}


def fixed_in(rec: dict, name: str) -> str:
    """The version a record's ECOSYSTEM range fixes, for the package `name`. GIT ranges give commits, not versions."""
    for affected in rec["affected"]:
        if index.norm(affected["package"]["name"]) == index.norm(name):
            for rng in affected["ranges"]:
                for event in rng["events"] if rng["type"] == "ECOSYSTEM" else []:
                    if "fixed" in event:
                        return event["fixed"]
    raise ValueError(f"{rec['id']} fixes nothing for {name}")


for name, pin in PINS.items():
    matched = checks.advisory_matches(records, name, pin)
    cves = {alias for rid in matched for alias in next(r for r in records if r["id"] == rid)["aliases"]
            if alias.startswith("CVE-")}
    print(f"{name} {pin}, records matched:", len(matched))
    print(f"{name} {pin}, advisories behind them (CVE ids):", len(cves))
    for rid in matched:
        print(f"{name} {pin}, {rid} fixed in:", fixed_in(next(r for r in records if r["id"] == rid), name))

ghsa = next(r for r in records if r["id"] == "GHSA-mrwq-x4v8-fh7p")
pysec = next(r for r in records if r["id"] == "PYSEC-2023-117")
print("CVE-2022-40896, GHSA record fixed in:", fixed_in(ghsa, "pygments"))
print("CVE-2022-40896, PYSEC record fixed in:", fixed_in(pysec, "pygments"))
```

Output:

```text
idna 3.3, records matched: 4
idna 3.3, advisories behind them (CVE ids): 2
idna 3.3, GHSA-65pc-fj4g-8rjx fixed in: 3.15
idna 3.3, GHSA-jjg7-2v4v-x38h fixed in: 3.7
idna 3.3, PYSEC-2024-60 fixed in: 3.7
idna 3.3, PYSEC-2026-215 fixed in: 3.15
pygments 2.7.4, records matched: 4
pygments 2.7.4, advisories behind them (CVE ids): 2
pygments 2.7.4, GHSA-5239-wwwm-4pmq fixed in: 2.20.0
pygments 2.7.4, GHSA-mrwq-x4v8-fh7p fixed in: 2.15.0
pygments 2.7.4, PYSEC-2023-117 fixed in: 2.15.1
pygments 2.7.4, PYSEC-2026-2987 fixed in: 2.20.0
CVE-2022-40896, GHSA record fixed in: 2.15.0
CVE-2022-40896, PYSEC record fixed in: 2.15.1
```

Both pins are affected, and each vulnerability is recorded twice. idna 3.3 falls inside 4 records for 2 CVEs, and pygments 2.7.4 inside 4 records for 2. The records are a copy that ships with the book, and it matched the live ones on Dec 31, 2026. To check a record by hand, see whether your pin comes before its fixed release:

| Pin | Record | Fixed in |
| --- | --- | --- |
| idna 3.3 | GHSA-jjg7-2v4v-x38h | 3.7 |
| idna 3.3 | GHSA-65pc-fj4g-8rjx | 3.15 |
| idna 3.3 | PYSEC-2024-60 | 3.7 |
| idna 3.3 | PYSEC-2026-215 | 3.15 |
| pygments 2.7.4 | GHSA-mrwq-x4v8-fh7p | 2.15.0 |
| pygments 2.7.4 | PYSEC-2023-117 | 2.15.1 |
| pygments 2.7.4 | GHSA-5239-wwwm-4pmq | 2.20.0 |
| pygments 2.7.4 | PYSEC-2026-2987 | 2.20.0 |

Read every row for a package, because two records of one vulnerability can name different fixes. For CVE-2022-40896 in pygments, the GHSA record names 2.15.0 and the PYSEC record 2.15.1. Each record's description matches its own range: the GHSA record stops the problem short of 2.15.0, and the PYSEC record takes in 2.15.0 itself. We can't tell which is right, and [the smallest fix](#take-the-smallest-fix) for pygments doesn't depend on it. Records also change after they're published. PYSEC-2023-117 dates from July 2023 and was last modified in June 2026, so cite a record with its modified date.

How fast you have to move depends on the code that the advisory touches. The idna records concern how `idna.encode()` handles some crafted hostnames, and the pygments records concern two of its lexers, the parts that colour text in a given language. If your program passes untrusted text to them, test the fix today. If it doesn't, you have more time, but take the fix all the same: what a program passes can change without anyone reading the advisory again.

## Why two audits print 4 and 8 {#why-two-audits-disagree}

You won't match records by hand for a whole lock, and two tools that do it for you give this one different totals. `uv audit` reads the lock. It's experimental in uv 0.14.0, and the option switches off the warning that says so:

```
uv audit --frozen --preview-features audit-command
```

pip-audit 2.10.1 reads a requirements file or an installed environment, and asks PyPI unless you add `-s osv` ([its project page](https://pypi.org/project/pip-audit/) lists the services). The run below gives both tools the same two pins and the same frozen records.

Example `two-audits` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Run `uv audit` (experimental) and pip-audit on one lock with the old pins of idna and pygments, against the same
frozen advisory records. The point rests on three printed counts: uv's advisories, pip-audit's rows, and the distinct
identifiers in those rows, which agree with uv."""
import json
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

from lib import envs, index, uvrun

PORT = 18310  # a fixed port, one per example that runs a server
SAMPLE = uvrun.DATA / "sec"
server, base = index.serve(uvrun.DATA, PORT)
try:
    with tempfile.TemporaryDirectory() as root:
        project = Path(root) / "old-pins"
        project.mkdir()
        (project / "pyproject.toml").write_bytes((SAMPLE / "old-pins.pyproject.sample").read_bytes())
        (project / "uv.lock").write_bytes((SAMPLE / "old-pins.uv.lock.sample").read_bytes())
        home = envs.offline_home()
        uv = uvrun.run_tool(home, ["uv", "audit", "--frozen", "--preview-features", "audit-command",
                                   "--service-url", f"{base}/v1", "--output-format", "json"], project)
        export = uvrun.run_tool(home, ["uv", "export", "--frozen", "--no-hashes", "--no-emit-project",
                                       "--format", "requirements-txt"], project)
        (project / "requirements.txt").write_text(export.stdout, encoding="utf-8")
        pip = subprocess.run([sys.executable, "-m", "pip_audit", "-r", "requirements.txt", "--no-deps",
                              "--disable-pip", "-s", "osv", "--osv-url", f"{base}/v1/query", "-f", "json",
                              "--cache-dir", str(home / "pip-audit")],
                             cwd=project, env=uvrun.tool_env(home), capture_output=True, text=True, check=False)
finally:
    index.stop(server)

uv_rows = json.loads(uv.stdout)["vulnerabilities"]
pip_rows = [(dep["name"], vuln) for dep in json.loads(pip.stdout)["dependencies"] for vuln in dep["vulns"]]
print("uv version:", envs.UV_VERSION)
print("uv audit (experimental), exit code:", uv.returncode)
print("uv audit, advisories:", len(uv_rows))
print("uv audit, packages with one:", len({row["dependency"]["name"] for row in uv_rows}))
print("pip-audit version:", version("pip-audit"))
print("pip-audit, exit code:", pip.returncode)
print("pip-audit, rows:", len(pip_rows))
print("pip-audit, packages with a row:", len({name for name, _ in pip_rows}))
print("pip-audit, distinct advisory ids in its rows:", len({vuln["id"] for _, vuln in pip_rows}))
```

Output:

```text
uv version: 0.14.0
uv audit (experimental), exit code: 1
uv audit, advisories: 4
uv audit, packages with one: 2
pip-audit version: 2.10.1
pip-audit, exit code: 1
pip-audit, rows: 8
pip-audit, packages with a row: 2
pip-audit, distinct advisory ids in its rows: 4
```

| Tool | What it prints | Count | Exit code |
| --- | --- | --- | --- |
| uv audit, 0.14.0 | one entry per advisory | 4 | 1 |
| pip-audit, 2.10.1 | one row per record here | 8 | 1 |

Both found the same vulnerabilities. pip-audit's 8 rows carry 4 distinct identifiers, each printed twice, and those are the advisories that uv lists once. The live services gave the same two totals on Dec 31, 2026.

pip-audit means to merge aliases too. Its code collapses records that share an alias into one result, but at 2.10.1 it adds every result that it names by a PYSEC identifier without comparing them. All four pairs here include one, so each prints twice. A pair without one prints once. So don't read its rows as a count of anything: count distinct identifiers, and keep each record's fixed release beside its identifier when you make the list of what to fix.

## When a clean audit means little {#when-a-clean-audit-means-little}

Exit code 0 from an audit means that no record matched what it read. It doesn't say what it read, and each of the clean results below comes from reading the wrong thing. The project here lists holidays and cachetools, and someone has also installed pygments 2.7.4 by hand.

Example `audit-what-is-installed` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Audit one project four ways, then audit one lock against two dates of the same database. The point rests on the
packages that each audit read: a list, an invented name and a folder that doesn't exist all exit 0. The environment is
metadata only: a folder and a METADATA file for each package, and no code. pip-audit reads names and versions there."""
from lib import envs, uvrun
import tempfile
from datetime import datetime, timezone
from pathlib import Path

PORT = 18311  # this example's own port
CUTOFF = datetime(2026, 1, 1, tzinfo=timezone.utc)  # the first day of the year, chosen before the run
LISTED = "holidays==0.111\ncachetools==8.0.0\n"
INSTALLED = {"holidays": "0.111", "cachetools": "8.0.0", "pygments": "2.7.4"}  # pygments is missing from the list

with tempfile.TemporaryDirectory() as folder:
    root, home = Path(folder), envs.offline_home()
    for name, version in INSTALLED.items():
        info = root / "site-packages" / f"{name}-{version}.dist-info"
        info.mkdir(parents=True)
        (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n")
    (root / "list.txt").write_text(LISTED, encoding="utf-8")
    (root / "invented.txt").write_text(LISTED + "report-builder-colours==1.0\n", encoding="utf-8")  # on no index
    everything = uvrun.frozen_database(root)
    from_a_list = ["--no-deps", "--disable-pip", "-r"]  # read the pins as they stand, and resolve nothing
    for label, options in {"the list": [*from_a_list, "list.txt"],
                           "the list with an invented package": [*from_a_list, "invented.txt"],
                           "the environment": ["--path", "site-packages"],
                           "a folder that doesn't exist": ["--path", "site-package"]}.items():
        found = uvrun.run_audit(everything, ["pip-audit", *options], root, home, PORT)
        print(f"{label}, packages read:", found["packages"])
        print(f"{label}, rows:", found["entries"])
        print(f"{label}, distinct advisories:", found["distinct"])
        print(f"{label}, exit code:", found["exit"])
    for name in ("pyproject.toml", "uv.lock"):
        sample = uvrun.DATA / "sec" / f"old-pins.{name.removesuffix('.toml')}.sample"
        (root / name).write_bytes(sample.read_bytes())
    before = uvrun.frozen_database(root, CUTOFF)
    audit = ["uv", "audit", "--frozen", "--preview-features", "audit-command"]
    print("cutoff:", CUTOFF.date().isoformat())
    print("records published before the cutoff:", len(sorted((before / "advisories").iterdir())))
    for label, database in {"records before the cutoff": before, "all records": everything}.items():
        print(f"uv audit, {label}, advisories:", uvrun.run_audit(database, audit, root, home, PORT)["entries"])
```

Output:

```text
the list, packages read: 2
the list, rows: 0
the list, distinct advisories: 0
the list, exit code: 0
the list with an invented package, packages read: 3
the list with an invented package, rows: 0
the list with an invented package, distinct advisories: 0
the list with an invented package, exit code: 0
the environment, packages read: 3
the environment, rows: 4
the environment, distinct advisories: 2
the environment, exit code: 1
a folder that doesn't exist, packages read: 0
a folder that doesn't exist, rows: 0
a folder that doesn't exist, distinct advisories: 0
a folder that doesn't exist, exit code: 0
cutoff: 2026-01-01
records published before the cutoff: 4
uv audit, records before the cutoff, advisories: 2
uv audit, all records, advisories: 4
```

| pip-audit was given | Packages read | Rows | Exit code |
| --- | --- | --- | --- |
| the list | 2 | 0 | 0 |
| the list and an invented package | 3 | 0 | 0 |
| the environment | 3 | 4 | 1 |
| a folder that doesn't exist | 0 | 0 | 0 |

Only the environment shows the problem: 4 rows, for 2 advisories. The list is clean because it leaves pygments out. The invented package passes because no database has heard of it, and a private package or a mistyped name passes the same way. The last run read nothing at all, and it exits as a clean audit does.

So audit what's installed, name the folder, and ask for the packages that were read:

```
uvx pip-audit@2.10.1 --path .venv/lib/python3.13/site-packages -f json
```

The JSON lists every package under `dependencies`. If that list is empty, the path is wrong. Never leave the path out: `uvx pip-audit@2.10.1` alone audits the environment that uvx made for pip-audit itself. In a project with both old pins installed, it printed "No known vulnerabilities found" and exited with 0.

A database also has a date. Against the 4 frozen records published before 2026-01-01, `uv audit` finds 2 advisories in the report builder's lock. Against all of them it finds 4. The lock didn't change between the two.

**Working rule:** Keep three facts with every audit: the packages it read, the database, and the day. In a gate, stop on any exit code but 0, and stop on 0 as well when the package list is empty or lacks a package that you know is installed. A code other than 0 can also mean that the audit itself failed, because pip-audit exits with 1 when it can't reach its service, so read the output before you look for a fix.

## Take the smallest version that fixes it {#take-the-smallest-fix}

An audit tells you to move, and the next question is how far. The smallest fix is the first final release above the pin that no advisory record covers. To find it for a pin of your own, list the package's final releases in version order, leave out any that was yanked or doesn't support your Python, and step up from the pin until no record's affected range holds the release. Check each release against every record for the package, not only against the one that the audit named first.

Example `smallest-fix` (Python 3.13.16 · griffelib 2.5.0 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""The smallest version that fixes each old pin: the first final release above the pin that no advisory record covers,
over every final release in release_times.csv (not a candidate list). The figure draws each package's releases as dots
on a line, in version order, and one bar per advisory over the releases it covers, ending at the last one. The hollow
ring is the pin and the square the smallest fix, the first release past the pin outside every bar; the assert checks
that the drawing and the function agree."""
from lib import checks, index
from lib.figures import ACCENT, INK, MUTED, new_figure, save
from lib.uvrun import DATA
import csv
import json
from packaging.version import Version

records = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((DATA / "advisories").glob("*.json"))]
with (DATA / "index" / "release_times.csv").open(encoding="utf-8", newline="") as fh:
    rows = list(csv.DictReader(fh))
PINS = {"idna": "3.3", "pygments": "2.7.4"}
fig, axes = new_figure(rows=len(PINS), height=4.4, sharex=False)
for ax, (name, pin) in zip(axes, PINS.items()):
    versions = sorted({r["version"] for r in rows if r["package"] == name and not Version(r["version"]).is_prerelease}, key=Version)
    fix = checks.smallest_fix(records, name, pin, versions)
    groups = {}  # CVE id -> its GHSA and PYSEC records, which share the alias
    for rec in records:
        if any(index.norm(a["package"]["name"]) == index.norm(name) for a in rec["affected"]):
            groups.setdefault(next((a for a in rec["aliases"] if a.startswith("CVE-")), rec["id"]), []).append(rec)
    bars = {cve: [i for i, v in enumerate(versions) if checks.advisory_matches(recs, name, v)] for cve, recs in sorted(groups.items())}
    free = [i for i in range(versions.index(pin) + 1, len(versions)) if not any(i in covered for covered in bars.values())]
    assert versions[free[0]] == fix
    print(f"{name}, final releases in the table:", len(versions))
    print(f"{name}, smallest fix above {pin}:", fix)
    for cve, covered in bars.items():
        print(f"{name}, {cve}, last release covered:", versions[covered[-1]])
    ax.plot(range(len(versions)), [0] * len(versions), "-o", color=MUTED, markersize=3, linewidth=0.8)
    for level, (cve, covered) in enumerate(bars.items(), start=1):
        ax.hlines(level, covered[0], covered[-1], color=ACCENT, linewidth=5)
        ax.text(covered[0], level + 0.25, f"{cve}: {versions[covered[-1]]} and below", fontsize=8, color=INK)
    ax.plot(versions.index(pin), 0, "o", markerfacecolor="none", markeredgecolor=INK, markersize=8)
    ax.plot(versions.index(fix), 0, "s", color=INK, markersize=8)
    ax.text(versions.index(pin), -0.5, f"pin {pin}", fontsize=8, color=INK, ha="center", va="top")
    ax.text(versions.index(fix), -0.5, f"smallest fix {fix}", fontsize=8, color=INK, ha="center", va="top")
    ax.set_ylim(-1.2, len(bars) + 0.9)
    ax.axis("off")
    ax.set_title(f"{name}: releases from {versions[0]} to {versions[-1]}", fontsize=9, color=MUTED, loc="left")
save(fig, "smallest-fix-by-advisory")
```

Output:

```text
idna, final releases in the table: 44
idna, smallest fix above 3.3: 3.15
idna, CVE-2024-3651, last release covered: 3.6
idna, CVE-2026-45409, last release covered: 3.14
pygments, final releases in the table: 68
pygments, smallest fix above 2.7.4: 2.20.0
pygments, CVE-2022-40896, last release covered: 2.15.0
pygments, CVE-2026-4539, last release covered: 2.19.2
figure: figures/smallest-fix-by-advisory.svg
```

The fix comes where the last advisory ends, not the first. idna's CVE-2024-3651 covers releases through 3.6, so 3.7 looks like the fix. But CVE-2026-45409 covers releases through 3.14, and its record says that the 2024 fix wasn't complete. The smallest fix for idna is 3.15. For pygments it's 2.20.0, because CVE-2026-4539 covers releases through 2.19.2. Both 2.15.0 and 2.15.1 are inside that range, so the two records that disagree about CVE-2022-40896 change nothing.

In Figure 9.1, each dot is a release, in version order, and each bar is an advisory over the releases that it covers. The hollow ring is the pin. Follow the longer bar to its right-hand end: the square, the smallest fix, is the next dot.

*Figure 9.1. The smallest fix is where every bar has ended.*

![For idna and for pygments, the smallest fix is the first release after the longer of two advisory bars ends, well past the end of the shorter one and before the newest release.](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.3/figures/smallest-fix-by-advisory.svg)

The report builder pins both packages exactly, so one command for each moves its pin, the lock and the environment. Neither package needs the other, so take them one at a time, and compare the output after each:

```
uv add idna==3.15
uv add pygments==2.20.0
```

Run both audits again afterwards. In a fresh project with these pins, `uv audit` then found nothing in 2 packages, and pip-audit's JSON listed idna 3.15 and pygments 2.20.0 with no vulnerabilities. If either command fails or a pin stays where it was, look for [the rule in the way](#find-the-rule-in-the-way). It may be your own cutoff, which the next section turns to.

We recommend the smallest fix over the newest release because it brings the fewest other changes, which is why [chapter 4](#move-one-package-at-a-time) moved one package at a time. It's still an upgrade. Compare the output, and trace any changed line before you accept the move.

## Wait three days, or take it now {#wait-or-take-it-now}

A **waiting period** is a set number of days between a release's upload and the first day that you accept it. It gives other people time to find a problem first. A **security update** is an update taken to remove a known vulnerability, by moving a package to a version that isn't affected by it. Every day that it waits is a day more on a vulnerable release. [Chapter 3](#choose-a-cutoff-day) gave you a setting that makes releases wait, the cutoff in `pyproject.toml`, and that setting can't tell a fix from any other release.

Suppose that the report builder allowed `idna>=3.3`, and its cutoff was written on May 1, 2026. idna 3.15 was uploaded on May 12. The next example tries each way of asking for the fix.

Example `a-cutoff-hides-a-fix` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Lock idna under a cutoff that is older than its fix. The index holds every final idna release at PyPI's upload times,
as metadata without code, so uv can lock them. The point rests on the exit codes: asking for a newer idna exits 0
and stays on 3.13, and a plain `uv lock` exits 0 as it takes back a fix that was exempted on the command line."""
from lib import envs, index, uvrun
import tempfile
from pathlib import Path

PORT = 18312  # this example's own port
CUTOFF = 'exclude-newer = "2026-05-01T00:00:00Z"'  # written before idna 3.15 was uploaded, on May 12, 2026
EXEMPTION = 'exclude-newer-package = { idna = "2026-05-13T00:00:00Z" }'  # the first midnight (UTC) after that upload


def settings(requirement: str, *lines: str) -> None:
    """Write the project: one requirement, the frozen index, and the lines under [tool.uv]."""
    path = uvrun.write_project(project, [requirement], "report-builder")
    source = f'\n[[tool.uv.index]]\nurl = "{base}/simple/"\ndefault = true\n'
    path.write_text(path.read_text() + "\n[tool.uv]\n" + "\n".join(lines) + "\n" + source, encoding="utf-8")


def lock(label: str, *options: str) -> str:
    """Run `uv lock` in the project, print its exit code and the idna in the lock file, and return its messages."""
    done = uvrun.run_tool(home, ["uv", "lock", *options], project)
    print(f"{label}, exit code:", done.returncode)
    print(f"{label}, idna in the lock:", uvrun.pins_from_lock(project / "uv.lock")["idna"])
    return done.stderr


with tempfile.TemporaryDirectory() as folder:
    project, home = Path(folder) / "report-builder", envs.offline_home()
    server, base = index.serve(uvrun.metadata_only_index(Path(folder), ["idna"]), PORT)
    try:
        settings("idna>=3.3", CUTOFF)
        lock("first lock")
        assert "exclude-newer" not in lock("ask for a newer idna", "--upgrade-package", "idna")  # nothing says why
        assert "exclude-newer" in lock("ask for 3.15 by number", "--upgrade-package", "idna==3.15")  # the hint does
        lock("exempt on the command line", "--upgrade-package", "idna==3.15",
             "--exclude-newer-package", "idna=2026-05-13T00:00:00Z")
        lock("the next plain uv lock")
        settings("idna>=3.15", CUTOFF, EXEMPTION)
        lock("exemption in pyproject.toml")
        lock("a plain uv lock after that")
        settings("idna>=3.15", CUTOFF)
        lock("exemption deleted too early")
        settings("idna>=3.15", CUTOFF.replace("2026-05-01", "2026-12-31"), EXEMPTION)
        lock("cutoff moved on, exemption left in", "--upgrade")
        settings("idna>=3.15", CUTOFF.replace("2026-05-01", "2026-12-31"))
        lock("cutoff moved on, exemption deleted", "--upgrade")
    finally:
        index.stop(server)
```

Output:

```text
first lock, exit code: 0
first lock, idna in the lock: 3.13
ask for a newer idna, exit code: 0
ask for a newer idna, idna in the lock: 3.13
ask for 3.15 by number, exit code: 1
ask for 3.15 by number, idna in the lock: 3.13
exempt on the command line, exit code: 0
exempt on the command line, idna in the lock: 3.15
the next plain uv lock, exit code: 0
the next plain uv lock, idna in the lock: 3.13
exemption in pyproject.toml, exit code: 0
exemption in pyproject.toml, idna in the lock: 3.15
a plain uv lock after that, exit code: 0
a plain uv lock after that, idna in the lock: 3.15
exemption deleted too early, exit code: 1
exemption deleted too early, idna in the lock: 3.15
cutoff moved on, exemption left in, exit code: 0
cutoff moved on, exemption left in, idna in the lock: 3.15
cutoff moved on, exemption deleted, exit code: 0
cutoff moved on, exemption deleted, idna in the lock: 3.22
```

| Step | Exit code | idna in the lock |
| --- | --- | --- |
| `uv lock --upgrade-package idna` | 0 | 3.13 |
| `uv lock --upgrade-package idna==3.15` | 1 | 3.13 |
| the same, exempted on the command line | 0 | 3.15 |
| `uv lock`, run next | 0 | 3.13 |
| `uv lock`, exempted in `pyproject.toml` | 0 | 3.15 |

Two of these steps report success and leave you vulnerable. The first stays on 3.13 and never mentions the cutoff. The fourth is worse, because it takes away a fix that you already had: the exemption was an option on one command, so the next `uv lock` drops it and moves idna back. uv prints one line about the move from 3.15 to 3.13, and exits with 0. When the package is on your own list, asking for the fix by number makes a hidden one stop with an error, and the error's hint names the setting to use. When another package brings it in, that isn't enough. We asked for idna 3.15 the same way in a project that lists only requests, and uv exited with 0: it went back to requests 2.15.1, which doesn't require idna, and removed idna from the lock.

Write both halves into `pyproject.toml`, the fixed version and the exemption:

```toml
[project]
name = "report-builder"
version = "0.0.0"
requires-python = ">=3.13"
dependencies = ["idna>=3.15"]

[tool.uv]
exclude-newer = "2026-05-01T00:00:00Z"
exclude-newer-package = { idna = "2026-05-13T00:00:00Z" }
```

The exemption is idna's own cutoff, the first midnight in UTC after the fix was uploaded. It holds through every later `uv lock`. The requirement guards it: delete the exemption too early, and `uv lock` exits with 1 and leaves the lock at 3.15. If another package brings idna in, add `idna>=3.15` to your own list all the same. A line in uv's `constraint-dependencies` guards less: when we tried one with requests and no exemption, uv exited with 0 and went back to requests 2.15.1 again.

Delete the exemption once the main cutoff has passed that date, because by then it holds idna back. With the cutoff at Dec 31 and the exemption left in, `uv lock --upgrade` stays on 3.15. Without it, idna moves to 3.22. The next fix would be hidden by the line that let in this one.

Update bots have waiting periods too, and theirs exempt security updates. Dependabot's [default cooldown](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference) is three days, for version updates only. Renovate's [minimum release age](https://docs.renovatebot.com/key-concepts/minimum-release-age/) is skipped for security updates, though its documentation warns that a package manager's own release age still applies when the lock is written. We ran neither bot. The exemption helps only where security updates are switched on: both bots need the repository's dependency graph and Dependabot alerts, and Dependabot needs [its security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-security-updates) enabled. For Python, Dependabot also can't update an indirect dependency, as idna often is, when the package that requires it would have to move too.

You won't see a held fix, because no pull request opens for it. Look for the absence: an advisory on a pin, a fixed release on PyPI, and nothing in the queue. Compare each audit with the open pull requests. In Renovate's settings, look for a `minimumReleaseAge` inside [`vulnerabilityAlerts`](https://docs.renovatebot.com/configuration-options/), where the default is null.

How long should everything else wait? You can count how often another release follows closely, and the next example does, over the final releases of idna and pygments.

Example `wait-three-days` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Count the releases that a newer one replaced within three days, for idna and pygments, over every release in
release_times.csv. The rule: a final release counts when the next final release of its package, in version order, was
uploaded less than three days after it (PyPI's upload times, UTC). Pre-releases are left out. A bot that holds each
release for three days takes it three days after upload, so a counted release is one such a bot would take, and a
newer one would replace it less than three days later. The table covers each package's history up to Dec 31, 2026, so the counts are for that
period. releases.csv isn't used: it holds the versions the chapters chose, so its gaps mean nothing here."""
from lib.uvrun import DATA
import csv
from datetime import datetime, timedelta

from packaging.version import Version

WAIT = timedelta(days=3)
with (DATA / "index" / "release_times.csv").open(encoding="utf-8", newline="") as fh:
    rows = list(csv.DictReader(fh))
total_pairs = total_within = 0
for name in sorted({row["package"] for row in rows}):
    releases = sorted(((Version(row["version"]), datetime.fromisoformat(row["upload_time"]))
                       for row in rows if row["package"] == name and not Version(row["version"]).is_prerelease),
                      key=lambda item: item[0])
    pairs = list(zip(releases, releases[1:]))  # each release with the next one
    within = [older for older, newer in pairs if newer[1] - older[1] < WAIT]
    print(f"{name}, final releases that have a newer one:", len(pairs))
    print(f"{name}, of which the newer one came within three days:", len(within))
    total_pairs += len(pairs)
    total_within += len(within)
print("both packages, final releases that have a newer one:", total_pairs)
print("both packages, of which the newer one came within three days:", total_within)
```

Output:

```text
idna, final releases that have a newer one: 43
idna, of which the newer one came within three days: 7
pygments, final releases that have a newer one: 67
pygments, of which the newer one came within three days: 14
both packages, final releases that have a newer one: 110
both packages, of which the newer one came within three days: 21
```

| Package | Final releases with a newer one | Newer one uploaded within three days |
| --- | --- | --- |
| idna | 43 | 7 |
| pygments | 67 | 14 |
| both packages | 110 | 21 |

The next release came less than three days later in 21 of 110 cases. The count doesn't say why, or that the earlier release was bad, so it gives no reason to wait three days rather than two or seven. Nor can a wait promise to catch a malicious release. In [a 2023 study of malicious PyPI packages](https://arxiv.org/pdf/2309.11021), 28% of those collected had been on the index for more than two months before they were detected.

What follows is our judgement, not a result. We wait three days because that's Dependabot's default, and one habit is easier to keep than two. We exempt every security update. The cost is that you take a release that few people have tried, so give it the comparison that any upgrade gets.

**Working rule:** Make version updates wait three days, and never make a security update wait for its age. Write the exemption where the wait is written: beside the cutoff in `pyproject.toml`, in the bot's settings, and in the rule that says what merges, as [chapter 10](#write-the-gate) does. If a fix changes a line that you can't accept, keep the old pin only with a written reason and a date to look again.

## Check where a file came from {#check-where-a-file-came-from}

The fix is a file that wasn't in your lock before, and the lock can't vouch for it. [Chapter 3](#what-a-lock-leaves-open) showed what a hash does: the installer stops on a file whose bytes differ from the locked ones. When a new file enters a lock, though, its hash can't warn you, because the lock takes the hash from the index at that moment. From then on, it shows that everyone installs that same file. [Dependency pins](https://rollingedition.com/securing-llm-applications-and-agents/s/dependency-pins), in the free book *Securing LLM Applications and Agents*, separates the two controls: a version pin says which release you get, and a hash says which file.

Who built the file is a separate question, and an attestation speaks to it. An **attestation** is a signed statement about a file, such as which workflow built or published it. Anyone who downloads the file can check the signature, to confirm who made the statement and that it's about exactly that file. [PEP 740](https://peps.python.org/pep-0740/) brought them to Python package indexes, and the [packaging specification](https://packaging.python.org/en/latest/specifications/index-hosted-attestations/) keeps the rules. On PyPI, a certificate names the signer, such as the workflow that a project publishes from, and you still decide whether that's the one you expected. The signature doesn't say that the source is clean.

The report builder's two fixes show how far that gets you. On Dec 31, 2026, [PyPI](https://pypi.org/) had an attestation for the wheel of idna 3.15 and none for the wheel of pygments 2.20.0. A missing attestation isn't a warning, since many projects publish without one. It means that for pygments you're trusting PyPI to have served what the project uploaded, as you did for every pin before it.
