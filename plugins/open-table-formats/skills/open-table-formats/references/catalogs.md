---
title: "Open Table Formats"
chapter: "Register tables in a catalog and query them from DuckDB"
chapter_id: catalogs
book: open-table-formats
edition: 2027.01.1
verified: 2027-01-01
edition_code: 7Q58-M7BN
canonical: https://rollingedition.com/open-table-formats/catalogs
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Register tables in a catalog and query them from DuckDB,” chapter 8 of Open Table Formats, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/open-table-formats/catalogs. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Register tables in a catalog and query them from DuckDB

In this chapter you register an Iceberg table in a SQL [catalog](#create-catalog-and-table), attach a DuckLake catalog, open a Delta Lake table by its path, and run one DuckDB statement that joins a table from Iceberg with a table from DuckLake. You also learn what each catalog holds, and what happens to a table when its catalog and its data files disagree.

The earlier chapters opened each table by its own route: a catalog object for Iceberg, a file for DuckLake, a folder for Delta Lake. [The first table](#create-catalog-and-table) registered `wiki.pageviews_hourly` in an Iceberg SQL catalog under the name `local`. This chapter explains what that name does, and what each format uses in its place. It also adds a second table, `wiki.domains`. It is a 4-row list of domain codes and the language each one is in. That table lives in the DuckLake catalog, and [the join section](#join-tables-from-two-catalogs) joins it to the Iceberg pageviews.

## What a catalog holds {#what-a-catalog-holds}

Ask where `wiki.pageviews_hourly` lives, and the answer depends on the format. Underneath, every format stores a table as data files plus [metadata](#what-a-table-format-adds). The metadata names the table's current state: its schema, its partition spec and, directly or through manifest files, the data files of its current snapshot or version. Each commit writes new metadata and moves the table to it. The catalog is the registry that maps a table's name to the place where its current metadata is. For Iceberg, a reader that asks the catalog for `wiki.pageviews_hourly` gets a pointer to the metadata, and then reads the data files that the metadata lists.

For Iceberg, the catalog holds pointers, not the rows. The Parquet files stay in the warehouse folder, and the catalog says where to start reading. Names have a second level as well: `wiki` is a namespace, and every Iceberg table name in this book is a namespace and a table name joined by a dot.

Choosing a catalog comes down to two questions: who writes the table, and what reads it. A table that one job writes and one engine reads can live in a file-based catalog and be found by its path. A table that several engines read needs a name each of them can resolve, which is what a [SQL catalog](#register-iceberg-in-sql-catalog) or a service provides. We recommend one catalog for each table, and a record next to the table that names its catalog and its owner. A join across catalogs, as [the join section](#join-tables-from-two-catalogs) shows, works in one session. It does not make the two catalogs one.

The three formats in this book use three different catalogs:

| Format | What names the table | Where the current metadata is |
| --- | --- | --- |
| Iceberg | A SQL catalog object, here named `local` | The catalog's database, which points at the metadata file |
| DuckLake | The catalog file, attached by path | Inside the catalog file |
| Delta Lake | Nothing; the table's folder path | In the table's folder |

Iceberg also has a catalog of another kind, which is a service and not a file. The Iceberg REST catalog is a standard HTTP API through which query engines find Apache Iceberg tables and commit changes to them. Any service can implement it, so one client can work with many catalogs. Its [REST catalog page](https://iceberg.apache.org/rest-catalog-spec/) specifies the API with OpenAPI, and says the protocol uses change-based commits, so the service can resolve conflicts and retry on its side, and that the catalog service writes the root metadata. This chapter runs no REST catalog. Each one needs a running service, and the examples here run offline with no service. The book does not compare the products that implement the protocol.

A catalog can hold more than names. Classifications and retention rules are table metadata too. [*Data Governance as Code*](https://rollingedition.com/data-governance-as-code) covers them, and this book does not teach them.

**Working rule:** Before you write to a table, find out which catalog or path names it, and back up that catalog along with the data folder. Parquet files do not name a table. The catalog does, as [the failure section](#catalog-production-failures) shows.

## Register a table in a SQL catalog {#register-iceberg-in-sql-catalog}

A SQL catalog is an Apache Iceberg catalog that keeps its list of tables, with the location of each one's current metadata file, in a relational database such as SQLite. It needs no separate catalog service. In pyiceberg it is the `SqlCatalog` class. You give it a `uri` for the database and a `warehouse` for the folder where it writes data files and metadata. This book uses a SQLite file for the database and a local folder for the warehouse. The [pyiceberg configuration page](https://py.iceberg.apache.org/configuration/) says the SQL catalog needs a database behind it, and warns that SQLite is not built for concurrency and suits exploratory or development use. These examples are for development, so that limit does not change anything in them. A production catalog needs a database that several writers can use.

The next example opens the same catalog file a second time, with the same name, and reads the table through that second object. It then registers a second name for the table's metadata, and shows what a catalog object with a different name can see.

Example `register-iceberg-table` (Python 3.12.15 · deltalake 1.7.0 · duckdb 2.0.1 · pyarrow 27.0.0 · pyiceberg 0.12.0), passing in Edition 2027.01.1:

```python
"""Register an Iceberg table in a SQL catalog, then reach it through a second catalog object, a stale object and a
second name. The point rests on the 'loaded object' and 'after a reload' lines, and the last line shows what an
object under another catalog name can see."""

from lib.lakehouse import (ICEBERG_ID, NAMESPACE, create_iceberg_table, new_warehouse,
                           open_catalog, read_cut_hour, safe_error, scan_arrow)

with new_warehouse() as wh:
    table = create_iceberg_table(wh)
    for hour in range(3):                                # hours 0, 1 and 2 of the cut, one commit each
        table.append(read_cut_hour(hour))

    # A second object with the same catalog name sees the same tables.
    same = open_catalog(wh)                              # the default name, local, as the first object had
    loaded = same.load_table(ICEBERG_ID)
    print("rows read through the second object:", scan_arrow(loaded).num_rows)

    # A loaded table is a snapshot of the catalog as it was when loaded.
    stale = same.load_table(ICEBERG_ID)
    table.append(read_cut_hour(3))                       # the fourth hour, committed after stale was loaded
    print("rows in the loaded object after another append:", scan_arrow(stale).num_rows)
    print("rows after a reload:", scan_arrow(same.load_table(ICEBERG_ID)).num_rows)

    # Register the same metadata file under a new name: a pointer, not a copy.
    same.create_namespace("archive")
    same.register_table("archive.pageviews_copy", table.metadata_location)
    print("rows in archive copy:", scan_arrow(same.load_table("archive.pageviews_copy")).num_rows)

    # An object with another name does not see the namespace: the SQL catalog keeps tables apart by catalog name.
    try:
        open_catalog(wh, name="other").list_tables(NAMESPACE)
    except Exception as exc:
        print("other name:", safe_error(exc, wh))
```

Output:

```text
rows read through the second object: 1499
rows in the loaded object after another append: 1499
rows after a reload: 1999
rows in archive copy: 1999
other name: NoSuchNamespaceError: Namespace does not exist: wiki
```

The second object reads 1499 rows of `wiki.pageviews_hourly`, the three hours that [chapter 1](#land-three-hours) landed. pyiceberg stores each table under the catalog name you pass to `SqlCatalog`. An object with the same name finds the same tables.

The catalog and the warehouse folder are a pair. The catalog holds the locations of the metadata files, and those locations sit under the folder that the `warehouse` property names. A copy of the catalog file without the warehouse folder, or the folder without the file, gives you pointers to files that are not there. Back up both, and move both together.

Each process opens its own catalog object, and none shares state with another. Two objects in one process stand in for two processes here.

A loaded table keeps the state it had when it was loaded. An object from before the fourth hour's append still reads 1499 rows, where a reload reads 1999. A process that loads a table at its start and reads it at its end reads the state from the start. It has to reload to see the commits made in between.

**Working rule:** Open a SQL catalog file with one name everywhere in your code, and reload a table before you read it when another writer may have committed since you loaded it. Keep SQLite for one writer at a time, and use a database built for concurrent writers before you run several.

### Register a table from its metadata file {#register-from-metadata-file}

`register_table(identifier, metadata_location)` adds a name for an existing metadata file. The [pyiceberg API page](https://py.iceberg.apache.org/api/) gives it as the way to register a table from its metadata, and says that passing `overwrite=True` replaces an entry that already exists. The example registers the table's metadata under `archive.pageviews_copy`, in a namespace it creates first. The archive name reads the same rows as the original table, 1999 of them. Both names point at the same metadata, and the registration writes no data files.

In this book, a registered name is a second name for an Apache Iceberg table, added to a catalog by pointing it at one of the table's metadata files. It doesn't follow changes made through the original name, so the first commit through either name splits the table in two. The two still share the old data files. Treat a second name as a read route, and not as a backup.

Example `registered-names-split` (Python 3.12.15 · deltalake 1.7.0 · duckdb 2.0.1 · pyarrow 27.0.0 · pyiceberg 0.12.0), passing in Edition 2027.01.1:

```python
"""Register a second name for a table's metadata, then commit through each name in turn. The point rests on the
'archive rows after a commit through wiki' line: the registered name keeps the rows it read before that commit."""

from lib.lakehouse import ICEBERG_ID, create_iceberg_table, new_warehouse, open_catalog, parquet_files, read_cut_hour, scan_arrow

ARCHIVE_ID = "archive.pageviews_copy"


def rows_by_name(catalog):
    """Return the row counts that the two names read now, each through a freshly loaded table."""
    wiki = scan_arrow(catalog.load_table(ICEBERG_ID)).num_rows
    archive = scan_arrow(catalog.load_table(ARCHIVE_ID)).num_rows
    return wiki, archive


with new_warehouse() as wh:
    table = create_iceberg_table(wh)
    table.append(read_cut_hour(0))
    table.append(read_cut_hour(1))

    # register_table adds a catalog row that points at the metadata file as it is now.
    catalog = open_catalog(wh)
    catalog.create_namespace("archive")
    catalog.register_table(ARCHIVE_ID, table.metadata_location)
    wiki, archive = rows_by_name(catalog)
    print("wiki rows at registration:", wiki)
    print("archive rows at registration:", archive)

    # The first commit goes through the original name, so only that name's pointer moves.
    table.append(read_cut_hour(2))
    wiki_after, archive_after = rows_by_name(catalog)
    print("wiki rows after a commit through wiki:", wiki_after)
    print("archive rows after a commit through wiki:", archive_after)
    assert wiki_after > wiki
    assert archive_after == archive

    # Two commits go through the registered name, so its count differs from the original's. Each load is fresh,
    # because a loaded table keeps the state it had at load time.
    for hour in (3, 4):
        catalog.load_table(ARCHIVE_ID).append(read_cut_hour(hour))
    wiki_again, archive_again = rows_by_name(catalog)
    print("wiki rows after two commits through archive:", wiki_again)
    print("archive rows after two commits through archive:", archive_again)
    print("data files both names list:", len(set(parquet_files(catalog.load_table(ICEBERG_ID))) & set(parquet_files(catalog.load_table(ARCHIVE_ID)))))
    assert wiki_again == wiki_after
    assert archive_again > archive_after
```

Output:

```text
wiki rows at registration: 999
archive rows at registration: 999
wiki rows after a commit through wiki: 1499
archive rows after a commit through wiki: 999
wiki rows after two commits through archive: 1499
archive rows after two commits through archive: 1999
data files both names list: 2
```

A commit through either name moves only that name's pointer. After a commit through the original, the registered name still reads 999 rows, where the original reads 1499. After two commits through the registered name, it reads 1999 rows, and the original still reads 1499.

The two names still list 2 of the same data files.

**Working rule:** Keep one writer name for each table. Register a metadata file under a second name only for a read you will remove afterwards, and pass `overwrite=True` only when you mean to replace that entry.

## Attach a DuckLake catalog {#attach-ducklake-catalog}

DuckLake's catalog is a database file, and DuckDB attaches it with an `ATTACH` statement that starts with `ducklake:` and gives the file's path. The data path, in DuckLake, is the storage location where a catalog's tables keep their Parquet files, such as a folder. It's given when the catalog is created and is recorded in the catalog, so later connections need only the catalog. The [DuckLake connecting page](https://ducklake.select/docs/stable/duckdb/usage/connecting) describes both steps. The helper `connect_ducklake` loads DuckLake into the DuckDB session with downloads off, and `attach_ducklake` runs the `ATTACH` for a catalog file under a folder.

The next example creates `wiki.domains` in a fresh DuckLake catalog, detaches it, and attaches the file again with no data path. It then lists the tables in the `wiki` schema of the file.

Example `attach-ducklake` (Python 3.12.15 · deltalake 1.7.0 · duckdb 2.0.1 · pyarrow 27.0.0 · pyiceberg 0.12.0), passing in Edition 2027.01.1:

```python
"""Attach a DuckLake catalog file, detach it, and attach it again from the file alone. The point rests on the
'rows after re-attach' line, and the table list shows what the catalog holds, not what the data folder holds."""

from lib.lakehouse import (DUCKLAKE_ALIAS, NAMESPACE, attach_ducklake, connect_ducklake,
                           create_ducklake_domains, new_warehouse, print_rows, sql_rows)

with new_warehouse() as wh:
    con = connect_ducklake(wh.con)
    create_ducklake_domains(con, wh.root)                # inlining is off, so the rows become Parquet files
    print("rows written:", sql_rows(con, f"SELECT count(*) FROM {DUCKLAKE_ALIAS}.{NAMESPACE}.domains")[0][0])

    # Detach, then attach with no DATA_PATH: the catalog file stores the data path.
    con.execute(f"DETACH {DUCKLAKE_ALIAS}")
    attach_ducklake(con, DUCKLAKE_ALIAS, wh.root)
    print("tables in the catalog:")
    print_rows(sql_rows(con, f"""SELECT schema_name, table_name FROM duckdb_tables()
                                 WHERE database_name = '{DUCKLAKE_ALIAS}' AND schema_name = '{NAMESPACE}'"""))
    print("rows after re-attach:", sql_rows(con, f"SELECT count(*) FROM {DUCKLAKE_ALIAS}.{NAMESPACE}.domains")[0][0])
```

Output:

```text
rows written: 4
tables in the catalog:
wiki	domains
rows after re-attach: 4
```

The 4 rows of `wiki.domains` are written, and 4 rows read back after the re-attach. The table list shows one table in the `wiki` schema, `domains`. The second attach needed no data path, because the file already held it. The listing comes from the catalog, not from the data folder. The catalog file holds the list of tables, and the data folder holds the bytes. Losing the first loses the names even when the second is intact, as [the failure section](#catalog-production-failures) shows.

The [same connecting page](https://ducklake.select/docs/stable/duckdb/usage/connecting) says that DuckLake inlines small inserts into the catalog database, with a default limit of 10 rows. The helper this chapter uses sets the inlining limit to 0, so every insert in these examples becomes a Parquet file in the data folder, the setting [chapter 1](#what-a-table-format-adds) explains. Without that setting, a small table lives in the catalog file, and a copy of the data folder would not hold its rows. That is one reason the catalog file needs a backup of its own.

**Working rule:** Back up a DuckLake catalog file with the data folder, and copy the file while no session has it attached. Give the data path when you create a catalog, and attach later with the catalog file alone.

## Find a table by path, with no catalog {#find-delta-by-path}

A Delta Lake table in this book is a folder. It has no catalog, and nothing in this book's setup names it apart from its path. The `deltalake` package opens the folder with `DeltaTable(path)`, and every read goes through that path. The three appends in the next example are versions 0, 1 and 2.

Example `open-delta-by-path` (Python 3.12.15 · deltalake 1.7.0 · duckdb 2.0.1 · pyarrow 27.0.0 · pyiceberg 0.12.0), passing in Edition 2027.01.1:

```python
"""Open a Delta Lake table by its path, with no catalog, and read its first version and its current one. The point
rests on the 'rows at that version' and 'rows at version 0' lines, and the missing-path line shows the error."""

from deltalake import DeltaTable, write_deltalake

from lib.lakehouse import new_warehouse, read_cut_hour, read_delta

with new_warehouse() as wh:
    path = str(wh.root / "delta" / "pageviews_hourly")
    for hour in range(3):
        write_deltalake(path, read_cut_hour(hour), mode="append")   # each append is one version, counted from 0

    table = DeltaTable(path)
    print("delta version:", table.version())
    print("rows at that version:", read_delta(path).num_rows)
    print("rows at version 0:", read_delta(path, version=0).num_rows)

    # The path is the only name a Delta table has here: a wrong path is a missing table.
    try:
        DeltaTable(str(wh.root / "delta" / "pageviews_typo"))           # a path never written, so no log to open
        print("missing path: opened")
    except Exception as exc:
        print("missing path:", type(exc).__name__)
```

Output:

```text
delta version: 2
rows at that version: 1499
rows at version 0: 499
missing path: TableNotFoundError
```

The table's current version is 2, and it reads 1499 rows. Version 0 holds 499 rows, the first hour alone. The rows here come through `read_delta`, which returns an Arrow table. The [decisions](#catalog-decisions) at the end of this chapter say why the book reads Delta tables that way.

The path is the whole name, so a typo in it is a missing table. The example opens a folder that does not exist, and `DeltaTable` raises `TableNotFoundError`. The error names the path it tried, but only once the wrong path has been used, so the check belongs in the code that builds the path.

A path is a good name for a table that one job writes and a few jobs read. It needs no service and no setup. It has costs, though. A path does not say which namespace a table is in, so two tables with the same folder name in different places look identical to a reader. An engine that wants to find the table by name has nothing to look up. The Delta tables in this book are small and local, and the path is enough for them. A shared lake read by several engines needs a catalog for its Delta Lake tables, and this book does not teach one.

**Working rule:** Keep each Delta table's path in one place your code reads, such as a configuration value, and open the table once at the start of a job to confirm the path. A path that does not exist is an error, not an empty table.

## Join tables from two catalogs {#join-tables-from-two-catalogs}

DuckDB can query an Arrow table that a library hands it, and a DuckLake table that is attached to the same session, in one statement. The Iceberg table leaves pyiceberg as an Arrow table through `scan_arrow`. DuckDB registers that table under a name, and the join reads `wiki.domains` through the attached catalog. The book does not load DuckDB's `iceberg` extension for this, so the Iceberg side is the Arrow table and nothing else.

Example `join-pageviews-and-domains` (Python 3.12.15 · deltalake 1.7.0 · duckdb 2.0.1 · pyarrow 27.0.0 · pyiceberg 0.12.0), passing in Edition 2027.01.1:

```python
"""Join an Iceberg table, read through Arrow, with a DuckLake table in one DuckDB statement. The point rests on the
'rows with no language' line, and the top-three block shows which rows the join returns first."""

from lib.lakehouse import (DUCKLAKE_ALIAS, NAMESPACE, connect_ducklake, create_iceberg_table,
                           create_ducklake_domains, new_warehouse, print_rows, read_cut_hour,
                           scan_arrow, sql_rows)

with new_warehouse() as wh:
    table = create_iceberg_table(wh)
    for hour in range(3):                                # hours 0, 1 and 2 of the cut
        table.append(read_cut_hour(hour))
    con = connect_ducklake(wh.con)
    create_ducklake_domains(con, wh.root)

    pageviews = scan_arrow(table)                        # read now: the join sees the table as it is at this line
    # sql_rows registers pageviews under that keyword name, so the SQL can refer to it as pageviews
    joined = f"FROM pageviews p JOIN {DUCKLAKE_ALIAS}.{NAMESPACE}.domains d ON p.domain_code = d.domain_code"
    print("joined rows:", sql_rows(con, f"SELECT count(*) {joined}", pageviews=pageviews)[0][0])
    # the left join keeps every pageview, and this condition counts the ones that found no domain row
    print("rows with no language:", sql_rows(con, f"""SELECT count(*) FROM pageviews p
        LEFT JOIN {DUCKLAKE_ALIAS}.{NAMESPACE}.domains d ON p.domain_code = d.domain_code
        WHERE d.domain_code IS NULL""", pageviews=pageviews)[0][0])
    print("top three by views:")
    print_rows(sql_rows(con, f"""SELECT p.domain_code, d.language, p.page_title, p.views {joined}
        ORDER BY p.views DESC, p.domain_code, p.page_title, p.hour_utc LIMIT 3""", pageviews=pageviews, keep_order=True),
        keep_order=True)
```

Output:

```text
joined rows: 1499
rows with no language: 0
top three by views:
en	English	Main_Page	64859
en	English	Main_Page	64564
en	English	Main_Page	61107
```

Every domain code in the pageviews is in the 4-row dimension. The join matches 1499 pageview rows to a language and leaves 0 without one. The top three by views are the same page, `Main_Page` on the English domain.

The join key is `domain_code`, a string on both sides. A join on a key that differs in case or in trailing spaces matches nothing: the joined-row count would drop to 0, and the count of rows with no language would equal the table's row count. Check the key on both sides, in the same session, before you trust a join.

The query works because both sides meet in one DuckDB session. It does not make the two tables one. Each keeps its own commits, and the Arrow table is a snapshot of the Iceberg table at the moment `scan_arrow` ran. A join over a table that another writer is changing reads whatever state was current at that moment.

We recommend a cross-catalog join for lookups like this one: a small dimension table that stays in its own catalog, read by a query over a large table. When one table appears in almost every query that reads another, copy it into the catalog those queries use. Chapter 9 copies a table between formats and [checks each copy](#check-copy-with-digest), and that check is the step to take before you move a table anywhere.

**Working rule:** Join across catalogs in one session only when the side you read as Arrow fits in memory. Choose its state before you read it, and count the rows that find no match, which should be zero.

## What goes wrong in production {#catalog-production-failures}

The symptoms are usually small: a count that stops moving, a namespace that is missing, or a read error on a table that was read before. Each case here starts from one of them.

Only the last failure below has no example.

**The wrong catalog name.** The last line of [register-iceberg-table](#register-iceberg-in-sql-catalog) opens the same file under the name `other`. Listing the namespace then fails with `NoSuchNamespaceError: Namespace does not exist: wiki`. The table is still in the file. The SQL catalog scopes its tables by catalog name, so the second name sees an empty catalog. The message names the namespace, not the name, so the error looks like a missing schema. A job that builds its catalog name from configuration can fail this way after a small edit. You notice it at the first read, not at the write, so log the catalog name at the start of the job.

**The stale pointer.** A process that loads a table and reads it much later reads the state from when it loaded. [register-iceberg-table](#register-iceberg-in-sql-catalog) showed 1499 rows in the loaded object, where a reload shows 1999. Nothing fails. The job runs and reports fewer rows than the table holds. You notice it when two jobs disagree about a count, so keep the load next to the read.

**The catalog file replaced by an empty one.** The next example attaches a fresh, empty catalog file to the data folder of a live catalog, then runs `ducklake_delete_orphaned_files` with `cleanup_all => true`. The [DuckLake cleanup page](https://ducklake.select/docs/stable/duckdb/maintenance/cleanup_of_files) shows `cleanup_all` deleting all orphaned files, and `dry_run` listing them instead. It defines an [orphan](#find-orphan-files) as a file that the catalog you run it against does not track. A fresh catalog tracks nothing, so every Parquet file in the folder is an orphan to it.

Example `ducklake-orphan-cleanup-hazard` (Python 3.12.15 · deltalake 1.7.0 · duckdb 2.0.1 · pyarrow 27.0.0 · pyiceberg 0.12.0), passing in Edition 2027.01.1:

```python
"""Run cleanup_all against a fresh, empty DuckLake catalog that shares a data folder with a live one. The point rests
on the 'parquet files after cleanup_all' line and the 'reading the live catalog' line."""

from lib.lakehouse import (DUCKLAKE_ALIAS, NAMESPACE, connect_ducklake, create_ducklake_domains,
                           new_warehouse, sql_rows)

# One statement, run twice: first with dry_run => true, then for real. {dry} holds the dry-run argument or nothing.
CLEANUP = "CALL ducklake_delete_orphaned_files('fresh', cleanup_all => true{dry})"

def parquet_count(root):
    # the data folder that attach_ducklake gives the catalog with the live alias; rglob searches it at any depth
    return len(list((root / f"{DUCKLAKE_ALIAS}_data").rglob("*.parquet")))

with new_warehouse() as wh:
    con = connect_ducklake(wh.con)
    create_ducklake_domains(con, wh.root)
    print("parquet files, live catalog:", parquet_count(wh.root))

    # A replacement catalog: a new, empty file that points at the same data folder.
    con.execute(f"DETACH {DUCKLAKE_ALIAS}")
    # Attached by hand: attach_ducklake would give fresh its own data folder, not the live one.
    con.execute(f"ATTACH 'ducklake:{wh.root}/fresh.ducklake' AS fresh (DATA_PATH '{wh.root}/{DUCKLAKE_ALIAS}_data/')")
    print("files the dry run lists:", len(sql_rows(con, CLEANUP.format(dry=", dry_run => true"))))
    con.execute(CLEANUP.format(dry=""))
    print("parquet files after cleanup_all:", parquet_count(wh.root))

    # The live catalog still names the table, and its data files are gone.
    con.execute(f"ATTACH 'ducklake:{wh.root}/{DUCKLAKE_ALIAS}.ducklake' AS live")
    print("count through the live catalog:", sql_rows(con, f"SELECT count(*) FROM live.{NAMESPACE}.domains")[0][0])
    try:
        print("reading the live catalog:", len(sql_rows(con, f"SELECT domain_code, language FROM live.{NAMESPACE}.domains")))
    except Exception as exc:
        print("reading the live catalog:", type(exc).__name__)
```

Output:

```text
parquet files, live catalog: 1
files the dry run lists: 1
parquet files after cleanup_all: 0
count through the live catalog: 4
reading the live catalog: IOException
```

A fresh catalog is enough to delete the live data. Before the cleanup, the live catalog's data is in 1 Parquet file. The dry run with `cleanup_all` lists 1 file, which the real run deletes, and afterwards the folder holds 0 Parquet files.

A count check passes here, and that is the trap: it does not show missing files. The live catalog still names the table, and it answers `count(*)` with 4, from the catalog's statistics. Reading its columns fails with `IOException`.

The safe order begins with what the example skipped. Back up the catalog file first. Run the cleanup with `dry_run => true` against the catalog that owns the data folder, and read the list. Run it for real only when every listed file is one you know is orphaned. Never run `cleanup_all => true` against a catalog you have not confirmed.

**Two writers on one SQLite catalog.** The pyiceberg documentation says SQLite is not built for concurrency. This chapter does not show what two writers do to the SQL catalog, so the book does not claim that they are safe. The stale-pointer example is the nearest case it does show: an object loaded before a commit reads the older state, and no error is raised. A writer that holds an old object does not write against that old state. At the pinned version of pyiceberg, an append through such an object is retried against the new metadata and commits on top of the newer state. The book makes no claim for other operations, or for two processes on one SQLite catalog. The reload rule in [the SQL catalog section](#register-iceberg-in-sql-catalog) applies to reads.

**Working rule:** Run an orphan cleanup with `dry_run => true` first, against the catalog that owns the data folder, and read the list before any real run. If the catalog file is missing or empty, restore it before you run anything that deletes files.

## Decisions this chapter made {#catalog-decisions}

- **Iceberg is registered in a pyiceberg SQL catalog on SQLite, with a local warehouse.** The book has one catalog name, `local`, and every example uses it. The pyiceberg documentation describes SQLite for development, and the examples are development examples.
- **Iceberg tables reach DuckDB as Arrow tables.** The book does not use DuckDB's `iceberg` extension, so the examples read Iceberg data through `scan_arrow`.
- **Delta Lake tables are found by path, and the book teaches no Delta catalog.** Every Delta example opens a folder, and a missing folder is an error.
- **Delta tables are read through `QueryBuilder` only.** This is a measurement from the book's build, not a primary source. At the pinned versions, the other Arrow conversion methods aborted the process at exit in about 17 of 20 runs. The `QueryBuilder` path aborted in none of 24 runs, including reads of earlier versions.
- **DuckLake is loaded by `connect_ducklake`, with downloads off.** Every example runs offline on the pinned DuckDB.
- **The cleanup hazard runs in a temporary folder and prints counts only.** The book shows the failure so the order of the safe steps is clear. It does not print file names, which change on every run.
- **Each example prints counts and labelled values only,** for the reason in [chapter 1](#first-table-decisions): the output then reads the same on every run and on every machine.
- **REST catalogs have no runnable example.** They need a network, so the chapter describes the protocol from its page and makes no claim about any product.
