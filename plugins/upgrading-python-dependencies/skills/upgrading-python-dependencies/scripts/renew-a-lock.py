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
