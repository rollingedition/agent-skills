"""Hold holidays at 0.109, ask for python-dateutil 4.0.0 in the same command, and read the rule that uv names. uv exits 1,
names holidays 0.109's rule, python-dateutil below 3, and leaves the lock file as it was. The point rests on the exit
code and that rule's line."""
import re
import tempfile
from pathlib import Path

from lib import index, uvrun

SETTINGS = '\n[tool.uv]\nexclude-newer = "2026-12-31T00:00:00Z"\n\n[[tool.uv.index]]\nurl = "{index_url}"\ndefault = true\n'
OLD = ["--upgrade-package", "holidays==0.109", "--upgrade-package", "python-dateutil==2.9.0.post0"]
HELD = ["--upgrade-package", "python-dateutil==4.0.0", "--upgrade-package", "holidays==0.109"]
server, index_url = uvrun.start_index(18307)

try:
    with tempfile.TemporaryDirectory() as root:
        home, folder = Path(root) / "home", Path(root) / "project"
        home.mkdir()
        path = uvrun.write_project(folder, ["holidays", "python-dateutil"])
        path.write_text(path.read_text(encoding="utf-8") + SETTINGS.format(index_url=index_url), encoding="utf-8")
        assert uvrun.run_tool(home, ["uv", "lock", *OLD], folder).returncode == 0  # a lock that holds the old pins
        before = (folder / "uv.lock").read_bytes()
        # The version wanted of one package, and the suspect held at the version it has.
        done = uvrun.run_tool(home, ["uv", "lock", *HELD], folder)
        assert (folder / "uv.lock").read_bytes() == before  # a failed request leaves the lock file alone
finally:
    index.stop(server)

rule = re.search(r"holidays\S*0\.109 depends on (\S+)", done.stderr)
print("exit code with holidays held at 0.109 and python-dateutil 4.0.0 asked for:", done.returncode)
print("uv's rule for holidays 0.109:", rule.group(1))
assert done.returncode == 1
