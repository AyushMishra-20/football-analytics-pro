"""
Shared UI Components, Styling, Global Sidebar Filters, and Export Helpers.
"""

from typing import Dict, Any, Tuple
import streamlit as st
import pandas as pd
from data.loaders import load_unified_player_season_stats, load_unified_team_season_stats
from metrics.per90 import compute_per90_metrics, apply_possession_adjustment, filter_sample_size
from metrics.percentiles import compute_positional_percentiles


def setup_page_header(page_title: str, icon: str = "⚽"):
    """Configures page options and loads custom responsive CSS.

    When the app is launched via dashboard/enhanced_app.py (Streamlit Cloud),
    st.set_page_config() is already called by the shim.  Streamlit raises
    StreamlitSetPageConfigMustBeFirstCommandError on a second call, so we
    swallow that specific exception here to stay compatible with both
    entrypoints (direct app.py run and the shim).
    """
    try:
        st.set_page_config(
            page_title=f"{page_title} | Football Analytics Pro",
            page_icon=icon,
            layout="wide",
            initial_sidebar_state="expanded",
        )
    except Exception:
        # Already configured by the navigation shim — safe to ignore.
        pass

    theme = st.session_state.get("theme", "dark")
    bg = "#0f172a" if theme == "dark" else "#f8fafc"
    card_bg = "#1e293b" if theme == "dark" else "#ffffff"
    text_color = "#f8fafc" if theme == "dark" else "#0f172a"
    sub_color = "#94a3b8" if theme == "dark" else "#64748b"
    border_color = "#334155" if theme == "dark" else "#e2e8f0"

    st.markdown(f"""
    <style>
        .stApp {{
            background-color: {bg};
            color: {text_color};
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}
        .metric-card {{
            background-color: {card_bg};
            border: 1px solid {border_color};
            border-radius: 12px;
            padding: 1.25rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }}
        .metric-title {{
            color: {sub_color};
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        .metric-big-val {{
            color: {text_color};
            font-size: 2.1rem;
            font-weight: 700;
            margin: 0.2rem 0;
        }}
        .metric-sub {{
            color: #38bdf8;
            font-size: 0.85rem;
            font-weight: 500;
        }}
        .badge {{
            display: inline-block;
            padding: 0.25rem 0.6rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            background-color: #0284c7;
            color: white;
            margin-right: 0.4rem;
        }}
    </style>
    """, unsafe_allow_html=True)


def render_global_sidebar() -> Dict[str, Any]:
    """
    Renders standardized sidebar with persistent session filters:
    League, Season, Position, Min Minutes, and Theme toggle.
    """
    # Logo: using text header (avoids broken-image on cloud due to network fetch)
    st.sidebar.markdown("## ⚽ Football Analytics Pro")
    st.sidebar.caption("Portfolio-Grade Scouting & Match Intelligence")
    st.sidebar.divider()

    # Theme selector
    if "theme" not in st.session_state:
        st.session_state["theme"] = "dark"

    theme_choice = st.sidebar.radio("Appearance Theme", ["Dark Mode", "Light Mode"], index=0 if st.session_state["theme"] == "dark" else 1)
    st.session_state["theme"] = "dark" if theme_choice == "Dark Mode" else "light"

    st.sidebar.markdown("#### 🎯 Global Filters")

    # League Filter
    leagues = ["All Leagues", "Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1", "Champions League"]
    if "selected_league" not in st.session_state:
        st.session_state["selected_league"] = "All Leagues"
    selected_league = st.sidebar.selectbox("League", leagues, index=leagues.index(st.session_state["selected_league"]))
    st.session_state["selected_league"] = selected_league

    # Season Filter
    seasons = ["All Seasons", "2023/2024", "2024/2025"]
    if "selected_season" not in st.session_state:
        st.session_state["selected_season"] = "2023/2024"
    selected_season = st.sidebar.selectbox("Season", seasons, index=seasons.index(st.session_state["selected_season"]))
    st.session_state["selected_season"] = selected_season

    # Position Group Filter
    positions = ["All Positions", "FW", "MF", "DF", "GK"]
    if "selected_position" not in st.session_state:
        st.session_state["selected_position"] = "All Positions"
    selected_position = st.sidebar.selectbox("Position Group", positions, index=positions.index(st.session_state["selected_position"]))
    st.session_state["selected_position"] = selected_position

    # Minimum Minutes Slider (Default 900 minutes)
    if "min_minutes" not in st.session_state:
        st.session_state["min_minutes"] = 900
    min_minutes = st.sidebar.slider("Min Minutes Filter", min_value=90, max_value=2500, value=st.session_state["min_minutes"], step=90)
    st.session_state["min_minutes"] = min_minutes

    st.sidebar.divider()
    st.sidebar.caption("Data: StatsBomb Open Data & FBref/Transfermarkt Standardized")

    return {
        "league": selected_league,
        "season": selected_season,
        "position": selected_position,
        "min_minutes": min_minutes,
        "theme": st.session_state["theme"]
    }


def get_filtered_players(filters: Dict[str, Any]) -> pd.DataFrame:
    """Loads and enriches players according to global sidebar filters."""
    raw = load_unified_player_season_stats(
        league=filters["league"],
        season=filters["season"],
        min_minutes=0
    )

    enriched = compute_per90_metrics(raw)
    enriched = apply_possession_adjustment(enriched)
    enriched = compute_positional_percentiles(enriched)

    # Filter minutes
    filtered = filter_sample_size(enriched, min_minutes=filters["min_minutes"])

    if filters["position"] != "All Positions":
        filtered = filtered[filtered["position_group"] == filters["position"]]

    return filtered.reset_index(drop=True)


def render_csv_export_button(df: pd.DataFrame, filename: str = "export_data.csv", label: str = "📥 Export to CSV"):
    """Renders a standard Streamlit CSV download button."""
    if df.empty:
        st.info("No data available to export.")
        return
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=label,
        data=csv_bytes,
        file_name=filename,
        mime="text/csv"
    )
