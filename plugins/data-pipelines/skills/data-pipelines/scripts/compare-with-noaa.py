"""Compare the rough load with NOAA's full file for 1 October to 29 November, reading by reading and then tank by tank.
The full file also holds readings NOAA sent after the night, so its tanks are NOAA's answer, not the pipeline's."""
from lib import runtime

work = runtime.apply(runtime.scratch("compare-with-noaa"))

from lib import files, rough  # noqa: E402

con, _ = rough.build(work, "2026-11-29")
files.load_full_file(con)
con.execute("""create temp table noaa as select station, day, element, value from raw.full_file
    where day between '2026-10-01' and '2026-11-29' and element in ('TMAX', 'TMIN')""")
con.execute("create temp table sent as select station, day, element, value from raw.reading_changes where kind = 'insert'")
con.execute("create temp table lacking as select * from noaa except select * from sent")
con.execute("create temp table no_insert as select station, day, element from noaa except select station, day, element from sent")
other = con.sql("""select count(*) from lacking l where exists (select 1 from sent s
    where s.station = l.station and s.day = l.day and s.element = l.element)""").fetchall()[0][0]
changed = con.sql("select count(*) from no_insert n where exists (select 1 from raw.reading_changes c where c.station = n.station and c.day = n.day and c.element = n.element)").fetchall()[0][0]
assert changed == 0  # no reading without an insert row has any change row by the night
print("full-file readings the rough load lacks at that value:", f"{con.sql('select count(*) from lacking').fetchall()[0][0]:,}")
print("  with no insert row:", f"{con.sql('select count(*) from no_insert').fetchall()[0][0]:,}")
print("  with an insert row, all with another value:", f"{other:,}")
had_it, changed_after = rough.values_noaa_changed(con)
assert had_it + changed_after == other   # every one of these readings is one case or the other
print("  with another value, NOAA's value already loaded as an update:", had_it)
print("  with another value, NOAA's value sent only after the night:", changed_after)
print("  with no insert row, and with a change row of any kind:", changed)
repeated, _, withdrawn = rough.repeats(con)
print("readings with two or more insert rows:", f"{repeated:,}")
print("  of them, with a delete between the first and last insert:", f"{withdrawn:,}")

rough_called = {row[0] for row in con.sql("select tank_id from main.rough_refill_list where is_called").fetchall()}
noaa_called = rough.noaa_called_tanks(con)
once_called = rough.distinct_inserts_called_tanks(con)
only_rough, only_noaa = rough_called - noaa_called, noaa_called - rough_called
print("tanks called by the rough list:", len(rough_called))
print("tanks called from NOAA's full file:", len(noaa_called))
print("called by both:", len(rough_called & noaa_called))
print("called by the rough list only:", len(only_rough))
print("called from NOAA's full file only:", len(only_noaa))
print("called by one list only:", len(rough_called ^ noaa_called))
print("  of the rough list only, still called when each reading counts once:", len(only_rough & once_called))
# The rough list's distinct readings, plus the readings NOAA sent only after the night.
unsent_called = rough.called_tanks(con, """select distinct station, day, element, value from sent where day <= '2026-11-29' union all select l.* from lacking l join no_insert using (station, day, element)""")
print("  of NOAA's only, called once the unsent readings are added:", len(only_noaa & unsent_called))
# Every tank that only NOAA's list calls is called once the unsent readings are in.
assert not only_rough & once_called and withdrawn == repeated and "T179" in only_rough and only_noaa <= unsent_called
