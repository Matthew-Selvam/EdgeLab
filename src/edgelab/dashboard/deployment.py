"""Explicit public results-only snapshot; never read odds or run models."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REVISION = "e6744429ee395bc86f247348c6184bb08d4eb361"
# All hashes are frozen existing outputs, not values computed by the web app.
FILES = {
    "premier_league_matches.csv": "db975a7f31eafe2848b5e7e8a56437d47ce6d5aa260462c52ee21964a5e1ccb9",
    "premier_league_expanded.csv": "bfd462a1578d2428ca677e083153ebb7c981d308ee2a741082a51b000733f2ca",
    "predictions/predictions.csv": "22fb97231cdcb4e8b9f60500c9ed0b65cee62d2e04b604617fe4c88f6e0f4927",
    "predictions/metrics.json": "591319922d52dbb6aef7121620bcc3d14f2075e47797467576e39fc70e289ad4",
    "robustness/metrics.json": "ad6dc39eacf52217c999664ad3e35951683eda4e2a927f3e2bb392f695be0ccd",
    "robustness/season_metrics.csv": "1a48e251c756de945aa488fe9c590de293032710b08f88ceb7c73b3742b52355",
    "robustness/reliability_bins.csv": "f4f61cd297d5ef188ca01108daa0c2ee621ab40a9a8b8aa63c440afa4c590964",
    "calibration/metrics.json": "17a6dcc65e994540b9607a329c925839c8e64bf981fce556fb35a3a4cce58958",
    "calibration/calibrated_predictions.csv": "3a11afbfb362ab80a406cf2d55af9830e504f50840b1dcebb0b797c2b4c02343",
    "calibration/reliability_bins.csv": "dd069b4e63a760c7dd9c6d421725503ca3fdce992feffc66cc258390347b1e3c",
}


class BundleError(ValueError):
    """A public snapshot is missing, changed, or contains unapproved material."""


def manifest() -> dict:
    return {
        "schema_version": 1,
        "research_release": "v0.3.0",
        "source": "OpenFootball football.json",
        "source_revision": REVISION,
        "source_license": "CC0-1.0",
        "source_license_url": f"https://github.com/openfootball/football.json/blob/{REVISION}/LICENSE.md",
        "source_manifests": ["docs/OPENFOOTBALL_SOURCES.json", "docs/OPENFOOTBALL_EXPANSION_SOURCES.json"],
        "files": FILES,
        "excluded": "Football-Data odds and all fixture-level market derivatives; no live forecasts",
    }


def verify_bundle(root: Path) -> Path:
    """Fail closed on missing/changed/extra files, including symlinks."""
    try:
        if root.is_symlink():
            raise BundleError("Public snapshot must not be a symlink.")
        if json.loads((root / "manifest.json").read_text()) != manifest():
            raise BundleError("Public snapshot manifest differs from the approved results-only manifest.")
        expected = {"manifest.json"} | {f"data/processed/{name}" for name in FILES}
        paths = list(root.rglob("*"))
        if any(p.is_symlink() for p in paths):
            raise BundleError("Public snapshot must not contain symlinks.")
        actual = {p.relative_to(root).as_posix() for p in paths if p.is_file()}
        if actual != expected:
            raise BundleError("Public snapshot has missing or unapproved files.")
        for name, sha in FILES.items():
            if hashlib.sha256((root / "data/processed" / name).read_bytes()).hexdigest() != sha:
                raise BundleError(f"Public snapshot checksum mismatch: {name}")
    except (OSError, ValueError) as exc:
        if isinstance(exc, BundleError):
            raise
        raise BundleError("Public research snapshot is unavailable or unreadable.") from exc
    return root


def build_bundle(source: Path, output: Path) -> None:
    """Copy only the ten pinned public files; validate everything before writing."""
    if output.is_symlink() or source.resolve() == output.resolve():
        raise BundleError("Public snapshot output must be separate from the research checkout.")
    contents = {}
    for name, sha in FILES.items():
        path = source / "data/processed" / name
        data = path.read_bytes()
        if path.is_symlink() or hashlib.sha256(data).hexdigest() != sha:
            raise BundleError(f"Frozen source checksum mismatch: {name}")
        contents[f"data/processed/{name}"] = data
    contents["manifest.json"] = (json.dumps(manifest(), indent=2, sort_keys=True) + "\n").encode()
    if output.exists():
        expected = set(contents)
        if any(p.is_symlink() or (p.is_file() and p.relative_to(output).as_posix() not in expected)
               for p in output.rglob("*")):
            raise BundleError("Refusing to build into a snapshot containing unapproved files.")
    for name, data in contents.items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    verify_bundle(output)
