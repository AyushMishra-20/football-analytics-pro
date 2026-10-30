"""
Scouting & Decision Support Page.
Features custom multi-criteria Shortlist Builder and 'Hidden Gems' value detector.
"""

import sys
import os
import streamlit as st
import pandas as pd
import plotly.express as px

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.ui import setup_page_header, render_global_sidebar, render_csv_export_button
from data.loaders import load_unified_player_season_stats
from scouting.shortlist import build_scouting_shortlist
from scouting.hidden_gems import find_hidden_gems
from viz.theme import get_theme

setup_page_header("Scouting Room", icon="💎")
filters = render_global_sidebar()
th = get_theme(filters["theme"])

st.title("💎 Scouting Room & Recruitment Intelligence")
st.markdown("Algorithmic shortlist generation, contract tracking, and undervalued player discovery.")
st.divider()

raw_players = load_unified_player_season_stats()

tab_shortlist, tab_gems = st.tabs(["📋 Custom Shortlist Builder", "✨ Hidden Gems Finder"])

# --- Tab 1: Shortlist Builder ---
with tab_shortlist:
    st.markdown("#### 🎯 Recruitment Criteria")
    f_c1, f_c2, f_c3 = st.columns(3)

    with f_c1:
        age_range = st.slider("Age Window", 16, 36, (18, 25), key="scout_age")
        max_val_m = st.slider("Maximum Transfer Budget (€M)", 5, 200, 75, step=5, key="scout_val")

    with f_c2:
        pos_choice = st.multiselect("Target Position Group", ["FW", "MF", "DF", "GK"], default=["FW", "MF", "DF"])
        contract_max = st.selectbox("Contract Expiry Year Ceiling", [2025, 2026, 2027, 2028, 2029, 2030], index=3)

    with f_c3:
        min_prog_passes = st.slider("Min Progressive Passes / 90", 0.0, 10.0, 2.0, step=0.5)
        min_minutes = st.slider("Min Minutes Played", 180, 2000, 600, step=90, key="scout_min")

    shortlist = build_scouting_shortlist(
        raw_players,
        min_age=age_range[0],
        max_age=age_range[1],
        positions=pos_choice if pos_choice else None,
        min_minutes=min_minutes,
        max_market_value_eur=float(max_val_m * 1e6),
        max_contract_expiry_year=contract_max,
        min_prog_passes=min_prog_passes
    )

    st.markdown(f"##### Identified Candidates ({len(shortlist)} matching criteria)")

    if shortlist.empty:
        st.info("No candidates currently meet all specified recruitment criteria. Relax filters to expand candidates.")
    else:
        disp_cols = ["player", "team", "league", "age", "position_group", "recruitment_score", "market_value_eur", "contract_expiry_year", "goals_per90", "xg_per90", "progressive_passes_per90", "progressive_carries_per90"]
        styled_df = shortlist[[c for c in disp_cols if c in shortlist.columns]].copy()
        styled_df["market_value_eur"] = styled_df["market_value_eur"].apply(lambda v: f"€{v/1e6:.1f}M")
        styled_df.columns = [c.replace("_", " ").title() for c in styled_df.columns]

        st.dataframe(styled_df, hide_index=True, use_container_width=True)
        render_csv_export_button(shortlist, filename="recruitment_shortlist.csv", label="📥 Export Shortlist (CSV)")


# --- Tab 2: Hidden Gems ---
with tab_gems:
    st.markdown("#### ✨ Hidden Gems (Value vs Performance Delta)")
    st.markdown("""
    Detects market inefficiencies by finding players whose **Performance Percentile**
    drastically exceeds their **Market Valuation Percentile**.
    """)

    g_c1, g_c2 = st.columns(2)
    with g_c1:
        min_delta = st.slider("Minimum Percentile Delta (Performance - Market Value)", 10.0, 60.0, 20.0, step=5.0)
    with g_c2:
        max_gem_val_m = st.slider("Max Market Value (€M)", 10, 150, 60, step=5, key="gem_val_slider")

    gems_df = find_hidden_gems(
        raw_players,
        min_minutes=500,
        min_gem_delta=min_delta,
        max_market_value_eur=float(max_gem_val_m * 1e6)
    )

    if gems_df.empty:
        st.info("No hidden gems found with current threshold. Try lowering the minimum percentile delta.")
    else:
        st.markdown(f"##### Top Value Opportunities ({len(gems_df)} players identified)")

        # Scatter plot of Market Value Percentile vs Performance Percentile
        fig_gems = px.scatter(
            gems_df,
            x="market_value_pctile",
            y="performance_pctile",
            text="player",
            color="position_group",
            size="gem_delta",
            hover_data=["team", "age", "market_value_eur"],
            title="Performance Percentile vs Market Valuation Percentile (Bubble Size = Gem Delta)",
            template=th["plotly_template"]
        )
        fig_gems.add_trace(px.line(x=[0, 100], y=[0, 100]).data[0])
        fig_gems.update_traces(textposition="top center")
        fig_gems.update_xaxes(title="Market Value Percentile (Lower = Cheaper)")
        fig_gems.update_yaxes(title="Composite Performance Percentile (Higher = Better)")
        fig_gems.update_layout(paper_bgcolor=th["bg_color"], plot_bgcolor=th["bg_color"])
        st.plotly_chart(fig_gems, use_container_width=True)

        # Formatted Table
        disp_gem_cols = ["player", "team", "age", "position_group", "performance_pctile", "market_value_pctile", "gem_delta", "market_value_eur", "contract_expiry_year", "scouting_tier"]
        view_df = gems_df[[c for c in disp_gem_cols if c in gems_df.columns]].copy()
        view_df["market_value_eur"] = view_df["market_value_eur"].apply(lambda v: f"€{v/1e6:.1f}M")
        view_df.columns = [c.replace("_", " ").title() for c in view_df.columns]

        st.dataframe(view_df, hide_index=True, use_container_width=True)
        render_csv_export_button(gems_df, filename="hidden_gems_scouting.csv", label="📥 Export Hidden Gems (CSV)")
