"""The pack that an agent gets for Hafen's line, written to a folder, and the two times that the company's first wording
could have meant."""
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import lib  # first: fixes threads and seeds
from dateutil import tz
from lib import envs
from lib import patchcheck as pc

booked = datetime(2027, 3, 28, 2, 30, tzinfo=tz.gettz("Europe/Berlin"))
next_time = booked
while not tz.datetime_exists(next_time):
    next_time += timedelta(minutes=1)
print(f"the next time that exists: {next_time:%H:%M}")
print(f"the visit moved forward by the skipped hour: {tz.resolve_imaginary(booked):%H:%M}")

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    pythons = {pins: envs.build_env(pins, envs.PINS[pins], root) for pins in ("old", "new")}
    pack = root / "pack"
    pack.mkdir()
    for name, text in sorted(pc.evidence_pack(pythons, root).items()):
        (pack / name).write_text(text, encoding="utf-8")
        print(f"{name}: {len(text.splitlines())} lines")
    print("files in the pack:", len(sorted(pack.iterdir())))
    print("kilobytes in the pack:", round(sum(path.stat().st_size for path in pack.iterdir()) / 1000))
    print((pack / "tests.txt").read_text(encoding="utf-8"), end="")
    print("causes:", ", ".join(line.split()[-1] for line in (pack / "changed-lines.txt").read_text().splitlines() if "cause:" in line))
