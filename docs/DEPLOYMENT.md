# Public deployment preparation (v0.4.0 candidate)

Status: local preparation only; no deployment, commit, push, tag or release is
authorised by this document. The installed package version remains 0.3.0 until
a separate release decision. The application is interactive historical research,
not a service forecasting upcoming matches.

## Recommended hosting

Use **Streamlit Community Cloud**, public app, Python **3.12**, repository
`Matthew-Selvam/EdgeLab`, approved deployment branch, entry point
`deployment/streamlit_app.py`. Use the repository's existing root
`.streamlit/config.toml` and bundled Barlow fonts unchanged. No secrets, database,
background jobs, source downloads or external inference API are required.

The [official dependency selection rules](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
search the entry-point directory before the repository root. Thus
`deployment/requirements.txt` provides 34 pinned runtime packages, all matching
the original research requirements, without installing unused modelling or
development dependencies. No `packages.txt` or OS libraries are needed by this
app. Community Cloud executes from the repository root and uses Linux; choose
Python 3.12 explicitly in Advanced settings rather than assuming its default.

Community Cloud [advertises free hosting](https://docs.streamlit.io/deploy/streamlit-community-cloud).
Expected hosting cost: **US$0/month**, with no API or paid-storage charges in
this design. Availability and quotas can change; this is not a cost guarantee.
Its [resource guidance](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)
still labels its approximate limits as February 2024 estimates: 0.078–2 CPU
cores, 690 MB–2.7 GB RAM and up to 50 GB storage. Do not treat these as a present
SLA. Apps without traffic for 12 hours may sleep and need waking.

## Architecture and data boundary

```text
Offline research reproduction in a private checkout
  pinned CC0 OpenFootball inputs -> existing fixed research pipelines
  -> ten exact, frozen results-only files
  -> python scripts/prepare_public_bundle.py
  -> deployment/public/{manifest.json,data/processed/...}

Public runtime
  Community Cloud -> deployment/streamlit_app.py
  -> verify exact file set and SHA-256 checksums (read-only)
  -> existing dashboard main(public_root)
  -> five saved-research tabs; no training or source acquisition
```

The explicit `root` argument resolves the deployment's data paths independently
of the current working directory or site-packages. The entry point adds this
checkout's `src` directory for imports and preserves the default local dashboard
command. Styles and font files remain relative to the dashboard module. This is
a source-checkout deployment, not a redesign of standalone wheel packaging.

Both canonical CSVs are included unchanged. The original 3,800 fixtures supply
historical scores; the separate 5,320-fixture expansion is available in the
snapshot but does not enter model evaluation or add an interface feature.
Predictions, evaluation metrics, robustness season scores and bins, and
calibration metrics, probabilities and bins support all existing views.

See [the file-by-file redistribution audit](../deployment/ATTRIBUTION.md).
This is an explicit policy exception for these public CC0-based artifacts only.
Private `data/`, raw odds and fixture-level market derivatives stay ignored.
The public entry point never falls back to private files. Missing, changed,
extra or symlinked bundle files produce an unavailable-snapshot state, without
fabricated results. Existing research views retain their own consistency checks.
The market benchmark remains unavailable in the dashboard; only the existing
aggregate retrospective discussion is public documentation.

## Reproduce and verify the public bundle

First reproduce the research in a separate checkout using
[REPRODUCIBILITY.md](REPRODUCIBILITY.md). Do not regenerate over archives you
intend to preserve. Then run:

```bash
python3.12 scripts/prepare_public_bundle.py
```

The builder checks every frozen source hash before writing, copies only ten
named files, records no machine paths or current timestamps, refuses unknown
output files and never reads odds. Repeated builds produce identical contents.
It deliberately refuses to refresh a changed model's outputs automatically.
New research requires a separate protocol and explicit hash review.

For the runtime alone, using the prepared public snapshot:

```bash
python3.12 -m venv .venv-cloud
.venv-cloud/bin/python -m pip install --no-cache-dir -r deployment/requirements.txt
.venv-cloud/bin/python -m pip check
.venv-cloud/bin/python -m streamlit run deployment/streamlit_app.py
```

The complete research suite still requires the raw source sets and generated
research artifacts described in REPRODUCIBILITY.md. To run just the deployment
AppTest and bundle tests in a fully reproduced research environment:

```bash
.venv/bin/python -m pytest -q tests/test_deployment.py
.venv/bin/python -m pytest -q
```

## Publish only after approval

1. Review the proposed public allowlist and artifact rights audit. Confirm the
   six public research hashes and exact bundle manifest. Approve the code and
   public-data exception before committing or pushing.
2. After the approved snapshot is on GitHub, sign in to Streamlit Community
   Cloud and connect the intended GitHub account/repository. No API token belongs
   in source or the app's configuration.
3. Create an app from `Matthew-Selvam/EdgeLab`, selecting the approved branch and
   `deployment/streamlit_app.py`. In Advanced settings choose Python 3.12. Use a
   free `streamlit.app` subdomain; public visibility is a publication action.
4. Confirm deployment logs selected the colocated requirements and that the
   bundle check passed. Confirm all five tabs and both evaluation periods load.
5. Inspect 1440px and 390px layouts, fonts, charts and accessible navigation.
   Check that no download, fit, private path or market dataset appears in logs
   or UI. Record actual cloud memory and startup observations.
6. Only after checking the live URL, add it to the README. This preparation does
   not invent a URL or claim an app is already online.

For rollback, choose a previously approved deployment branch/snapshot and reboot
the app using Cloud controls. Do not rewrite Git history or regenerate results.

## Verification evidence

Verified locally on 2026-12-23, macOS arm64, Python 3.12.16. The isolated
snapshot initially contained only the 103 public allowlisted files and a fresh
venv without system-site packages or any private `data/` directory.

| Check / measurement | Actual result |
|:--|:--|
| No-cache installation of 34 runtime pins | Passed; 51.94 seconds |
| Runtime environment disk footprint before test tools | Approximately 439 MiB |
| Public bundle size (ten data files + manifest) | 2,320,791 bytes (2.21 MiB) |
| Streamlit health endpoint ready | 0.90 seconds, before browser rendering |
| First AppTest execution after importing the test framework | 17.74 seconds |
| AppTest evaluation-period rerun | 0.22 seconds |
| Peak AppTest process resident memory (macOS ru_maxrss) | 166.09 MiB |
| Clean environment `pip check` | No broken requirements found |
| Linux CPython 3.12 x86-64 wheel resolution | All 34 pinned wheels available for Debian-compatible manylinux targets |
| Original checkout full suite | 255 passed in 12.35 seconds |
| Fresh isolated environment full suite | 255 passed in 15.20 seconds |
| Six frozen artifact hashes | Exact matches in original checkout, regenerated isolated outputs and public bundle |
| All 51 original raw/research files | Pre-task SHA-256 hashes unchanged |
| Public text path/credential-pattern scan | No findings |
| Model / evaluation / ingestion implementations and splits | Unchanged |
| Fonts, CSS, theme and existing preview assets | Unchanged |

The 255 tests include all 244 existing tests plus 11 deployment cases. The new
checks cover deterministic copying, source preservation, checksums, missing or
changed files, unexpected content, symlinks, manifest injection, source drift,
actual public-data AppTest, validation/test controls and the unavailable state.
An initial new test incorrectly looked for the development-fit count in a
DataFrame; it was corrected to assert the actual robustness and calibration
score-table schemas. No existing test was weakened.

The runtime-only simulation passed AppTest before any private research inputs
were added. To run the full research suite independently, four pinned test-tool
packages (pytest, iniconfig, pluggy and Pygments) were then installed only in the
disposable verification environment. The two acquisition helpers downloaded all
14 pinned CC0 results sources there; the documented ingestion, expansion,
evaluation, robustness and calibration commands regenerated the research files.
No odds were downloaded, copied or evaluated. The six reference hashes in the
research report and expansion documentation matched exactly.

The real running isolated dashboard was inspected at 1440×1000 and 390×844.
All five tabs rendered at both widths; saved scoreboard and calibration charts,
Barlow loading, evaluation-period switching and arrow-key tab navigation worked.
No browser errors or page-width overflow were observed. These checks do not
constitute a full accessibility audit or multi-user load test.

A fresh local environment and Linux wheel resolution are **not** a hosted Linux
execution. No container runtime was available locally. Cloud-specific quotas,
actual Linux startup, cold-wake latency, network behavior and multi-user memory
remain to be measured after approval. The font/stylesheet assets and source paths
were exercised successfully without installing EdgeLab or creating venv symlinks.
The existing standalone wheel limitation still applies to the research CLI.

**Preparation verdict: GO for review and approval of a deployment trial.**
There is no live URL yet. Publishing the candidate branch and creating a public
Community Cloud app remain separate approval steps. The results-only public
bundle is a deliberate release-policy change requiring review, not permission
to publish the private research tree.

## Exact proposed changes

The candidate comprises 103 public paths, with 25 changed or new files relative
to v0.3.0. Nothing is staged. Repository-relative paths:

```text
.gitignore
README.md
deployment/ATTRIBUTION.md
deployment/public/data/processed/calibration/calibrated_predictions.csv
deployment/public/data/processed/calibration/metrics.json
deployment/public/data/processed/calibration/reliability_bins.csv
deployment/public/data/processed/predictions/metrics.json
deployment/public/data/processed/predictions/predictions.csv
deployment/public/data/processed/premier_league_expanded.csv
deployment/public/data/processed/premier_league_matches.csv
deployment/public/data/processed/robustness/metrics.json
deployment/public/data/processed/robustness/reliability_bins.csv
deployment/public/data/processed/robustness/season_metrics.csv
deployment/public/manifest.json
deployment/requirements.txt
deployment/streamlit_app.py
docs/DEPLOYMENT.md
docs/LICENSING.md
docs/METHODOLOGY.md
docs/PUBLIC_FILES.txt
docs/REPRODUCIBILITY.md
scripts/prepare_public_bundle.py
src/edgelab/dashboard/app.py
src/edgelab/dashboard/deployment.py
tests/test_deployment.py
```

