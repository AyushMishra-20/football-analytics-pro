"""
Positional Peer Percentile Ranking Engine.
Computes empirical percentile ranks (0 - 100) benchmarked against
positional peers (FW, MF, DF, GK) within and across competitions.
"""

from typing import List, Optional, Dict
import pandas as pd
import numpy as np

# Core metrics benchmarked by position group
POSITION_KEY_METRICS: Dict[str, List[str]] = {
    "FW": [
        "goals_per90", "xg_per90", "npxg_per90", "assists_per90", "xa_per90",
        "shots_per90", "shots_on_target_per90", "progressive_carries_per90", "key_passes_per90"
    ],
    "MF": [
        "xg_chain_per90", "xg_buildup_per90", "key_passes_per90", "progressive_passes_per90",
        "progressive_carries_per90", "pass_accuracy", "tackles_interceptions_padj_per90", "pressures_padj_per90"
    ],
    "DF": [
        "tackles_interceptions_padj_per90", "clearances_per90", "blocks_per90",
        "progressive_passes_per90", "pass_accuracy", "xg_buildup_per90"
    ],
    "GK": [
        "psxg", "save_pct", "clean_sheets", "pass_accuracy"
    ]
}

# Metrics where lower is better (inverted percentiles)
INVERTED_METRICS = ["goals_conceded", "goals_conceded_per90"]


def compute_positional_percentiles(
    df: pd.DataFrame,
    position_col: str = "position_group",
    league_col: Optional[str] = None,
    min_minutes: int = 450,
    benchmark_metrics: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Computes percentile ranks (0 to 100) for each player against their positional peers.
    If league_col is provided and has multiple leagues, can benchmark within league or cross-league.
    
    Returns a DataFrame with '{metric}_pctile' columns added.
    """
    if df.empty or position_col not in df.columns:
        return df

    result = df.copy()

    # Determine metric columns to rank
    if benchmark_metrics is None:
        metric_candidates = [
            c for c in result.columns
            if c.endswith("_per90") or c.endswith("_padj_per90") or c in [
                "goals", "assists", "xg", "npxg", "xa", "xg_chain", "xg_buildup",
                "pass_accuracy", "psxg", "save_pct", "clean_sheets"
            ]
        ]
    else:
        metric_candidates = [m for m in benchmark_metrics if m in result.columns]

    # Filter sample subset for distribution estimation
    peer_pool = result[result["minutes"] >= min_minutes] if "minutes" in result.columns else result
    if peer_pool.empty:
        peer_pool = result

    # Group by position
    for pos_group in result[position_col].dropna().unique():
        group_mask = result[position_col] == pos_group
        pool_mask = peer_pool[position_col] == pos_group

        if pool_mask.sum() == 0:
            continue

        for col in metric_candidates:
            if col not in result.columns:
                continue

            # Reference distribution from pool
            ref_values = pd.to_numeric(peer_pool.loc[pool_mask, col], errors="coerce").dropna()
            if len(ref_values) < 2:
                result.loc[group_mask, f"{col}_pctile"] = 50.0
                continue

            target_values = pd.to_numeric(result.loc[group_mask, col], errors="coerce").fillna(0.0)

            # Compute rank percentiles
            # For each value, calculate percent of reference values <= target
            pctiles = target_values.apply(
                lambda v: float(np.mean(ref_values <= v) * 100.0)
            )

            if col in INVERTED_METRICS:
                pctiles = 100.0 - pctiles

            result.loc[group_mask, f"{col}_pctile"] = pctiles.round(1)

    return result


def get_player_percentile_profile(
    df: pd.DataFrame,
    player_name: str,
    position_group: Optional[str] = None
) -> Dict[str, float]:
    """
    Retrieves dictionary of key metric percentiles for a specific player.
    """
    player_row = df[df["player"].str.lower() == player_name.lower()]
    if player_row.empty:
        return {}

    row = player_row.iloc[0]
    pos = position_group or row.get("position_group", "MF")
    metrics = POSITION_KEY_METRICS.get(pos, POSITION_KEY_METRICS["MF"])

    profile = {}
    for m in metrics:
        pct_col = f"{m}_pctile"
        if pct_col in row:
            profile[m] = float(row[pct_col])
        elif m in row:
            # Fallback to absolute value if percentile not precalculated
            profile[m] = float(row[m])

    return profile
