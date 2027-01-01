"""Lock the pair twice, each time in a new folder with its own cache, at the same cutoff of Nov 20, 2026. Both lock
files are read from the frozen index, so the same inputs give the same bytes: their fingerprints match and the files
are identical. The point rests on the identical line."""
from lib import index, uvrun
import tempfile
from pathlib import Path

CUTOFF = "2026-11-20T00:00:00Z"
server, index_url = uvrun.start_index(18301)
try:
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        locks = []
        for name in ("first", "second"):
            folder = root / name
            home = root / f"home-{name}"  # a scratch HOME and cache for this lock alone
            home.mkdir()
            uvrun.write_project(folder, ["holidays", "python-dateutil"])
            done = uvrun.run_tool(home, ["uv", "lock", "--default-index", index_url, "--exclude-newer", CUTOFF], folder)
            assert done.returncode == 0, done.stderr
            locks.append(folder / "uv.lock")
        # The files exist only inside this folder, so everything read from them is read here.
        first, second = (path.read_bytes() for path in locks)
        pins = uvrun.pins_from_lock(locks[0])
        fingerprints = [uvrun.sha256_prefix(path) for path in locks]
finally:
    index.stop(server)

for name, version in sorted(pins.items()):
    print(f"{name} pin: {version}")
print("lock sha256 of the first lock, 16 hex:", fingerprints[0])
print("lock sha256 of the second lock, 16 hex:", fingerprints[1])
assert first == second
print("identical:", "yes")
