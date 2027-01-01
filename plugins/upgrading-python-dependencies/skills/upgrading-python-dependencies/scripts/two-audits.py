"""Run `uv audit` (experimental) and pip-audit on one lock with the old pins of idna and pygments, against the same
frozen advisory records. The point rests on three printed counts: uv's advisories, pip-audit's rows, and the distinct
identifiers in those rows, which agree with uv."""
import json
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

from lib import envs, index, uvrun

PORT = 18310  # a fixed port, one per example that runs a server
SAMPLE = uvrun.DATA / "sec"
server, base = index.serve(uvrun.DATA, PORT)
try:
    with tempfile.TemporaryDirectory() as root:
        project = Path(root) / "old-pins"
        project.mkdir()
        (project / "pyproject.toml").write_bytes((SAMPLE / "old-pins.pyproject.sample").read_bytes())
        (project / "uv.lock").write_bytes((SAMPLE / "old-pins.uv.lock.sample").read_bytes())
        home = envs.offline_home()
        uv = uvrun.run_tool(home, ["uv", "audit", "--frozen", "--preview-features", "audit-command",
                                   "--service-url", f"{base}/v1", "--output-format", "json"], project)
        export = uvrun.run_tool(home, ["uv", "export", "--frozen", "--no-hashes", "--no-emit-project",
                                       "--format", "requirements-txt"], project)
        (project / "requirements.txt").write_text(export.stdout, encoding="utf-8")
        pip = subprocess.run([sys.executable, "-m", "pip_audit", "-r", "requirements.txt", "--no-deps",
                              "--disable-pip", "-s", "osv", "--osv-url", f"{base}/v1/query", "-f", "json",
                              "--cache-dir", str(home / "pip-audit")],
                             cwd=project, env=uvrun.tool_env(home), capture_output=True, text=True, check=False)
finally:
    index.stop(server)

uv_rows = json.loads(uv.stdout)["vulnerabilities"]
pip_rows = [(dep["name"], vuln) for dep in json.loads(pip.stdout)["dependencies"] for vuln in dep["vulns"]]
print("uv version:", envs.UV_VERSION)
print("uv audit (experimental), exit code:", uv.returncode)
print("uv audit, advisories:", len(uv_rows))
print("uv audit, packages with one:", len({row["dependency"]["name"] for row in uv_rows}))
print("pip-audit version:", version("pip-audit"))
print("pip-audit, exit code:", pip.returncode)
print("pip-audit, rows:", len(pip_rows))
print("pip-audit, packages with a row:", len({name for name, _ in pip_rows}))
print("pip-audit, distinct advisory ids in its rows:", len({vuln["id"] for _, vuln in pip_rows}))
