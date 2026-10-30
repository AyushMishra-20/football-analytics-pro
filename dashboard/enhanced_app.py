"""
Football Analytics Pro - Streamlit Cloud Entrypoint Shim.

This file is permanently locked as the entrypoint on Streamlit Cloud
(dashboard/enhanced_app.py). It uses st.navigation() with absolute
Path-resolved st.Page() objects so that Streamlit finds the correct
pages/ directory regardless of where this shim lives in the repo.

DO NOT use exec/compile here — that breaks Streamlit's MPA page discovery.
"""

from pathlib import Path
import streamlit as st

# Resolve repository root (one level up from dashboard/)
ROOT = Path(__file__).resolve().parent.parent

# ── Must be the very first Streamlit call ──────────────────────────────────────
st.set_page_config(
    page_title="Football Analytics Pro",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Build navigation using absolute paths ──────────────────────────────────────
# st.Page() with a filesystem path makes Streamlit load the file directly,
# bypassing the relative-pages/ discovery that breaks cross-directory runs.
nav = st.navigation(
    [
        st.Page(str(ROOT / "app.py"),                          title="Home Hub",        icon="⚽", default=True),
        st.Page(str(ROOT / "pages" / "1_Player_Analysis.py"), title="Player Analysis",  icon="👤"),
        st.Page(str(ROOT / "pages" / "2_Team_Analysis.py"),   title="Team Analysis",    icon="🛡️"),
        st.Page(str(ROOT / "pages" / "3_Match_Centre.py"),    title="Match Centre",     icon="⚡"),
        st.Page(str(ROOT / "pages" / "4_Scouting.py"),        title="Scouting Room",    icon="💎"),
        st.Page(str(ROOT / "pages" / "5_Predictions.py"),     title="Predictions Lab",  icon="🔮"),
        st.Page(str(ROOT / "pages" / "6_Methodology.py"),     title="Methodology",      icon="📖"),
    ]
)

nav.run()
