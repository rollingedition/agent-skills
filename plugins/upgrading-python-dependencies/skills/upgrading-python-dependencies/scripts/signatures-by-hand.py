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
