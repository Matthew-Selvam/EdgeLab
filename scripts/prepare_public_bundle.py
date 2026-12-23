"""Copy the reviewed CC0-results-only public snapshot, without running models."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgelab.dashboard.deployment import build_bundle

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "deployment/public")
    args = parser.parse_args()
    build_bundle(args.source_root, args.output)
    print("Verified public snapshot: ten pinned results-only files. No odds accessed.")
