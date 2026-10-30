"""
Pitch-Based Visualizations Using mplsoccer.
Generates shot maps, pass networks, heatmaps, pressure maps,
and progressive-pass vectors with full theme support.
"""

from typing import Optional, Tuple
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
from mplsoccer import Pitch, VerticalPitch
from viz.theme import get_theme
from metrics.event_metrics import is_progressive_pass


def plot_shot_map(
    events: pd.DataFrame,
    team: Optional[str] = None,
    player: Optional[str] = None,
    theme: str = "dark"
) -> plt.Figure:
    """
    Renders an attacking half-pitch shot map.
    Shots are sized proportionally to xG and colored by outcome.
    Includes summary statistics overlay (shots, xG, goals, xG/shot).
    """
    th = get_theme(theme)
    pitch = VerticalPitch(
        pitch_type="statsbomb",
        half=True,
        pitch_color=th["pitch_bg"],
        line_color=th["pitch_lines"],
        linewidth=1.5
    )

    fig, ax = pitch.draw(figsize=(8, 7))
    fig.set_facecolor(th["bg_color"])

    shots = events[events["type"] == "Shot"].copy() if not events.empty else pd.DataFrame()

    if team and not shots.empty and "team" in shots.columns:
        shots = shots[shots["team"] == team]
    if player and not shots.empty and "player" in shots.columns:
        shots = shots[shots["player"] == player]

    total_shots = len(shots)
    total_xg = 0.0
    goals = 0

    if not shots.empty:
        # Extract coordinates and outcomes
        for _, s in shots.iterrows():
            loc = s.get("location")
            if not isinstance(loc, (list, tuple)) or len(loc) < 2:
                continue

            x, y = float(loc[0]), float(loc[1])
            xg = float(s.get("shot_statsbomb_xg", 0.08) or 0.08)
            total_xg += xg
            outcome = str(s.get("shot_outcome", "Saved")).lower()

            # Marker size and color
            size = max(60, min(800, xg * 900))
            if "goal" in outcome:
                color = th["goal_color"]
                edge_color = "#ffffff"
                marker = "*"
                goals += 1
                size = max(200, size * 1.3)
            elif "saved" in outcome:
                color = th["saved_color"]
                edge_color = th["pitch_lines"]
                marker = "o"
            elif "blocked" in outcome:
                color = th["blocked_color"]
                edge_color = th["pitch_lines"]
                marker = "s"
            else:  # Missed / Off target / Post
                color = th["missed_color"]
                edge_color = th["pitch_lines"]
                marker = "X"

            pitch.scatter(
                x, y,
                s=size,
                c=color,
                edgecolors=edge_color,
                linewidth=1.2,
                alpha=0.85,
                marker=marker,
                ax=ax,
                zorder=3
            )

    xg_per_shot = (total_xg / total_shots) if total_shots > 0 else 0.0

    title_text = f"Shot Map: {player if player else (team if team else 'All Shots')}"
    ax.text(
        40, 122,
        title_text,
        color=th["text_primary"],
        fontsize=14,
        fontweight="bold",
        ha="center"
    )

    stats_text = f"Shots: {total_shots} | Goals: {goals} | xG: {total_xg:.2f} | xG/Shot: {xg_per_shot:.2f}"
    ax.text(
        40, 118,
        stats_text,
        color=th["text_secondary"],
        fontsize=10,
        ha="center"
    )

    plt.tight_layout()
    return fig


def plot_pass_network(
    events: pd.DataFrame,
    team: str,
    min_pass_count: int = 3,
    theme: str = "dark"
) -> plt.Figure:
    """
    Renders team passing network and average player positions.
    Nodes indicate average location; line thickness indicates connection volume.
    """
    th = get_theme(theme)
    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color=th["pitch_bg"],
        line_color=th["pitch_lines"],
        linewidth=1.5
    )

    fig, ax = pitch.draw(figsize=(10, 6.5))
    fig.set_facecolor(th["bg_color"])

    passes = events[(events["type"] == "Pass") & (events["team"] == team)].copy() if not events.empty else pd.DataFrame()
    if passes.empty:
        ax.text(60, 40, f"No pass data available for {team}", color=th["text_primary"], ha="center", fontsize=12)
        return fig

    # Keep only successful passes
    if "pass_outcome" in passes.columns:
        successful_passes = passes[passes["pass_outcome"].isna()].copy()
    else:
        successful_passes = passes.copy()

    # Calculate average position per player
    pos_data = []
    for p, grp in passes.groupby("player"):
        locs = grp["location"].dropna()
        if len(locs) < 3:
            continue
        valid_locs = [l for l in locs if isinstance(l, (list, tuple)) and len(l) >= 2]
        if not valid_locs:
            continue
        avg_x = np.mean([l[0] for l in valid_locs])
        avg_y = np.mean([l[1] for l in valid_locs])
        pos_data.append({"player": p, "x": avg_x, "y": avg_y, "count": len(valid_locs)})

    pos_df = pd.DataFrame(pos_data)

    if not pos_df.empty and "pass_recipient" in successful_passes.columns:
        # Calculate pair frequency
        pairs = successful_passes.groupby(["player", "pass_recipient"]).size().reset_index(name="count")
        pairs = pairs[pairs["count"] >= min_pass_count]

        pos_dict = pos_df.set_index("player")[["x", "y"]].to_dict("index")

        for _, row in pairs.iterrows():
            p1, p2, cnt = row["player"], row["pass_recipient"], row["count"]
            if p1 in pos_dict and p2 in pos_dict:
                x1, y1 = pos_dict[p1]["x"], pos_dict[p1]["y"]
                x2, y2 = pos_dict[p2]["x"], pos_dict[p2]["y"]
                alpha = min(0.85, 0.2 + (cnt / 15.0))
                lw = min(6.0, 1.0 + (cnt * 0.4))
                pitch.lines(x1, y1, x2, y2, color=th["accent"], alpha=alpha, lw=lw, ax=ax, zorder=2)

    # Plot player nodes
    if not pos_df.empty:
        pitch.scatter(
            pos_df["x"], pos_df["y"],
            s=pos_df["count"] * 10,
            c=th["accent_secondary"],
            edgecolors=th["text_primary"],
            linewidth=1.5,
            ax=ax,
            zorder=3
        )
        for _, row in pos_df.iterrows():
            name_parts = str(row["player"]).split()
            display_name = name_parts[-1] if name_parts else row["player"]
            pitch.annotate(
                display_name,
                (row["x"], row["y"] - 3),
                color=th["text_primary"],
                fontsize=8,
                ha="center",
                ax=ax,
                zorder=4
            )

    ax.set_title(f"Pass Network: {team}", color=th["text_primary"], fontsize=14, fontweight="bold", pad=12)
    plt.tight_layout()
    return fig


