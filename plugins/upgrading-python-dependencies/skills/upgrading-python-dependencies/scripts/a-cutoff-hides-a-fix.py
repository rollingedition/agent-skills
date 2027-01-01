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
