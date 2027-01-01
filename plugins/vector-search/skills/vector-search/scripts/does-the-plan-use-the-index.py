"""The plan that PostgreSQL 16 picks for six queries over the same 30,000 papers, which have an HNSW index on their vectors and
an ordinary index on their field. A plan is printed as its node names, from the top down. The planner's estimates of rows and
of cost are printed for the filter on math."""
import lib                                              # fixes threads and seeds before any numerical library loads

from lib import postgres as pg
from lib import store

vectors = store.load_vectors()[:pg.ROWS]
sample = [pg.vector_text(query) for query in pg.title_queries(50)[0]]
text = sample[0]
NEAREST = "SELECT row_id FROM papers ORDER BY emb <#> %s::vector LIMIT 10"
NO_LIMIT = "SELECT row_id FROM papers ORDER BY emb <#> %s::vector"
TIE_BREAK = "SELECT row_id FROM papers ORDER BY emb <#> %s::vector, row_id LIMIT 10"
# the index supplies ten papers to the inner query, and the outer one puts those ten in a fixed order
STABLE = ("SELECT row_id FROM (SELECT row_id, emb <#> %s::vector AS distance FROM papers ORDER BY distance LIMIT 10) "
          "AS nearest ORDER BY distance + 0, row_id")
FIELD = 'SELECT row_id FROM papers WHERE "group" = %s ORDER BY emb <#> %s::vector LIMIT 10'

with pg.server() as conn:
    pg.load_rows(conn, vectors, range(pg.ROWS))
    pg.build_hnsw(conn)
    cur = conn.cursor()
    cur.execute('CREATE INDEX papers_group ON papers ("group")')
    guess = pg.estimated_rows(conn, FIELD, ("math", text))     # no ANALYZE yet, so the planner has only a default
    cur.execute("ANALYZE papers")
    estimate = pg.estimated_rows(conn, FIELD, ("math", text))
    plans = {"nearest_ten": pg.plan_nodes(conn, NEAREST, (text,)), "no_limit": pg.plan_nodes(conn, NO_LIMIT, (text,)),
             "tie_break": pg.plan_nodes(conn, TIE_BREAK, (text,)), "stable": pg.plan_nodes(conn, STABLE, (text,)),
             "math": pg.plan_nodes(conn, FIELD, ("math", text)), "econ": pg.plan_nodes(conn, FIELD, ("econ", text))}
    walks = [sum("Index Scan" in pg.plan_nodes(conn, sql, (t,)) for t in sample) for sql in (NEAREST, TIE_BREAK, STABLE)]
    by_index = pg.estimated_cost(conn, FIELD, ("math", text))
    cur.execute("SET enable_indexscan = off")                  # the exact plan for math, priced for comparison
    by_sort = pg.estimated_cost(conn, FIELD, ("math", text))
    cur.execute("""SELECT count(*) FILTER (WHERE "group" = 'math'), count(*) FILTER (WHERE "group" = 'econ') FROM papers""")
    math_papers, econ_papers = cur.fetchone()

for label, names in plans.items():
    print(f"{label}_plan: {', '.join(names)}")
for label, count in zip(("nearest_ten", "tie_break", "stable"), walks):
    print(f"{label}_walks_of_50: {count:,}")
print(f"math_rows_guessed_before_analyze: {guess}")
print(f"math_rows_estimated_after_analyze: {estimate}")
print(f"math_papers: {math_papers:,}")
print(f"econ_papers: {econ_papers}")
print(f"math_cost_of_sorting_over_walking: {by_sort / by_index:.0f}")
pg.draw_plans([("nearest ten, all papers", plans["nearest_ten"]), (f"economics, {econ_papers} papers", plans["econ"])])
