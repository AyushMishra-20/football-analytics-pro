"""
Tactical Team Style Profiling Engine.
Generates comprehensive tactical style profiles: Pressing Intensity,
Build-up Style, Directness, and Territorial Dominance cards.
"""

from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


def generate_team_style_profile(
    team_name: str,
    teams_df: pd.DataFrame
) -> Dict[str, Any]:
    """
    Constructs tactical style profile card data for a specified team.
    """
    match_rows = teams_df[teams_df["team"].str.lower() == team_name.lower()]
    if match_rows.empty:
        # Default fallback
        row = {
            "team": team_name,
            "ppda": 10.5,
            "field_tilt": 55.0,
            "possession_avg": 53.0,
            "xg_difference": 12.0,
            "matches": 38,
            "goals_for": 65,
            "goals_against": 45
        }
    else:
        row = match_rows.iloc[0].to_dict()

    ppda = float(row.get("ppda", 10.5))
    field_tilt = float(row.get("field_tilt", 52.0))
    possession = float(row.get("possession_avg", 51.0))
    xg_diff = float(row.get("xg_difference", 10.0))

    # 1. Pressing Intensity (Inverted scale from PPDA: lower PPDA = higher pressing)
    # Range typically 7.0 (ultra-high press) to 16.0 (deep block)
    press_score = max(20.0, min(99.0, (18.0 - ppda) * 7.5))
    if ppda <= 8.8:
        press_label = "🔥 Ultra-Aggressive High Press"
        press_desc = "Relentless front-foot counter-pressing in opponent third; forces immediate turnovers."
    elif ppda <= 11.5:
        press_label = "⚡ Structured Mid-Block Press"
        press_desc = "Organized pressing traps activated upon triggers in the middle third."
    else:
        press_label = "🛡️ Compact Low-Block Defense"
        press_desc = "Conservative zonal containment; protects box space and denies central passing lanes."

    # 2. Build-up & Possession Style
    build_score = max(20.0, min(99.0, (possession - 35.0) * 2.5 + (field_tilt - 35.0) * 0.8))
    if possession >= 60.0 and field_tilt >= 62.0:
        build_label = "👑 Positional Dominance & Control"
        build_desc = "Patient, suffocating territorial dominance through short-passing triangles."
    elif possession >= 54.0:
        build_label = "📐 Balanced Progressive Build-Up"
        build_desc = "Methodical progression combining central overloads and switches of play."
    else:
        build_label = "⚡ Vertical Direct Transition"
        build_desc = "Quick attacking transitions, direct through-balls, and counter-attacks."

    # 3. Directness (Opposite of slow circulation)
    directness_score = max(20.0, min(99.0, 100.0 - (possession * 0.9) + (10.0 if ppda > 11.0 else -5.0)))
    if directness_score >= 65.0:
        direct_label = "🚀 High Verticality (Direct)"
        direct_desc = "Attacks opponent defensive line quickly before defensive shape resets."
    else:
        direct_label = "🔄 Patient Circumstantial (Indirect)"
        direct_desc = "Prolonged circulation waiting for optimal gaps and defensive disorganization."

    # 4. Overall Dominance Index (Composite of xGD and Field Tilt)
    dom_score = max(25.0, min(99.0, 50.0 + (xg_diff * 0.7) + (field_tilt - 50.0) * 0.8))

    return {
        "team": row.get("team", team_name),
        "league": row.get("league", "Top Flight"),
        "season": row.get("season", "2023/2024"),
        "ppda": round(ppda, 1),
        "field_tilt": round(field_tilt, 1),
        "possession_avg": round(possession, 1),
        "xg_difference": round(xg_diff, 1),
        "pressing": {
            "score": round(press_score, 1),
            "label": press_label,
            "description": press_desc
        },
        "buildup": {
            "score": round(build_score, 1),
            "label": build_label,
            "description": build_desc
        },
        "directness": {
            "score": round(directness_score, 1),
            "label": direct_label,
            "description": direct_desc
        },
        "dominance": {
            "score": round(dom_score, 1),
            "label": "Elite Contender" if dom_score >= 75 else ("Challenger" if dom_score >= 55 else "Mid-Table / Developing")
        }
    }
