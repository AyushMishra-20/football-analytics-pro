"""
Visualization Suite for Football Analytics Pro.
Includes pitch maps (mplsoccer), pizza charts, comparison radars,
and interactive match flow timelines (Plotly).
"""

from viz.theme import get_theme, THEMES
from viz.pitches import (
    plot_shot_map,
    plot_pass_network,
    plot_progressive_passes,
    plot_heatmap
)
from viz.radars import (
    plot_pizza_chart,
    plot_comparison_radar
)
from viz.interactive import (
    plot_xg_match_timeline,
    plot_scatter_outliers,
    plot_rolling_form,
    plot_league_table
)

__all__ = [
    "get_theme",
    "THEMES",
    "plot_shot_map",
    "plot_pass_network",
    "plot_progressive_passes",
    "plot_heatmap",
    "plot_pizza_chart",
    "plot_comparison_radar",
    "plot_xg_match_timeline",
    "plot_scatter_outliers",
    "plot_rolling_form",
    "plot_league_table"
]
