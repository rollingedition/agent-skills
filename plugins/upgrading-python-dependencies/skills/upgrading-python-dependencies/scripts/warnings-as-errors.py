"""The helper holiday_check.py on cachetools 7.3.3 and 8.0.0: run as a script, imported by another module, with and
without warnings as errors. A default run shows a DeprecationWarning only when the module it is attributed to is
__main__. The decorator's line is in holiday_check, so the script run shows the warning and the import is silent.
The printed lines keep only the warning's text: no path."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs
from lib.compare import heard_line

WARNINGS_AS_ERRORS = ["-W", "error::DeprecationWarning"]
IMPORT_IT = ["-c", "import sys; sys.path.insert(0, 'case'); import holiday_check"]
AS_SCRIPT = ["case/holiday_check.py"]


with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    pythons = {"7.3.3": envs.build_env("old", envs.PINS["old"], root),          # cachetools 7.3.3, the old pins
               "8.0.0": envs.build_env("o-cache", envs.PINS["o-cache"], root)}  # cachetools 8.0.0, nothing else moved
    runs = []
    for version, python in pythons.items():
        for how, target in (("as a script", AS_SCRIPT), ("imported by another module", IMPORT_IT)):
            for mode, flags in (("default", []), ("warnings as errors", WARNINGS_AS_ERRORS)):
                run = envs.run_with_flags(python, flags, target)
                runs.append((f"cachetools {version}, {how}, {mode}", run))

for label, run in runs:
    print(f"exit code, {label}: {run.returncode}")
    print(f"heard, {label}: {heard_line(run.stderr)}")
