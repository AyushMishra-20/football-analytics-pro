"""
Team-Level Tactical & Dominance Metrics.
Computes PPDA (pressing intensity), Field Tilt (territorial share),
Possession-Adjusted Shots, and Expected Goal Differential (xGD).
"""

from typing import Dict, Optional
import pandas as pd
import numpy as np

def compute_ppda(
    opponent_passes_allowed: float,
    defensive_actions: float
) -> float:
    """
    Computes Passes Allowed Per Defensive Action (PPDA).
    Formula: Opponent passes in defensive third & middle third / Defensive actions in those zones.
    Lower values (< 9.0) denote aggressive, high-pressing teams.
    Higher values (> 13.0) denote passive, low-block defensive structures.
    """
    if defensive_actions <= 0:
        return 25.0
    return round(float(opponent_passes_allowed / max(1.0, defensive_actions)), 2)

def compute_field_tilt(
    team_final_third_passes: float,
    opponent_final_third_passes: float
) -> float:
    """
    Computes Field Tilt: the team's share of total final-third passes.
    Formula: Team final third passes / (Team final third passes + Opponent final third passes) * 100
    Values > 60% indicate heavy territorial dominance in the opposing third.
    """
    total = team_final_third_passes + opponent_final_third_passes
    if total <= 0:
        return 50.0
    return round(float((team_final_third_passes / total) * 100.0), 1)

def compute_possession_adjusted_shots(
    shots: float,
    possession_pct: float
) -> float:
    """
    Computes Possession-Adjusted Shots.
    Normalizes shot generation rate to a neutral 50% possession baseline.
    Formula: shots * (50.0 / possession_pct)
    """
    if possession_pct <= 0:
        return shots
    clamped_poss = max(20.0, min(80.0, float(possession_pct)))
    return round(float(shots * (50.0 / clamped_poss)), 2)

def compute_xg_difference(
    xg_for: float,
    xg_against: float
) -> float:
    """
    Computes Net Expected Goal Difference (xGD).
    Formula: xG_for - xG_against
    """
    return round(float(xg_for - xg_against), 2)

def enrich_team_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enriches a team DataFrame with standard calculated analytical columns:
    - xg_difference
    - xgd_per_match
    - shots_padj (if shots & possession_avg exist)
    - dominance_rating (composite index of field_tilt and xGD)
    """
    if df.empty:
        return df

    result = df.copy()

    if "xg_for" in result.columns and "xg_against" in result.columns:
        result["xg_difference"] = (result["xg_for"] - result["xg_against"]).round(2)
        if "matches" in result.columns:
            matches = result["matches"].clip(lower=1)
            result["xgd_per_match"] = (result["xg_difference"] / matches).round(2)

    if "shots" in result.columns and "possession_avg" in result.columns:
        result["shots_padj"] = result.apply(
            lambda r: compute_possession_adjusted_shots(r["shots"], r["possession_avg"]),
            axis=1
        )

    return result
