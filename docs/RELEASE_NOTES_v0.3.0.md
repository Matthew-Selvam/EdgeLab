# EdgeLab v0.3.0 — Research dashboard redesign

## What's new

- Redesigned the existing Streamlit dashboard around a compact, research-first visual system.
- Added responsive views captured from the running dashboard at 1440px, 768px and 390px.
- Bundled the Barlow typeface and its SIL Open Font License so the dashboard does not depend on a remote font service.
- Improved responsive tab navigation, count summaries, model comparison spacing and accessible labels while keeping saved-artifact behavior intact.

## Research scope

This release changes the dashboard presentation and package contents only. It does not add a model, refit a model, change an evaluation split, or regenerate historical forecasts. The dashboard continues to display saved results and does not provide live predictions or betting recommendations.

The original 3,800-match Premier League dataset and the separate 5,320-match expanded dataset remain distinct. The held-out 2024–25 season still covers one season and does not establish long-run superiority. The retrospective market comparison remains subject to the timing limitations in the research report.

## Verification

- Full local test suite: **244 passed**, with one dependency deprecation warning.
- Live dashboard smoke checks at 1440×1000, 768×1024 and 390×844: all five tabs, saved chart, evaluation-period control and bundled Barlow font verified; no page-width overflow or browser page errors observed.
- Final Impeccable visual review: **Ship**.
- Staged whitespace audit: passed with the single upstream OFL exception documented below.

## Frozen-artifact integrity

The local hashes below match the recorded values in the research report:

| Artifact | SHA-256 |
|:--|:--|
| Original canonical 3,800-match CSV | `db975a7f31eafe2848b5e7e8a56437d47ce6d5aa260462c52ee21964a5e1ccb9` |
| Frozen out-of-sample predictions | `22fb97231cdcb4e8b9f60500c9ed0b65cee62d2e04b604617fe4c88f6e0f4927` |
| Frozen evaluation metrics | `591319922d52dbb6aef7121620bcc3d14f2075e47797467576e39fc70e289ad4` |
| Walk-forward robustness metrics | `ad6dc39eacf52217c999664ad3e35951683eda4e2a927f3e2bb392f695be0ccd` |
| Temperature-scaling metrics | `17a6dcc65e994540b9607a329c925839c8e64bf981fce556fb35a3a4cce58958` |

The expanded 5,320-match CSV remains separate and local. Its recorded hash is `bfd462a1578d2428ca677e083153ebb7c981d308ee2a741082a51b000733f2ca`.

The market metrics file matches the later local hash `0be8a10cca07ba6f5318a7040630715e0e2454f4efbc3bcf5b305b1ca6b3b20d`, documented in the research report. It does not match the earlier historical snapshot hash `006b96e6f0e3a916ba2ef8cb88d4e8278330d9a54eab0cc87baaa07aed1233b1`; the report already notes that historical byte identity cannot be established because that prior file is unavailable and the current JSON includes absolute paths.

## Data and licensing

The repository does not include local match data, raw Football-Data odds, or fixture-level market derivatives. Football-Data's source-use terms still apply to the locally acquired odds, and the MIT license applies only to original EdgeLab material. The bundled Barlow font files are third-party assets distributed under the included SIL Open Font License.

## Upstream licence whitespace exception

`src/edgelab/dashboard/fonts/OFL.txt` is preserved byte-for-byte from
[Google Fonts revision 8acd41abf23f6795163d97ffef8406d2449c63da](https://github.com/google/fonts/blob/8acd41abf23f6795163d97ffef8406d2449c63da/ofl/barlow/OFL.txt).
Its SHA-256 is `186d750eb496a4c17a76385f82be6aea2ac1cf2de074a811d63786cf374ea73f`.
Upstream line 21 ends with one space after `embedded,`; this is the sole accepted
`git diff --cached --check` finding. The licence text is intentionally unmodified.
No global whitespace-check configuration is changed. Verify its hash separately
and check all other staged files with:

```bash
git diff --cached --check -- . ':(exclude)src/edgelab/dashboard/fonts/OFL.txt'
```

The supported reproduction workflow uses an editable installation. A standalone
wheel requires checkout-relative data and manifest paths; it is not self-contained.
