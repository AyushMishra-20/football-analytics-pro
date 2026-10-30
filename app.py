"""
Football Analytics Pro - Flagship Home & Command Hub.
Portfolio-grade football analytics platform powered by StatsBomb Open Data,
calibrated machine learning models, and advanced tactical metrics.
"""

import sys
import os
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# Ensure project root is in Python path so imports resolve from either
# entrypoint (app.py directly, or dashboard/enhanced_app.py shim).
_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(_ROOT))

from utils.ui import setup_page_header, render_global_sidebar, get_filtered_players, render_csv_export_button
from data.loaders import load_unified_team_season_stats
from viz.interactive import plot_scatter_outliers, plot_league_table
from viz.theme import get_theme

# Page setup
setup_page_header("Home Hub", icon="⚽")
filters = render_global_sidebar()
th = get_theme(filters["theme"])

# Main Header Banner
st.title("⚽ Football Analytics Pro")
st.markdown("""
Welcome to **Football Analytics Pro** — an elite, portfolio-grade football intelligence platform
combining **StatsBomb Open Data**, **calibrated xG models**, **Dixon-Coles outcome forecasting**,
and **algorithmic scouting engines**.
""")

st.divider()

# Load Data
players_df = get_filtered_players(filters)
teams_df = load_unified_team_season_stats(league=filters["league"], season=filters["season"])

# Key Ecosystem Metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Active Database Pool</div>
        <div class="metric-big-val">{len(players_df)}</div>
        <div class="metric-sub">Filter: ≥{filters['min_minutes']} mins</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    total_goals = players_df["goals"].sum() if "goals" in players_df.columns else 0
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Total Goals Tracked</div>
        <div class="metric-big-val">{total_goals}</div>
        <div class="metric-sub">Across 5 European Leagues</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_xg = players_df["xg_per90"].mean() if "xg_per90" in players_df.columns else 0.25
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Mean xG / 90</div>
        <div class="metric-big-val">{avg_xg:.2f}</div>
        <div class="metric-sub">Filtered Positional Benchmark</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Predictive Models</div>
        <div class="metric-big-val">4 Active</div>
        <div class="metric-sub">xG • Dixon-Coles • Elo • KNN</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("### 📊 Interactive Macro Performance Explorer")

if players_df.empty:
    st.warning("No players match the current filters. Lower the minimum minutes slider or select 'All Leagues' in the sidebar.")
else:
    tab1, tab2 = st.tabs(["🎯 Outlier Scatter Matrix", "🏆 Tactical League Standings"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            x_metric = st.selectbox(
                "X-Axis Metric",
                ["xg_per90", "progressive_passes_per90", "progressive_carries_per90", "pass_accuracy", "tackles_interceptions_padj_per90"],
                index=0
            )
        with c2:
            y_metric = st.selectbox(
                "Y-Axis Metric",
                ["goals_per90", "assists_per90", "xa_per90", "key_passes_per90", "xg_chain_per90"],
                index=0
            )

        scatter_fig = plot_scatter_outliers(
            players_df,
            x_col=x_metric,
            y_col=y_metric,
            label_col="player",
            color_col="position_group",
            theme=filters["theme"]
        )
        st.plotly_chart(scatter_fig, use_container_width=True)

    with tab2:
        st.markdown("##### Season Standings with Expected Goal Differential & PPDA")
        table_fig = plot_league_table(teams_df, theme=filters["theme"])
        st.plotly_chart(table_fig, use_container_width=True)

# Navigation Hub
st.divider()
st.markdown("### 🚀 Platform Modules")
mc1, mc2, mc3 = st.columns(3)

with mc1:
    st.markdown("#### 👤 Player Analysis")
    st.markdown("Deep dive into individual shot maps, percentiles, pizza charts, and side-by-side comparison.")
    st.page_link(str(_ROOT / "pages" / "1_Player_Analysis.py"), label="Explore Player Profiles →", icon="🔍")

with mc2:
    st.markdown("#### 🏟️ Team & Match Centre")
    st.markdown("Inspect match event streams, passing networks, heatmaps, and live xG timelines from StatsBomb.")
    st.page_link(str(_ROOT / "pages" / "3_Match_Centre.py"), label="Open Match Centre →", icon="⚡")

with mc3:
    st.markdown("#### 🔭 Scouting & Predictions")
    st.markdown("Find hidden gems, build custom shortlists, and simulate match scorelines with Dixon-Coles.")
    st.page_link(str(_ROOT / "pages" / "4_Scouting.py"), label="Launch Scouting Room →", icon="💎")

st.divider()
render_csv_export_button(players_df, filename="football_analytics_pro_players.csv", label="📥 Export Current Master Dataset (CSV)")
