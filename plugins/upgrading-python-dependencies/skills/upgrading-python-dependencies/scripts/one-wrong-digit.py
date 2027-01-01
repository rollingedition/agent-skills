"""Install the Nov 20 pins with uv pip install --require-hashes, using the hashes of the shipped wheels, then again with one digit of
the holidays hash changed. The first install passes; the second stops with "Hash mismatch" and exit code 1, and installs
nothing. The point rests on the exit codes and the one changed digit. Nothing here reaches the network: the wheels are
read from examples/data/wheels/ with --no-index."""
from lib import uvrun
import tempfile
from pathlib import Path

# Each pin with its wheel. --no-deps needs every dependency listed, as the requirements file does.
PINS = [("holidays", "0.109", "holidays-0.109-py3-none-any.whl"),
        ("python-dateutil", "2.9.0.post0", "python_dateutil-2.9.0.post0-py2.py3-none-any.whl"),
        ("six", "1.17.0", "six-1.17.0-py2.py3-none-any.whl")]

good = {name: uvrun.wheel_sha256(wheel) for name, _, wheel in PINS}
changed = dict(good)
changed["holidays"] = uvrun.with_first_digit_changed(good["holidays"])
print("digits changed:", sum(a != b for a, b in zip(good["holidays"], changed["holidays"])))

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    home = root / "home"
    home.mkdir()
    outcomes = {}
    for label, hashes in (("hashes as shipped", good), ("one digit changed", changed)):
        reqs = root / f"{label.replace(' ', '-')}.txt"
        reqs.write_text(uvrun.hashed_requirements(PINS, hashes), encoding="utf-8")
        outcomes[label] = uvrun.uv_install_hashed(home, reqs, root / f"target-{label.replace(' ', '-')}")

for label, (code, _, _) in outcomes.items():
    print(f"exit code, {label}: {code}")
ok_code, _, ok_installed = outcomes["hashes as shipped"]
bad_code, bad_text, bad_installed = outcomes["one digit changed"]
mismatch = [line.strip() for line in bad_text.splitlines() if "Hash mismatch" in line]
print("hash mismatch lines, one digit changed:", len(mismatch))
print("error, one digit changed:", mismatch[0])
print("installed, one digit changed:", "yes" if bad_installed else "no")
assert ok_code == 0 and ok_installed
assert bad_code == 1 and mismatch and not bad_installed
