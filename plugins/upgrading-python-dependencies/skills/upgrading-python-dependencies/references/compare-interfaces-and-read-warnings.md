---
title: "Upgrading Python Dependencies"
chapter: "Compare the interfaces, and turn the warnings into errors"
chapter_id: compare-interfaces-and-read-warnings
book: upgrading-python-dependencies
edition: 2027.01.3
verified: 2027-01-01
edition_code: J24W-03XT
canonical: https://rollingedition.com/upgrading-python-dependencies/compare-interfaces-and-read-warnings
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Compare the interfaces, and turn the warnings into errors,” chapter 6 of Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/compare-interfaces-and-read-warnings. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Compare the interfaces, and turn the warnings into errors

On the new pins, `import holiday_check` fails. The helper is a small script beside the planner that counts a region's public holidays in a year, and it stops at its decorator with `TypeError: cache must not be None`. The planner, which gives a lift company's engineers their visits, never imports it. So the plan shows nothing: moved alone, cachetools 8.0.0 [changes no line](#move-one-package-at-a-time), and [the snapshot](#store-the-plan-as-a-snapshot) passes. The next person at the company who needs the helper is the one who finds out.

Two checks could have told us before the upgrade, and this chapter builds both. One compares what each release offers, read from its files, without running either. The other makes a deprecated call fail your tests while it still works. Then we set both beside the checks from the earlier chapters, to see which kinds of change each one misses.

## Diff two interfaces without running them {#diff-two-interfaces}

What did cachetools 8.0.0 take away? The answer is in the release's files, and nothing has to be installed or run to read it. A **public interface** is the set of names in a package, with their signatures, that its maintainers offer for others to use. Anything outside it is internal, and may change without notice. By convention, a name is public when it doesn't start with an underscore, and a signature is the list of parameters that a function takes. An **interface diff** is a list of what was added, removed or changed between the public interfaces of two releases of a package.

Python's `ast` module turns source text into a tree of statements, which is enough to build a small one by hand. This one reads the functions and classes at the top level of each file, the methods of each class, the parameters that can be passed by position, and each class's bases. It also keeps three special methods that callers reach without typing their names, such as `__copy__`, which `copy.copy` looks for.

Example `signatures-by-hand` (Python 3.13.16 · griffelib 2.5.0 · numpy 2.6.0 · packaging 26.4), passing in Edition 2027.01.3:

```python
"""Read each release's public names with ast, without importing it, and diff the two lists by hand: which names were
removed, which were added, and which changed their parameters. The case's cachetools 7.3.3 and 8.0.0, read from their
wheels."""
from lib import checks  # first: fixes threads and seeds

import ast
import tempfile
from pathlib import Path

OLD, NEW = "cachetools-7.3.3-py3-none-any.whl", "cachetools-8.0.0-py3-none-any.whl"
DUNDER = {"__copy__", "__setstate__", "__init__"}   # the dunder methods a caller can reach


def positional(function: ast.FunctionDef) -> tuple:
    """The names of the parameters that a caller can pass by position, in order."""
    return tuple(a.arg for a in [*function.args.posonlyargs, *function.args.args])




def surface(root: Path) -> dict:
    """Public top-level functions and classes, and each class's public methods, by dotted name."""
    names = {}
    for path in sorted((root / "cachetools").rglob("*.py")):
        parts = path.relative_to(root).with_suffix("").parts
        if any(p.startswith("_") and p != "__init__" for p in parts):
            continue
        module = ".".join(p for p in parts if p != "__init__")
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                names[f"{module}.{node.name}"] = ("def", positional(node))
            elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                names[f"{module}.{node.name}"] = ("class", tuple(ast.unparse(b) for b in node.bases))
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and (not item.name.startswith("_") or item.name in DUNDER):
                        names[f"{module}.{node.name}.{item.name}"] = ("method", positional(item))
    return names


with tempfile.TemporaryDirectory() as tmp:
    old = surface(checks.unpack_wheel(OLD, Path(tmp) / "old"))
    new = surface(checks.unpack_wheel(NEW, Path(tmp) / "new"))

removed = sorted(set(old) - set(new))
added = sorted(set(new) - set(old))
changed = sorted(k for k in set(old) & set(new) if old[k] != new[k])
print("public names, cachetools 7.3.3:", len(old))
print("public names, cachetools 8.0.0:", len(new))
for label, names in (("removed", removed), ("added", added)):
    print(f"{label}:", len(names))
    for name in names:
        print("  ", name)
print("changed parameters:", len(changed))
# The change that stops the helper isn't in either list: cached takes the same parameters in both releases
assert old["cachetools.cached"] == new["cachetools.cached"]
```

Output:

```text
public names, cachetools 7.3.3: 58
public names, cachetools 8.0.0: 51
removed: 8
   cachetools.Cache.__copy__
   cachetools.FIFOCache.__copy__
   cachetools.LFUCache.__copy__
   cachetools.LFUCache.__setstate__
   cachetools.LRUCache.__copy__
   cachetools.RRCache.__copy__
   cachetools.TLRUCache.__copy__
   cachetools.TTLCache.__copy__
added: 1
   cachetools.CacheInfo
changed parameters: 0
```

cachetools 8.0.0 lacks 8 of the 58 public names that 7.3.3 has, and adds 1. All but one of the missing names are `__copy__`, on the base class and on the caches built from it. The other is `LFUCache.__setstate__`, which `pickle` and `copy.deepcopy` use.

It's tempting to read that list as calls that no longer work, and to search your code for them. The search would find nothing, because nobody types `cache.__copy__()`. The code to look for is `copy.copy` on a cache, or `pickle` and `copy.deepcopy` on an `LFUCache`. And `copy.copy` still works, in its way:

Example `copy-a-cache` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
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
```

Output:

```text
items in the original, cachetools 7.3.3: 1
items that the original counts, cachetools 7.3.3: 1
items in the original, cachetools 8.0.0: 2
items that the original counts, cachetools 8.0.0: 1
```

The code adds a second city to the copy, and never touches the original. On 7.3.3 the original still holds 1 item. On 8.0.0 it holds 2 and counts 1, because the two caches share their items while each keeps its own count. A program that copies a cache to try something out would change the original too, and no error would say so. A removed name is a place to look, not always a call that fails.

8.0.0 didn't take the `__copy__` methods out. [PyPI's dates](https://pypi.org/project/cachetools/#history) explain why it lacks them: 8.0.0 came out on Nov 7, 2026, and the methods first appear five days later, in 7.3.1. The higher number is the older release, so it lacks a repair that the old pin has. 8.0.1, from Nov 17, has it too, so a project that copies its caches should move to that release and skip 8.0.0.

The change that stops the helper isn't in the diff at all. It's in how the helper turns the cache off:

```python
@cached(cache=None)
def holidays_uncached(country: str, subdiv: str, year: int) -> frozenset:
```

`cachetools.cached` takes the same parameters in both releases. What 8.0.0 dropped is one value of one parameter, `None` for `cache`, and a signature says which parameters there are, not which values they accept.

## What an interface diff misses {#what-an-interface-diff-misses}

Bazaar's visit is the changed line that hurts the company: [an engineer is sent on a public holiday](#read-every-changed-line). Would an interface diff of holidays have warned us? For a package of that size we use griffe, which reads a release's files as our code did and compares more: default values, keyword-only parameters, and what kind of object each name is. It calls each change that it reports a breakage.

To run it on a package of your own, install griffe, then put the two releases in two folders:

```bash
uv pip install --no-deps --target old cachetools==7.3.3
uv pip install --no-deps --target new cachetools==8.0.0
```

```python
import griffe

old = griffe.load("cachetools", search_paths=["old"])
new = griffe.load("cachetools", search_paths=["new"])
for breakage in griffe.find_breaking_changes(old, new):
    print(f"{breakage.obj.path}: {breakage.kind.value}")
```

That prints the names that our own diff found missing. The book's example makes the same comparison for eight pairs of releases, and counts the plan's changed lines wherever the planner can run with that package moved alone.

Example `griffe-on-every-pair` (Python 3.13.16 · griffelib 2.5.0 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""griffe's breaking changes for each of the eight pairs of releases the book ships, read from their wheels without
importing any of them. A count is griffe's breakages for one pair, by kind. It counts changes to public names, not
calls that would fail, so a long list can still leave the plan unchanged, and a short one can change it. The planner's
changed lines sit beside the counts for the four pairs the planner can run alone from the old pins."""
from lib import griffepairs  # first: fixes threads and seeds

PAIRS = [  # (old wheel, new wheel, label, the planner's environment for the new release alone or None)
    ("python_dateutil-2.9.0.post0-py2.py3-none-any.whl", "python_dateutil-3.0.0-py2.py3-none-any.whl",
     "dateutil 2.9.0.post0 to 3.0.0", None),
    ("python_dateutil-2.9.0.post0-py2.py3-none-any.whl", "python_dateutil-4.0.0-py3-none-any.whl",
     "dateutil 2.9.0.post0 to 4.0.0", None),
    ("python_dateutil-3.0.0-py2.py3-none-any.whl", "python_dateutil-4.0.0-py3-none-any.whl",
     "dateutil 3.0.0 to 4.0.0", None),
    ("holidays-0.109-py3-none-any.whl", "holidays-0.111-py3-none-any.whl", "holidays 0.109 to 0.111", "h111"),
    ("phonenumbers-9.0.45-py2.py3-none-any.whl", "phonenumbers-9.0.46-py2.py3-none-any.whl",
     "phonenumbers 9.0.45 to 9.0.46", "o-phone"),
    ("sqlglot-30.31.0-py3-none-any.whl", "sqlglot-30.36.0-py3-none-any.whl", "sqlglot 30.31.0 to 30.36.0",
     "o-sqlglot-36"),
    ("cachetools-7.3.3-py3-none-any.whl", "cachetools-8.0.0-py3-none-any.whl", "cachetools 7.3.3 to 8.0.0",
     "o-cache"),
    ("xgboost_cpu-3.4.1-py3-none-manylinux_2_28_x86_64.whl", "xgboost_cpu-3.5.0-py3-none-manylinux_2_28_x86_64.whl",
     "xgboost-cpu 3.4.1 to 3.5.0", None),
]

if __name__ == "__main__":
    found = griffepairs.measure(PAIRS)
    changes = griffepairs.plan_changes(PAIRS)
    griffepairs.show(PAIRS, found, changes)
    griffepairs.draw(PAIRS, found, changes)
```

Output:

```text
A count is griffe's breakages: one for each change it reports, its kind printed under the pair. A public
object removed, a base class removed, a public object pointing at another kind, or a parameter removed,
moved, made required or given another default. Added objects are not counted; a count is not a number of calls.
dateutil 2.9.0.post0 to 3.0.0: 4 breakages
  dateutil 2.9.0.post0 to 3.0.0, Parameter was removed: 1
  dateutil 2.9.0.post0 to 3.0.0, Public object was removed: 3
  dateutil 2.9.0.post0 to 3.0.0, first: dateutil.relativedelta.relativedelta.__ne__: Public object was removed
  dateutil 2.9.0.post0 to 3.0.0, changed lines in the plan: not run (no environment for this move alone)
dateutil 2.9.0.post0 to 4.0.0: 23 breakages
  dateutil 2.9.0.post0 to 4.0.0, Base class was removed: 6
  dateutil 2.9.0.post0 to 4.0.0, Parameter was removed: 1
  dateutil 2.9.0.post0 to 4.0.0, Public object points to a different kind of object: 3
  dateutil 2.9.0.post0 to 4.0.0, Public object was removed: 13
  dateutil 2.9.0.post0 to 4.0.0, first: dateutil.parser._parser.parser: Base class was removed
  dateutil 2.9.0.post0 to 4.0.0, changed lines in the plan: not run (no environment for this move alone)
dateutil 3.0.0 to 4.0.0: 21 breakages
  dateutil 3.0.0 to 4.0.0, Base class was removed: 6
  dateutil 3.0.0 to 4.0.0, Public object points to a different kind of object: 4
  dateutil 3.0.0 to 4.0.0, Public object was removed: 11
  dateutil 3.0.0 to 4.0.0, first: dateutil.parser._parser.parser: Base class was removed
  dateutil 3.0.0 to 4.0.0, changed lines in the plan: not run (no environment for this move alone)
holidays 0.109 to 0.111: 893 breakages
  holidays 0.109 to 0.111, Base class was removed: 6
  holidays 0.109 to 0.111, Public object was removed: 887
  holidays 0.109 to 0.111, first: holidays.ABW: Public object was removed
  holidays 0.109 to 0.111, changed lines in the plan, of 15: 1
phonenumbers 9.0.45 to 9.0.46: 2 breakages
  phonenumbers 9.0.45 to 9.0.46, Public object was removed: 2
  phonenumbers 9.0.45 to 9.0.46, first: phonenumbers.geodata.data27: Public object was removed
  phonenumbers 9.0.45 to 9.0.46, changed lines in the plan, of 15: 2
sqlglot 30.31.0 to 30.36.0: 8 breakages
  sqlglot 30.31.0 to 30.36.0, Parameter was added as required: 2
  sqlglot 30.31.0 to 30.36.0, Parameter was removed: 4
  sqlglot 30.31.0 to 30.36.0, Public object was removed: 2
  sqlglot 30.31.0 to 30.36.0, first: sqlglot.optimizer.optimize_joins.JOIN_ATTRS: Public object was removed
  sqlglot 30.31.0 to 30.36.0, changed lines in the plan, of 15: 1
cachetools 7.3.3 to 8.0.0: 8 breakages
  cachetools 7.3.3 to 8.0.0, Public object was removed: 8
  cachetools 7.3.3 to 8.0.0, first: cachetools.Cache.__copy__: Public object was removed
  cachetools 7.3.3 to 8.0.0, changed lines in the plan, of 15: 0
xgboost-cpu 3.4.1 to 3.5.0: 34 breakages
  xgboost-cpu 3.4.1 to 3.5.0, Base class was removed: 3
  xgboost-cpu 3.4.1 to 3.5.0, Parameter default was changed: 1
  xgboost-cpu 3.4.1 to 3.5.0, Parameter is now required: 2
  xgboost-cpu 3.4.1 to 3.5.0, Parameter was added as required: 5
  xgboost-cpu 3.4.1 to 3.5.0, Parameter was removed: 11
  xgboost-cpu 3.4.1 to 3.5.0, Positional parameter was moved: 1
  xgboost-cpu 3.4.1 to 3.5.0, Public object was removed: 11
  xgboost-cpu 3.4.1 to 3.5.0, first: xgboost.compat.SKLEARN_INSTALLED: Public object was removed
  xgboost-cpu 3.4.1 to 3.5.0, changed lines in the plan: not run (no environment for this move alone)
figure: figures/griffe-count-against-changed-lines.svg
```

The holidays pair has 893 breakages, far more than any other, and nearly all of them say that a public object was removed. The first is `holidays.ABW`. Before you believe a list like that, try its names in the new release:

Example `removed-names-tried` (Python 3.13.16 · griffelib 2.5.0 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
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
```

Output:

```text
reported as removed: 887
still there when 0.111 runs: 883
gone when 0.111 runs: 4
breakages, as released: 893
breakages, with the imports in plain view: 10
```

Of the 887 objects reported as removed, 883 are still there when 0.111 runs, `holidays.ABW` among them. Only 4 are gone. The rest are on the list because of how 0.111 writes its imports. Its `countries` and `financial` packages keep them under `if TYPE_CHECKING:`, a block that type checkers read and a running program skips, and load each name when a program first uses it. griffe doesn't follow imports in that block. Change the condition to `if True:` in a copy of 0.111, and the whole list shrinks to 10 breakages. "Removed" means that griffe didn't find the name in the source, and a package can move a name out of griffe's sight without taking it from anyone.

So the long list is mostly about how the package is written, and neither the long list nor the short one mentions Mar 22. It couldn't. Four kinds of change are outside what this comparison reads:

- **A value.** The date of a holiday is data inside the package. No name or parameter changes with it.
- **An accepted argument.** `cache=None` stopped working under a signature that stayed the same.
- **A return type.** griffe's [guide](https://github.com/mkdocstrings/griffe/blob/2.5.0/docs/guide/users/checking.md) lists it as not yet supported.
- **A default set outside the signature.** XGBoost 3.5.0 has one, set in its compiled code, and [chapter 7](#prove-the-default-did-it) shows how far it moves a model.

Figure 6.1 shows how little the length of the list says about the plan. It has the four packages that the planner can move alone.

*Figure 6.1. Breakages that griffe reports for four pairs of releases, against the plan's changed lines.*

![The pair with by far the most breakages changed one line of the plan, and the pair with the fewest changed two](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.3/figures/griffe-count-against-changed-lines.svg)

phonenumbers has the shortest list, 2 breakages, and the most changed lines, 2. sqlglot and cachetools have 8 breakages each, and only sqlglot changes a line. The other pairs aren't drawn: holidays 0.109 doesn't accept the newer python-dateutil releases, and the planner doesn't use XGBoost.

**Working rule:** Use an interface diff to find out where to look: search your code for what reaches each name, and try the name in the new release before you call it gone. Don't read a short list, or an empty one, as permission to skip the run.

## Who hears a deprecation warning {#who-hears-a-warning}

The diff has nothing to say about `cache=None`, but cachetools itself did. cachetools 7.3.3, the release that the old pins hold, warns that the form is deprecated each time the helper loads, and 8.0.0 stops accepting it. A **deprecation warning** is a message, raised when code uses a feature that still works, to say that the feature is discouraged and likely to be removed in a later release. So why did nobody at the company see one?

Example `warnings-as-errors` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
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
```

Output:

```text
exit code, cachetools 7.3.3, as a script, default: 0
heard, cachetools 7.3.3, as a script, default: DeprecationWarning: @cachetools.cached(cache=None) is deprecated
exit code, cachetools 7.3.3, as a script, warnings as errors: 1
heard, cachetools 7.3.3, as a script, warnings as errors: DeprecationWarning: @cachetools.cached(cache=None) is deprecated
exit code, cachetools 7.3.3, imported by another module, default: 0
heard, cachetools 7.3.3, imported by another module, default: nothing printed
exit code, cachetools 7.3.3, imported by another module, warnings as errors: 1
heard, cachetools 7.3.3, imported by another module, warnings as errors: DeprecationWarning: @cachetools.cached(cache=None) is deprecated
exit code, cachetools 8.0.0, as a script, default: 1
heard, cachetools 8.0.0, as a script, default: TypeError: cache must not be None
exit code, cachetools 8.0.0, as a script, warnings as errors: 1
heard, cachetools 8.0.0, as a script, warnings as errors: TypeError: cache must not be None
exit code, cachetools 8.0.0, imported by another module, default: 1
heard, cachetools 8.0.0, imported by another module, default: TypeError: cache must not be None
exit code, cachetools 8.0.0, imported by another module, warnings as errors: 1
heard, cachetools 8.0.0, imported by another module, warnings as errors: TypeError: cache must not be None
```

It depends on how the helper starts. Run as a script on 7.3.3, it prints `DeprecationWarning: @cachetools.cached(cache=None) is deprecated`. Imported by another module, it prints nothing, and both runs end with exit code 0. A helper is there to be imported, so the silent case is the usual one.

Python hides the warning on purpose. By default it shows a `DeprecationWarning` only "when triggered directly by code in `__main__`", as [its documentation](https://docs.python.org/3.13/library/warnings.html) puts it, and ignores the rest, so that people who use a program aren't bothered with messages for its developers. A script's own code is `__main__`. The same code, imported, is the module `holiday_check`.

The warning counts as the helper's because cachetools says so. It raises the warning in its own file, and passes a `stacklevel` that attributes it to the line that called for the decorator. That matters in the next section, where we filter by module: a library that leaves `stacklevel` out has its warnings attributed to itself.

On 8.0.0 there's no warning left to miss. The helper stops with the `TypeError` both ways, and the exit code is 1. Not every removal is announced like this one, either. When a library gives no warning, what's left before the upgrade is its release notes and the interface diff, and then a run on the new release.

## Turn warnings into errors in tests {#turn-warnings-into-errors}

To hear the next warning, make it stop the run. In plain Python, the option goes before the script's name:

```bash
python -W error::DeprecationWarning your_script.py
```

With it, the import that was silent on 7.3.3 ends with exit code 1, and the traceback leads to the decorator's line. That's the gain: the failure comes on the old pins, while the call still works and there's time to replace it. On 8.0.0 the option adds nothing.

Tests are the place to keep it, and pytest takes the same option: `python -m pytest -W error::DeprecationWarning`. pytest already lists the warnings that a plain import hides, in a summary under a passing run, but nobody has to read a summary when the run has passed. Turning them into errors has one drawback. The option applies to every module, and sooner or later a dependency will call something deprecated in its own code. Then the whole run is red over a line that you can't edit, and if you drop the option, your own warnings go with it.

So name your own modules. In `pyproject.toml`:

```toml
[tool.pytest.ini_options]
filterwarnings = ["error::DeprecationWarning:holiday_check"]
```

The last part is the module that the warning is attributed to. Here we try that setting and two other places for the same filter, with one test that imports the helper.

Example `filter-by-module` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Make the helper's deprecation warning fail a pytest run and leave other modules' warnings alone: three places for the
filter, on cachetools 7.3.3, then the repaired helper under the same setting on both releases. The test file does
nothing but import the helper and call it once."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, pytests

TEST = "import holiday_check\n\n\ndef test_it_counts():\n    assert holiday_check.holidays_uncached('IN', 'MH', 2027)\n"
SETTING = '[tool.pytest.ini_options]\nfilterwarnings = ["error::DeprecationWarning:holiday_check"]\n'
CALL = 'import warnings\n\nwarnings.filterwarnings("error", category=DeprecationWarning, module="holiday_check")\n'
FLAG = ["-W", "error::DeprecationWarning:holiday_check"]

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    pythons = {envs.PINS[name]["cachetools"]: envs.build_env(name, envs.PINS[name], root) for name in ("old", "o-cache")}
    for python in pythons.values():
        envs.lend_runtime(python, ["pytest"])

    def run(label: str, version: str, files: dict, flags: list, repaired: bool = False) -> None:
        """One pytest run in a fresh copy of the project, which holds FILES as well as the test."""
        project = pytests.copy_examples(root / label.replace(" ", "-"))
        for name, text in {"case/test_helper.py": TEST, **files}.items():
            (project / name).write_text(text, encoding="utf-8")
        helper = project / "case" / "holiday_check.py"
        if repaired:                                # without the decorator and its import, nothing else changed
            text = helper.read_text(encoding="utf-8")
            for line in ("from cachetools import cached\n", "@cached(cache=None)\n"):
                text = text.replace(line, "")
            helper.write_text(text, encoding="utf-8")
        done = pytests.run_pytest(pythons[version], project, ["-q", *flags, "case/test_helper.py"])
        print(f"exit code, {label}: {done.returncode}")

    run("no filter", "7.3.3", {}, [])
    run("call in conftest.py", "7.3.3", {"conftest.py": CALL}, [])
    run("setting in pyproject.toml", "7.3.3", {"pyproject.toml": SETTING}, [])
    run("flag on the command line", "7.3.3", {}, FLAG)
    run("repaired helper with the setting, cachetools 7.3.3", "7.3.3", {"pyproject.toml": SETTING}, [], repaired=True)
    run("repaired helper with the setting, cachetools 8.0.0", "8.0.0", {"pyproject.toml": SETTING}, [], repaired=True)
```

Output:

```text
exit code, no filter: 0
exit code, call in conftest.py: 0
exit code, setting in pyproject.toml: 2
exit code, flag on the command line: 2
exit code, repaired helper with the setting, cachetools 7.3.3: 0
exit code, repaired helper with the setting, cachetools 8.0.0: 0
```

The setting stops the run, with exit code 2, and so does `-W error::DeprecationWarning:holiday_check` on pytest's command line. A call to `warnings.filterwarnings` in `conftest.py` doesn't: the test passes with exit code 0, as if the filter weren't there, because pytest puts its own filters in front when it collects and runs the tests. Whichever place you choose, check it once on a call that you know is deprecated.

Two details matter when you name a module. In pytest's setting the module is a regular expression, matched from the start of the name, so `holiday_check` also covers a module called `holiday_check_two`, and a package's name covers all of its modules. After `-W`, in Python 3.13.16 and in pytest, it's one whole module name, and a pattern or a part of a name matches nothing, without a message. And a file that you run as a script is `__main__`, so a filter on `holiday_check` lets its warning through as a warning.

The repair is short. `cache=None` meant no cache, and a function without the decorator has none, so the decorator goes, and its import with it. The repaired helper passes the same test under the same setting on both releases, with exit code 0 on 7.3.3 and 0 on 8.0.0. It can go in before the upgrade, on the old pins, as a change of its own.

**Working rule:** Make a `DeprecationWarning` an error in your tests for the modules that you own, and import each of those modules in at least one test. Leave a dependency's warnings as warnings, and read them in pytest's summary. Some libraries announce a change with `FutureWarning` instead, which this filter doesn't stop: add a second line for it where you use one.

## Which check catches what {#which-check-catches-what}

The import hid a warning, and the diff had no word for a date. Would the other checks have done better? Here are five of them, on cachetools and holidays from the case, and on the two DuckDB releases that [changed what `MERGE` does](#read-notes-against-behaviour).

Two of the five are rules about version numbers, the kind that [chapter 2](#check-the-usual-advice) tested. A major-release rule holds the next major release, and a patch-merge rule lets only patches through. They never look at what changed, so their cells say *held* or *let through*. The other three look: the interface diff, warnings as errors, and an output check, such as the plan's snapshot. For those, *caught* means that the check saw the change, and *missed* that it ran and didn't. No cell says whether the new result is right.

Example `checks-against-changes` (Python 3.13.16 · griffelib 2.5.0 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Five checks against four changes, a cell for each pair. The two version rules compare numbers alone, so their cells say
held or let through. The other three look at the change: caught, missed, or not run where the book has nothing to run.
No cell says whether the new result is right. The checks are in lib/check_grid.py."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import check_grid

CHANGES = [  # (column, package, old release, new release)
    ("cachetools 7.3.3 to 8.0.0", "cachetools", "7.3.3", "8.0.0"),
    ("holidays 0.109 to 0.111", "holidays", "0.109", "0.111"),
    ("DuckDB 1.5.2 to 2.0.0", "duckdb", "1.5.2", "2.0.0"),
    ("DuckDB 2.0.0 to 2.0.1", "duckdb", "2.0.0", "2.0.1"),
]
CHECKS = ["major-release rule", "patch-merge rule", "interface diff", "warnings as errors", "output check"]

grid, lines = {}, []
with tempfile.TemporaryDirectory() as root:
    sets = check_grid.build_sets(Path(root))
    for column, package, old, new in CHANGES:
        cells, text = check_grid.run_column(column, package, old, new, sets, Path(root))
        grid.update({(check, column): cell for check, cell in cells.items()})
        lines += text

cells = [grid[(check, column)] for check in CHECKS for column, *_ in CHANGES]
print(f"cells in the grid: {len(cells)}")
for state in ("held", "let through", "caught", "missed", "not run"):
    print(f"{state}: {cells.count(state)}")
for line in lines:
    print(line)
for check in CHECKS:
    for column, *_ in CHANGES:
        print(f"{check}, {column}: {grid[(check, column)]}")
```

Output:

```text
cells in the grid: 20
held: 5
let through: 3
caught: 4
missed: 4
not run: 4
release before, cachetools 7.3.3 to 8.0.0: 7.3.3
release after, cachetools 7.3.3 to 8.0.0: 8.0.0
range of the major-release rule, cachetools 7.3.3 to 8.0.0: >=7.3.3,<8
range of the patch-merge rule, cachetools 7.3.3 to 8.0.0: ~=7.3.3
interface diff, changes in the pair, cachetools 7.3.3 to 8.0.0: 8
interface diff, changes naming a call the case makes, cachetools 7.3.3 to 8.0.0: 0
planner on the old pins, warnings as errors, cachetools 7.3.3 to 8.0.0: passed
helper on the old pins, warnings as errors, cachetools 7.3.3 to 8.0.0: DeprecationWarning: @cachetools.cached(cache=None) is deprecated
changed lines in the plan, cachetools 7.3.3 to 8.0.0: 0
release before, holidays 0.109 to 0.111: 0.109
release after, holidays 0.109 to 0.111: 0.111
range of the major-release rule, holidays 0.109 to 0.111: >=0.109,<1
range of the patch-merge rule, holidays 0.109 to 0.111: ~=0.109.0
interface diff, changes in the pair, holidays 0.109 to 0.111: 893
interface diff, changes naming a call the case makes, holidays 0.109 to 0.111: 0
planner on the old pins, warnings as errors, holidays 0.109 to 0.111: passed
helper on the old pins, warnings as errors, holidays 0.109 to 0.111: DeprecationWarning: @cachetools.cached(cache=None) is deprecated
changed lines in the plan, holidays 0.109 to 0.111: 1
release before, DuckDB 1.5.2 to 2.0.0: 1.5.2
release after, DuckDB 1.5.2 to 2.0.0: 2.0.0
range of the major-release rule, DuckDB 1.5.2 to 2.0.0: >=1.5.2,<2
range of the patch-merge rule, DuckDB 1.5.2 to 2.0.0: ~=1.5.2
shapes that differ in DuckDB's recorded MERGE, DuckDB 1.5.2 to 2.0.0: 1
release before, DuckDB 2.0.0 to 2.0.1: 2.0.0
release after, DuckDB 2.0.0 to 2.0.1: 2.0.1
range of the major-release rule, DuckDB 2.0.0 to 2.0.1: >=2.0.0,<3
range of the patch-merge rule, DuckDB 2.0.0 to 2.0.1: ~=2.0.0
shapes that differ in DuckDB's recorded MERGE, DuckDB 2.0.0 to 2.0.1: 1
major-release rule, cachetools 7.3.3 to 8.0.0: held
major-release rule, holidays 0.109 to 0.111: let through
major-release rule, DuckDB 1.5.2 to 2.0.0: held
major-release rule, DuckDB 2.0.0 to 2.0.1: let through
patch-merge rule, cachetools 7.3.3 to 8.0.0: held
patch-merge rule, holidays 0.109 to 0.111: held
patch-merge rule, DuckDB 1.5.2 to 2.0.0: held
patch-merge rule, DuckDB 2.0.0 to 2.0.1: let through
interface diff, cachetools 7.3.3 to 8.0.0: missed
interface diff, holidays 0.109 to 0.111: missed
interface diff, DuckDB 1.5.2 to 2.0.0: not run
interface diff, DuckDB 2.0.0 to 2.0.1: not run
warnings as errors, cachetools 7.3.3 to 8.0.0: caught
warnings as errors, holidays 0.109 to 0.111: missed
warnings as errors, DuckDB 1.5.2 to 2.0.0: not run
warnings as errors, DuckDB 2.0.0 to 2.0.1: not run
output check, cachetools 7.3.3 to 8.0.0: missed
output check, holidays 0.109 to 0.111: caught
output check, DuckDB 1.5.2 to 2.0.0: caught
output check, DuckDB 2.0.0 to 2.0.1: caught
```

| Check | cachetools 7.3.3 to 8.0.0 | holidays 0.109 to 0.111 | `MERGE`, DuckDB 1.5.2 to 2.0.0 | `MERGE`, DuckDB 2.0.0 to 2.0.1 |
| --- | --- | --- | --- | --- |
| Major-release rule | held | let through | held | let through |
| Patch-merge rule | held | held | held | let through |
| Interface diff | missed | missed | not run | not run |
| Warnings as errors, on the old release | caught | missed | not run | not run |
| Output check | missed | caught | caught | caught |

The cachetools and holidays columns are opposites. The warning catches the call that the plan never reaches, and the plan catches the date that no warning mentions. Each cell also depends on what its check was given. The output check here reads the plan alone; run on the helper, it would have met the `TypeError`. The interface diff counts a breakage only when it ends in one of the three names that the planner and the helper call: `cached`, `LRUCache` and `country_holidays`. That's a narrow test, because it can't see a class that a call returns.

`MERGE` is where the rules do worst. When a source repeats an `id`, DuckDB 2.0.0 stops with an error, and the releases on either side of it don't. Both rules hold the release that brings the error. Both let through the one that takes it away, because that one is a patch. The output check catches both moves, since 1 of the recorded `MERGE` results differs each time. We compared recorded results and didn't have DuckDB's files to read or run, so the diff and the warnings are marked "not run". That isn't a pass, and in a table of your own it deserves the same words.

A rule's verdict can also turn on one digit. The patch-merge rule for holidays is `~=0.109.0`, which stops before 0.110. Typed as `~=0.109`, it would accept 0.111, and every later release before 1.0. The major-release rule, `>=0.109,<1`, can't hold any of those.

We recommend the output check on every upgrade, because it compares what people use and doesn't need to know in advance where a change might be. Add warnings as errors on the modules that you own: it's the only one of the five that can speak before the new release is even out. Keep the interface diff for a release that you already have a reason to look into. A version rule can sort the queue, by saying which updates a person opens first, but it can't say that one is fine.

What none of them covers is code that nothing runs. The helper broke outside every test and every plan, and only a run that imports it could have said so.
