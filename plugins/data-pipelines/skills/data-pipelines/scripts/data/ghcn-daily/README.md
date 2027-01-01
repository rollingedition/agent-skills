# NOAA data for the refill pipeline

These files are extracts of NOAA's Global Historical Climatology Network Daily
(GHCN-Daily). They are a **modified extract**: the preparation script keeps 144
stations in three states, two elements and one period, and writes NOAA's rows as
separate files. The values and flags of the kept rows are not changed. NOAA does not endorse this
extract, its analysis or the book.

`prepare_noaa.py` makes these files from NOAA's own downloads. It needs the
network and a download folder, so it is not an example. The examples read the
extracts.

## Source

- NOAA National Centers for Environmental Information (NCEI), GHCN-Daily.
  - Daily change files, `superghcnd_diff_YYYYMMDD_to_YYYYMMDD.tar.gz`, from
    `https://www.ncei.noaa.gov/pub/data/ghcn/daily/superghcnd/`.
  - The full file for 2026, `by_year/2026.csv.gz`, from
    `https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_year/`.
  - The station list, `ghcnd-stations.txt`.
- All files were fetched on 31 December 2026 between 17:14:23 and 17:14:52 UTC,
  after the directory listing was read at about 17:13 UTC. Each file's URL,
  fetch time, `Last-Modified` header, size and SHA-256 are in `manifest.csv`.
- The newest change file in the extract ends on 30 December 2026. The season
  therefore runs from 1 October to 30 December 2026.

## Licence and attribution

- NOAA's Registry of Open Data on AWS says: "NOAA data disseminated through NODD
  is made available under the Creative Commons 1.0 Universal Public Domain
  Dedication (CC0-1.0) license." (Read on 31 December 2026.)
- The change files and the full file are served from NCEI's own server, not
  through NODD. NCEI's Open Data Policy (Policy Directive 10-2-02) covers them:
  data produced by NOAA or another federal agency "are in the public domain in
  the United States", and NCEI "will work to ensure a Creative Commons CC0
  license is applied" for international users. (Read on 31 December 2026:
  `https://www.ncei.noaa.gov/sites/default/files/2023-12/NCEI%20PD-10-2-02%20-%20Open%20Data%20Policy%20Signed.pdf`.)
- Please cite the dataset, and the journal article, as NOAA's readme gives them:
  - Menne et al. (2012), Global Historical Climatology Network - Daily
    (GHCN-Daily), Version 3:
    `http://doi.org/10.7289/V5D21VHZ`
  - Menne et al. (2012), An overview of the Global Historical Climatology Network-Daily Database,
    *Journal of Atmospheric and Oceanic Technology*, 29, 897-910:
    `doi:10.1175/JTECH-D-11-00103.1`
- Say that this is a modified extract, and do not present its values as
  NOAA's original output.

## Slice

- **Stations:** Vermont, New Hampshire and Maine stations (state codes VT, NH,
  ME) that have a daily high or low (TMAX or TMIN) dated 1 July 2026 or later
  in NOAA's 2026 full file. That gives 144 stations. Five of them stopped
  reporting before October, so the change files name only 139.
- **Elements:** TMAX and TMIN only. Both are in tenths of a degree Celsius.
- **Change files:** reading dates from 1 October 2026 onwards.
- **Full file:** reading dates from 1 July 2026 to 30 December 2026, the end
  date of the newest change file.
- **Not kept:** latitude and longitude. Some stations are at observers' homes.

## Files

| File | What it is |
|---|---|
| `changes/superghcnd_diff_YYYYMMDD_to_YYYYMMDD.csv` | One file per NOAA change file, with that file's slice. Rows are kept in NOAA's own form. Header only if the slice is empty. |
| `full/by_year_2026_tmax_tmin_20260701_20261230.csv.gz` | NOAA's full file for the slice, from 1 July to 30 December 2026. Gzip, compression level 9, modification time 0. |
| `stations.csv` | The 144 stations: `id`, `name`, `state`, `elevation` (metres; -999.9 means NOAA has no elevation). |
| `manifest.csv` | Each source file (URL, fetch time UTC, `Last-Modified`, size, SHA-256) and each shipped file (rows, size, SHA-256). Change files also give rows by kind. |

The change files have these columns, in this order:

| Column | Meaning |
|---|---|
| `kind` | `insert`, `update` or `delete`. NOAA's own file name. |
| `id` | Station ID (NOAA's `ID`). |
| `date` | Reading date, `YYYYMMDD` (NOAA's `YEAR/MONTH/DAY`). |
| `element` | `TMAX` or `TMIN`. |
| `value` | NOAA's `DATA VALUE`, in tenths of a degree Celsius. |
| `mflag`, `qflag`, `sflag` | NOAA's measurement, quality and source flags. A blank flag means none. |
| `obs_time` | Time of observation, `HHMM`, if NOAA has one. |

NOAA's files have no header line. The extracts add the header above.

Rows within each change file are sorted by kind (insert, update, delete), then by
`id`, `date`, `element` and the remaining columns. The full file is sorted the
same way, without `kind`.

## Quality flags

A non-blank `qflag` means NOAA's quality check failed for that value (see section
III of NOAA's readme for the codes). These rows are kept, not dropped, so that
the book can show them. The count in this extract is 60 change rows (32 inserts,
21 updates, 7 deletes) and 41 rows of the full file. The book decides what to do
with them.

## Shape of the chain

- 65 change files end between 2 October and 30 December 2026. Some days have no
  file ending on them. Two files are empty for these stations: 1 October to 2
  October and 6 October to 7 October. Twelve files span more than one day.
- The files ending 14 December and 19 December both start on 13 December, so
  they overlap. The 14 December file is superseded by the 19 December file.
  NOAA still serves it, and its two readings (station USC00435982, 13 December,
  TMAX and TMIN) are not in the 19 December file.
- Some days have no file ending on them, for example 30 November. See
  `manifest.csv` for the complete list of files.

## Rebuilding

    python prepare_noaa.py DOWNLOAD_DIR

`DOWNLOAD_DIR` holds NOAA's files exactly as fetched, with the same names, and a
`sources.csv` with the columns `file`, `url`, `fetched_utc`, `last_modified`,
`sha256` and `bytes`. The script checks each file against `sources.csv` before it
reads it. It rebuilds `changes/`, `full/`, `stations.csv` and `manifest.csv`, and
running it twice gives byte-identical output.
