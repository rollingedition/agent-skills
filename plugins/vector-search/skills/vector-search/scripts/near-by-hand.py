"""Nearness as a dot product, worked by hand: three short vectors, then two real papers in the same field. The
prose's point rests on the last two lines: the two papers' cosine, and the middle cosine of one of them with every other
paper."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store


def dot(u, v):
    """The dot product by hand: multiply matching numbers, then add the products up."""
    return sum(x * y for x, y in zip(u, v))


a, b, c = [3, 0, 4], [1, 2, 2], [-4, 1, 3]           # short whole-number vectors, small enough to check on paper
print("a with b:", dot(a, b))                        # 3*1 + 0*2 + 4*2
print("a with c:", dot(a, c))                        # 3*-4 + 0*1 + 4*3: the two products cancel
print("b with c:", dot(b, c))
assert dot(a, b) == np.dot(a, b)                     # NumPy computes the same sum

papers = store.load_papers()
vectors = store.load_vectors()
first = 0
# The next paper in row 0's field: the first match is row 0 itself, so the second is taken.
second = int(np.flatnonzero(papers.group.to_numpy() == papers.group.iloc[first])[1])
for row in (first, second):
    paper = papers.iloc[row]
    print(f"row {row}:", paper.id, f"[{paper.group}]", paper.title)
# Every shipped vector has length 2,000, to within rounding.
print("length of each vector:", int(np.rint(np.linalg.norm(vectors[first]))))
pair = int(vectors[first] @ vectors[second])         # a whole number: the shipped vectors hold whole numbers
print("score of the pair:", pair)
# Dividing by both lengths, 2,000 each, takes the lengths out: what is left is the cosine of the angle between them.
print("cosine of the pair:", f"{pair / (np.linalg.norm(vectors[first]) * np.linalg.norm(vectors[second])):.2f}")
# Row 0 against every other paper: half of the collection scores above the median.
others = np.delete(vectors @ vectors[first], first) / 2000 ** 2
print("median cosine of row 0 with the rest:", f"{np.median(others):.2f}")
