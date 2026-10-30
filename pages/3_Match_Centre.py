"""
Match Centre Page - Event-Level Tactical Intelligence.
Visualizes match event streams from StatsBomb Open Data:
Shot Maps, Passing Networks, Heatmaps, Progressive Passes, and xG Flow Timelines.
"""

import sys
import os
import streamlit as st
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.ui import setup_page_header, render_global_sidebar, render_csv_export_button
from data.loaders import load_sample_match_events, load_statsbomb_competitions, load_statsbomb_matches, load_statsbomb_events
from viz.pitches import plot_shot_map, plot_pass_network, plot_progressive_passes, plot_heatmap
from viz.interactive import plot_xg_match_timeline

setup_page_header("Match Centre", icon="⚡")
filters = render_global_sidebar()

st.title("⚡ Match Centre & Event Intelligence")
st.markdown("Pitch-level spatial analytics powered by high-resolution **StatsBomb Open Data**.")
st.divider()

# Load Featured Match
events, meta = load_sample_match_events()

# Match Header Banner
m_c1, m_c2, m_c3 = st.columns([1.5, 1, 1.5])
with m_c1:
    st.markdown(f"### 🇦🇷 {meta['home_team']}")
    st.markdown(f"**Score:** {meta['home_score']}")
with m_c2:
    st.markdown(f"<div style='text-align: center;'><h3>VS</h3><p>{meta['competition']} • {meta['stage']}</p><p>{meta['match_date']}</p></div>", unsafe_allow_html=True)
with m_c3:
    st.markdown(f"<div style='text-align: right;'><h3>{meta['away_team']} 🇫🇷</h3><p><b>Score:</b> {meta['away_score']}</p></div>", unsafe_allow_html=True)

st.divider()

# Interactive xG Match Flow Timeline
st.markdown("### ⏱️ Cumulative Expected Goals (xG) Flow Timeline")
fig_timeline = plot_xg_match_timeline(
    events,
    home_team=meta["home_team"],
    away_team=meta["away_team"],
    theme=filters["theme"]
)
st.plotly_chart(fig_timeline, use_container_width=True)

st.divider()

# Pitch Analytics Tabs
st.markdown("### 🏟️ Spatial Pitch Visualizations")
tab_shots, tab_pass, tab_prog, tab_heat = st.tabs([
    "🎯 Shot Map", "🕸️ Pass Network", "🏹 Progressive Passes", "🔥 Defensive Pressures Heatmap"
])

with tab_shots:
    st.markdown("##### Attacking Half Shot Quality Map")
    shot_team = st.radio("Filter Shots by Team", ["Both Teams", meta["home_team"], meta["away_team"]], horizontal=True)
    team_arg = None if shot_team == "Both Teams" else shot_team

    fig_shot = plot_shot_map(events, team=team_arg, theme=filters["theme"])
    st.pyplot(fig_shot)
    plt.close(fig_shot)

with tab_pass:
    st.markdown("##### Passing Connections & Average Player Shape")
    pass_team = st.selectbox("Select Team for Passing Network", [meta["home_team"], meta["away_team"]], index=0)
    min_passes = st.slider("Min Pass Connection Volume", 2, 8, 3)

    fig_pass = plot_pass_network(events, team=pass_team, min_pass_count=min_passes, theme=filters["theme"])
    st.pyplot(fig_pass)
    plt.close(fig_pass)

with tab_prog:
    st.markdown("##### Progressive Ball Movement Vectors")
    prog_team = st.radio("Progressive Passes for", [meta["home_team"], meta["away_team"]], horizontal=True, key="prog_team_radio")

    fig_prog = plot_progressive_passes(events, team=prog_team, theme=filters["theme"])
    st.pyplot(fig_prog)
    plt.close(fig_prog)

with tab_heat:
    st.markdown("##### Territorial Pressure & Defensive Action Heatmap")
    heat_player = st.selectbox("Select Player for Pressure Heatmap", ["All Players"] + sorted(events["player"].dropna().unique().tolist()))
    player_arg = None if heat_player == "All Players" else heat_player

    fig_heat = plot_heatmap(events, player=player_arg, event_type="Pressure", theme=filters["theme"])
    st.pyplot(fig_heat)
    plt.close(fig_heat)

st.divider()
render_csv_export_button(events, filename=f"match_{meta['match_id']}_events.csv", label="📥 Export Match Event Stream (CSV)")
