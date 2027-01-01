"""One query with a tie-break, on two versions of PostgreSQL. Each server holds the same 30,000 papers and an HNSW index on
their vectors. The query sorts by distance and then by row, as the book's truth does. It runs as it stands, and then with
index scans turned off for the transaction, and each list is compared with NumPy's true ten."""
import lib                                              # fixes threads and seeds before any numerical library loads

from lib import postgres as pg
from lib import store
from lib.exact import exact_top

QUERY = "SELECT row_id FROM papers ORDER BY emb <#> %s::vector, row_id LIMIT 10"

queries, _ = pg.title_queries(100)
vectors = store.load_vectors()[:pg.ROWS]
truth, _ = exact_top(queries, vectors, k=10)           # NumPy's answer over the same 30,000 papers


def wrong_lists(cur, scans_off):
    """How many queries get a list that isn't the true ten in the true order."""
    wrong = 0
    for query, expected in zip(queries, truth):
        cur.execute("BEGIN")
        if scans_off:
            cur.execute("SET LOCAL enable_indexscan = off")     # LOCAL: the setting ends with the transaction
        cur.execute(QUERY, (pg.vector_text(query),))
        wrong += [row for (row,) in cur.fetchall()] != expected.tolist()
        cur.execute("COMMIT")
    return wrong


print(f"title_queries: {len(queries)}")
for version in (16, 18):
    with pg.server(version) as conn:
        pg.load_rows(conn, vectors, range(pg.ROWS))
        pg.build_hnsw(conn)
        cur = conn.cursor()
        cur.execute("SELECT current_setting('server_version'), extversion FROM pg_extension WHERE extname = 'vector'")
        postgresql, pgvector = cur.fetchone()
        plan = pg.plan_nodes(conn, QUERY, (pg.vector_text(queries[0]),))
        as_it_stands, scans_off = wrong_lists(cur, False), wrong_lists(cur, True)
    print(f"postgresql_{version}: {postgresql}")
    print(f"pgvector_{version}: {pgvector}")
    print(f"plan_on_{version}: {', '.join(plan)}")
    # each build of the index gives its own count on 18, so the count is printed against a bar
    print(f"wrong_lists_on_{version}: {'more than 5' if as_it_stands > 5 else as_it_stands}")
    print(f"wrong_lists_scans_off_on_{version}: {scans_off}")
