"""Public deployment runs offline from explicit, immutable results-only inputs."""

import hashlib
import json
from pathlib import Path
import shutil

import pytest
from streamlit.testing.v1 import AppTest

from edgelab.dashboard.data import load_dashboard_data
from edgelab.dashboard.deployment import BundleError, FILES, build_bundle, verify_bundle
from edgelab.dashboard.research import load_research_data

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "deployment/public"


def test_public_bundle_preserves_frozen_research_and_all_views():
    verify_bundle(PUBLIC)
    for name, expected in FILES.items():
        public = (PUBLIC / "data/processed" / name).read_bytes()
        assert hashlib.sha256(public).hexdigest() == expected
        assert public == (ROOT / "data/processed" / name).read_bytes()
    dashboard = load_dashboard_data(PUBLIC)
    research = load_research_data(PUBLIC, dashboard)
    assert dashboard.scores_available and len(dashboard.predictions) == 2280
    assert research.robustness is not None and research.calibration is not None
    assert not research.warnings


def test_builder_is_deterministic_and_preserves_source(tmp_path):
    before = {name: (ROOT / "data/processed" / name).read_bytes() for name in FILES}
    output = tmp_path / "public"
    build_bundle(ROOT, output)
    first = {str(p.relative_to(output)): p.read_bytes() for p in output.rglob("*") if p.is_file()}
    build_bundle(ROOT, output)
    assert first == {str(p.relative_to(output)): p.read_bytes() for p in output.rglob("*") if p.is_file()}
    assert before == {name: (ROOT / "data/processed" / name).read_bytes() for name in FILES}


@pytest.mark.parametrize("problem", ["missing", "tampered", "extra", "manifest", "symlink"])
def test_invalid_public_bundle_fails_closed(tmp_path, problem):
    output = tmp_path / "public"
    shutil.copytree(PUBLIC, output)
    target = output / "data/processed/predictions/predictions.csv"
    if problem == "missing":
        target.unlink()
    elif problem == "tampered":
        target.write_text("changed")
    elif problem == "extra":
        (output / "market_predictions.csv").write_text("restricted placeholder")
    elif problem == "manifest":
        metadata = json.loads((output / "manifest.json").read_text())
        metadata["files"]["../../unexpected"] = "abc"
        (output / "manifest.json").write_text(json.dumps(metadata))
    else:
        target.unlink()
        target.symlink_to(ROOT / "data/processed/predictions/predictions.csv")
    with pytest.raises(BundleError):
        verify_bundle(output)


def test_builder_rejects_source_drift_without_partial_output(tmp_path):
    source = tmp_path / "source"
    shutil.copytree(PUBLIC, source)
    (source / "data/processed/calibration/metrics.json").write_text("{}")
    with pytest.raises(BundleError, match="checksum"):
        build_bundle(source, tmp_path / "output")
    assert not (tmp_path / "output").exists()


def test_builder_refuses_extra_files_and_original_root(tmp_path):
    with pytest.raises(BundleError):
        build_bundle(ROOT, ROOT)
    output = tmp_path / "public"
    output.mkdir()
    (output / "unapproved.csv").write_text("placeholder")
    with pytest.raises(BundleError, match="unapproved"):
        build_bundle(ROOT, output)
    assert (output / "unapproved.csv").read_text() == "placeholder"


def test_cloud_entrypoint_uses_public_bundle_without_training():
    app = AppTest.from_file(str(ROOT / "deployment/streamlit_app.py")).run(timeout=30)
    assert not app.exception and not app.error
    assert [tab.label for tab in app.tabs] == [
        "Scoreboard", "Calibration", "Fixture explorer", "Research explorer", "Methodology"]
    assert any("Variant" in item.value.columns for item in app.dataframe)
    assert any("ECE H" in item.value.columns and "Season" in item.value.columns
               for item in app.dataframe)
    app.radio(key="main_evaluation_split").set_value("test").run(timeout=30)
    assert not app.exception
    assert any("2024-25" in str(item.value) for item in app.markdown)


def test_cloud_missing_snapshot_has_informative_unavailable_state(tmp_path):
    entry = tmp_path / "deployment/streamlit_app.py"
    entry.parent.mkdir()
    shutil.copy(ROOT / "deployment/streamlit_app.py", entry)
    app = AppTest.from_file(str(entry)).run(timeout=30)
    assert not app.exception
    assert "snapshot is unavailable" in app.error[0].value
    assert len(app.tabs) == 0
