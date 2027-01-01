"""Audit one project four ways, then audit one lock against two dates of the same database. The point rests on the
packages that each audit read: a list, an invented name and a folder that doesn't exist all exit 0. The environment is
metadata only: a folder and a METADATA file for each package, and no code. pip-audit reads names and versions there."""
from lib import envs, uvrun
import tempfile
from datetime import datetime, timezone
from pathlib import Path

PORT = 18311  # this example's own port
CUTOFF = datetime(2026, 1, 1, tzinfo=timezone.utc)  # the first day of the year, chosen before the run
LISTED = "holidays==0.111\ncachetools==8.0.0\n"
INSTALLED = {"holidays": "0.111", "cachetools": "8.0.0", "pygments": "2.7.4"}  # pygments is missing from the list

with tempfile.TemporaryDirectory() as folder:
    root, home = Path(folder), envs.offline_home()
    for name, version in INSTALLED.items():
        info = root / "site-packages" / f"{name}-{version}.dist-info"
        info.mkdir(parents=True)
        (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n")
    (root / "list.txt").write_text(LISTED, encoding="utf-8")
    (root / "invented.txt").write_text(LISTED + "report-builder-colours==1.0\n", encoding="utf-8")  # on no index
    everything = uvrun.frozen_database(root)
    from_a_list = ["--no-deps", "--disable-pip", "-r"]  # read the pins as they stand, and resolve nothing
    for label, options in {"the list": [*from_a_list, "list.txt"],
                           "the list with an invented package": [*from_a_list, "invented.txt"],
                           "the environment": ["--path", "site-packages"],
                           "a folder that doesn't exist": ["--path", "site-package"]}.items():
        found = uvrun.run_audit(everything, ["pip-audit", *options], root, home, PORT)
        print(f"{label}, packages read:", found["packages"])
        print(f"{label}, rows:", found["entries"])
        print(f"{label}, distinct advisories:", found["distinct"])
        print(f"{label}, exit code:", found["exit"])
    for name in ("pyproject.toml", "uv.lock"):
        sample = uvrun.DATA / "sec" / f"old-pins.{name.removesuffix('.toml')}.sample"
        (root / name).write_bytes(sample.read_bytes())
    before = uvrun.frozen_database(root, CUTOFF)
    audit = ["uv", "audit", "--frozen", "--preview-features", "audit-command"]
    print("cutoff:", CUTOFF.date().isoformat())
    print("records published before the cutoff:", len(sorted((before / "advisories").iterdir())))
    for label, database in {"records before the cutoff": before, "all records": everything}.items():
        print(f"uv audit, {label}, advisories:", uvrun.run_audit(database, audit, root, home, PORT)["entries"])
