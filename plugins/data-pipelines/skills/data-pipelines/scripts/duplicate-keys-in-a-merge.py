"""Build the season with a merge whose source keeps every change row of a touched key, and count its two kinds of damage:
keys with two or more rows, and keys with one row that is the wrong one. Then write small batches into a small table, to
show which keys the two strategies leave with two rows."""
from lib import runtime

work = runtime.apply(runtime.scratch("duplicate-keys-in-a-merge"))

from lib import incremental as inc  # noqa: E402

FAULT = "05-build-only-what-changed/faults/merge-without-dedupe"  # the source keeps every change row of a touched key
season = inc.season_duplicates(runtime.scratch("season"), FAULT)   # a build that failed would stop the example here
print("keys with two or more change rows:", f"{season['changed_twice']:,}")
print("rows in readings:", f"{season['rows']:,}")
print("keys in readings:", f"{season['keys']:,}")
print("keys with two or more rows:", season["repeated"])
# Which source row a merge keeps isn't fixed, so the exact count changes from run to run. A floor holds on every run.
assert season["wrong"] > 100
print("keys with one row, and the wrong one:", "more than 100")
assert season["hidden"] > season["wrong"] / 2   # most of those mark a live reading as deleted
assert season["grew"] == 0            # no key that had one row gained a second
assert season["most_in_a_file"] == 1  # one change file never has two rows for a key

ONE, TWO = [(1, 10)], [(1, 10), (1, 20)]   # one row for key 1, and two rows for key 1
for label, table, batch in (("new key, two rows in the batch", [], TWO),
                            ("one row in the table, two in the batch", ONE, TWO),
                            ("two rows in the table, one in the batch", TWO, ONE)):
    for strategy in ("merge", "delete+insert"):
        print(f"{label}, {strategy}:", inc.small_write(strategy, table, batch))
