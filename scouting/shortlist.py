"""
Scouting Shortlist Builder.
Filters player pool by age, league, position, minutes, contract expiry,
market valuation, and key per-90 metrics with exportable formatting.
"""

from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np
from metrics.per90 import compute_per90_metrics, apply_possession_adjustment
from metrics.percentiles import compute_positional_percentiles


def build_scouting_shortlist(
    df: pd.DataFrame,
    min_age: int = 16,
    max_age: int = 35,
    leagues: Optional[List[str]] = None,
    positions: Optional[List[str]] = None,
    min_minutes: int = 500,
    max_market_value_eur: Optional[float] = None,
    max_contract_expiry_year: Optional[int] = None,
    min_goals: Optional[int] = None,
    min_xg: Optional[float] = None,
    min_prog_passes: Optional[float] = None,
    min_prog_carries: Optional[float] = None,
    min_tackles_padj: Optional[float] = None
) -> pd.DataFrame:
    """
    Applies multi-criteria recruitment filters to build a customized scouting shortlist.
    Returns enriched DataFrame ready for export.
    """
    if df.empty:
        return pd.DataFrame()

    data = compute_per90_metrics(df)
    data = apply_possession_adjustment(data)

    # Core demographic & contract filters
    filtered = data[
        (data["age"] >= min_age) &
        (data["age"] <= max_age) &
        (data["minutes"] >= min_minutes)
    ].copy()

    if leagues and "All Leagues" not in leagues:
        filtered = filtered[filtered["league"].isin(leagues)]

    if positions and "All Positions" not in positions:
        filtered = filtered[filtered["position_group"].isin(positions) | filtered["position"].isin(positions)]

    if max_market_value_eur is not None:
        filtered = filtered[filtered["market_value_eur"] <= max_market_value_eur]

    if max_contract_expiry_year is not None:
        filtered = filtered[filtered["contract_expiry_year"] <= max_contract_expiry_year]

    # Metric thresholds
    if min_goals is not None:
        filtered = filtered[filtered["goals"] >= min_goals]
    if min_xg is not None and "xg_per90" in filtered.columns:
        filtered = filtered[filtered["xg_per90"] >= min_xg]
    if min_prog_passes is not None and "progressive_passes_per90" in filtered.columns:
        filtered = filtered[filtered["progressive_passes_per90"] >= min_prog_passes]
    if min_prog_carries is not None and "progressive_carries_per90" in filtered.columns:
        filtered = filtered[filtered["progressive_carries_per90"] >= min_prog_carries]
    if min_tackles_padj is not None and "tackles_interceptions_padj_per90" in filtered.columns:
        filtered = filtered[filtered["tackles_interceptions_padj_per90"] >= min_tackles_padj]

    # Calculate overall recruitment score (0 - 100)
    filtered = compute_positional_percentiles(filtered)
    pct_cols = [c for c in filtered.columns if c.endswith("_pctile")]
    if pct_cols:
        filtered["recruitment_score"] = filtered[pct_cols].mean(axis=1).round(1)
    else:
        filtered["recruitment_score"] = 75.0

    return filtered.sort_values(by="recruitment_score", ascending=False).reset_index(drop=True)
