---
title: "Vector Search"
chapter: "Put the index in PostgreSQL"
chapter_id: index-in-postgres
book: vector-search
edition: 2027.01.1
verified: 2027-01-01
edition_code: BVYM-T5AD
canonical: https://rollingedition.com/vector-search/index-in-postgres
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Put the index in PostgreSQL,” chapter 9 of Vector Search, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/index-in-postgres. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Put the index in PostgreSQL

By the end of this chapter you can keep vectors in the database that holds the papers, tell an exact answer from an approximate one there, fill a page that a filter empties, and delete a paper and its vector at once.

One of the 30,000 papers that this chapter searches is ABDS: Classifying Protocol Divergence Causes via AS-Boundary Correlation. It has been withdrawn, and the university's database says so. A security engineer reads it anyway. It is number 6 in the true ten for the title VPID: An Integrated Framework for Vulnerability Prioritization and Intrusion Detection in Enterprise Networks, and it reaches the page because the [finder of chapter 1](#the-collection) searches its own copy of the vectors, in a Python process that never reads the database's flag.

Two copies drift apart. This chapter keeps one: the vectors move into PostgreSQL, where the pgvector extension stores each one in the same row as the paper's title and field. Delete the row, and the paper and its vector go together.

The move has a price. Your code used to say which index a search went through, and when a filter was applied. PostgreSQL now settles both for each query, by a rule that never looks at recall. The same few lines of SQL can be exact on one server and approximate on another. So before you trust the database with the finder, you need four things from it: an exact answer to measure against, a way to see which kind of answer you got, a filter that doesn't lose papers, and a delete that leaves nothing behind.

Every recall here is for title queries. The chapter loads only the first 30,000 papers, so that each example can start a server and build its own index in seconds, and its figures don't compare with those of earlier chapters.

## Get an exact answer that stays exact {#exact-first}

