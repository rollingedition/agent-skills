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
