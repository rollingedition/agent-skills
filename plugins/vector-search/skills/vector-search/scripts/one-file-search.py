"""One file: a vec0 table, made by the sqlite-vec extension for SQLite, answers the nearest ten for the same 30,000 papers. It
offers distances and no inner product, which is what the truth uses. So each distance is checked against the truth twice over
100 title queries, on the first paper alone and on the ten as a set. NumPy then sorts every paper by the same distance, which
shows whether a difference comes from the file or from the distance."""
import lib                                              # fixes threads and seeds before any numerical library loads

import sqlite3
import tempfile
from pathlib import Path

import numpy as np
import sqlite_vec

from lib import postgres as pg
from lib import store
from lib.exact import exact_top

queries, _ = pg.title_queries(100)
vectors = store.load_vectors()[:pg.ROWS]
truth, _ = exact_top(queries, vectors, k=10)           # NumPy's dot-product answer over the same papers


def sqlite_answers(metric):
    """The rows of the ten nearest papers for each query, from a vec0 table with this distance metric (l2 or cosine)."""
    with tempfile.TemporaryDirectory() as folder:
        db = sqlite3.connect(Path(folder) / "papers.db")
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.execute(f"CREATE VIRTUAL TABLE papers_vec USING vec0(embedding float[384] distance_metric={metric})")
        db.executemany("INSERT INTO papers_vec(rowid, embedding) VALUES (?, ?)",
                       [(row, sqlite_vec.serialize_float32(vector)) for row, vector in enumerate(vectors)])
        answers = [[row for (row,) in db.execute("SELECT rowid FROM papers_vec WHERE embedding MATCH ? AND k = 10 "
                                                 "ORDER BY distance", (sqlite_vec.serialize_float32(query),))]
                   for query in queries]
        db.close()
    return np.array(answers)


def numpy_answers(metric):
    """The same tens by the same distance, with every paper scored and none skipped."""
    lengths = np.linalg.norm(vectors.astype(np.float64), axis=1)
    score = queries.astype(np.float64) @ vectors.T.astype(np.float64)
    # both start from the inner product: cosine divides it by the paper's length, and L2 takes the squared length from twice it
    return np.argsort(-(score / lengths if metric == "cosine" else 2 * score - lengths ** 2), axis=1)[:, :10]


for metric in ("l2", "cosine"):
    found = sqlite_answers(metric)
    kept = [len(set(ten) & set(true_ten)) for ten, true_ten in zip(found.tolist(), truth.tolist())]
    print(f"{metric}_first_paper_agrees: {(found[:, 0] == truth[:, 0]).sum()}")
    print(f"{metric}_tens_that_differ: {sum(count < 10 for count in kept)}")
    print(f"{metric}_most_papers_swapped: {10 - min(kept)}")
    same = [set(ten) == set(by_numpy) for ten, by_numpy in zip(found.tolist(), numpy_answers(metric).tolist())]
    print(f"{metric}_tens_same_as_numpy: {sum(same)}")
