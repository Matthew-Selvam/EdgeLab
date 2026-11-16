"""Fetch only the four pinned, historical EPL expansion inputs."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    manifest = json.loads((ROOT / "docs/OPENFOOTBALL_EXPANSION_SOURCES.json").read_text())
    destination = ROOT / "data/raw/openfootball_expansion"
    pending = []
    receipt = []
    for entry in manifest["files"]:
        path = destination / entry["local_filename"]
        if path.exists():
            data = path.read_bytes()
            retrieved_at = "already present; original retrieval time unavailable"
        else:
            with urlopen(entry["url"], timeout=60) as response:
                data = response.read()
            retrieved_at = datetime.now(timezone.utc).isoformat()
            pending.append((path, data))
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError(f"Source hash mismatch: {entry['season']}; no files written")
        receipt.append({
            "season": entry["season"], "source_url": entry["url"],
            "local_file": str(path.relative_to(ROOT)), "sha256": entry["sha256"],
            "retrieved_at_utc": retrieved_at,
        })
    destination.mkdir(parents=True, exist_ok=True)
    for path, data in pending:
        with path.open("xb") as output:
            output.write(data)
    receipt_path = ROOT / "data/processed/expansion/source_acquisition.json"
    if not receipt_path.exists():
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_path.write_text(json.dumps({"revision": manifest["revision"],
                                            "files": receipt}, indent=2) + "\n")
    print(f"Verified {len(receipt)} pinned expansion files; downloaded {len(pending)} missing.")


if __name__ == "__main__":
    main()
