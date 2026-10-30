"""
Interactive Plotly Visualizations for Football Analytics.
Includes xG match flow timelines, rolling form trackers,
outlier scatter plots, and tactical tables.
"""

from typing import Optional, List
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from viz.theme import get_theme


def plot_xg_match_timeline(
    events: pd.DataFrame,
    home_team: str,
    away_team: str,
    theme: str = "dark"
) -> go.Figure:
    """
    Renders cumulative xG timeline (0 - 90+ mins) as a step-line chart.
    Marks goal events with star icons and xG tooltips.
    """
    th = get_theme(theme)
    shots = events[events["type"] == "Shot"].copy() if not events.empty else pd.DataFrame()

    fig = go.Figure()

    if not shots.empty:
        # Sort chronologically by minute and second
        shots = shots.sort_values(by=["minute", "second"]).reset_index(drop=True)

        for team, color, line_dash in [(home_team, th["accent"], "solid"), (away_team, th["accent_secondary"], "dot")]:
            team_shots = shots[shots["team"] == team].copy()

            timeline_mins = [0]
            cum_xg = [0.0]
            current_xg = 0.0

            for _, s in team_shots.iterrows():
                minute = int(s["minute"])
                xg = float(s.get("shot_statsbomb_xg", 0.08) or 0.08)
                current_xg += xg
                timeline_mins.append(minute)
                cum_xg.append(round(current_xg, 2))

            # Extend to end of match (at least 90 mins or max shot minute)
            max_m = max(90, max(timeline_mins))
            timeline_mins.append(max_m)
            cum_xg.append(cum_xg[-1])

            fig.add_trace(go.Scatter(
                x=timeline_mins,
                y=cum_xg,
                mode="lines",
                name=f"{team} (xG: {cum_xg[-1]:.2f})",
                line=dict(color=color, width=3, shape="hv", dash=line_dash)
            ))

            # Mark goals
            goals = team_shots[team_shots["shot_outcome"].str.lower().str.contains("goal", na=False)]
            if not goals.empty:
                g_mins = []
                g_xgs = []
                g_labels = []
                for _, g in goals.iterrows():
                    m = int(g["minute"])
                    g_mins.append(m)
                    # Find cumulative xG up to this point
                    g_xg_cum = [cum_xg[i] for i, min_val in enumerate(timeline_mins) if min_val <= m][-1]
                    g_xgs.append(g_xg_cum)
                    shooter = str(g.get("player", "Goal"))
                    g_labels.append(f"⚽ {shooter} ({m}')<br>Shot xG: {float(g.get('shot_statsbomb_xg', 0.1)):.2f}")

                fig.add_trace(go.Scatter(
                    x=g_mins,
                    y=g_xgs,
                    mode="markers+text",
                    name=f"{team} Goals",
                    marker=dict(symbol="star", size=14, color=th["goal_color"], line=dict(color="#ffffff", width=1.5)),
                    text=[f"⚽ {m}'" for m in g_mins],
                    textposition="top left",
                    hovertext=g_labels,
                    hoverinfo="text",
                    showlegend=False
                ))

    # Add vertical line for half-time
    fig.add_vline(x=45, line_width=1, line_dash="dash", line_color=th["pitch_lines"], annotation_text="HT", annotation_font_color=th["text_secondary"])

    fig.update_layout(
        template=th["plotly_template"],
        title=dict(text=f"Match xG Timeline: {home_team} vs {away_team}", font=dict(color=th["text_primary"], size=16)),
        xaxis=dict(title="Match Minute", range=[0, 95], tickfont=dict(color=th["text_secondary"])),
        yaxis=dict(title="Cumulative Expected Goals (xG)", tickfont=dict(color=th["text_secondary"])),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=th["text_primary"])),
        paper_bgcolor=th["bg_color"],
        plot_bgcolor=th["bg_color"],
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig


