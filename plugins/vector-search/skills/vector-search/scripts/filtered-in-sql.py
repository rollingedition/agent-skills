"""The nearest ten papers in math, asked five ways of the same 30,000 papers. First, how many of a title's true 40 nearest
papers are in math, for titles from math and from outside it: 40 is what the index hands to the filter by default. Then each
way is scored for the two kinds of title apart. A recall moves from build to build, so it's printed against a bar."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import postgres as pg
from lib import store
from lib.exact import exact_top, returned_scores, score_recall

queries, own_rows = pg.title_queries(200)
vectors = store.load_vectors()[:pg.ROWS]
group = store.load_papers().group.to_numpy()[:pg.ROWS]
inside = group[own_rows] == "math"                      # a title is inside when its own paper is in math
in_math = (group[exact_top(queries, vectors, 40)[0]] == "math").sum(axis=1)       # of the 40 nearest, those that pass
tenth = exact_top(queries, vectors, 10, allowed=np.flatnonzero(group == "math"))[1][:, 9]
print(f"inside_titles: {inside.sum()}")
print(f"outside_titles: {(~inside).sum()}")
print(f"inside_math_in_nearest_40: {in_math[inside].mean():.1f}")
print(f"outside_math_in_nearest_40: {in_math[~inside].mean():.1f}")
print(f"outside_titles_with_none_in_40: {(in_math[~inside] == 0).sum()}")


def report(conn, way, inside_bar, outside_bar, mode, width=40):
    """Ask for every title's ten in math this way, and print how each kind of title does against its bar."""
    rows = pg.search_padded(conn, queries, field="math", mode=mode, width=width)
    recall = score_recall(returned_scores(queries, vectors, rows), tenth, 10)
    for kind, chosen, bar in (("inside", inside, inside_bar), ("outside", ~inside, outside_bar)):
        print(f"{way}_{kind}: {'at least' if recall[chosen].mean() >= bar else 'below'} {bar}")
    print(f"{way}_short_lists: {'none' if (rows >= 0).all() else 'some'}")


with pg.server() as conn:
    pg.load_rows(conn, vectors, range(pg.ROWS))
    pg.build_hnsw(conn)
    conn.cursor().execute("ANALYZE papers")
    report(conn, "off", 0.85, 0.2, "off")
    report(conn, "strict", 0.9, 0.8, "strict_order")
    report(conn, "relaxed", 0.9, 0.9, "relaxed_order")
    # an index over the math papers alone: every paper that it holds passes the filter
    pg.build_hnsw(conn, name="math_emb_hnsw", where="WHERE \"group\" = 'math'")
    report(conn, "partial", 0.9, 0.9, "off")
    report(conn, "partial_wider", 0.98, 0.98, "off", width=100)
