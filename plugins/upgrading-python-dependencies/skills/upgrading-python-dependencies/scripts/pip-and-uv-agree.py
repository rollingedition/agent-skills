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
