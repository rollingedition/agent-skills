"""Which of the old pins require python-dateutil, and with what rule? First by hand, from the Requires-Dist lines of the
shipped wheels; then uv tree --invert on a lock of holidays and python-dateutil at those pins. Both answers name
holidays 0.109 alone, with python-dateutil below 3. The point rests on the rule holidays 0.109 puts on python-dateutil."""
import re
import tempfile
import zipfile
from pathlib import Path

from lib import index, uvrun

HERE = Path(__file__).resolve().parent
OLD = {"holidays": "0.109", "python-dateutil": "2.9.0.post0", "six": "1.17.0", "phonenumbers": "9.0.45",
       "sqlglot": "30.31.0", "cachetools": "7.3.3"}
SETTINGS = '\n[tool.uv]\nexclude-newer = "2026-11-20T00:00:00Z"\n\n[[tool.uv.index]]\nurl = "{index_url}"\ndefault = true\n'

# By hand: each old pin's wheel, read as a zip; keep its plain requirements (no extra) on python-dateutil.
by_hand = {}
for name, version in OLD.items():
    wheel = sorted((HERE / "data" / "wheels").glob(f"{name.replace('-', '_')}-{version}-*.whl"))[0]
    with zipfile.ZipFile(wheel) as zf:
        lines = zf.read(next(n for n in zf.namelist() if n.endswith("/METADATA"))).decode("utf-8").splitlines()
    rules = [line.split(": ", 1)[1] for line in lines if line.startswith("Requires-Dist: python-dateutil")
             and "extra ==" not in line]
    if rules:
        by_hand[name] = rules[0]
print("old pins that require python-dateutil, by hand:", len(by_hand))
for name, rule in by_hand.items():
    print(f"by hand, {name} {OLD[name]} requires python-dateutil:", rule)

# uv tree: a lock of the pair at the same pins, from the local index on port 18309.
server, index_url = uvrun.start_index(18309)
try:
    with tempfile.TemporaryDirectory() as root:
        home, folder = Path(root) / "home", Path(root) / "project"
        home.mkdir()
        path = uvrun.write_project(folder, ["holidays", "python-dateutil"])
        path.write_text(path.read_text(encoding="utf-8") + SETTINGS.format(index_url=index_url), encoding="utf-8")
        assert uvrun.run_tool(home, ["uv", "lock"], folder).returncode == 0
        tree = uvrun.run_tool(home, ["uv", "tree", "--invert", "--package", "python-dateutil", "--frozen", "--universal"],
                              folder)
finally:
    index.stop(server)

# Depth-one lines are the direct requirers; the project itself is one of them, and is left out.
packages = [re.sub(r"^[├└]── ", "", line) for line in tree.stdout.splitlines()
            if re.match(r"^[├└]── ", line) and "case-pair" not in line]
print("uv tree, python-dateutil pinned at:", tree.stdout.splitlines()[0].split(" v", 1)[1])
print("uv tree, packages that require python-dateutil:", len(packages))
print("uv tree, requirer:", packages[0])
assert [p.split(" v")[0] for p in packages] == list(by_hand)
