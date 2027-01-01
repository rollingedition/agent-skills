"""Load the 65 change files in a shuffled order, with a build after every fifth file, and compare the table with one
build over the same files. The digests are equal, because each touched key is rebuilt from all of its loaded change rows.
Then build one late file for its own night instead of the newest: some readings go back to older values."""
import random

from lib import runtime

work = runtime.apply(runtime.scratch("rebuild-touched-keys"))

from lib import files, incremental as inc, warehouse as w  # noqa: E402

ends = [f["end"] for f in files.change_files()]              # load order: by end date
order = list(ends)
random.Random(20261231).shuffle(order)                        # the book's seed, so the shuffle is the same every run
print("change files:", len(ends))
# end dates compare as text; a file is late when any file before it in the shuffle ends after it
print("files that arrive after one that ends later:", sum(end < max(order[:i], default="") for i, end in enumerate(order)))
one_work, shuffled_work = runtime.scratch("one-build"), runtime.scratch("shuffled")
one = inc.arrive(one_work, ends, every=len(ends))   # every file, then one build: the reference
shuffled = inc.arrive(shuffled_work, order, every=5)
print("builds, one after every fifth file:", shuffled[3])
print("readings in the shuffled table:", f"{shuffled[1]:,}")
print("digest, shuffled arrival:", shuffled[0])
print("digest, one build:", one[0])
assert shuffled[0] == one[0]
print("equal digests:", "yes")

# As if the file ending 29 November had arrived last: the table forgets that file, and a build finds it as new. The two
# builds differ only in their night, which sets the files that the staging model reads: those that end by it.
con = w.connect()
con.execute("delete from main.applied_files where file_end = ?", [inc.HELD])
con.close()
for label, night in (("built for the file's own night", inc.HELD), ("then for the newest night", inc.END)):
    inc.build(night)
    con = inc.open_against(shuffled_work, one_work)
    inc.compare(con, label)
    con.close()
