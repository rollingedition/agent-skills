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
