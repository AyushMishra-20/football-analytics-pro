"""
Unified Football Analytics Schema Definitions and Validation.
Standardizes player, team, match, and event structures across StatsBomb, FBref, Understat, and Transfermarkt.
"""

from typing import Dict, List, Tuple, Set, Optional
import pandas as pd
import numpy as np

# Core canonical positions
POSITION_GROUPS: Dict[str, str] = {
    # Forwards / Wingers
    "FW": "FW",
    "Forward": "FW",
    "Striker": "FW",
    "ST": "FW",
    "CF": "FW",
    "LW": "FW",
    "RW": "FW",
    "Left Wing": "FW",
    "Right Wing": "FW",
    "Winger": "FW",
    "Second Striker": "FW",
    
    # Midfielders
    "MF": "MF",
    "Midfielder": "MF",
    "CM": "MF",
    "Central Midfield": "MF",
    "AM": "MF",
    "CAM": "MF",
    "Attacking Midfield": "MF",
    "DM": "MF",
    "CDM": "MF",
    "Defensive Midfield": "MF",
    "LM": "MF",
    "RM": "MF",
    "Left Midfield": "MF",
    "Right Midfield": "MF",
    
    # Defenders
    "DF": "DF",
    "Defender": "DF",
    "CB": "DF",
    "Center Back": "DF",
    "Centre-Back": "DF",
    "FB": "DF",
    "Fullback": "DF",
    "LB": "DF",
    "Left Back": "DF",
    "RB": "DF",
    "Right Back": "DF",
    "WB": "DF",
    "LWB": "DF",
    "RWB": "DF",
    "Wing Back": "DF",
    
    # Goalkeepers
    "GK": "GK",
    "Goalkeeper": "GK"
}

# Required unified schema columns for Player Season Statistics
PLAYER_SCHEMA_TYPES: Dict[str, type] = {
    "player": str,
    "team": str,
    "league": str,
    "season": str,
    "position": str,
    "position_group": str,
    "age": int,
    "minutes": int,
    "matches": int,
    "goals": int,
    "assists": int,
    "shots": int,
    "shots_on_target": int,
    "xg": float,
    "npxg": float,
    "xa": float,
    "xg_chain": float,
    "xg_buildup": float,
    "passes_completed": int,
    "passes_attempted": int,
    "pass_accuracy": float,
    "key_passes": int,
    "progressive_passes": int,
    "progressive_carries": int,
    "pressures": int,
    "tackles": int,
    "interceptions": int,
    "tackles_interceptions": int,
    "clearances": int,
    "blocks": int,
    "psxg": float,
    "goals_conceded": int,
    "clean_sheets": int,
    "save_pct": float,
    "market_value_eur": float,
    "contract_expiry_year": int,
}

# Team Level Metrics Schema
TEAM_SCHEMA_TYPES: Dict[str, type] = {
    "team": str,
    "league": str,
    "season": str,
    "matches": int,
    "wins": int,
    "draws": int,
    "losses": int,
    "points": int,
    "goals_for": int,
    "goals_against": int,
    "goal_difference": int,
    "xg_for": float,
    "xg_against": float,
    "xg_difference": float,
    "possession_avg": float,
    "ppda": float,           # Passes Allowed Per Defensive Action
    "field_tilt": float,      # Share of final-third passes (%)
    "shots_padj": float,      # Possession-adjusted shots per 90
    "deep_completions": int,
}

def map_position_to_group(pos: Optional[str]) -> str:
    """Normalize detailed position strings to one of FW, MF, DF, GK."""
    if not pos or pd.isna(pos):
        return "MF"
    pos_str = str(pos).strip()
    if pos_str in POSITION_GROUPS:
        return POSITION_GROUPS[pos_str]
    for key, group in POSITION_GROUPS.items():
        if key.lower() in pos_str.lower():
            return group
    return "MF"

def validate_player_dataset(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """
    Validate that a DataFrame conforms to the unified player schema.
    Returns (is_valid, list_of_errors_or_warnings).
    """
    messages = []
    if df is None or df.empty:
        return False, ["DataFrame is empty or None."]

    missing_cols = [c for c in PLAYER_SCHEMA_TYPES.keys() if c not in df.columns]
    if missing_cols:
        messages.append(f"Missing required columns: {missing_cols}")

    # Check for nulls in primary identifiers
    for id_col in ["player", "team", "league", "season"]:
        if id_col in df.columns:
            null_count = df[id_col].isna().sum()
            if null_count > 0:
                messages.append(f"Column '{id_col}' has {null_count} null rows.")

    is_valid = len(missing_cols) == 0
    return is_valid, messages
