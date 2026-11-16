# Historical Premier League dataset expansion

## Result

| Component | Matches |
|:--|--:|
| Frozen 2015–16 through 2024–25 dataset | 3,800 |
| 2011–12 | 380 |
| 2012–13 | 380 |
| 2013–14 | 380 |
| 2014–15 | 380 |
| **Separate expanded dataset** | **5,320** |

The expansion accepted 1,520 additional genuine historical fixtures.
It rejected **0** records and found **0** duplicates. All 3,800 original
rows are semantically identical in the expanded CSV, with unchanged IDs.
The original canonical CSV, source JSONs, forecasts, calibration, robustness
and market results remain separate.

The expanded output is `data/processed/premier_league_expanded.csv` (SHA-256
`bfd462a1578d2428ca677e083153ebb7c981d308ee2a741082a51b000733f2ca`).
The deterministic machine-readable audit is
`data/processed/expansion/ingestion_audit.json` (SHA-256
`daca36260041f5b2e063cbe705ac139d1a9105e88db374bd9e44e9be89a6af2b`).
Both are local and gitignored. The audit lists every accepted new match ID,
source row index, URL and source SHA-256.

## Method and validation

The four older seasons were chosen to reach the target within the same
competition and the existing pinned OpenFootball revision. The dedicated
[source audit](DATA_SOURCE_AUDIT.md) records URLs, hashes, licensing and
coverage. The [data dictionary](DATA_DICTIONARY.md) defines every output field.

Acquisition verifies every SHA-256 before writing and never replaces a
differing source file. The builder checks the original canonical CSV's frozen
hash, all four source hashes, source competition labels and exact expected
season set. Every new row requires a date within its season, two explicitly
mapped distinct teams, a full-time two-goal score with non-negative integers,
and a unique match ID and canonical fixture identity. Outcome is derived
from score. It reports rejected rows with reasons and refuses to write the
expanded CSV if any source file has fewer or more than 380 accepted rows.

Five older source names now have explicit identities: Blackburn Rovers,
Bolton Wanderers, Queens Park Rangers, Reading FC → Reading, and Wigan
Athletic. Existing club identities are unchanged.

## Reproduce

After the Python 3.12 setup and original core data generation described in
[REPRODUCIBILITY.md](REPRODUCIBILITY.md):

```bash
.venv/bin/python scripts/fetch_openfootball_expansion.py
.venv/bin/python -m edgelab.data.expand
.venv/bin/python -m pytest -q
```

The first command retrieves only missing pinned expansion files. The second
reads the original canonical CSV and four new source files, then writes only
the separate expanded CSV and expansion audit. Neither command runs model
evaluation. Existing evaluation split definitions assign no role to these
older seasons, so the expanded CSV must not be substituted into the frozen
backtest, robustness, calibration or market commands.

## Limitations

This is a results-data expansion, not evidence of better predictions. Source
match dates are retained at calendar-date resolution, and results were not
independently checked fixture by fixture against another provider. The
expanded dataset has no new model settings or evaluation protocol. Its CC0
source and attribution do not change the restricted use conditions for the
separate Football-Data odds files. See [LICENSING.md](LICENSING.md).
