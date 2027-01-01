"""Claims about the cause of a changed line, each tested on the planner without a patch: the package moves alone from the
old pins, and goes back alone on the new ones. The last two claims are about a line that two packages change."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs
from lib import patchcheck as pc

SITES = (envs.EXAMPLES / "case" / "sites.csv").read_text(encoding="utf-8")

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    both = root / "both.csv"
    both.write_text(SITES.replace("030 23125 417", "49 030 23125 512"), encoding="utf-8")   # Hafen, Marktplatz's number
    for label, name, package, sites in [
        ("Hafen", "Hafen 2", "tzdata", None),
        ("Hafen", "Hafen 2", "python-dateutil", None),
        ("Marktplatz", "Marktplatz 1", "phonenumbers", None),
        ("two causes", "Hafen 2", "python-dateutil", both),
        ("two causes", "Hafen 2", "phonenumbers", both),
    ]:
        found = pc.cause(name, pc.moves(package, root, sites))
        print(f"{label}, {package}, moved alone it gives the new line: {found['forward']}")
        print(f"{label}, {package}, put back alone it gives the old line: {found['backward']}")
        print(f"{label}, {package}: {found['verdict']}")
