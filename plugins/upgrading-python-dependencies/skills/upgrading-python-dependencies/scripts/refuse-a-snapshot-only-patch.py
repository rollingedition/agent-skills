"""Three patches for Hafen's line. Each is compared with the stored plan as the patch leaves it, and then goes through
the checks, on both sets of pins."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, planlines
from lib import patchcheck as pc

with tempfile.TemporaryDirectory() as folder:
    pythons = {pins: envs.build_env(pins, envs.PINS[pins], Path(folder)) for pins in ("old", "new", "rollout")}
    judges = {pins: pythons[pins] for pins in ("old", "new")}
    print(f"no patch, refused because: {'; '.join(pc.check({}, judges))}")
    for name in ("patch-1", "patch-2", "patch-3"):
        patch = pc.read_patch(name)
        with pc.trial(patch) as copy:
            plans = {pins: pc.plan(python, copy) for pins, python in pythons.items()}
            tests = all(pc.passes(python, copy, "test_planner.py") for python in judges.values())
        stored = patch.get("data/patches/stored-plan.txt", pc.STORED.read_text(encoding="utf-8")).splitlines()
        print(f"{name} changes: {', '.join(patch)}")
        print(f"{name}, the planner's tests: {'pass' if tests else 'fail'}")
        print(f"{name}, lines that differ from its stored plan on the new pins: {len(planlines.changed(stored, plans['new']))}")
        print(f"{name}, refused because: {'; '.join(pc.check(patch, judges)) or 'nothing, so read the diff'}")
        if name == "patch-1":
            print(f"{name}, lines it moves on the old pins: {', '.join(pc.names(planlines.changed(pc.STORED_LINES, plans['old'])))}")
            switch = pc.names(planlines.changed(plans["old"], plans["rollout"]))
            print(f"{name}, lines that Germany's step still changes: {', '.join(switch)}")
