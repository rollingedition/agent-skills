"""Build the rough refill list for the night of 29 November 2026 and print the tanks it calls. Its count starts from
every insert row, so the tanks with the most gallons show where it goes wrong."""
from lib import runtime

work = runtime.apply(runtime.scratch("build-the-refill-list"))

from datetime import date  # noqa: E402

from lib import rough  # noqa: E402

NIGHT = "2026-11-29"
con, _ = rough.build(work, NIGHT)
on_books = con.sql("select count(*) from raw.dealer_tanks where removed_on is null").fetchall()[0][0]
listed, called = con.sql("select count(*), count(*) filter (where is_called) from main.rough_refill_list").fetchall()[0]
missing = con.sql("""select tank_id from raw.dealer_tanks where removed_on is null
    and tank_id not in (select tank_id from main.rough_refill_list) order by tank_id""").fetchall()
days = (date.fromisoformat(NIGHT) - date(2026, 10, 1)).days + 1
for kind in ("insert", "update", "delete"):   # the rough list reads the inserts and ignores the other two
    print(f"{kind} rows loaded:", f"{con.sql(f"select count(*) from raw.reading_changes where kind = '{kind}'").fetchall()[0][0]:,}")
print("tanks on the books:", on_books)
print("tanks on the list:", listed)
print("tanks called:", called)
print("on the books but not on the list:", ", ".join(row[0] for row in missing))
print("days from 1 October to the night:", days)
for tank, gallons in con.sql("""select tank_id, gallons_burned from main.rough_refill_list
        order by gallons_burned desc, tank_id limit 10""").fetchall():   # ties broken by tank ID, so the order is fixed
    print(f"{tank}, gallons burned: {gallons:,.1f}")
rows = con.sql("select station_day_rows from main.rough_refill_list where tank_id = 'T179'").fetchall()[0][0]
print("T179, station-day rows:", rows)
