"""
Player Analysis & Comparative Profiling Page.
Displays in-depth player statistics, percentile pizza charts,
side-by-side radar comparisons, and tactical archetype classification.
"""

import sys
import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.ui import setup_page_header, render_global_sidebar, get_filtered_players, render_csv_export_button
from utils.export import render_report_download_button
from viz.radars import plot_pizza_chart, plot_comparison_radar
from metrics.percentiles import POSITION_KEY_METRICS
from models.similarity import PlayerSimilarityEngine
from models.role_clustering import PlayerArchetypeClusterer

setup_page_header("Player Analysis", icon="👤")
filters = render_global_sidebar()

st.title("👤 Player Performance & Profile Analysis")
st.markdown("Detailed quantitative profiling, positional peer percentiles, and side-by-side comparison.")
st.divider()

players_df = get_filtered_players(filters)

if players_df.empty:
    st.warning("No players found matching current filters. Please adjust the sidebar settings.")
    st.stop()

tab_profile, tab_compare, tab_similar = st.tabs(["📋 Individual Profile", "⚔️ Side-by-Side Comparison", "👥 Replacement Matcher"])

# --- Tab 1: Individual Profile ---
with tab_profile:
    player_names = sorted(players_df["player"].unique())
    col_sel, col_empty = st.columns([2, 2])
    with col_sel:
        default_idx = player_names.index("Erling Haaland") if "Erling Haaland" in player_names else 0
        selected_player = st.selectbox("Select Player to Inspect", player_names, index=default_idx)

    p_data = players_df[players_df["player"] == selected_player].iloc[0]

    # Archetype Classifier
    clusterer = PlayerArchetypeClusterer()
    clusterer.load_or_fit()
    archetype_info = clusterer.predict_player_archetype(p_data.to_dict())

    # Player Info Bar
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"### {p_data['player']}")
        st.caption(f"**Club:** {p_data['team']} | **League:** {p_data['league']}")
        st.caption(f"**Role:** {p_data['position']} ({p_data['position_group']})")
    with c2:
        val_m = p_data.get("market_value_eur", 0) / 1e6
        st.metric("Market Valuation", f"€{val_m:.1f}M", f"Expires: {p_data.get('contract_expiry_year', 2026)}")
    with c3:
        st.metric("Minutes Played", f"{p_data['minutes']:,}", f"Matches: {p_data['matches']}")
    with c4:
        st.markdown(f"**Archetype:**<br><span class='badge'>{archetype_info['archetype']}</span>", unsafe_allow_html=True)
        st.caption(archetype_info["description"])

    st.divider()

    # Visualizations & Key Metrics
    v_col1, v_col2 = st.columns([1.2, 1])

    with v_col1:
        st.markdown("#### 🍕 Positional Peer Percentile Pizza")
        pos_grp = p_data["position_group"]
        key_metrics = POSITION_KEY_METRICS.get(pos_grp, POSITION_KEY_METRICS["MF"])

        labels = []
        pct_values = []
        for m in key_metrics:
            pct_col = f"{m}_pctile"
            val = float(p_data.get(pct_col, 50.0))
            labels.append(m.replace("_per90", "").replace("_padj", "").replace("_", " ").title())
            pct_values.append(val)

        if labels and pct_values:
            fig_pizza = plot_pizza_chart(
                player_name=p_data["player"],
                params=labels,
                values=pct_values,
                sub_title=f"Percentile vs Top-Flight {pos_grp} Peers",
                theme=filters["theme"]
            )
            st.pyplot(fig_pizza)
            plt.close(fig_pizza)

    with v_col2:
        st.markdown("#### 📈 Key Production Statistics")
        stat_table = pd.DataFrame({
            "Metric": ["Goals", "xG", "Assists", "xA", "Key Passes / 90", "Prog Passes / 90", "Prog Carries / 90", "Pass Accuracy %", "Tackles+Int (PAdj)"],
            "Absolute Value": [
                f"{p_data.get('goals', 0)}",
                f"{p_data.get('xg', 0.0):.2f}",
                f"{p_data.get('assists', 0)}",
                f"{p_data.get('xa', 0.0):.2f}",
                f"{p_data.get('key_passes_per90', 0.0):.2f}",
                f"{p_data.get('progressive_passes_per90', 0.0):.2f}",
                f"{p_data.get('progressive_carries_per90', 0.0):.2f}",
                f"{p_data.get('pass_accuracy', 0.0):.1f}%",
                f"{p_data.get('tackles_interceptions_padj_per90', 0.0):.2f}"
            ],
            "Percentile": [
                f"{p_data.get('goals_per90_pctile', 50.0):.0f}th",
                f"{p_data.get('xg_per90_pctile', 50.0):.0f}th",
                f"{p_data.get('assists_per90_pctile', 50.0):.0f}th",
                f"{p_data.get('xa_per90_pctile', 50.0):.0f}th",
                f"{p_data.get('key_passes_per90_pctile', 50.0):.0f}th",
                f"{p_data.get('progressive_passes_per90_pctile', 50.0):.0f}th",
                f"{p_data.get('progressive_carries_per90_pctile', 50.0):.0f}th",
                f"{p_data.get('pass_accuracy_pctile', 50.0):.0f}th",
                f"{p_data.get('tackles_interceptions_padj_per90_pctile', 50.0):.0f}th"
            ]
        })
        st.dataframe(stat_table, hide_index=True, use_container_width=True)

        st.markdown("##### 📥 Dossier Export")
        render_report_download_button(p_data, archetype_info)


