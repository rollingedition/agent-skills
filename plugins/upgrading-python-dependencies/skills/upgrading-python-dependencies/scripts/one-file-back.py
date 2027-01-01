"""Swap one file between two phonenumbers releases, in both directions, and compare each plan with the old plan. The old
file in 9.0.46 shows whether the lines need the new file; the new file in 9.0.45 shows whether it is enough alone."""
from lib import envs, planlines  # first: fixes threads and seeds

import re
import tempfile
import zipfile
from pathlib import Path

RELEASE_FILE = "phonenumbers/data/region_DE.py"
TYPED = "4903023125512"  # Marktplatz's contact, 49 030 23125 512, without its spaces
# The first pattern in the file: the digits that can be a German number of any kind, without the country code.
GENERAL = re.compile(r"general_desc=PhoneNumberDesc\(national_number_pattern='(.+?)'")

def members(version: str) -> dict[str, bytes]:
    """Every file in the phonenumbers wheel of this version, by its path in the wheel."""
    wheel = next(envs.WHEELS.glob(f"phonenumbers-{version}-*.whl"))
    with zipfile.ZipFile(wheel) as archive:
        return {name: archive.read(name) for name in archive.namelist()}

old_files, new_files = members("9.0.45"), members("9.0.46")
# The .dist-info folders carry the version in their names, so they are left out of the count of package files.
package = [name for name in sorted(set(old_files) | set(new_files)) if not name.split("/")[0].endswith(".dist-info")]
differ = [name for name in package if name in old_files and name in new_files and old_files[name] != new_files[name]]
print("package files in both releases that differ:", len(differ))
print("package files in one release only:", len([name for name in package if (name in old_files) != (name in new_files)]))
assert RELEASE_FILE in differ
print("file swapped:", RELEASE_FILE)

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    old_python = envs.build_env("old", envs.PINS["old"], root)
    old = envs.run_in_env(old_python, "case/planner.py").stdout.splitlines()
    released = envs.build_env("o-phone", envs.PINS["o-phone"], root)
    as_released = envs.run_in_env(released, "case/planner.py").stdout.splitlines()
    (envs.site_packages(released) / RELEASE_FILE).write_bytes(old_files[RELEASE_FILE])
    restored = envs.run_in_env(released, "case/planner.py").stdout.splitlines()
    (envs.site_packages(old_python) / RELEASE_FILE).write_bytes(new_files[RELEASE_FILE])
    put_in = envs.run_in_env(old_python, "case/planner.py").stdout.splitlines()

print("changed lines, 9.0.46 as released:", len(planlines.changed(old, as_released)))
print("changed lines, 9.0.46 with the 9.0.45 file restored:", len(planlines.changed(old, restored)))
print("changed lines, 9.0.45 with the 9.0.46 file put in:", len(planlines.changed(old, put_in)))
assert put_in == as_released
for version, files in (("9.0.45", old_files), ("9.0.46", new_files)):
    # The pattern is written as a Python string, so its backslashes are doubled in the file.
    pattern = GENERAL.search(files[RELEASE_FILE].decode()).group(1).replace("\\\\", "\\")
    print(f"{TYPED} fits Germany's general pattern, {version}:", "yes" if re.fullmatch(pattern, TYPED) else "no")
