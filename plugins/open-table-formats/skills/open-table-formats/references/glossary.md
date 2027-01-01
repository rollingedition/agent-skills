---
title: "Glossary"
book: "Open Table Formats"
edition: "2027.01.1"
canonical: "https://rollingedition.com/open-table-formats/glossary"
---

# Glossary of *Open Table Formats*

The 50 terms this book defines, as Edition 2027.01.1 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/open-table-formats/glossary

## append

An append is a write that adds new rows to a table without changing or removing existing ones. In Apache Iceberg, it adds data files and removes none.

- A kind of: operation
- Defined in: [A commit names the table's files](first-table.md#files-metadata-and-commit)
- Address: https://rollingedition.com/concepts/data-engineering/append

## catalog

A catalog, in an open table format, is the registry that query engines use to find a table by its name. It points to the table's current metadata, as in Apache Iceberg, or holds that metadata itself, as in DuckLake.

- Defined in: [Create the table in a catalog](first-table.md#create-catalog-and-table)
- Address: https://rollingedition.com/concepts/table-formats/catalog

## cleanup

Cleanup, in an open table format, is the maintenance step that deletes files the table no longer needs, to free storage. In Apache Iceberg and DuckLake, those are files that no remaining snapshot lists. In Delta Lake, an older version may still list them, and that version can't be read in full afterwards.

- Defined in: [Snapshots keep files alive](expiry-and-cleanup.md#snapshots-keep-files-alive)
- Address: https://rollingedition.com/concepts/table-formats/cleanup

## column mapping

Column mapping is an optional Delta Lake feature that separates a column's name in the data files from the name that readers see. In tools that support it, a column can then be renamed or dropped without rewriting the files.

- Defined in: [Columns are tracked by ID](evolving-schema.md#columns-tracked-by-id)
- Address: https://rollingedition.com/concepts/data-engineering/column-mapping

## commit

A commit, in a table format such as Apache Iceberg, is a single all-or-nothing change to a table. It writes new metadata in one step, so readers see the table before the change or after it, never halfway.

- Also: commits
- Comes before: snapshot
- Defined in: [What a table format adds to files](first-table.md#what-a-table-format-adds)
- Address: https://rollingedition.com/concepts/data-engineering/commit

## compaction

Compaction, in an open table format, is rewriting many small data files into fewer, larger ones without changing the table's rows. A query then has fewer files to open, and the table's metadata has fewer to list.

- A kind of: commit
- Defined in: [Hourly appends leave small files](compaction.md#hourly-appends-leave-small-files)
- Address: https://rollingedition.com/concepts/data-engineering/compaction

## copy

A copy of a table is a second table filled with the first one's rows as they stood at one moment. It is independent from then on: later changes to the original don't reach it.

- Comes before: cutover problem
- Contrasts with: registered name
- Defined in: [What a copy keeps and loses](migrating-formats.md#what-a-copy-keeps-and-loses)
- Address: https://rollingedition.com/concepts/table-formats/copy

## copy-on-write

Copy-on-write is a way for a table format to apply deletes and updates: the writer makes a new copy, with the change made, of every data file that holds an affected row. Writes cost more, and reads stay fast because nothing has to be merged.

- Contrasts with: merge-on-read
- The same as: https://rollingedition.com/concepts/data-warehousing/copy-on-write
- Implemented by: pyiceberg 0.12.0
- Implemented by: deltalake 1.7.0
- Defined in: [Delete rows, and what each format writes](corrections-and-merges.md#delete-rows-iceberg-and-delta)
- Address: https://rollingedition.com/concepts/data-engineering/copy-on-write

## correction

In this book, a correction is a batch of rows that arrives after a table was loaded, to change some of its rows and add any that it lacks, matched by key. A write that does both is usually called an upsert.

- Also: corrections
- Defined in: [Late data arrives as a correction](corrections-and-merges.md#late-data-as-correction)
- Address: https://rollingedition.com/concepts/data-pipelines/correction

## cutover problem

In this book, the cutover problem is that writes keep reaching the original table after a job has copied it, so the copy is out of date when readers switch to it. The writers have to stop before the copy, or their later changes have to be copied too.

- Defined in: [Copy the pageviews table into DuckLake](migrating-formats.md#iceberg-to-ducklake)
- Address: https://rollingedition.com/concepts/data-engineering/cutover-problem

## data file

A data file is a file, often Parquet, that holds some of a table's rows, as opposed to the metadata that tracks which files make up the table. A table is usually spread over many of them.

- Also: data files
- Comes before: snapshot
- Comes before: copy-on-write
- Comes before: compaction
- Defined in: [Compact the small files that hourly appends leave](compaction.md)
- Address: https://rollingedition.com/concepts/data-engineering/data-file

## data path

The data path, in DuckLake, is the storage location where a catalog's tables keep their Parquet files, such as a folder. It's given when the catalog is created and is recorded in the catalog, so later connections need only the catalog.

- True for: duckdb 2.0.1
- Part of: catalog
- Defined in: [Attach a DuckLake catalog](catalogs.md#attach-ducklake-catalog)
- Address: https://rollingedition.com/concepts/data-engineering/data-path

## day transform

The day transform, in Apache Iceberg, is a partitioning rule that groups rows by the calendar day of a date or timestamp column. A query that filters on that column can then skip the files of other days.

- Part of: partition spec
- Implemented by: pyiceberg 0.12.0
- Defined in: [Move from daily to hourly partitions](partition-evolution.md#daily-to-hourly-partitions)
- Address: https://rollingedition.com/concepts/data-engineering/day-transform

## delete

A delete is a change that removes the rows that match a condition, called a predicate, such as every row for one customer. In an open table format, earlier states of the table still hold those rows until the old files are cleaned up.

- A kind of: commit
- Comes before: copy-on-write
- Comes before: merge-on-read
- Defined in: [Delete rows, and what each format writes](corrections-and-merges.md#delete-rows-iceberg-and-delta)
- Address: https://rollingedition.com/concepts/data-engineering/delete

## delete file

A delete file, in a table format such as Apache Iceberg or DuckLake, records which rows in the table's data files have been deleted. Readers skip those rows, so a delete doesn't have to rewrite the data files straight away.

- Also: delete files
- Kinds: https://rollingedition.com/concepts/data-warehousing/position-delete
- Part of: merge-on-read
- Defined in: [Delete rows, and what each format writes](corrections-and-merges.md#delete-rows-iceberg-and-delta)
- Address: https://rollingedition.com/concepts/data-engineering/delete-file

## deletion vector

A deletion vector, in a table format such as Delta Lake, is a compact record of which rows in one data file have been deleted, by their position in the file. Readers skip those rows, so a delete doesn't have to rewrite the data file.

- Also: deletion vectors
- Contrasts with: https://rollingedition.com/concepts/data-warehousing/position-delete
- A kind of: merge-on-read
- Defined in: [Copy-on-write and merge-on-read](corrections-and-merges.md#copy-on-write-and-merge-on-read)
- Address: https://rollingedition.com/concepts/data-engineering/deletion-vector

## digest

A digest is a short value computed from data by a hash function, used to check whether two copies hold the same content. For a table, sorting the rows first makes the digest ignore the order they're stored in.

- Also: sorted digest
- Defined in: [Check each copy with a sorted digest](migrating-formats.md#check-copy-with-digest)
- Address: https://rollingedition.com/concepts/data-engineering/digest

## dimension table

A dimension table is a table in a data warehouse that describes the things being measured, such as customers, products or dates, usually with one row for each. Queries join it to a fact table, which holds the events or amounts, to filter and group them.

- Defined in: [Merge a changed label into the domains table](corrections-and-merges.md#merge-domains-table)
- Address: https://rollingedition.com/concepts/data-warehousing/dimension-table

## display name

A display name is the column name that people see and query in a Delta Lake table with column mapping turned on. It can change without rewriting any data, because the data files hold the column's physical name instead.

- Part of: column mapping
- Defined in: [Columns are tracked by ID](evolving-schema.md#columns-tracked-by-id)
- Address: https://rollingedition.com/concepts/data-engineering/display-name

## dry run

A dry run is a run of a command that reports what it would do without doing it. Before a vacuum or another cleanup, it lists what would be deleted and deletes none of it.

- True for: deltalake 1.7.0, duckdb 2.0.1
- Implemented by: deltalake 1.7.0
- Implemented by: duckdb 2.0.1
- Contrasts with: vacuum
- Defined in: [Dry run first](expiry-and-cleanup.md#vacuum-dry-run-first)
- Address: https://rollingedition.com/concepts/data-engineering/dry-run

## DuckLake snapshot

A DuckLake snapshot is the numbered state of everything in a DuckLake catalog, its schemas, tables and data, after one commit. Unlike an Iceberg snapshot, which covers one table, it lets you query the whole catalog as it was then.

- True for: duckdb 2.0.1
- Part of: catalog
- A kind of: snapshot
- Implemented by: duckdb 2.0.1
- Defined in: [Read a commit by its number in each format](snapshots-and-time-travel.md#versions-in-ducklake-and-delta)
- Address: https://rollingedition.com/concepts/data-engineering/ducklake-snapshot

## expiry

Expiry, or snapshot expiry, removes old saved states of a table, called snapshots, from the table's metadata, so queries can no longer go back to them. Data files that no remaining snapshot uses can then be deleted to free storage.

- Also: snapshot expiry
- Comes before: cleanup
- The same as: https://rollingedition.com/concepts/data-warehousing/snapshot-expiry
- Implemented by: pyiceberg 0.12.0
- Implemented by: duckdb 2.0.1
- Defined in: [Snapshots keep files alive](expiry-and-cleanup.md#snapshots-keep-files-alive)
- Address: https://rollingedition.com/concepts/data-engineering/expiry

## field ID

A field ID is a permanent integer that Apache Iceberg gives each column of a table when the column is created. Files are read by ID, not by name or position, so a column can be renamed or moved without rewriting data.

- Also: field IDs
- Part of: metadata
- The same as: https://rollingedition.com/concepts/data-warehousing/field-id
- Defined in: [Columns are tracked by ID](evolving-schema.md#columns-tracked-by-id)
- Address: https://rollingedition.com/concepts/data-engineering/field-id

## hour transform

The hour transform, in Apache Iceberg, is a partitioning rule that groups rows by the date and hour of a timestamp column, so each hour of each day has a group of its own. A query for one hour can then skip the files of every other hour.

- Part of: partition spec
- Implemented by: pyiceberg 0.12.0
- Defined in: [Move from daily to hourly partitions](partition-evolution.md#daily-to-hourly-partitions)
- Address: https://rollingedition.com/concepts/data-engineering/hour-transform

## Iceberg REST catalog

The Iceberg REST catalog is a standard HTTP API through which query engines find Apache Iceberg tables and commit changes to them. Any service can implement it, so one client can work with many catalogs.

- Also: REST catalog
- A kind of: catalog
- Contrasts with: SQL catalog
- Defined in: [What a catalog holds](catalogs.md#what-a-catalog-holds)
- Address: https://rollingedition.com/concepts/data-engineering/rest-catalog

## key

A key is the column, or set of columns, whose values identify one row in a table. Updates and merges use it to find the existing row that an incoming row changes.

- Comes before: correction
- Comes before: upsert
- Comes before: MERGE
- Defined in: [Late data arrives as a correction](corrections-and-merges.md#late-data-as-correction)
- Address: https://rollingedition.com/concepts/data-pipelines/key

## manifest

A manifest is a file in an Apache Iceberg table that lists some of the table's data or delete files, with column statistics for each. A query engine reads it to skip files that can't hold matching rows.

- Also: manifests
- Part of: metadata
- The same as: https://rollingedition.com/concepts/data-warehousing/manifest
- Defined in: [What a table format adds to files](first-table.md#what-a-table-format-adds)
- Address: https://rollingedition.com/concepts/data-engineering/manifest

## manifest list

A manifest list, in Apache Iceberg, is the file that describes one snapshot, a saved state of a table. It names the manifests, the files that in turn list the data and delete files, and summarizes each one so that a query can skip those it doesn't need.

- Part of: metadata
- Defined in: [What a table format adds to files](first-table.md#what-a-table-format-adds)
- Address: https://rollingedition.com/concepts/data-engineering/manifest-list

## MERGE

MERGE is a SQL statement that applies a batch of rows to a table in one step. It matches each incoming row to the table, usually by key, and says what to do in each case, such as update the row that matches and insert the one that doesn't.

- Implemented by: duckdb 2.0.1
- Defined in: [MERGE in DuckLake](corrections-and-merges.md#merge-in-ducklake)
- Address: https://rollingedition.com/concepts/data-pipelines/merge-statement

## merge-on-read

Merge-on-read is a way for a table format to apply deletes and updates: the writer leaves the data files alone and records the changes in separate small files. Writes are cheap, and every read has to combine the two.

- Implemented by: duckdb 2.0.1
- The same as: https://rollingedition.com/concepts/data-warehousing/merge-on-read
- Defined in: [Delete rows, and what each format writes](corrections-and-merges.md#delete-rows-iceberg-and-delta)
- Address: https://rollingedition.com/concepts/data-engineering/merge-on-read

## metadata

Metadata, in an open table format, is the record, kept apart from the rows, of a table's schema and of which data files made up the table at each point in its history. Query engines read it to find the files they need.

- Comes before: commit
- Comes before: catalog
- Defined in: [What a table format adds to files](first-table.md#what-a-table-format-adds)
- Address: https://rollingedition.com/concepts/table-formats/metadata

## metadata file

A metadata file, in Apache Iceberg, is the file that describes a whole table: its columns, its partitioning and its snapshots, the saved states that can be read. Every change to the table writes a new one, and the table's catalog points to the current one.

- Comes before: registered name
- Part of: metadata
- Defined in: [What a table format adds to files](first-table.md#what-a-table-format-adds)
- Address: https://rollingedition.com/concepts/data-engineering/metadata-file

## operation

In Apache Iceberg, the operation is the field in a snapshot's summary that says what kind of change made the snapshot: append, replace, overwrite or delete. A program that reads the table's history can use it to skip the snapshots it has no use for.

- Part of: snapshot summary
- Defined in: [Every data commit leaves a snapshot](snapshots-and-time-travel.md#every-commit-is-a-snapshot)
- Address: https://rollingedition.com/concepts/data-engineering/operation

## orphan

An orphan, or orphan file, is a file in a table's storage location that is neither part of the table's metadata nor listed in it, left by a failed write or by the removal of old snapshots. Queries never read it, but it takes up space until a cleanup job deletes it.

- Also: orphan file, orphan files, orphans
- The same as: https://rollingedition.com/concepts/data-warehousing/unreferenced-file
- Defined in: [Find orphan files after expiry](expiry-and-cleanup.md#find-orphan-files)
- Address: https://rollingedition.com/concepts/data-engineering/orphan

## partition spec

A partition spec is an Apache Iceberg table's definition of how its rows are split into groups of files: which columns to use and the transform, or rule, applied to each, such as a timestamp's day. A query that filters on those columns can skip the files of the other groups.

- Also: partition specs
- Part of: metadata
- Defined in: [Partition specs are versioned too](partition-evolution.md#partition-specs-are-versioned)
- Address: https://rollingedition.com/concepts/data-engineering/partition-spec

## partitionColumns

partitionColumns is the field in a Delta Lake table's metadata that lists the names of the columns by which its data is partitioned. It holds names only, so to partition by day, a table needs a column that holds the day.

- Contrasts with: partition spec
- Defined in: [Partitioning in the other formats](partition-evolution.md#partitioning-in-other-formats)
- Address: https://rollingedition.com/concepts/data-engineering/partition-columns

## physical name

A physical name is the name that a column has inside the data files of a Delta Lake table with column mapping turned on. It stays the same for as long as the column exists, whatever name readers see.

- Part of: column mapping
- Defined in: [Columns are tracked by ID](evolving-schema.md#columns-tracked-by-id)
- Address: https://rollingedition.com/concepts/data-engineering/physical-name

## plan count

In this book, a plan count is the number of data files that a query's plan says it must read. Set against the number of files in the table, it shows how many the query skips.

- Measured from: scan
- Defined in: [Check what a query scans](partition-evolution.md#check-what-a-query-scans)
- Address: https://rollingedition.com/concepts/data-engineering/plan-count

## reader check

In this book, a reader check is a test that a tool can open a table through the tool's own interface, run before anything is written to the table in production. It catches a tool that lacks support for the format or for one of its features.

- Defined in: [Deletion vectors need a protocol upgrade](choosing-a-format.md#delta-deletion-vectors)
- Address: https://rollingedition.com/concepts/data-engineering/reader-check

## reader feature

A reader feature, in Delta Lake, is a capability that a table lists as required for reading it, such as support for deletion vectors. A tool that lacks it can't read the table correctly.

- Also: reader features
- Defined in: [Deletion vectors need a protocol upgrade](choosing-a-format.md#delta-deletion-vectors)
- Address: https://rollingedition.com/concepts/data-engineering/reader-feature

## registered name

In this book, a registered name is a second name for an Apache Iceberg table, added to a catalog by pointing it at one of the table's metadata files. It doesn't follow changes made through the original name, so the first commit through either name splits the table in two.

- Defined in: [Register a table from its metadata file](catalogs.md#register-from-metadata-file)
- Address: https://rollingedition.com/concepts/data-engineering/registered-name

## scan

A scan, in a table format such as Apache Iceberg, is a read of a table as it stood at one snapshot, or saved state. It uses the table's metadata to find the data files that could hold the rows asked for, then reads only those.

- Comes before: cutover problem
- Implemented by: pyiceberg 0.12.0
- Defined in: [Query the table with DuckDB](first-table.md#query-with-duckdb)
- Address: https://rollingedition.com/concepts/data-engineering/scan

## snapshot

A snapshot, in an open table format, is the saved state of a table, or of a whole DuckLake catalog, at one moment. Through it, a reader finds every data file that the table held then, so a query can go back and read the table as it was.

- Also: snapshots
- Comes before: scan
- Comes before: expiry
- Comes before: orphan
- Part of: metadata
- Defined in: [A commit names the table's files](first-table.md#files-metadata-and-commit)
- Address: https://rollingedition.com/concepts/data-engineering/snapshot

## snapshot ID

A snapshot ID is the unique number that Apache Iceberg gives to each snapshot, a saved state of a table. A query that names the ID reads the table as it was then, as long as the snapshot and its files are still kept.

- Also: snapshot IDs
- Part of: snapshot
- Defined in: [Append each hour as a commit](first-table.md#append-each-hour)
- Address: https://rollingedition.com/concepts/data-engineering/snapshot-id

## snapshot summary

A snapshot summary, in Apache Iceberg, is the record that each snapshot keeps of what its commit did: the kind of change and, usually, counts such as the rows and files added. It lets you see what changed without reading the table's data.

- Also: summary
- Part of: snapshot
- Defined in: [Append each hour as a commit](first-table.md#append-each-hour)
- Address: https://rollingedition.com/concepts/data-engineering/snapshot-summary

## SQL catalog

A SQL catalog is an Apache Iceberg catalog that keeps its list of tables, with the location of each one's current metadata file, in a relational database such as SQLite. It needs no separate catalog service.

- Also: SqlCatalog
- True for: pyiceberg 0.12.0
- A kind of: catalog
- Implemented by: pyiceberg 0.12.0
- Defined in: [Register a table in a SQL catalog](catalogs.md#register-iceberg-in-sql-catalog)
- Address: https://rollingedition.com/concepts/data-engineering/sql-catalog

## tombstone

A tombstone, in Delta Lake, is an entry that a commit adds to the table's log when it removes or replaces a data file. It says that the file is no longer part of the table, while the file itself stays on disk until a vacuum deletes it.

- Also: remove action
- Comes before: vacuum
- Defined in: [Vacuum a table with deltalake](expiry-and-cleanup.md#vacuum-in-delta-lake)
- Address: https://rollingedition.com/concepts/data-engineering/tombstone

## upsert

An upsert is a write that updates the rows that a table already has and inserts those it lacks, matching them by key, the columns that identify a row.

- Also: upserts
- Contrasts with: append
- Implemented by: pyiceberg 0.12.0
- Defined in: [Upsert a corrected hour](corrections-and-merges.md#upsert-corrected-hour)
- Address: https://rollingedition.com/concepts/data-pipelines/upsert

## vacuum

Vacuum, in Delta Lake, is the command that permanently deletes files that the table stopped using longer ago than a set retention period. It frees storage, but versions that need those files can't be read in full afterwards.

- True for: deltalake 1.7.0
- A kind of: cleanup
- Implemented by: deltalake 1.7.0
- Defined in: [Vacuum a table with deltalake](expiry-and-cleanup.md#vacuum-in-delta-lake)
- Address: https://rollingedition.com/concepts/table-formats/vacuum

## version

A version, in Delta Lake, is the state of a table after one commit, numbered from 0 upwards. Each commit makes a new one, and you can query an earlier one by its number as long as its files are kept.

- Also: versions, Delta version
- A kind of: commit
- Contrasts with: snapshot ID
- Defined in: [Every data commit leaves a snapshot](snapshots-and-time-travel.md#every-commit-is-a-snapshot)
- Address: https://rollingedition.com/concepts/table-formats/version
