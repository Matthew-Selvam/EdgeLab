"""Build a separate 2011–25 EPL results file from pinned older seasons.

The original canonical CSV and all existing evaluation outputs are read only.
Run: python -m edgelab.data.expand
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path

from edgelab.data.ingest import CSV_COLUMNS, _build_match_id
from edgelab.data.validators import derive_outcome
from edgelab.models.teams import TeamAliasMapper

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "docs/OPENFOOTBALL_EXPANSION_SOURCES.json"
RAW_DIR = ROOT / "data/raw/openfootball_expansion"
ORIGINAL = ROOT / "data/processed/premier_league_matches.csv"
OUTPUT = ROOT / "data/processed/premier_league_expanded.csv"
AUDIT = ROOT / "data/processed/expansion/ingestion_audit.json"
SEASONS = ("2011-12", "2012-13", "2013-14", "2014-15")
FROZEN_ORIGINAL_SHA256 = "db975a7f31eafe2848b5e7e8a56437d47ce6d5aa260462c52ee21964a5e1ccb9"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _date_in_season(value: str, season: str) -> bool:
    parsed = date.fromisoformat(value)
    start = int(season[:4])
    return date(start, 8, 1) <= parsed <= date(start + 1, 7, 31)


def validate_match(raw: object, season: str, source: str, index: int,
                   mapper: TeamAliasMapper) -> dict[str, str]:
    """Validate a completed EPL fixture and retain source names in output."""
    if not isinstance(raw, dict):
        raise ValueError("match is not an object")
    for field in ("date", "team1", "team2", "score"):
        if field not in raw:
            raise ValueError(f"missing {field}")
    when = raw["date"]
    if not isinstance(when, str):
        raise ValueError("date is not a string")
    try:
        if date.fromisoformat(when).isoformat() != when:
            raise ValueError("date is not ISO YYYY-MM-DD")
    except ValueError as exc:
        raise ValueError("invalid date") from exc
    if not _date_in_season(when, season):
        raise ValueError("date outside intended season")
    known = set(mapper.get_all_canonical_teams())
    names = []
    for field in ("team1", "team2"):
        name = raw[field]
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"invalid {field}")
        if name not in mapper._name_to_canonical:
            raise ValueError(f"unreviewed team identity: {name}")
        names.append(name)
    home, away = names
    if mapper.canonicalize(home) not in known or mapper.canonicalize(away) not in known:
        raise ValueError("unreviewed canonical team identity")
    if mapper.canonicalize(home) == mapper.canonicalize(away):
        raise ValueError("home and away resolve to the same team")
    score = raw["score"]
    if not isinstance(score, dict) or "ft" not in score:
        raise ValueError("missing full-time score")
    ft = score["ft"]
    if not isinstance(ft, list) or len(ft) != 2:
        raise ValueError("full-time score must contain two goals")
    if any(type(goals) is not int or goals < 0 for goals in ft):
        raise ValueError("goals must be non-negative integers")
    return {
        "match_id": _build_match_id(season, when, home, away),
        "competition": "Premier League", "season": season, "match_date": when,
        "home_team": home, "away_team": away, "home_goals": str(ft[0]),
        "away_goals": str(ft[1]), "outcome": derive_outcome(*ft).value,
        "source": source,
    }


def build_expanded_dataset(manifest_path: Path = MANIFEST, raw_dir: Path = RAW_DIR,
                           original_path: Path = ORIGINAL, output_path: Path = OUTPUT,
                           audit_path: Path = AUDIT) -> dict:
    """Validate every input before writing the expanded CSV and deterministic audit."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if tuple(item["season"] for item in manifest["files"]) != SEASONS:
        raise ValueError("expansion manifest must contain exactly the four approved seasons")
    revision = "e6744429ee395bc86f247348c6184bb08d4eb361"
    if manifest["revision"] != revision:
        raise ValueError("unexpected OpenFootball revision")
    mapper = TeamAliasMapper()
    original_bytes = original_path.read_bytes()
    if hashlib.sha256(original_bytes).hexdigest() != FROZEN_ORIGINAL_SHA256:
        raise ValueError("original canonical CSV hash differs from frozen research input")
    with original_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != CSV_COLUMNS:
            raise ValueError("original canonical schema changed")
        original = list(reader)
    if len(original) != 3800 or Counter(row["season"] for row in original) != {
            f"{year}-{str(year + 1)[-2:]}": 380 for year in range(2015, 2025)}:
        raise ValueError("original canonical dataset differs from the frozen 3,800 rows")
    existing_ids = {row["match_id"] for row in original}
    if len(existing_ids) != len(original):
        raise ValueError("duplicate original match IDs")
    accepted: list[dict[str, str]] = []
    lineage: list[dict] = []
    rejected: list[dict] = []
    source_audit: list[dict] = []
    seen_ids = set(existing_ids)
    seen_fixtures = {(row["season"], mapper.canonicalize(row["home_team"]),
                      mapper.canonicalize(row["away_team"])) for row in original}
    duplicates = 0
    for entry in manifest["files"]:
        season = entry["season"]
        path = raw_dir / entry["local_filename"]
        digest = _sha(path)
        if digest != entry["sha256"]:
            raise ValueError(f"source hash mismatch: {season}")
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("name") != f"English Premier League {season[:4]}/{season[-2:]}":
            raise ValueError(f"source competition or season label changed: {season}")
        matches = data.get("matches")
        if not isinstance(matches, list):
            raise ValueError(f"missing matches list: {season}")
        start = len(accepted)
        rejected_start = len(rejected)
        for index, raw in enumerate(matches):
            try:
                row = validate_match(raw, season, entry["local_filename"], index, mapper)
                fixture = (season, mapper.canonicalize(row["home_team"]),
                           mapper.canonicalize(row["away_team"]))
                if row["match_id"] in seen_ids or fixture in seen_fixtures:
                    duplicates += 1
                    raise ValueError("duplicate match ID or canonical fixture")
                seen_ids.add(row["match_id"])
                seen_fixtures.add(fixture)
                accepted.append(row)
                lineage.append({"match_id": row["match_id"], "source": entry["local_filename"],
                                "source_index": index, "source_sha256": digest,
                                "source_url": entry["url"]})
            except ValueError as exc:
                rejected.append({"season": season, "source": entry["local_filename"],
                                 "source_index": index, "reason": str(exc)})
        source_audit.append({"season": season, "source": entry["local_filename"],
                             "url": entry["url"], "sha256": digest,
                             "rows_read": len(matches), "accepted": len(accepted) - start,
                             "rejected": len(rejected) - rejected_start})
    audit = {
        "provider": manifest["provider"], "revision": revision,
        "license": manifest["license"], "original_sha256": hashlib.sha256(original_bytes).hexdigest(),
        "original_count": len(original), "new_count": len(accepted),
        "final_count": len(original) + len(accepted), "duplicate_count": duplicates,
        "rejected_count": len(rejected), "rejections": rejected,
        "sources": source_audit, "accepted_lineage": lineage,
    }
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n",
                          encoding="utf-8")
    if rejected or any(item["rows_read"] != 380 or item["accepted"] != 380
                       for item in source_audit):
        raise ValueError("expansion source validation failed; inspect ingestion_audit.json")
    accepted.sort(key=lambda row: (row["season"], row["match_date"],
                                   row["home_team"], row["away_team"]))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(accepted)
        writer.writerows(original)
    return audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Build separate historical EPL expansion")
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--original", type=Path, default=ORIGINAL)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--audit", type=Path, default=AUDIT)
    args = parser.parse_args()
    report = build_expanded_dataset(args.manifest, args.raw_dir, args.original,
                                    args.output, args.audit)
    print(f"Expanded EPL: {report['original_count']} + {report['new_count']} = "
          f"{report['final_count']}; rejected {report['rejected_count']}.")


if __name__ == "__main__":
    main()
