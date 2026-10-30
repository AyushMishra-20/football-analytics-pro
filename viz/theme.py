"""
Unified Visual Theme Configuration for Dark and Light Modes.
Provides consistent colors, typography, and styling across mplsoccer and Plotly.
"""

THEMES = {
    "dark": {
        "bg_color": "#0f172a",          # Slate 900
        "card_bg": "#1e293b",           # Slate 800
        "pitch_bg": "#0b0f19",          # Pitch dark turf
        "pitch_lines": "#475569",       # Slate 600
        "text_primary": "#f8fafc",      # Slate 50
        "text_secondary": "#94a3b8",    # Slate 400
        "accent": "#38bdf8",            # Sky 400
        "accent_secondary": "#818cf8",  # Indigo 400
        "goal_color": "#22c55e",        # Green 500
        "saved_color": "#0ea5e9",       # Sky 500
        "missed_color": "#ef4444",      # Red 500
        "blocked_color": "#64748b",     # Slate 500
        "plotly_template": "plotly_dark"
    },
    "light": {
        "bg_color": "#f8fafc",
        "card_bg": "#ffffff",
        "pitch_bg": "#f1f5f9",
        "pitch_lines": "#94a3b8",
        "text_primary": "#0f172a",
        "text_secondary": "#475569",
        "accent": "#0284c7",
        "accent_secondary": "#6366f1",
        "goal_color": "#16a34a",
        "saved_color": "#0284c7",
        "missed_color": "#dc2626",
        "blocked_color": "#94a3b8",
        "plotly_template": "plotly_white"
    }
}

def get_theme(theme_name: str = "dark") -> dict:
    """Returns theme color dictionary."""
    return THEMES.get(theme_name.lower(), THEMES["dark"])
