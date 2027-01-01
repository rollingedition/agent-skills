"""Load the 65 change files in order, building after every eighth file, once with delete+insert and once with merge, and
compare the two tables. They agree because the model's source keeps one row for each key before either strategy writes."""
from lib import runtime

work = runtime.apply(runtime.scratch("merge-against-delete-insert"))

from lib import files, incremental as inc  # noqa: E402

MERGE = "05-build-only-what-changed/faults/merge"  # the same model with incremental_strategy='merge', laid on last
ends = [f["end"] for f in files.change_files()]
delete_insert = inc.arrive(runtime.scratch("delete-insert"), ends, every=8)
merged = inc.arrive(runtime.scratch("merge"), ends, every=8, fault=MERGE)
print("rows, delete+insert:", f"{delete_insert[1]:,}")
print("keys, delete+insert:", f"{delete_insert[2]:,}")
print("rows, merge:", f"{merged[1]:,}")
print("keys, merge:", f"{merged[2]:,}")
print("digest, delete+insert:", delete_insert[0])
print("digest, merge:", merged[0])
assert delete_insert[1] == delete_insert[2] and merged[1] == merged[2]   # one row for each key in both tables
assert delete_insert[0] == merged[0]
print("equal digests:", "yes")