Every recall in this book needs a [true ten](#ground-truth) to be measured against. With the papers in a database, the natural place to compute it is a query, and the query looks simple: sort by score, break ties by row, keep ten.

pgvector writes the score as `<#>`, which is the inner product with its sign changed. PostgreSQL's indexes can return rows only from the lowest value up, and the changed sign puts the highest score first ([pgvector's README](https://github.com/pgvector/pgvector/blob/v0.8.5/README.md)). The query is then this, with the numbers of the vector left out:

```sql
SELECT row_id FROM papers
ORDER BY emb <#> '[...]', row_id
LIMIT 10;
```

Whether that is exact depends on what PostgreSQL does with an index on the vectors. Take three papers. Row 4 scores 9, and rows 9 and 12 both score 7. The true order is 4, 9, 12. The index returns papers by score alone, and an approximate index can miss one: say it returns 4 and 12, and never reaches 9. Sorting by row afterwards can't help. A sort puts in order what it was given, and row 9 was never given to it.

PostgreSQL 16 never gets into that position. It uses an index for sorting only if the index supplies the whole order, and a vector index holds no order for `row_id`. The tie-break rules the index out, so the query reads every paper. PostgreSQL 17 [dropped that condition](https://github.com/postgres/postgres/blob/REL_17_0/src/backend/optimizer/path/indxpath.c#L922-L934). It can take the order by score from the index, and then sort only the papers that tie. The example runs 18.4, which keeps the change. There the plan for this query is Limit, Incremental Sort, Index Scan: the index is walked, and only the ties are sorted.

Example `exact-in-sql` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · pg8000 1.31.8 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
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
```

Output:

```text
title_queries: 100
postgresql_16: 16.14
pgvector_16: 0.8.5
plan_on_16: Limit, Sort, Seq Scan
wrong_lists_on_16: 0
wrong_lists_scans_off_on_16: 0
postgresql_18: 18.4
pgvector_18: 0.8.5
plan_on_18: Limit, Incremental Sort, Index Scan
wrong_lists_on_18: more than 5
wrong_lists_scans_off_on_18: 0
```

An upgrade therefore turns this query from exact to approximate, with no change to its text. On PostgreSQL 16.14 it gave the true ten for all 100 titles. On 18.4, over the same papers and with the same pgvector, more than 5 of the lists were wrong. Had this been your ground truth, every recall measured since the upgrade would be a comparison of one approximate search with another.

The repair is to say what you mean. Turn index scans off, for this one transaction:

```sql
BEGIN;
SET LOCAL enable_indexscan = off;
SELECT row_id FROM papers
ORDER BY emb <#> '[...]', row_id
LIMIT 10;
COMMIT;
```

Without index scans there is nothing left but to read every paper and sort. `SET LOCAL` lasts until the transaction ends, so the next query on the same connection can use the index again. In this form both versions gave the true ten for every title.

**Working rule:** Run every query that serves as the truth with index scans turned off, in its own transaction. After each upgrade of PostgreSQL or pgvector, compare it with a truth computed outside the database, as this example does with NumPy.

## Read the plan to see which answer you got {#read-the-plan}

An exact ten and an approximate one come back in the same form. What differs is how the database found them, and PostgreSQL shows you that when you put `EXPLAIN` in front of the query.

A **query plan** is the list of steps that a database follows to run a query, such as reading an index or sorting a whole table. Two plans can return the same rows at very different costs. They can also return different rows, when one of them reads an approximate index and the other doesn't.

Five papers show how. To find the nearest two, one plan walks the vector index and stops when it has two. Another reads all five, sorts them and keeps two. The walk can miss a paper, and the sort can't. PostgreSQL's planner compares the two by [an estimate of how long each will take](https://www.postgresql.org/docs/16/sql-explain.html), and runs the cheaper. Recall has no place in the estimate.

Example `does-the-plan-use-the-index` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · pg8000 1.31.8 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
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
```

Output:

```text
nearest_ten_plan: Limit, Index Scan
no_limit_plan: Sort, Seq Scan
tie_break_plan: Limit, Sort, Seq Scan
stable_plan: Sort, Subquery Scan, Limit, Index Scan
math_plan: Limit, Index Scan, Filter
econ_plan: Limit, Sort, Bitmap Heap Scan, Bitmap Index Scan
nearest_ten_walks_of_50: 50
tie_break_walks_of_50: 0
stable_walks_of_50: 50
math_rows_guessed_before_analyze: 150
math_rows_estimated_after_analyze: 6654
math_papers: 6,654
econ_papers: 214
math_cost_of_sorting_over_walking: 11
figure: figures/two-plans.svg
```

Here are the plans for six queries on PostgreSQL 16.14. `Index Scan` walks the vector index. `Seq Scan` reads the whole table. The two `Bitmap` steps look up the matching rows in an ordinary index and fetch them, and `Filter` marks a step that drops the rows failing a condition.

| Query | Plan, from the top down | Answer |
| --- | --- | --- |
| nearest ten | Limit, Index Scan | approximate |
| with a tie-break | Limit, Sort, Seq Scan | exact |
| ten from the index, then sorted | Sort, Subquery Scan, Limit, Index Scan | approximate |
| all papers, no limit | Sort, Seq Scan | exact |
| nearest ten in math | Limit, Index Scan, Filter | approximate |
| nearest ten in economics | Limit, Sort, Bitmap Heap Scan, Bitmap Index Scan | exact |

The second and third rows answer a need that the finder has every day. When two papers score the same, their order on the page should not change between one request and the next. The tie-break gives that on PostgreSQL 16 by giving up the index: of 50 titles, 0 got a plan that walks it. To keep the index and the order, let the index supply ten papers, and sort those ten outside:

```sql
SELECT row_id FROM (
  SELECT row_id, emb <#> '[...]' AS distance
  FROM papers ORDER BY distance LIMIT 10
) AS nearest
ORDER BY distance + 0, row_id;
```

The inner query has no tie-break, so the planner can keep the index for it. On PostgreSQL 16 it did, for 50 of the 50 titles. The `+ 0` changes no value. Without it, PostgreSQL may treat the inner order as already right and sort only the ties, which gives a wrong order once a [filter](#filters-come-back-short) is involved. This form has one limit: if two papers tie for tenth place, the index still settles which of them is in the ten.

So a finder needs two queries: the exact one, with index scans off, to measure against, and this one to serve. A tie-break added to a plain query is neither, since what it does depends on the version.

The last two rows show what an estimate without recall leads to. Figure 9.1 draws the plan for the nearest ten beside the one for economics.

*Figure 9.1. The plans for the nearest ten over all papers and for the economics filter, as node names.*

![Two plan trees: the nearest ten over all papers walks the vector index in one Index Scan, and economics reads the field's index and then sorts the papers that match](https://rollingedition.ai/books/vector-search/2027.01.1/figures/two-plans.svg)

Economics has only 214 papers here. Reading and sorting them is cheap, so the planner does that, and the answer is exact. [Chapter 5's rule](#a-routing-rule) also scans a filter this small, but only after recall has been measured both ways. The planner gets there by cost alone, and for math the same arithmetic goes the other way. Sorting 6,654 papers is estimated at about 11 times the cost of walking the index, so math gets the walk. The next section shows what that saving loses.

The estimate also depends on how many papers a filter keeps, and after a load the planner has only a default guess until `ANALYZE` samples the table. Before `ANALYZE` ran, the guess for math was 150 papers. Run `ANALYZE` at the end of every load.

So run `EXPLAIN` on each kind of query that the finder sends, with its limit and its filter, before you release it and after every upgrade. If the vector index is anywhere in the plan, the answer is approximate and needs a recall. If it isn't, the answer is exact, and the thing to watch is its cost as the table grows.

## Fill the page that a filter empties {#filters-come-back-short}

A robotics researcher wants the mathematics behind a method. They type a title from their own field and ask for papers in math only. This is chapter 5's [question from outside the filter](#related-questions), and the plan for math says what will happen to it: the index hands over its nearest papers, and `Filter` drops those that aren't in math.

The index hands over 40 papers by default, the search width that pgvector calls `hnsw.ef_search`. Math is about a fifth of the papers, so if the filter had nothing to do with the question, the 40 would hold nearly a page of math papers. But it has everything to do with it. For a title from math, 30.9 of the true 40 nearest papers are in math on average. For a title from outside, 1.6 are. For 110 of the 157 outside titles there are none, and a search that stops at 40 has nothing to put on the page.

An **iterative scan** is a way to search a vector index that goes back for more candidates when a filter or deleted rows leave too few results. It stops when it has enough, or at a limit on the rows visited or memory used. pgvector has two kinds, and leaves both off by default in 0.8.5.

The kinds differ in what they do with a paper that turns up late. Suppose that the page needs two math papers. The first batch from the index has one, with a score of 7. The scan goes back, and the next batch has one that scores 8, which the walk had not reached before. `strict_order` promises papers from nearest to farthest. It has already returned the 7, so it [drops the 8](https://github.com/pgvector/pgvector/blob/v0.8.5/src/hnswscan.c#L313-L319) and looks further. `relaxed_order` returns 7 and then 8: the right papers in the wrong order. The [outer sort](#read-the-plan) puts that right, and neither paper is lost:

```sql
BEGIN;
SET LOCAL hnsw.iterative_scan = relaxed_order;
SELECT row_id FROM (
  SELECT row_id, emb <#> '[...]' AS distance
  FROM papers WHERE "group" = 'math'
  ORDER BY distance LIMIT 10
) AS nearest
ORDER BY distance + 0, row_id;
COMMIT;
```

The mode is a setting of the session, not part of the query. `SET LOCAL` matters for that reason: with a plain `SET` on a pooled connection, one reader's mode would carry over to the next reader's search.

Example `filtered-in-sql` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · pg8000 1.31.8 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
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
```

Output:

```text
inside_titles: 43
outside_titles: 157
inside_math_in_nearest_40: 30.9
outside_math_in_nearest_40: 1.6
outside_titles_with_none_in_40: 110
off_inside: at least 0.85
off_outside: below 0.2
off_short_lists: some
strict_inside: at least 0.9
strict_outside: at least 0.8
strict_short_lists: none
relaxed_inside: at least 0.9
relaxed_outside: at least 0.9
relaxed_short_lists: none
partial_inside: at least 0.9
partial_outside: at least 0.9
partial_short_lists: none
partial_wider_inside: at least 0.98
partial_wider_outside: at least 0.98
partial_wider_short_lists: none
```

Every build of an HNSW index in PostgreSQL comes out [a little different](#build-with-threads), and its recall with it. So this chapter gives each recall as a bar that the search reached or didn't.

| Search | Titles from math | Titles from outside | Short lists |
| --- | --- | --- | --- |
| no iterative scan | at least 0.85 | below 0.2 | some |
| strict order | at least 0.9 | at least 0.8 | none |
| relaxed order | at least 0.9 | at least 0.9 | none |
| index on math alone | at least 0.9 | at least 0.9 | none |
| the same, width 100 | at least 0.98 | at least 0.98 | none |

Relaxed order wins back most of what the outside titles lost. It doesn't win back all of it, and a full page won't tell you so: every list in that row holds ten papers, and some of the ten are the wrong ones. The scan's own limits can't help with that. `hnsw.max_scan_tuples` stops it after about 20,000 rows, and `hnsw.scan_mem_multiplier` caps its memory. Raising them helps a list that is still short. Once ten papers have passed, the scan has already stopped.

What helps is an index in which every paper passes. A **partial index** is a database index that covers only the rows of a table that meet a fixed condition. It is smaller than a full index, and a search through it meets no row that fails the condition. This one covers math:

```sql
CREATE INDEX math_emb_hnsw ON papers
USING hnsw (emb vector_ip_ops)
WHERE ("group" = 'math');
```

The walk now stays among math papers, whoever is asking. With no iterative scan and a width of 100, titles from outside reach the same high bar as titles from math. The cost is one more index to build and store for each value, so it suits a filter with few values, such as the field. For a filter with many, pgvector's README suggests [partitioning the table](https://github.com/pgvector/pgvector/blob/v0.8.5/README.md#filtering). There is also a trap in how the query is sent. PostgreSQL matches a partial index [when it plans the query](https://www.postgresql.org/docs/16/indexes-partial.html), so a prepared statement that is planned with a parameter in place of `'math'` can't use it. Write the value into the query, from a list in your own code, and check the plan.

**Working rule:** For a filter that few papers pass, add the filter to the [exact query](#exact-first), which loses nothing. For the rest, start with relaxed order and the outer sort, and measure titles from inside and outside the filter apart. If the outside ones miss your bar, give that value a partial index, and widen `hnsw.ef_search` until both kinds reach it.

## Withdraw a paper, then clean the index {#deletes-and-vacuum}

Return to the withdrawn paper that the engineer was shown. With one store, one statement takes it out and writes down that it went:

```sql
WITH gone AS (
  DELETE FROM papers WHERE withdrawn RETURNING id
)
INSERT INTO withdrawals SELECT id FROM gone;
```

A single statement is a single transaction, so either both halves happen or neither does. The 32 withdrawn papers among the 30,000 were deleted this way. Each was then searched for with its own vector, the question likeliest to bring it back, and 0 came back.

If you'd rather keep the row and set a flag, the flag is a filter. Every query must carry it, and it can shorten a page as any filter can.

The `DELETE` settles what readers see. It doesn't settle what the index holds. The paper's entry is still in the graph, and the walk still goes through it.

**VACUUM** is the PostgreSQL command that reclaims the space of deleted and replaced rows, in a table and, when there are enough of them, in its indexes. It doesn't hide a deleted row: later queries stop seeing it once the delete commits.

What the dead entries do is take up places. An index hands over four papers for a page that needs three. Two of the four are deleted, so PostgreSQL drops them, and the page has two papers left. No filter is involved. The papers that would have filled the page were fifth and sixth, and nobody asked for them. With 40 places and ten needed, that takes at least 31 dead entries near one question. Scattered withdrawals never do it. A cleared-out subject can.

Example `delete-and-vacuum` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · pg8000 1.31.8 · pyarrow 27.0.0), passing in Edition 2027.01.1:

```python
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
```

Output:

```text
opening_title: VPID: An Integrated Framework for Vulnerability Prioritization and Intrusion Detection in Enterprise Networks
opening_withdrawn: ABDS: Classifying Protocol Divergence Causes via AS-Boundary Correlation
opening_place: 6
withdrawals_recorded: 32
withdrawn_returned_after_delete: 0
vacuum_cleaned_the_index: no
papers_in_second_delete: 1,993
papers_left: 27,975
short_before_vacuum: more than 45 of 60
short_before_vacuum_relaxed: 0
vacuum_cleaned_the_index_again: yes
short_after_vacuum: 0
```

To see it happen, the example deletes the 35 papers nearest to each of 60 titles, 1,993 in all, and searches for those titles again. This is the worst case on purpose, with every deletion where a question will land. Lists came back short for more than 45 of 60 titles, though the table still held 27,975 papers. After a VACUUM, lists came back short for 0 titles.

VACUUM takes the dead entries out of the graph and [repairs the links of their neighbours](https://github.com/pgvector/pgvector/blob/v0.8.5/src/hnswvacuum.c). Relaxed order, which goes back for more, left 0 lists short before the VACUUM, at the cost of a longer walk whenever a search has to go back.

Don't assume that VACUUM has done this for you. PostgreSQL's autovacuum starts on a table when its dead rows pass [50 plus 20 per cent of the table](https://www.postgresql.org/docs/16/routine-vacuuming.html#AUTOVACUUM) by default, which is 6,050 of these 30,000 rows. The second delete removed 1,993 papers, a third of that, and those deletions are what shortened the lists. And even a VACUUM that runs may leave the indexes alone: [when very few rows are dead](https://www.postgresql.org/docs/16/sql-vacuum.html), it skips them. After the 32 withdrawals, it did.

So lower the threshold for a table that has a vector index, for example with `ALTER TABLE papers SET (autovacuum_vacuum_scale_factor = 0.02)`, and run VACUUM yourself after any large delete. Use relaxed order as the default for unfiltered searches too if deletions are frequent. For a large graph, pgvector's README advises [`REINDEX INDEX CONCURRENTLY` first](https://github.com/pgvector/pgvector/blob/v0.8.5/README.md#vacuuming), because the VACUUM is slow without it. No example runs the `ALTER` or the `REINDEX`; both are as those documents describe them.

## Check a file that has no dot product {#one-file-search-too}

A single file might suit a research group that has 30,000 papers and nobody to run a server. SQLite is one, and the sqlite-vec extension adds a table that searches vectors. It offers [L1, L2 and cosine distance](https://github.com/asg017/sqlite-vec/blob/v0.1.9/sqlite-vec.c#L2436-L2450) and no inner product, the case that [chapter 2](#same-measure) warned about: an engine that can't use the measure your truth uses.

The two can disagree only where papers differ in length, since cosine divides a score by the paper's length and L2 charges for it. The collection's vectors are almost equally long, so expect close calls to swap and nothing else.

Example `one-file-search` (Python 3.13.16 · numpy 2.5.5 · pg8000 1.31.8 · pyarrow 27.0.0 · sqlite-vec 0.1.9), passing in Edition 2027.01.1:

```python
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
```

Output:

```text
l2_first_paper_agrees: 100
l2_tens_that_differ: 6
l2_most_papers_swapped: 1
l2_tens_same_as_numpy: 100
cosine_first_paper_agrees: 100
cosine_tens_that_differ: 6
cosine_most_papers_swapped: 1
cosine_tens_same_as_numpy: 100
```

The first paper agreed with the truth for 100 of 100 titles, under L2 and cosine alike. A check that stopped there would call the file exact. The tens as a whole tell more: 6 of them differed from the truth under cosine and 6 under L2, by one paper each. The file isn't skipping papers. NumPy, sorting every paper by the same distances, gave the same ten for all 100 titles. The difference is the measure's doing.

6 lists in 100, each out by one paper, is a price that this group could accept. Vectors that vary more in length would cost more, and there is a repair for them: scale every vector to the same length before you store it, and compute the truth on the scaled vectors too. L2, cosine and the inner product then rank papers alike.

## Run it in service {#postgres-in-service}

One store ends the disagreement that this chapter opened on. What can still change without anyone touching your code is the way a query runs, so most of these records are about that.

1. **Versions, and what an upgrade changes.** Record both, here PostgreSQL 16.14 and pgvector 0.8.5. The next major version, pgvector 1.0.0, turns iterative scans on for HNSW, in [strict order](https://github.com/pgvector/pgvector/blob/v1.0.0/src/hnsw.c#L107-L109), which no example here ran. By its source, a filtered query that never set a mode would move from the first row of [the filter table](#filters-come-back-short) to something like the strict row: its pages fill, and each search does more work. It doesn't get relaxed order unless you set it. Queries that keep only papers within some distance can slow down, and the [upgrade notes](https://github.com/pgvector/pgvector/blob/v1.0.0/README.md#10) show how to rewrite them. Run `SHOW hnsw.iterative_scan` before and after, and set the mode in each transaction, so that no default applies.

2. **The other index has a default too.** Before 1.0.0, pgvector's IVFFlat, the [inverted file](#inverted-file) of chapter 3, opened one list for each query unless told otherwise. From 1.0.0 it opens [the square root of the number of lists](https://github.com/pgvector/pgvector/blob/v1.0.0/CHANGELOG.md). Set `ivfflat.probes` yourself, and record it.

3. **The plan of each kind of query.** Keep the node names from `EXPLAIN`, with the limit and the filter. When a plan gains the vector index, measure its recall before you release it. When one loses the index, look for a missing `LIMIT`, a new tie-break, or a load without `ANALYZE`.

4. **Recall for each filter, inside and outside apart.** Keep the mode, the width and the bar beside it. If the outside figure falls, try a partial index before a wider search.

5. **Dead rows and short lists.** Read `n_dead_tup` and `last_autovacuum` for the table in `pg_stat_user_tables`, and count the unfiltered searches that return fewer than ten papers. When that count rises above zero, run VACUUM.

6. **The memory that each build had.** An HNSW build slows down sharply once its graph no longer fits in `maintenance_work_mem`, and pgvector [prints a notice](https://github.com/pgvector/pgvector/blob/v0.8.5/README.md#index-build-time) with the number of rows at which that happened. The builds here had 1 GB. Record the number of papers and the setting, and raise it when the notice appears.

What this chapter decided:

- Vectors live in the same row as the paper, and a withdrawal deletes the row and records it in one statement.
- The truth is computed with index scans turned off. The page is served by the index, with a sort outside it.
- Filtered searches use relaxed order, set for one transaction. A field whose outside questions still lose papers gets its own index.
- An engine without the inner product is judged on its whole ten, never on the first paper alone.
