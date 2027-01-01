"""Draw the chapter's dependency graph from dbt's manifest, the file dbt writes when it reads the project: each box is a
source table or a model, and each arrow runs from what a node reads to the node that reads it. The printed lines are the
ones the prose says about the figure."""
from lib import runtime

work = runtime.apply(runtime.scratch("draw-the-dependency-graph"))

import json  # noqa: E402

from lib import graph, project, warehouse as w  # noqa: E402
from lib.figures import save  # noqa: E402

w.setup(work, project.make_project(work, 3))
ok, _, error = w.dbt(["parse"])   # reads the project and writes the manifest; no data is loaded
assert ok, error
manifest = json.loads((work / "target" / "manifest.json").read_text())

names = {uid: n["name"] for uid, n in manifest["nodes"].items() if n["resource_type"] == "model"}
names.update({uid: f"{s['source_name']}.{s['name']}" for uid, s in manifest["sources"].items()})
parents = {uid: sorted(p for p in manifest["parent_map"].get(uid, []) if p in names) for uid in names}

depth = {}   # a source sits at 0; a model one step past the deepest node it reads
def level(uid):
    if uid not in depth:
        depth[uid] = 1 + max((level(p) for p in parents[uid]), default=-1)
    return depth[uid]
[level(uid) for uid in names]

print("nodes:", len(names))
print("arrows:", sum(len(p) for p in parents.values()))
for uid in sorted(names, key=names.get):
    if parents[uid]:
        print(f"{names[uid]} reads: {', '.join(sorted(names[p] for p in parents[uid]))}")

save(graph.draw(names, parents, depth), "dependency-graph")
