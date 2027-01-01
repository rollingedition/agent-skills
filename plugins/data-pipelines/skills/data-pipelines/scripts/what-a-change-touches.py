"""Lists the nodes that the keep-flagged edit selects, by comparing the edited project with a manifest of the project as it
ships. Four smaller edits show what the comparison sees and misses: the same eleven nodes, or none."""
from lib import runtime

work = runtime.apply(runtime.scratch("what-a-change-touches"))

from pathlib import Path  # noqa: E402

from lib import change as c  # noqa: E402

state = c.parse(Path(work) / "base")                         # the manifest of the project as it ships; nothing is built

MODEL, YAML = "models/marts/station_days.sql", "models/marts/schema.yml"
CONTRACT = "contract: {enforced: true}"                      # in the YAML, only station_days has one
SMALL_EDITS = [                                              # a name, the file, the text to replace, and the new text
    ("a comment in the model", MODEL, "with grid as (", "-- A comment, and nothing else.\nwith grid as ("),
    ("a tag in the YAML", YAML, CONTRACT, CONTRACT + "\n      tags: ['nightly']"),
    ("a meta entry in the YAML", YAML, CONTRACT, CONTRACT + "\n      meta: {owner: 'dispatch'}"),
    # refill_list reads list_day, so this value would make the list stop at 29 November.
    ("another value for list_day", "dbt_project.yml", "models:\n", "vars: {list_day: '2026-11-29'}\nmodels:\n"),
]
for number, (name, file, old, new) in enumerate(SMALL_EDITS):
    c.edit(Path(work) / f"small-{number}", file, old, new)
    print(f"selected by {name}:", len(c.selected(state, "state:modified+")))

c.switch_project(Path(work) / "keep", c.KEEP_FLAGGED)        # the keep-flagged edit, to station_days only
selected = c.selected(state, "state:modified+")              # the + adds everything downstream of what was modified
print("selected by the keep-flagged edit:", len(selected))
for name in selected:
    print(" ", name.removeprefix("data_pipelines.").removeprefix("marts."))
assert {"data_pipelines.marts.station_days", "data_pipelines.marts.refill_list"} <= set(selected)
assert "data_pipelines.marts.readings" not in selected       # readings is upstream of the edit, so it isn't selected
