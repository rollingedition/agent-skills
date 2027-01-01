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
