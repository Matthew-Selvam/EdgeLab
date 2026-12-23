# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary users are research reviewers comparing EdgeLab's saved historical football forecasting evidence. Students and analysts also use the dashboard to learn the evaluation process and inspect individual historical fixtures.

## Product Purpose

EdgeLab makes transparent Premier League outcome forecasts and their evaluation inspectable. The dashboard should help a reviewer compare saved out-of-sample evidence and understand its limits quickly.

## Positioning

EdgeLab exposes a reproducible comparison of a class-frequency baseline, Elo, and independent Poisson forecasts, alongside saved calibration and robustness studies. It treats evaluation boundaries and caveats as part of the evidence.

## Operating Context

The dashboard is a web interface built with Streamlit. It reads local saved prediction, metric, robustness, and calibration artifacts. It does not train models or recompute forecasts in the visitor flow.

## Capabilities and Constraints

- Visitors can compare validation and held-out test results, inspect model metrics and reliability summaries, browse historical fixture probabilities, and read methodology notes.
- Validation is 2023–24 and the held-out test is 2024–25. Results cover one held-out season and do not establish long-run superiority.
- The interface must preserve saved predictions, metric values, evaluation splits, and model calculations.
- The dashboard does not provide live forecasts or betting simulations. The retrospective closing-market benchmark is not strictly time-aligned and is not displayed as an executable opportunity.
- The expanded 5,320-match dataset is separate from the original 3,800-match model-evaluation dataset.

## Brand Commitments

Keep the product research-first. Avoid betting or promotional cues and do not imply evidence or functionality that the saved artifacts do not support.

## Evidence on Hand

- Saved evaluation forecasts, metrics, and report: `data/processed/predictions/` (local, not distributed in the public repository).
- Saved seven-fold robustness study: `data/processed/robustness/` (local generated artifacts).
- Saved temperature-scaling experiment: `data/processed/calibration/` (local generated artifacts).
- Canonical 3,800-match evaluation data and a separate 5,320-match expansion are locally generated; neither dataset is bundled in the public repository.
- No live forecast feed or upcoming-match evidence is available.

## Product Principles

- Put matched, out-of-sample results where reviewers can find them quickly.
- Keep validation, held-out testing, and development studies visibly distinct.
- Explain probability quality and uncertainty beside the values they qualify.
- Keep every displayed result tied to a saved artifact.
- Make historical exploration useful without suggesting forecasts are live.