def plot_progressive_passes(
    events: pd.DataFrame,
    team: Optional[str] = None,
    player: Optional[str] = None,
    theme: str = "dark"
) -> plt.Figure:
    """
    Renders progressive pass vectors and end arrows pointing toward opponent goal.
    """
    th = get_theme(theme)
    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color=th["pitch_bg"],
        line_color=th["pitch_lines"],
        linewidth=1.5
    )

    fig, ax = pitch.draw(figsize=(10, 6.5))
    fig.set_facecolor(th["bg_color"])

    passes = events[events["type"] == "Pass"].copy() if not events.empty else pd.DataFrame()
    if team and not passes.empty and "team" in passes.columns:
        passes = passes[passes["team"] == team]
    if player and not passes.empty and "player" in passes.columns:
        passes = passes[passes["player"] == player]

    prog_count = 0
    if not passes.empty:
        for _, p in passes.iterrows():
            start_loc = p.get("location")
            end_loc = p.get("pass_end_location")
            if not (isinstance(start_loc, (list, tuple)) and isinstance(end_loc, (list, tuple))):
                continue
            x1, y1 = float(start_loc[0]), float(start_loc[1])
            x2, y2 = float(end_loc[0]), float(end_loc[1])

            if is_progressive_pass(x1, y1, x2, y2):
                prog_count += 1
                pitch.arrows(
                    x1, y1, x2, y2,
                    color=th["accent"],
                    width=2,
                    headwidth=4,
                    headlength=4,
                    alpha=0.75,
                    ax=ax,
                    zorder=2
                )

    title_name = player if player else (team if team else "Match")
    ax.set_title(
        f"Progressive Passes: {title_name} (Total: {prog_count})",
        color=th["text_primary"],
        fontsize=14,
        fontweight="bold",
        pad=12
    )
    plt.tight_layout()
    return fig


def plot_heatmap(
    events: pd.DataFrame,
    player: Optional[str] = None,
    event_type: str = "Pressure",
    theme: str = "dark"
) -> plt.Figure:
    """
    Plots a 2D density / heatmap of actions (pressures, touches, passes) on the pitch.
    """
    th = get_theme(theme)
    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color=th["pitch_bg"],
        line_color=th["pitch_lines"],
        linewidth=1.5
    )

    fig, ax = pitch.draw(figsize=(10, 6.5))
    fig.set_facecolor(th["bg_color"])

    subset = events[events["type"] == event_type].copy() if not events.empty else pd.DataFrame()
    if player and not subset.empty and "player" in subset.columns:
        subset = subset[subset["player"] == player]

    if not subset.empty:
        locs = subset["location"].dropna()
        valid_locs = [l for l in locs if isinstance(l, (list, tuple)) and len(l) >= 2]
        if len(valid_locs) >= 4:
            x_vals = [l[0] for l in valid_locs]
            y_vals = [l[1] for l in valid_locs]

            # Kernel density estimate heatmap using mplsoccer
            kde = pitch.kdeplot(
                x_vals, y_vals,
                ax=ax,
                cmap="inferno" if theme == "dark" else "Blues",
                fill=True,
                levels=30,
                thresh=0.05,
                alpha=0.65,
                zorder=2
            )

    title_label = f"{event_type} Heatmap: {player if player else 'All Players'}"
    ax.set_title(title_label, color=th["text_primary"], fontsize=14, fontweight="bold", pad=12)
    plt.tight_layout()
    return fig
