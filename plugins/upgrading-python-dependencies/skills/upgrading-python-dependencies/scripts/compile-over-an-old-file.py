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
