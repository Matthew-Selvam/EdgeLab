# EdgeLab EPL match data dictionary

The original `data/processed/premier_league_matches.csv` and separate
`data/processed/premier_league_expanded.csv` share the same ten columns.
The expanded file adds four older seasons without changing any original row
or match ID. Neither file is committed to Git.

| Column | Type | Meaning |
|:--|:--|:--|
| `match_id` | string | Deterministic `EPL_<season>_<date>_<home>_vs_<away>` identifier using cleaned source team names. |
| `competition` | string | `Premier League` for every row. |
| `season` | string | `YYYY-YY` EPL season from the pinned source filename. |
| `match_date` | ISO date | Calendar match date; no kickoff timestamp is inferred. |
| `home_team`, `away_team` | string | Original OpenFootball team names, preserved in the CSV. |
| `home_goals`, `away_goals` | non-negative integer | Full-time score only. |
| `outcome` | `H`, `D`, `A` | Derived from the full-time score, from the home team's perspective. |
| `source` | string | Local season JSON filename; the pinned URL and SHA-256 are in the matching source manifest. |

The expansion audit's `accepted_lineage` maps each new `match_id` to its
source row index, filename, URL and hash. Original rows remain traceable
through `OPENFOOTBALL_SOURCES.json` and the original ingestion report.
Model team identities are resolved by the curated alias mapping; the
CSV retains source names.

This EPL-only schema does not represent multiple competitions or an explicit
source-reported match status. A future multi-competition dataset would need
separate competition IDs, country, collision-safe IDs, and reviewed status
semantics before use in any model evaluation.
