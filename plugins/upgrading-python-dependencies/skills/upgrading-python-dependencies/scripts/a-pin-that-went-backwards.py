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
