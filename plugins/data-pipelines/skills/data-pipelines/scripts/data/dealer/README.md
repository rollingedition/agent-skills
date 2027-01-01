# Dealer data for the refill pipeline

This data is invented. It describes a fuel dealer's tanks and the dealer's dated log of changes to them. No real
dealer, customer or tank is represented. Its station IDs are NOAA's, from the files in `../ghcn-daily/`, because
the refill list needs a real weather station for each tank.

- **Licence:** CC BY 4.0 (Creative Commons Attribution 4.0 International).
- **Made by:** `examples/lib/dealer.py`, from one fixed seed (20261231) and a second seed (20261232) for the log.
  Nothing is stored here. Running the module again gives the same tables.
- **Nothing is read from the clock.** `dealer_state(on)` gives the dealer's table as it stands at the end of a date.

## What the module makes

| Table in the pipeline | One row per | Columns |
| --- | --- | --- |
| `raw.dealer_tanks` | tank, as the dealer has it on a night | `tank_id, station, k_factor, size_gal, filled_on, updated_on, removed_on` |

- `tank_id`: `T001` to `T240` on 1 October, `T241` and `T242` added on 1 December.
- `station`: a NOAA station ID from `../ghcn-daily/stations.csv`.
- `k_factor`: the K-factor, the house's burn constant, between 4.0 and 7.5, to one decimal place.
- `size_gal`: 275 for every tank.
- `filled_on`: 1 October 2026 for every tank on the books that day, and 1 December 2026 for the two additions.
- `updated_on`: the day of the tank's last change (a K-factor or a removal), or `filled_on`.
- `removed_on`: the day the dealer removed the tank, or empty. A removal is a soft delete: the row stays.

## Counts

- **Stations:** 90 of the 91 stations with a complete July to September record (every day from 1 July to 30
  September with both a high and a low). The dealer takes the first 90 by station ID.
- **Tanks on 1 October:** 240. One per station (90 tanks), then 150 more, each on a station drawn at random from
  those 90. A station can hold more than one tank.
- **Rows on 29 November:** 240, of which 3 are removed. **Tanks on the books: 237.**
- **Rows on 30 December:** 242, of which 3 are removed. **Tanks on the books: 239.**

## Dated events

| Date | Event | Tanks |
| --- | --- | --- |
| 4 November 2026 | K-factor changes: a new K-factor, 10 to 25 per cent away from the old one | 12 tanks |
| 20 November 2026 | A typo: T076's K-factor is entered as 45.0 and corrected to 7.0 the same day | 1 tank |
| 20 November 2026 | Removals | 3 tanks (T134, T214, T108) |
| 1 December 2026 | Additions: two new tanks | 2 tanks (T241, T242) |

The typo and its fix share one date. A nightly export taken after the day's changes never shows the typo.

Each K-factor change comes from a change in the house (a boiler, a room added), so earlier days keep the old K-factor.
The log holds each new K-factor and its date; a tank's K-factor before a change is its 1 October value.
