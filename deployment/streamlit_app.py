"""Community Cloud entry point: source imports, no install/path-root assumptions."""

from pathlib import Path
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgelab.dashboard.app import main
from edgelab.dashboard.deployment import BundleError, verify_bundle

try:
    with st.spinner("Checking the saved research snapshot…"):
        public_root = verify_bundle(ROOT / "deployment/public")
except BundleError:
    st.title("EdgeLab")
    st.error("The saved public research snapshot is unavailable or failed its integrity check.")
    st.info("Please try again later. A maintainer must restore the verified public bundle; no results are generated here.")
    st.stop()

main(public_root)
