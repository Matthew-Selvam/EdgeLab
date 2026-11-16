# Historical EPL expansion source audit

The approved expansion uses only OpenFootball `football.json` at immutable
revision `e6744429ee395bc86f247348c6184bb08d4eb361`. Its
[licence text](https://github.com/openfootball/football.json/blob/e6744429ee395bc86f247348c6184bb08d4eb361/LICENSE.md)
is CC0 1.0; the [project README](https://github.com/openfootball/football.json/blob/e6744429ee395bc86f247348c6184bb08d4eb361/README.md)
also identifies its schema, data and scripts as public domain. Attribution
and exact URLs are retained in `OPENFOOTBALL_EXPANSION_SOURCES.json`.
This evidence applies to the selected OpenFootball files, not to the local
Football-Data odds inputs.

| EPL season | Upstream file | SHA-256 | Rows | Accepted | Rejected |
|:--|:--|:--|--:|--:|--:|
| 2011–12 | `2011-12/en.1.json` | `94e29260ec3500ba69e1ffe829576b0c6297cb570ecc223ab13a2fdcae81fb98` | 380 | 380 | 0 |
| 2012–13 | `2012-13/en.1.json` | `d41f9131f9dda654bff9067ffd370468b895b5ed4e9691a4b5cad2b2550fbc8b` | 380 | 380 | 0 |
| 2013–14 | `2013-14/en.1.json` | `821ea8a8a078753993ed1cc9f86fb739ec18824ef07aee1df4e83f6915e29782` | 380 | 380 | 0 |
| 2014–15 | `2014-15/en.1.json` | `2f24151bffd3d377810f3d2e85ead0f1b3dfef00153c6ea31f5e9ced63281a4d` | 380 | 380 | 0 |

The pinned files contain `round`, `date`, `time`, `team1`, `team2` and
`score`. All 1,520 inspected rows had dates, team names and two full-time
goals. The expansion validates every row again when building the CSV. It uses
the full-time score only; source kickoff times are not included in the
canonical date-resolution schema. No match status field is supplied.

The raw JSON files are stored in `data/raw/openfootball_expansion/`, apart
from the original ten inputs. The local acquisition receipt in
`data/processed/expansion/source_acquisition.json` records retrieval times.
Both directories are gitignored. A changed hash stops ingestion rather than
silently accepting a newer provider file.

Known risk: CC0 removes use restrictions claimed by this provider but does
not warrant factual accuracy. Team names, dates and results remain subject
to source errors; the 2019–20 date correction remains confined to the
original pipeline. This audit did not independently verify each historical
score against a second provider.
