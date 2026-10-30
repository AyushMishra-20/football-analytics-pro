"""
Per-90 Rate and Possession Adjustment (PAdj) Calculations.
Normalizes volume metrics to a standard 90-minute playing time basis
and adjusts defensive output for team possession share.
"""

from typing import List, Optional
import pandas as pd
import numpy as np

# Standard volume metrics normalized per 90
DEFAULT_PER90_METRICS = [
    "goals", "assists", "shots", "shots_on_target",
    "xg", "npxg", "xa", "xg_chain", "xg_buildup",
    "passes_completed", "passes_attempted", "key_passes",
    "progressive_passes", "progressive_carries",
    "pressures", "tackles", "interceptions", "tackles_interceptions",
    "clearances", "blocks"
]

# Metrics that require possession adjustment (defensive opportunity normalization)
DEFENSIVE_PADJ_METRICS = [
    "pressures", "tackles", "interceptions", "tackles_interceptions",
    "clearances", "blocks"
]

def filter_sample_size(df: pd.DataFrame, min_minutes: int = 900, minutes_col: str = "minutes") -> pd.DataFrame:
    """
    Filters players meeting minimum minutes threshold to prevent small-sample noise.
    Default threshold is 900 minutes (equivalent to 10 full matches).
    """
    if df.empty or minutes_col not in df.columns:
        return df
    return df[df[minutes_col] >= min_minutes].copy().reset_index(drop=True)

def compute_per90_metrics(
    df: pd.DataFrame,
    metrics: Optional[List[str]] = None,
    minutes_col: str = "minutes"
) -> pd.DataFrame:
    """
    Calculates per-90 rates for specified count metrics.
    Adds new columns with '_per90' suffix.
    """
    if df.empty or minutes_col not in df.columns:
        return df

    result = df.copy()
    cols = metrics if metrics is not None else [m for m in DEFAULT_PER90_METRICS if m in result.columns]

    # Convert minutes to 90s (clip min 1 minute to prevent ZeroDivisionError)
    nineties = (result[minutes_col].clip(lower=1.0) / 90.0)

    for col in cols:
        if col in result.columns:
            result[f"{col}_per90"] = (pd.to_numeric(result[col], errors="coerce").fillna(0.0) / nineties).round(2)

    return result

def apply_possession_adjustment(
    df: pd.DataFrame,
    padj_metrics: Optional[List[str]] = None,
    possession_col: str = "team_possession"
) -> pd.DataFrame:
    """
    Applies possession adjustment (PAdj) to defensive metrics.
    Formula: PAdj_metric = metric * (50.0 / (100.0 - team_possession))
    
    If team_possession is not present per-player, uses default baseline of 50.0%
    or infers from team if available.
    """
    if df.empty:
        return df

    result = df.copy()
    cols = padj_metrics if padj_metrics is not None else [m for m in DEFENSIVE_PADJ_METRICS if m in result.columns]

    if possession_col in result.columns:
        poss = result[possession_col].clip(lower=20.0, upper=80.0)
    else:
        # Default baseline factor = 1.0
        poss = pd.Series(50.0, index=result.index)

    # Opportunity factor: teams with 65% possession defend only 35% of the time,
    # so their defensive actions are scaled up by 50 / (100 - 65) = 50 / 35 = 1.43x
    scaling_factor = 50.0 / (100.0 - poss)

    for col in cols:
        base_col = f"{col}_per90" if f"{col}_per90" in result.columns else col
        if base_col in result.columns:
            result[f"{col}_padj_per90"] = (pd.to_numeric(result[base_col], errors="coerce").fillna(0.0) * scaling_factor).round(2)

    return result