def plot_scatter_outliers(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    label_col: str = "player",
    color_col: str = "position_group",
    title: Optional[str] = None,
    theme: str = "dark"
) -> go.Figure:
    """
    Renders an interactive scatter plot with quadrant crosshairs and labeled outliers.
    E.g. Goals vs xG, Progressive Carries vs Progressive Passes.
    """
    th = get_theme(theme)
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return go.Figure()

    clean_df = df.dropna(subset=[x_col, y_col]).copy()

    # Median lines
    med_x = clean_df[x_col].median()
    med_y = clean_df[y_col].median()

    # Identify top outliers (top 15% combined score)
    clean_df["outlier_score"] = (
        (clean_df[x_col] - clean_df[x_col].mean()) / clean_df[x_col].std() +
        (clean_df[y_col] - clean_df[y_col].mean()) / clean_df[y_col].std()
    )
    is_top_outlier = clean_df["outlier_score"] > clean_df["outlier_score"].quantile(0.85)

    chart_title = title or f"{y_col.replace('_', ' ').title()} vs {x_col.replace('_', ' ').title()}"

    fig = px.scatter(
        clean_df,
        x=x_col,
        y=y_col,
        color=color_col if color_col in clean_df.columns else None,
        hover_name=label_col if label_col in clean_df.columns else None,
        hover_data=[c for c in ["team", "minutes", "age"] if c in clean_df.columns],
        title=chart_title,
        template=th["plotly_template"]
    )

    # Reference crosshairs
    fig.add_vline(x=med_x, line_width=1, line_dash="dash", line_color=th["pitch_lines"], annotation_text="Median", annotation_font_color=th["text_secondary"])
    fig.add_hline(y=med_y, line_width=1, line_dash="dash", line_color=th["pitch_lines"], annotation_text="Median", annotation_font_color=th["text_secondary"])

    # Annotate top outliers
    for _, row in clean_df[is_top_outlier].iterrows():
        fig.add_annotation(
            x=row[x_col],
            y=row[y_col],
            text=str(row[label_col]),
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=1,
            arrowcolor=th["text_secondary"],
            ax=20,
            ay=-15,
            font=dict(color=th["text_primary"], size=9)
        )

    fig.update_layout(
        paper_bgcolor=th["bg_color"],
        plot_bgcolor=th["bg_color"],
        font=dict(color=th["text_primary"]),
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig


def plot_rolling_form(
    df: pd.DataFrame,
    metric: str = "xg",
    player_name: Optional[str] = None,
    window: int = 3,
    theme: str = "dark"
) -> go.Figure:
    """
    Renders rolling average form trajectory.
    """
    th = get_theme(theme)
    fig = go.Figure()

    if df.empty or metric not in df.columns:
        return fig

    series = df[metric].rolling(window=window, min_periods=1).mean()

    fig.add_trace(go.Scatter(
        x=list(range(1, len(series) + 1)),
        y=series,
        mode="lines+markers",
        name=f"Rolling {window}-Game {metric.upper()}",
        line=dict(color=th["accent"], width=3),
        fill="tozeroy",
        fillcolor="rgba(56, 189, 248, 0.15)" if theme == "dark" else "rgba(2, 132, 199, 0.15)"
    ))

    fig.update_layout(
        template=th["plotly_template"],
        title=dict(text=f"Rolling Form ({metric.upper()}) - {player_name or 'Player'}", font=dict(color=th["text_primary"])),
        xaxis=dict(title="Match Number", tickfont=dict(color=th["text_secondary"])),
        yaxis=dict(title=metric.upper(), tickfont=dict(color=th["text_secondary"])),
        paper_bgcolor=th["bg_color"],
        plot_bgcolor=th["bg_color"],
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig


def plot_league_table(df: pd.DataFrame, theme: str = "dark") -> go.Figure:
    """
    Renders a styled interactive Plotly league standings table with xG diff.
    """
    th = get_theme(theme)
    if df.empty:
        return go.Figure()

    cols = [c for c in ["team", "matches", "points", "goals_for", "goals_against", "goal_difference", "xg_difference", "ppda", "field_tilt"] if c in df.columns]
    table_df = df[cols].sort_values(by="points", ascending=False).reset_index(drop=True)

    header_names = [c.replace("_", " ").title() for c in cols]

    fig = go.Figure(data=[go.Table(
        header=dict(
            values=header_names,
            fill_color=th["card_bg"],
            font=dict(color=th["text_primary"], size=12, family="sans-serif"),
            align="center",
            height=32
        ),
        cells=dict(
            values=[table_df[c] for c in cols],
            fill_color=th["bg_color"],
            font=dict(color=th["text_primary"], size=11),
            align="center",
            height=28
        )
    )])

    fig.update_layout(
        template=th["plotly_template"],
        paper_bgcolor=th["bg_color"],
        margin=dict(l=10, r=10, t=10, b=10)
    )

    return fig
