"""
Hidden Gems Identification Engine.
Detects undervalued players whose performance percentile significantly exceeds
their market-valuation percentile (Value vs Performance Delta).
"""

from typing import Optional, List, Dict
import pandas as pd
import numpy as np
from metrics.per90 import compute_per90_metrics, apply_possession_adjustment
from metrics.percentiles import compute_positional_percentiles


def find_hidden_gems(
    df: pd.DataFrame,
    min_minutes: int = 500,
    min_gem_delta: float = 20.0,
    max_market_value_eur: Optional[float] = 60000000.0
) -> pd.DataFrame:
    """
    Identifies hidden gems where on-pitch performance percentile outstrips
    market valuation percentile.
    
    Formula: Gem Delta = Composite Performance Percentile - Market Value Percentile
    """
    if df.empty:
        return pd.DataFrame()

    data = df[df["minutes"] >= min_minutes].copy()
    if data.empty:
        return pd.DataFrame()

    data = compute_per90_metrics(data)
    data = apply_possession_adjustment(data)
    data = compute_positional_percentiles(data)

    # 1. Market Value Percentile (0 to 100)
    data["market_value_pctile"] = (
        data["market_value_eur"].rank(pct=True, ascending=True) * 100.0
    ).round(1)

    # 2. Composite Performance Percentile
    # Take the average of available percentile metrics for that player
    pct_cols = [c for c in data.columns if c.endswith("_pctile") and c != "market_value_pctile"]
    if pct_cols:
        data["performance_pctile"] = data[pct_cols].mean(axis=1).round(1)
    else:
        data["performance_pctile"] = 50.0

    # 3. Value-to-Performance Delta
    data["gem_delta"] = (data["performance_pctile"] - data["market_value_pctile"]).round(1)

    # Filter
    gems = data[data["gem_delta"] >= min_gem_delta].copy()
    if max_market_value_eur is not None:
        gems = gems[gems["market_value_eur"] <= max_market_value_eur]

    # Assign recommendation labels
    def assign_tier(row):
        d = row["gem_delta"]
        age = row["age"]
        if d >= 40.0 and age <= 23:
            return "💎 Elite Prodigy (Huge Upside)"
        elif d >= 35.0:
            return "⭐ High-Value Undervalued Target"
        elif age <= 22:
            return "🌱 Breakout Prospect"
        else:
            return "🎯 Efficient Value Contributor"

    gems["scouting_tier"] = gems.apply(assign_tier, axis=1)

    # Sort descending by gem delta
    return gems.sort_values(by="gem_delta", ascending=False).reset_index(drop=True)
