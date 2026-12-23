# Public deployment data boundary

This directory is a reviewed exception to the historical policy of keeping all
generated research files local. Only the ten files named and hash-pinned in
`src/edgelab/dashboard/deployment.py` may enter `deployment/public/`.
The source checkout's ignored `data/` directory remains private and unchanged.

## Source and rights audit

Both canonical results datasets derive exclusively from OpenFootball
[`football.json` revision e6744429ee395bc86f247348c6184bb08d4eb361](https://github.com/openfootball/football.json/tree/e6744429ee395bc86f247348c6184bb08d4eb361).
Its [licence at that revision](https://github.com/openfootball/football.json/blob/e6744429ee395bc86f247348c6184bb08d4eb361/LICENSE.md)
is CC0 1.0, permitting copying and redistribution of those results. The exact
fourteen source URLs and hashes remain in `docs/OPENFOOTBALL_SOURCES.json` and
`docs/OPENFOOTBALL_EXPANSION_SOURCES.json`. Source filenames remain in each
canonical row. The documented 66 July date corrections are already incorporated.

| Public file under `data/processed/` | Contents and provenance | Distribution basis |
|:--|:--|:--|
| `premier_league_matches.csv` | Original 3,800 CC0-result fixtures | CC0 source facts; preserve attribution |
| `premier_league_expanded.csv` | Separate 5,320 CC0-result fixtures | Same source rights; not model input |
| `predictions/predictions.csv` | 2,280 original EdgeLab probability vectors and CC0 fixture facts | Original project research using only CC0 inputs |
| `predictions/metrics.json` | Original model metrics and reliability summaries | Same results-only research |
| `robustness/metrics.json` | Seven folds, paired intervals and protocol | Same results-only research |
| `robustness/season_metrics.csv` | 21 model/season rows | Same results-only research |
| `robustness/reliability_bins.csv` | Saved class-wise development bins | Same results-only research |
| `calibration/metrics.json` | Original temperature experiment and intervals | Same results-only research |
| `calibration/calibrated_predictions.csv` | 760 experimental probability vectors and CC0 fixture facts | Same results-only research |
| `calibration/reliability_bins.csv` | Saved experimental class-wise bins | Same results-only research |

The owner's public-deployment instruction authorises dissemination of original
EdgeLab research outputs. No model uses bookmaker odds as inputs. CC0 source
facts are not relicensed under MIT; original code and authored documentation
retain the root MIT licence. This source audit is not an assertion of rights in
unrelated datasets, competition branding, logos or trademarks.

The manifest records the source, rights boundary and every file hash. No raw
JSON, upstream executable code or bundled source archive is included. Barlow
font software remains under its separate included SIL OFL; Python packages
retain their own licences and are installed from the package registry.

## Excluded material

Football-Data raw odds, raw implied market probabilities, normalized market
vectors, overrounds and every fixture-level market derivative are excluded.
The [Football-Data source policy](https://www.football-data.co.uk/contact.php)
does not provide a general redistribution licence; no broader permission is
assumed. The dashboard has no market tab; Methodology explains the limited
saved-research scope. No unavailable market values are invented or substituted.
Only previously published aggregate market discussion remains in documentation.

Also excluded: calibration HTML exports, full development forecast CSV, local
paths, credentials, logs, environments, caches and design-session artifacts.
The app never reads the private checkout data as a fallback when its public
bundle is unavailable. It displays an unavailable-snapshot message instead.
