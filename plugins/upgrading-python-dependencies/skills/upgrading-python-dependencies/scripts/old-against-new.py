"""Read the same strings on the old pins and on the new, and list where the two disagree. A disagreement isn't a fault
until someone reads it: of the day's minutes, all but one are misreads by the old pins, and that one is midnight."""
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import lib  # first: fixes the threads and seeds
from lib import compare, envs
from lib.typed_reads import MINUTES, TYPED, generated_dates, read_in

GENERATED = generated_dates()                       # 5,000 fourteen-digit strings, seconds included
MIDNIGHTS = [(datetime(2027, 1, 1) + timedelta(days=day)).strftime("%Y%m%d%H%M%S") for day in range(365)]

with tempfile.TemporaryDirectory() as root:
    root = Path(root)
    pythons = [envs.build_env(name, envs.PINS[name], root) for name in ("old", "new")]
    for python in pythons:
        envs.lend_runtime(python, ["hypothesis"])   # the reader module imports Hypothesis for its search

    def both(mode, texts):
        """What the old pins and the new pins make of each text, as two dictionaries."""
        return [dict(read_in(python, mode, texts, root / "texts.txt")) for python in pythons]

    old, new = both("strings", MINUTES)             # isoparse, the planner's reader
    old_midnights, new_midnights = both("strings", MIDNIGHTS)
    old_made, new_made = both("strings", GENERATED)
    old_parse, new_parse = both("parse", GENERATED)  # parse, dateutil's general reader

differing = compare.disagree(old.get, new.get, MINUTES)
assert all(b == "rejected" for _, _, b in differing)                 # never two different times for one string
left = [(text, a) for text, a, _ in differing if a == TYPED[text]]   # what the rule about misreads doesn't explain
print("minutes in the day:", len(MINUTES))
print("isoparse, disagreements on the day's minutes:", len(differing))
print("of those, misread by the old pins:", len(differing) - len(left))
print("of those, read as typed by the old pins:", len(left))

for text, value in left:
    print(f"left to read: {text}, old pins {value.replace('T', ' ')}, new pins rejected")
assert set(new_midnights.values()) == {"rejected"}
right = sum(value == f"{text[:4]}-{text[4:6]}-{text[6:8]}T00:00:00" for text, value in old_midnights.items())
print("midnights of 2027, read as typed by the old pins:", right)

print("generated strings:", len(GENERATED))
print("isoparse, disagreements on the generated strings:", len(compare.disagree(old_made.get, new_made.get, GENERATED)))
print("parse, disagreements on the generated strings:", len(compare.disagree(old_parse.get, new_parse.get, GENERATED)))
