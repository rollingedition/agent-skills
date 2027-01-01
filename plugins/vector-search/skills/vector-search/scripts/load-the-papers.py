"""Load the table of papers and their vectors, and size them up. The prose's point rests on the last two lines: what one
vector takes in memory, and what all of them take."""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import store

CC_BY = "http://creativecommons.org/licenses/by/4.0/"            # arXiv stores each licence as a URL
CC0 = "http://creativecommons.org/publicdomain/zero/1.0/"

papers = store.load_papers()
vectors = store.load_vectors()

first = papers.iloc[0]
print("row 0:", first.id, f"[{first.group}]", first.title)
print("papers:", f"{len(papers):,}")
print("groups:", papers.group.nunique())
print("withdrawn:", int(papers.withdrawn.sum()))
print("cc_by_4_0:", f"{int((papers.license == CC_BY).sum()):,}")
print("cc0:", int((papers.license == CC0).sum()))
print("bytes_per_vector:", f"{vectors.itemsize * vectors.shape[1]:,}")          # 4 bytes a number, 384 numbers a vector
print("megabytes_in_all:", f"{vectors.nbytes / 1e6:.1f}")          # a megabyte here is 10^6 bytes
