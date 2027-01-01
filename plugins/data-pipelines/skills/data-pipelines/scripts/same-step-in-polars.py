"""Compute the degree days of every station-day a second way, in Polars, from the readings table, and compare them with
station_days from dbt. Both use the same formula, which leaves a missing value unguarded: this example shows that the
two engines agree, and that agreement does not make the formula right."""
from lib import runtime

work = runtime.apply(runtime.scratch("same-step-in-polars"))

import polars as pl  # noqa: E402

from lib import nightly, project, warehouse as w  # noqa: E402

NIGHT = "2026-11-29"

w.setup(work, project.make_project(work, 3))
con = w.connect()
w.create_raw(con)
w.load_sources(con, NIGHT)
con.close()  # dbt writes to the same file, so no connection of ours is open while it runs
ok, nodes, error = nightly.build(NIGHT)
if not ok:
    raise RuntimeError(error)
con = w.connect()

print("greatest(0, NULL) in DuckDB:", con.sql("select greatest(0, NULL)").fetchall()[0][0])
print("max_horizontal(0, null) in Polars:", int(pl.select(pl.max_horizontal(pl.lit(0), pl.lit(None, pl.Float64))).item()))

readings = con.sql("select station, day, element, value_tenths_c, qflag from main.readings where not is_deleted").pl()
# A flagged value counts as missing, as in station_days. The grid holds every station and day with a live reading.
live = readings.with_columns(value=pl.when(pl.col("qflag").is_null()).then(pl.col("value_tenths_c")))
days = (live.group_by("station", "day")
        .agg(high=pl.col("value").filter(pl.col("element") == "TMAX").max(),
             low=pl.col("value").filter(pl.col("element") == "TMIN").max())
        .with_columns(high_f=pl.col("high") / 10 * 9 / 5 + 32, low_f=pl.col("low") / 10 * 9 / 5 + 32)
        # same formula as station_days: with a missing high or low, the sum is null, and max_horizontal reads that as 0
        .with_columns(hdd65=pl.max_horizontal(pl.lit(0), 65 - (pl.col("high_f") + pl.col("low_f")) / 2)))
dbt = con.sql("select station, day, hdd65 as hdd65_dbt from main.station_days").pl()
both = days.join(dbt, on=["station", "day"], how="full", coalesce=True)
print(f"station-days in Polars: {days.height:,}")
print(f"station-days in station_days: {dbt.height:,}")
# A station-day that only one engine has is null on the other side, and fill_null counts it as a disagreement.
disagree = both.filter(~((pl.col("hdd65") - pl.col("hdd65_dbt")).abs() < 1e-9).fill_null(False)).height
print("disagreements:", disagree)
assert disagree == 0
missing = days.filter(pl.col("high").is_null() | pl.col("low").is_null())
print("station-days missing a high or a low:", missing.height)
zero_in_both = missing.join(dbt, on=["station", "day"]).filter((pl.col("hdd65") == 0) & (pl.col("hdd65_dbt") == 0))
assert zero_in_both.height == missing.height   # both engines give every one of them 0
# NOAA sent the other value on these days, and station_days leaves it out because it has a quality flag.
flagged = readings.filter(pl.col("qflag").is_not_null()).select("station", "day").unique()
print("of those, NOAA sent the other value with a flag:",
      missing.join(flagged, on=["station", "day"], how="semi").height)
