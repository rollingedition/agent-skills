"""Try every name that griffe reports as removed from holidays 0.111 in a running 0.111, then run griffe once more on
a copy of 0.111 whose imports it can follow. holidays keeps many imports under `if TYPE_CHECKING:`, for editors and type
checkers, and loads those names when a program first asks for them. griffe reads the source and skips that block."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import checks, envs

TRY_NAMES = """
import pkgutil, sys

def there(name):
    try:
        pkgutil.resolve_name(name)      # imports the module, then follows the rest of the name attribute by attribute
        return True
    except (ImportError, AttributeError):
        return False

print(sum(there(name) for name in sys.argv[1:]))
"""

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    old = checks.unpack_wheel("holidays-0.109-py3-none-any.whl", root / "0.109")
    new = checks.unpack_wheel("holidays-0.111-py3-none-any.whl", root / "0.111")
    reported = checks.griffe_breakages(old, new)
    removed = [line.split(": ")[0] for line in reported if line.endswith("Public object was removed")]
    python = envs.build_env("h111", envs.PINS["h111"], root)    # the old pins, with holidays 0.111
    found = int(envs.run_with_flags(python, [], ["-c", TRY_NAMES, *removed]).stdout)
    for package in ("countries", "financial"):                  # the two packages that load their names on demand
        file = new / "holidays" / package / "__init__.py"
        file.write_text(file.read_text(encoding="utf-8").replace("if TYPE_CHECKING:", "if True:"), encoding="utf-8")
    followed = checks.griffe_breakages(old, new)

print("reported as removed:", len(removed))
print("still there when 0.111 runs:", found)
print("gone when 0.111 runs:", len(removed) - found)
print("breakages, as released:", len(reported))
print("breakages, with the imports in plain view:", len(followed))
