"""
Radar and Pizza Charts for Player Profiling and Comparative Scouting.
Features mplsoccer PyPizza for percentile profiles and Plotly interactive radars.
"""

from typing import List, Optional, Dict
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import numpy as np
from mplsoccer import PyPizza
from viz.theme import get_theme


def plot_pizza_chart(
    player_name: str,
    params: List[str],
    values: List[float],
    sub_title: str = "Percentile Rank vs Positional Peers",
    theme: str = "dark"
) -> plt.Figure:
    """
    Renders an elegant Pizza Chart (percentile profile) using mplsoccer PyPizza.
    Values should be percentiles (0 to 100).
    """
    th = get_theme(theme)

    # Slice colors: alternating gradient between accent and secondary
    slice_colors = []
    for i in range(len(params)):
        if i % 3 == 0:
            slice_colors.append(th["accent"])
        elif i % 3 == 1:
            slice_colors.append(th["accent_secondary"])
        else:
            slice_colors.append(th["goal_color"])

    # Instantiate PyPizza
    baker = PyPizza(
        params=params,
        straight_line_color=th["pitch_lines"],
        straight_line_lw=1,
        last_circle_lw=1,
        other_circle_lw=1,
        other_circle_ls="-."
    )

    fig, ax = baker.make_pizza(
        values,
        figsize=(8, 8),
        param_location=110,
        slice_colors=slice_colors,
        value_colors=[th["text_primary"]] * len(params),
        value_bck_colors=slice_colors,
        blank_alpha=0.08,
        kwargs_slices=dict(facecolor=th["card_bg"], edgecolor=th["pitch_lines"], zorder=2, linewidth=1),
        kwargs_params=dict(color=th["text_primary"], fontsize=10, va="center"),
        kwargs_values=dict(
            color=th["text_primary"], fontsize=9,
            zorder=3,
            bbox=dict(
                edgecolor=th["pitch_lines"], facecolor=th["card_bg"],
                boxstyle="round,pad=0.2", lw=1
            )
        )
    )

    fig.set_facecolor(th["bg_color"])

    # Titles using fig.text for PyPizza
    fig.text(
        0.515, 0.97,
        f"{player_name}",
        size=17,
        ha="center",
        color=th["text_primary"],
        weight="bold"
    )
    fig.text(
        0.515, 0.93,
        sub_title,
        size=10,
        ha="center",
        color=th["text_secondary"]
    )

    return fig


def plot_comparison_radar(
    player1_name: str,
    player1_values: List[float],
    player2_name: str,
    player2_values: List[float],
    categories: List[str],
    theme: str = "dark"
) -> go.Figure:
    """
    Renders an interactive side-by-side Plotly radar comparison chart.
    """
    th = get_theme(theme)

    # Close polygons
    cats = categories + [categories[0]]
    v1 = list(player1_values) + [player1_values[0]]
    v2 = list(player2_values) + [player2_values[0]]

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=v1,
        theta=cats,
        fill="toself",
        name=player1_name,
        line=dict(color=th["accent"], width=2.5),
        fillcolor="rgba(56, 189, 248, 0.25)" if theme == "dark" else "rgba(2, 132, 199, 0.25)"
    ))

    fig.add_trace(go.Scatterpolar(
        r=v2,
        theta=cats,
        fill="toself",
        name=player2_name,
        line=dict(color=th["accent_secondary"], width=2.5),
        fillcolor="rgba(129, 140, 248, 0.25)" if theme == "dark" else "rgba(99, 102, 241, 0.25)"
    ))

    fig.update_layout(
        template=th["plotly_template"],
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, max(100, max(v1 + v2) * 1.05)],
                tickfont=dict(color=th["text_secondary"], size=9)
            ),
            angularaxis=dict(
                tickfont=dict(color=th["text_primary"], size=10, weight="bold")
            )
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.08,
            xanchor="center",
            x=0.5,
            font=dict(color=th["text_primary"], size=12)
        ),
        margin=dict(l=40, r=40, t=50, b=40),
        paper_bgcolor=th["bg_color"],
        plot_bgcolor=th["bg_color"]
    )

    return fig
