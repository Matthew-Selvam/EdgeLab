"""Tests for chart scales and fixture presentation of saved outputs."""

import pandas as pd
import pytest

from edgelab.dashboard.app import (
    calibration_chart,
    comparison_chart,
    dashboard_stylesheet,
    fixture_detail_table,
)


def test_comparison_chart_keeps_a_zero_origin_and_saved_values() -> None:
    scores = pd.DataFrame([
        {"Model": "baseline", "Brier score": .64, "Log loss": 1.05, "Accuracy": .46},
        {"Model": "poisson", "Brier score": .56, "Log loss": .95, "Accuracy": .55},
    ])
    brier = comparison_chart(scores, "Brier score")
    assert list(brier.data[0].x) == [.64, .56]
    assert brier.layout.xaxis.range[0] == 0
    assert brier.layout.margin.r >= 80
    accuracy = comparison_chart(scores, "Accuracy")
    assert list(accuracy.data[0].x) == pytest.approx([46, 55])
    assert list(accuracy.layout.xaxis.range) == [0, 100]


def test_dashboard_uses_prominent_period_pills_and_compact_count_strip() -> None:
    from pathlib import Path

    source = Path(__file__).parents[1] / "src/edgelab/dashboard/app.py"
    markup = source.read_text(encoding="utf-8")
    assert 'st.radio("Evaluation period"' in markup
    assert '"Fixtures"' in markup
    assert "Models</span>" in markup
    assert "Selected / saved" in markup


def test_dashboard_styles_allow_tab_scrolling_on_narrow_viewports() -> None:
    from pathlib import Path

    stylesheet = Path(__file__).parents[1] / "src/edgelab/dashboard/styles.css"
    css = stylesheet.read_text(encoding="utf-8")
    assert "[role=\"tablist\"]" in css
    assert "overflow-x: auto" in css
    assert "[role=\"tab\"][aria-selected=\"true\"]" in css
    assert "[role=\"tab\"]:focus-visible" in css
    assert "@media (max-width: 700px)" in css
    assert "@media (min-width: 701px) and (max-width: 900px)" in css
    assert "st-key-scoreboard-comparison" in css
    assert '[data-testid="stColumn"]' in css


def test_evaluation_count_strip_is_a_named_accessible_group() -> None:
    from pathlib import Path

    markup = Path(__file__).parents[1] / "src/edgelab/dashboard/app.py"
    assert 'role="group" aria-label="Evaluation counts"' in markup.read_text(encoding="utf-8")


def test_dashboard_stylesheet_embeds_local_barlow_fonts() -> None:
    css = dashboard_stylesheet()
    assert 'font-family: "Barlow", sans-serif' in css
    assert "data:font/woff2;base64," in css
    assert 'url("fonts/barlow-400-latin.woff2")' not in css


def test_reliability_axes_stay_within_valid_probability_range() -> None:
    bins = pd.DataFrame([
        {"Model": "poisson", "Mean predicted": .4, "Observed frequency": .5,
         "Fixtures": 23, "Bin": "0.4–0.5"},
    ])
    figure = calibration_chart(bins, "H")
    assert list(figure.layout.xaxis.range) == [0, 1]
    assert list(figure.layout.yaxis.range) == [0, 1]
    assert figure.layout.yaxis.scaleanchor is None
    assert list(figure.data[1].x) == [.4]
    assert list(figure.data[1].y) == [.5]


def test_fixture_detail_shows_saved_probabilities_and_only_available_goals() -> None:
    rows = pd.DataFrame([
        {"model": "baseline", "p_home": .45, "p_draw": .23, "p_away": .32,
         "predicted_class": "H", "expected_home_goals": None, "expected_away_goals": None},
        {"model": "poisson", "p_home": .3, "p_draw": .2, "p_away": .5,
         "predicted_class": "A", "expected_home_goals": 1.234, "expected_away_goals": 1.89},
    ])
    detail = fixture_detail_table(rows)
    assert detail["Model"].tolist() == ["Class frequency baseline", "Independent Poisson"]
    assert detail["Home win %"].tolist() == [45, 30]
    assert detail["Away win %"].tolist() == [32, 50]
    assert detail["Expected goals H / A"].tolist() == ["—", "1.23 / 1.89"]
