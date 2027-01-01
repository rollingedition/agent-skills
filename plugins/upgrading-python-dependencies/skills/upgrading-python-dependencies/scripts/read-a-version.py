"""Take the planner's pins apart: which number moved in each upgrade, how versions sort, and what a specifier allows.

The lines to read first are the five moves: the phone library's is the only patch.
"""
import lib  # first: fixes the threads and seeds
from lib import envs
from packaging.specifiers import SpecifierSet
from packaging.version import Version

PARTS = ["major", "minor", "patch"]
old, new = envs.PINS["old"], envs.PINS["new"]

for name in sorted(old.keys() & new.keys()):  # six and tzdata are in one set only, so neither has a move
    before, after = Version(old[name]), Version(new[name])
    # major, minor and micro read a missing part as 0, so 0.109 is compared as 0.109.0
    pairs = zip(PARTS, (before.major, before.minor, before.micro), (after.major, after.minor, after.micro))
    moved = next(part for part, was, now in pairs if was != now)
    print(f"{name} {before} to {after}: {moved}")

print("as text, in order:", " < ".join(sorted(["9.9.0", "9.10.0"])))
print("as versions, in order:", " < ".join(sorted(["9.9.0", "9.10.0"], key=Version)))

constructed = ["2.9.0.post1", "2.9.0", "2.9.0rc1", "2.9.0.dev1", "2.9.0.post0"]
print("constructed, in order:", " < ".join(sorted(constructed, key=Version)))

for rule, version in [("~=9.0.45", "9.0.46"), ("~=9.0.45", "9.1.0"), ("~=2.9", "2.10"), ("~=2.9", "3.0.0"),
                      ("==9.0.45", "9.0.46")]:
    allowed = SpecifierSet(rule).contains(version)
    print(f"{rule} and {version}: {'allowed' if allowed else 'not allowed'}")