# --- Tab 2: Comparison Tool ---
with tab_compare:
    st.markdown("#### ⚔️ Side-by-Side Player Comparison")
    cmp_c1, cmp_c2 = st.columns(2)
    with cmp_c1:
        p1_name = st.selectbox("Player 1", player_names, index=0, key="cmp_p1")
    with cmp_c2:
        default_p2 = 1 if len(player_names) > 1 else 0
        p2_name = st.selectbox("Player 2", player_names, index=default_p2, key="cmp_p2")

    p1_row = players_df[players_df["player"] == p1_name].iloc[0]
    p2_row = players_df[players_df["player"] == p2_name].iloc[0]

    compare_metrics = ["goals_per90", "xg_per90", "assists_per90", "xa_per90", "key_passes_per90", "progressive_passes_per90", "progressive_carries_per90", "tackles_interceptions_padj_per90"]
    categories = [m.replace("_per90", "").replace("_padj", "").replace("_", " ").title() for m in compare_metrics]

    p1_vals = [float(p1_row.get(f"{m}_pctile", 50.0)) for m in compare_metrics]
    p2_vals = [float(p2_row.get(f"{m}_pctile", 50.0)) for m in compare_metrics]

    fig_cmp = plot_comparison_radar(
        p1_name, p1_vals,
        p2_name, p2_vals,
        categories,
        theme=filters["theme"]
    )
    st.plotly_chart(fig_cmp, use_container_width=True)


# --- Tab 3: Replacement Matcher ---
with tab_similar:
    st.markdown("#### 👥 Nearest-Neighbor Replacement Matcher")
    st.markdown("Finds statistically similar replacements using cosine distance across standardized per-90 metrics.")

    s_c1, s_c2, s_c3 = st.columns(3)
    with s_c1:
        target_name = st.selectbox("Target Player to Replace", player_names, index=0, key="sim_target")
    with s_c2:
        max_age_sim = st.slider("Max Replacement Age", 18, 36, 26, key="sim_max_age")
    with s_c3:
        max_budget_m = st.slider("Max Budget (€M)", 10, 200, 80, step=5, key="sim_budget")

    sim_engine = PlayerSimilarityEngine()
    sim_engine.load_or_fit()

    replacements = sim_engine.find_replacements(
        target_player_name=target_name,
        n_recommendations=6,
        max_age=max_age_sim,
        max_market_value_eur=float(max_budget_m * 1e6)
    )

    if replacements.empty:
        st.info("No replacements found within selected budget and age constraints. Try increasing the budget or age slider.")
    else:
        st.markdown(f"##### Recommended Replacements for {target_name}:")
        disp_cols = ["player", "team", "league", "age", "similarity_score", "market_value_eur", "contract_expiry", "goals_per90", "xg_per90", "prog_passes_per90"]
        styled_rep = replacements[[c for c in disp_cols if c in replacements.columns]].copy()
        if "market_value_eur" in styled_rep.columns:
            styled_rep["market_value_eur"] = styled_rep["market_value_eur"].apply(lambda v: f"€{v/1e6:.1f}M")
        if "similarity_score" in styled_rep.columns:
            styled_rep["similarity_score"] = styled_rep["similarity_score"].apply(lambda s: f"{s}%")

        st.dataframe(styled_rep, hide_index=True, use_container_width=True)
