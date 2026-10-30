"""
Team Tactical & Dominance Analysis Page.
Examines pressing intensity (PPDA), field tilt, possession-adjusted shots,
and team tactical style cards.
"""

import sys
import os
import streamlit as st
import pandas as pd
import plotly.express as px

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.ui import setup_page_header, render_global_sidebar, render_csv_export_button
from data.loaders import load_unified_team_season_stats
from scouting.team_profiling import generate_team_style_profile
from viz.theme import get_theme

setup_page_header("Team Analysis", icon="🛡️")
filters = render_global_sidebar()
th = get_theme(filters["theme"])

st.title("🛡️ Team Tactical & Dominance Profiling")
st.markdown("Detailed tactical profiling: Pressing intensity (PPDA), Field Tilt, and Expected Goal Differential.")
st.divider()

teams_df = load_unified_team_season_stats(league=filters["league"], season=filters["season"])

if teams_df.empty:
    st.warning("No team data found matching selected league filter. Select 'All Leagues' in the sidebar.")
    st.stop()

# Team selector
team_names = sorted(teams_df["team"].unique())
sel_c1, sel_c2 = st.columns([2, 2])
with sel_c1:
    default_team_idx = team_names.index("Manchester City") if "Manchester City" in team_names else 0
    selected_team = st.selectbox("Select Team to Profile", team_names, index=default_team_idx)

# Tactical Profile Card
profile = generate_team_style_profile(selected_team, teams_df)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Pressing Intensity</div>
        <div class="metric-big-val">{profile['ppda']} PPDA</div>
        <div class="metric-sub">{profile['pressing']['label']}</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Territorial Field Tilt</div>
        <div class="metric-big-val">{profile['field_tilt']}%</div>
        <div class="metric-sub">{profile['buildup']['label']}</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Average Possession</div>
        <div class="metric-big-val">{profile['possession_avg']}%</div>
        <div class="metric-sub">{profile['directness']['label']}</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Net xG Difference</div>
        <div class="metric-big-val">{profile['xg_difference']:+.1f}</div>
        <div class="metric-sub">Rating: {profile['dominance']['label']}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("### 📋 Tactical Identity Dossier")
tc1, tc2 = st.columns(2)
with tc1:
    st.info(f"**Pressing Structure:** {profile['pressing']['description']}")
    st.info(f"**Build-Up Mechanism:** {profile['buildup']['description']}")
with tc2:
    st.info(f"**Transition Directness:** {profile['directness']['description']}")
    xg_rank_text = "Positive goal expectation exceeding opponents consistently." if profile['xg_difference'] > 0 else "Net negative goal expectation; concedes more high-probability chances than generated."
    st.info(f"**Expected Goal Differential:** {xg_rank_text}")

st.divider()

# Macro Quadrant Analysis
st.markdown("### 🧭 League Tactical Landscape: Pressing Intensity vs Field Tilt")
fig_quad = px.scatter(
    teams_df,
    x="field_tilt",
    y="ppda",
    text="team",
    color="league" if "league" in teams_df.columns else None,
    hover_data=["matches", "xg_difference", "possession_avg"],
    title="Tactical Quadrants: Territorial Dominance (Field Tilt) vs Defensive Line Height (Inverted PPDA)",
    template=th["plotly_template"]
)

# Invert Y-axis because lower PPDA = higher pressing
fig_quad.update_yaxes(autorange="reversed", title="PPDA (Lower = More Aggressive Press)")
fig_quad.update_xaxes(title="Field Tilt % (Share of Final-Third Passes)")
fig_quad.update_traces(textposition="top center", marker=dict(size=12))

# Median quadrant crosshairs
fig_quad.add_vline(x=teams_df["field_tilt"].median(), line_dash="dash", line_color=th["pitch_lines"])
fig_quad.add_hline(y=teams_df["ppda"].median(), line_dash="dash", line_color=th["pitch_lines"])

fig_quad.update_layout(
    paper_bgcolor=th["bg_color"],
    plot_bgcolor=th["bg_color"],
    margin=dict(l=40, r=40, t=50, b=40)
)
st.plotly_chart(fig_quad, use_container_width=True)

st.divider()
render_csv_export_button(teams_df, filename="teams_tactical_data.csv", label="📥 Export Team Tactical Data (CSV)")
