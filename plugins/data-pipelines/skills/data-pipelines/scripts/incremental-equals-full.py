"""Build the season on the sixteen nights of the plan, and compare three tables with one build over every file, by digest.
It also counts, from the change rows, the keys that each design would write on those nights; dbt doesn't report them."""
from lib import runtime

work = runtime.apply(runtime.scratch("incremental-equals-full"))

from lib import files, nightly, incremental as inc, warehouse as w  # noqa: E402

inc.start(runtime.scratch("season"))
built, rebuilt, full_would_write = set(), 0, 0
for night in nightly.season_plan():
    inc.load_due(night)
    con = w.connect()
    new = [f["end"] for f in files.change_files() if f["end"] <= night and f["end"] not in built]
    con.execute("create or replace temp table new_files (file_end date)")
    con.executemany("insert into new_files values (?)", [[end] for end in new])
    # the touched-keys model writes the keys of the files that are new to this night
    rebuilt += con.sql("""select count(*) from (select distinct station, day, element from raw.reading_changes
        where file_end in (select file_end from new_files))""").fetchall()[0][0]
    # a full rebuild on this night would write every key that has a change row by the night
    full_would_write += con.execute("""select count(*) from (select distinct station, day, element
        from raw.reading_changes where file_end <= ?)""", [night]).fetchall()[0][0]
    con.close()
    inc.build(night)
    built.update(new)
con = w.connect()
season = inc.digests(con)
counts = {name: con.sql(f"select count(*) from main.{name}").fetchall()[0][0] for name in inc.TABLES}
changes = con.sql("select count(*) from raw.reading_changes").fetchall()[0][0]
con.close()
inc.one_build(runtime.scratch("one-build-warehouse"))
con = w.connect()
full = inc.digests(con)
con.close()
print("nightly builds:", len(nightly.season_plan()))
print("change rows in the season:", f"{changes:,}")
print("readings rows:", f"{counts['readings']:,}")
print("station_days rows:", f"{counts['station_days']:,}")
print("refill_list rows:", counts["refill_list"])
print("keys in the files new to each night, summed:", f"{rebuilt:,}")
print("keys in all the files up to each night, summed:", f"{full_would_write:,}")
for name in inc.TABLES:
    print(f"digest, {name}, nightly builds:", season[name])
    print(f"digest, {name}, one build:", full[name])
assert season == full
print("equal digests, all three tables:", "yes")
