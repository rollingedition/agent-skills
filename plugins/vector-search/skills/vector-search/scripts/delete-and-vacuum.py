"""Two sets of papers leave the table. First the withdrawn ones, recorded and deleted in one statement. Then the 35 papers
nearest to each of 60 titles, which is the hardest case for the index: the dead entries lie where the questions go. After
each, the searches run before VACUUM and after it, and VACUUM says whether it cleaned the vector index."""
import lib                                              # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import postgres as pg
from lib import store
from lib.exact import exact_top

queries, own_rows = pg.title_queries(60)
vectors = store.load_vectors()[:pg.ROWS]
papers = store.load_papers().iloc[:pg.ROWS]
withdrawn = np.flatnonzero(papers.withdrawn.to_numpy())
nearest = exact_top(queries, vectors, 35)[0]
query, place = np.argwhere(np.isin(nearest[:, :10], withdrawn))[0]     # the first title with a withdrawn paper in its ten
print(f"opening_title: {papers.title.iloc[own_rows[query]]}")
print(f"opening_withdrawn: {papers.title.iloc[nearest[query, place]]}")
print(f"opening_place: {place + 1}")


def short_lists(conn, mode="off"):
    """How many of the 60 titles get fewer than ten papers, with no filter."""
    return int((pg.search_padded(conn, queries, mode=mode) < 0).any(axis=1).sum())


with pg.server() as conn:
    pg.load_rows(conn, vectors, range(pg.ROWS))
    pg.build_hnsw(conn)
    cur = conn.cursor()
    cur.execute("CREATE TABLE withdrawals (id text PRIMARY KEY, recorded timestamptz NOT NULL DEFAULT now())")
    cur.execute("WITH gone AS (DELETE FROM papers WHERE withdrawn RETURNING id) INSERT INTO withdrawals SELECT id FROM gone")
    print(f"withdrawals_recorded: {cur.rowcount}")
    # each withdrawn paper's own vector is the likeliest to bring it back
    print(f"withdrawn_returned_after_delete: {sum(row in pg.search(conn, vectors[row]) for row in withdrawn)}")
    print(f"vacuum_cleaned_the_index: {'yes' if pg.vacuum(conn) else 'no'}")

    cur.execute("DELETE FROM papers WHERE row_id = ANY(%s)", (np.unique(nearest).tolist(),))
    print(f"papers_in_second_delete: {cur.rowcount:,}")
    cur.execute("SELECT count(*) FROM papers")
    print(f"papers_left: {cur.fetchone()[0]:,}")
    before = short_lists(conn)
    print(f"short_before_vacuum: {'more than 45' if before > 45 else before} of {len(queries)}")
    print(f"short_before_vacuum_relaxed: {short_lists(conn, 'relaxed_order')}")
    print(f"vacuum_cleaned_the_index_again: {'yes' if pg.vacuum(conn) else 'no'}")
    print(f"short_after_vacuum: {short_lists(conn)}")
