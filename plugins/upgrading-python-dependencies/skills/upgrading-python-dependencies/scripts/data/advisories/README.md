# Frozen advisories: idna 3.3 and pygments 2.7.4

Eight OSV records, one file each, as the OSV API returned them on **2026-12-31** (UTC) by `maintain/fetch_advisories.py`.
The files are the response bodies, not edited. The key order inside a record can differ between two fetches of the same
record (OSV does not fix it); the content does not. Each file was checked against an earlier fetch by parsing both and
comparing them.

| File | Package | Aliases | Fixed in (as the record says) |
| --- | --- | --- | --- |
| `GHSA-jjg7-2v4v-x38h.json` | idna 3.3 | CVE-2024-3651, PYSEC-2024-60 | 3.7 |
| `GHSA-65pc-fj4g-8rjx.json` | idna 3.3 | CVE-2026-45409, PYSEC-2026-215 | 3.15 |
| `PYSEC-2024-60.json` | idna 3.3 | CVE-2024-3651, GHSA-jjg7-2v4v-x38h | 3.7 |
| `PYSEC-2026-215.json` | idna 3.3 | CVE-2026-45409, GHSA-65pc-fj4g-8rjx | 3.15 |
| `GHSA-mrwq-x4v8-fh7p.json` | pygments 2.7.4 | CVE-2022-40896, PYSEC-2023-117 | 2.15.0 |
| `PYSEC-2023-117.json` | pygments 2.7.4 | CVE-2022-40896, GHSA-mrwq-x4v8-fh7p | 2.15.1 |
| `GHSA-5239-wwwm-4pmq.json` | pygments 2.7.4 | CVE-2026-4539, PYSEC-2026-2987 | 2.20.0 |
| `PYSEC-2026-2987.json` | pygments 2.7.4 | CVE-2026-4539, GHSA-5239-wwwm-4pmq | 2.20.0 |

Each advisory appears twice: once as the GitHub Advisory Database record (`GHSA-`) and once as the PyPA record
(`PYSEC-`). The two can disagree. For CVE-2022-40896 the GitHub record says the fix is in 2.15.0 and the PyPA record
says 2.15.1; the frozen server returns both, and the examples say so.

**Sources.** The records come from OSV (`https://api.osv.dev/v1/vulns/<id>`), which republishes the GitHub Advisory
Database and the PyPA advisory database.

**Licence.** Both databases are published under Creative Commons Attribution 4.0 International (CC BY 4.0).
- GitHub Advisory Database (`github/advisory-database`, file `LICENSE.md`, read at its raw URL on 2026-12-31): the file
  begins "Attribution 4.0 International".
- PyPA advisory database (`pypa/advisory-database`, file `LICENSE`, read at its raw URL on 2026-12-31): the file begins
  "Attribution 4.0 International". The repository's web page did not load for us; the file is the repository's own
  licence file on its default branch.

Attribution to carry with these files: "GitHub Advisory Database, CC BY 4.0" and "PyPA Advisory Database, CC BY 4.0",
with the advisory ids above.

**Names.** None of the eight records has a `credits` field. The text of each was searched for credited people, reporters
and acknowledgements: none names a person. The records' `references` are the URLs OSV holds, unchanged, and include
the advisory and fix links of the projects. Nothing was removed, so no field is missing.

**Size.** Eight files, 19,432 bytes in total.

**Rebuild.** `python3 maintain/fetch_advisories.py` (needs `api.osv.dev`). It refuses a response whose `id` is not the
one asked for.

## OSV answers for the new pins, `osv-answers-2026-12-31.csv`

One query per new pin, to `https://api.osv.dev/v1/query` (PyPI ecosystem), as asked on 2026-12-31 (UTC). Columns:
`package`, `version`, `asked_on`, `record_ids` (the ids OSV returned, separated by `;`; `none` when it returned no record).
The control: the same query for idna 3.3 returned its four records, so an empty answer is a real answer. These answers
are not the frozen set: the gate reads them for the new pins only, and a pin missing from the file counts as missing
evidence. They say what OSV answered that day, not that no advisory will be published later.
