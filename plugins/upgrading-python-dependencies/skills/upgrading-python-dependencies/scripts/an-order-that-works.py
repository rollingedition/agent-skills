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
