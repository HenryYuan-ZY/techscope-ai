"""Keep shared demo activity scoped to the current browser session."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import streamlit as st


def demo_enabled():
    return os.environ.get("TECHSCOPE_PUBLIC_DEMO") == "1"


def session_database():
    if not demo_enabled():
        return None
    if "demo_database_dir" not in st.session_state:
        st.session_state.demo_database_dir = TemporaryDirectory(prefix="techscope-demo-")
    return Path(st.session_state.demo_database_dir.name) / "runs.sqlite3"
