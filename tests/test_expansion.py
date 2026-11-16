"""Pinned EPL expansion checks, kept separate from the frozen evaluation."""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path

import pytest

from edgelab.data.expand import (MANIFEST, ORIGINAL, RAW_DIR, SEASONS,
                                 build_expanded_dataset, validate_match)
from edgelab.models.teams import TeamAliasMapper

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def example() -> dict:
    return {"date": "2011-08-13", "team1": "Blackburn Rovers",
            "team2": "Bolton Wanderers", "score": {"ft": [2, 1]}}


def test_new_clubs_have_explicit_reviewed_identities() -> None:
    mapper = TeamAliasMapper()
    for source, expected in {
        "Blackburn Rovers": "Blackburn Rovers",
        "Bolton Wanderers": "Bolton Wanderers",
        "Queens Park Rangers": "Queens Park Rangers",
        "Reading FC": "Reading",
        "Wigan Athletic": "Wigan Athletic",
    }.items():
        assert source in mapper._name_to_canonical
        assert mapper.canonicalize(source) == expected
        assert mapper.canonical_id(source) == mapper.canonical_id(expected)


def test_each_pinned_input_has_expected_hash_and_380_completed_matches() -> None:
    manifest = json.loads(MANIFEST.read_text())
    assert manifest["revision"] == "e6744429ee395bc86f247348c6184bb08d4eb361"
    assert tuple(item["season"] for item in manifest["files"]) == SEASONS
    for item in manifest["files"]:
        data = (RAW_DIR / item["local_filename"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == item["sha256"]
        assert len(json.loads(data)["matches"]) == 380
        assert item["url"].endswith(item["upstream_filename"])


@pytest.mark.parametrize(("change", "reason"), [
    ({"date": "2011-02-29"}, "invalid date"),
    ({"date": "2012-08-13"}, "outside intended season"),
    ({"score": {}}, "missing full-time score"),
    ({"score": {"ft": [-1, 0]}}, "non-negative integers"),
    ({"score": {"ft": [1.0, 0]}}, "non-negative integers"),
    ({"team2": "Blackburn Rovers"}, "same team"),
    ({"team2": "Unknown FC"}, "unreviewed team"),
])
def test_invalid_source_rows_are_rejected(example, change, reason) -> None:
    with pytest.raises(ValueError, match=reason):
        validate_match({**example, **change}, "2011-12", "2011-12.json", 0,
                       TeamAliasMapper())


def test_ids_outcomes_and_source_names_are_deterministic(example) -> None:
    first = validate_match(example, "2011-12", "2011-12.json", 0, TeamAliasMapper())
    assert first == validate_match(example, "2011-12", "2011-12.json", 0,
                                   TeamAliasMapper())
    assert first["match_id"] == "EPL_2011-12_2011-08-13_blackburnrovers_vs_boltonwanderers"
    assert first["outcome"] == "H"
    assert first["source"] == "2011-12.json"


def test_real_expansion_repeats_and_preserves_original_rows(tmp_path: Path) -> None:
    output = tmp_path / "expanded.csv"
    audit = tmp_path / "audit.json"
    first = build_expanded_dataset(output_path=output, audit_path=audit)
    output_hash = hashlib.sha256(output.read_bytes()).hexdigest()
    audit_hash = hashlib.sha256(audit.read_bytes()).hexdigest()
    second = build_expanded_dataset(output_path=output, audit_path=audit)
    assert first == second
    assert hashlib.sha256(output.read_bytes()).hexdigest() == output_hash
    assert hashlib.sha256(audit.read_bytes()).hexdigest() == audit_hash
    assert first["final_count"] == 5320
    assert first["duplicate_count"] == first["rejected_count"] == 0
    assert len(first["accepted_lineage"]) == 1520
    assert {row["source"] for row in first["accepted_lineage"]} == {
        f"{season}.json" for season in SEASONS}
    with ORIGINAL.open(newline="") as handle:
        old_rows = list(csv.DictReader(handle))
    with output.open(newline="") as handle:
        new_rows = list(csv.DictReader(handle))
    assert len(new_rows) == 5320
    assert new_rows[1520:] == old_rows
    assert {row["competition"] for row in new_rows} == {"Premier League"}
    assert {row["outcome"] for row in new_rows} == {"H", "D", "A"}
    assert len({row["match_id"] for row in new_rows}) == 5320


@pytest.mark.parametrize("different_date", [False, True])
def test_duplicate_source_fixture_fails_without_creating_dataset(
        tmp_path: Path, different_date: bool) -> None:
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    manifest = json.loads(MANIFEST.read_text())
    for item in manifest["files"]:
        raw = (RAW_DIR / item["local_filename"]).read_bytes()
        if item["season"] == "2011-12":
            data = json.loads(raw)
            duplicate = dict(data["matches"][0])
            if different_date:
                duplicate["date"] = "2011-08-14"
            data["matches"][1] = duplicate
            raw = json.dumps(data).encode()
            item["sha256"] = hashlib.sha256(raw).hexdigest()
        (raw_dir / item["local_filename"]).write_bytes(raw)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest))
    output = tmp_path / "expanded.csv"
    audit_path = tmp_path / "audit.json"
    with pytest.raises(ValueError, match="validation failed"):
        build_expanded_dataset(manifest_path, raw_dir, ORIGINAL, output, audit_path)
    assert not output.exists()
    audit = json.loads(audit_path.read_text())
    assert audit["duplicate_count"] == 1
    assert audit["rejected_count"] == 1
    assert "duplicate" in audit["rejections"][0]["reason"]


def test_acquisition_reuses_verified_raw_and_refuses_changed_file(tmp_path, monkeypatch) -> None:
    script = ROOT / "scripts/fetch_openfootball_expansion.py"
    spec = importlib.util.spec_from_file_location("fetch_expansion", script)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "ROOT", tmp_path)
    (tmp_path / "docs").mkdir()
    raw = b'{"name":"test","matches":[]}'
    (tmp_path / "docs/OPENFOOTBALL_EXPANSION_SOURCES.json").write_text(json.dumps({
        "revision": "pinned", "files": [{
            "season": "2011-12", "local_filename": "2011-12.json",
            "url": "https://example.invalid/pinned/2011-12/en.1.json",
            "sha256": hashlib.sha256(raw).hexdigest(),
        }]
    }))
    monkeypatch.setattr(module, "urlopen", lambda *args, **kwargs: io.BytesIO(raw))
    module.main()
    path = tmp_path / "data/raw/openfootball_expansion/2011-12.json"
    assert path.read_bytes() == raw
    receipt = tmp_path / "data/processed/expansion/source_acquisition.json"
    assert json.loads(receipt.read_text())["files"][0]["sha256"] == hashlib.sha256(raw).hexdigest()
    monkeypatch.setattr(module, "urlopen", lambda *args, **kwargs:
                        pytest.fail("verified source must not be downloaded again"))
    module.main()
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="hash mismatch"):
        module.main()
    assert path.read_bytes() == b"changed"
