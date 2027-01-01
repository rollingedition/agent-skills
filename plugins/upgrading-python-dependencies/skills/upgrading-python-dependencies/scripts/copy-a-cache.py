"""Copy a cache with copy.copy, add an item to the copy, and look at the original, on cachetools 7.3.3 and 8.0.0. The
interface diff lists Cache.__copy__ as absent from 8.0.0, and no caller types that name: copy.copy looks it up."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs

COPY_IT = """
import copy
from cachetools import LRUCache

original = LRUCache(maxsize=4)
original["Berlin"] = "read"
duplicate = copy.copy(original)     # calls __copy__ where a class has one, and copies the attributes where it hasn't
duplicate["Mumbai"] = "read"
print(len(original), original.currsize)   # currsize is the cache's own count of what it holds
"""

with tempfile.TemporaryDirectory() as root:
    for name in ("old", "o-cache"):                         # the old pins, then the same with cachetools 8.0.0 alone
        version = envs.PINS[name]["cachetools"]
        python = envs.build_env(name, envs.PINS[name], Path(root))
        run = envs.run_with_flags(python, [], ["-c", COPY_IT])
        assert run.returncode == 0 and not run.stderr       # the copy works on both releases, without a warning
        items, counted = run.stdout.split()
        print(f"items in the original, cachetools {version}: {items}")
        print(f"items that the original counts, cachetools {version}: {counted}")
