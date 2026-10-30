"""
Data Cleaning, Normalization, and Name Resolution Pipeline.
Handles character normalization, duplicate merging, null imputation,
and coordinate conversions.
"""

import unicodedata
import re
from typing import Optional, Dict
import pandas as pd
import numpy as np

# Canonical common name mappings
NAME_ALIASES: Dict[str, str] = {
    "de bruyne": "Kevin De Bruyne",
    "kevin de bruyne": "Kevin De Bruyne",
    "erling haaland": "Erling Haaland",
    "haaland": "Erling Haaland",
    "virgil van dijk": "Virgil van Dijk",
    "van dijk": "Virgil van Dijk",
    "lionel messi": "Lionel Messi",
    "messi": "Lionel Messi",
    "kylian mbappe": "Kylian Mbappé",
    "mbappe": "Kylian Mbappé",
    "kylian mbappé": "Kylian Mbappé",
    "bukayo saka": "Bukayo Saka",
    "saka": "Bukayo Saka",
    "martin odegaard": "Martin Ødegaard",
    "martin ødegaard": "Martin Ødegaard",
    "rodri": "Rodri",
    "rodrigo hernández cascante": "Rodri",
    "vinicius junior": "Vinicius Junior",
    "vinicius jr": "Vinicius Junior",
    "vinícius júnior": "Vinicius Junior",
    "jude bellingham": "Jude Bellingham",
    "bellingham": "Jude Bellingham",
    "mohamed salah": "Mohamed Salah",
    "salah": "Mohamed Salah",
    "harry kane": "Harry Kane",
    "kane": "Harry Kane",
    "bruno fernandes": "Bruno Fernandes",
    "william saliba": "William Saliba",
    "declan rice": "Declan Rice",
    "alisson becker": "Alisson",
    "ederson moraes": "Ederson",
    "thibaut courtois": "Thibaut Courtois"
}

def normalize_text(text: Optional[str]) -> str:
    """Normalize accents, diacritics and strip extra whitespace."""
    if text is None or pd.isna(text):
        return ""
    text_str = str(text).strip()
    # NFKD decomposes characters (e.g., 'é' into 'e' + accent)
    decomposed = unicodedata.normalize('NFKD', text_str)
    ascii_only = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', ascii_only).strip()

def resolve_player_name(raw_name: Optional[str]) -> str:
    """Resolves player aliases, abbreviations, and accents to canonical name."""
    if raw_name is None or pd.isna(raw_name):
        return "Unknown Player"
    cleaned = normalize_text(raw_name).lower()
    if cleaned in NAME_ALIASES:
        return NAME_ALIASES[cleaned]
    # Check if raw name with normalized spaces is present
    stripped = str(raw_name).strip()
    return stripped

def clean_player_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans raw player DataFrame:
    - Normalizes names and text fields
    - Deduplicates transfers by keeping record with highest minutes
    - Enforces numeric types and fills missing values gracefully
    - Normalizes position groups
    """
    if df is None or df.empty:
        return pd.DataFrame()

    data = df.copy()

    # Normalize player and team names
    if "player" in data.columns:
        data["player"] = data["player"].apply(resolve_player_name)
    if "team" in data.columns:
        data["team"] = data["team"].astype(str).str.strip()
    if "league" in data.columns:
        data["league"] = data["league"].astype(str).str.strip()

    # Deduplicate: if player appears multiple times in same season & league, sort by minutes and drop duplicates
    sort_cols = [c for c in ["player", "season", "league", "minutes"] if c in data.columns]
    if len(sort_cols) >= 3:
        data = data.sort_values(by="minutes", ascending=False)
        data = data.drop_duplicates(subset=[c for c in ["player", "season", "league"] if c in data.columns], keep="first")

    # Map position to group
    from data.schema import map_position_to_group, PLAYER_SCHEMA_TYPES
    if "position" in data.columns:
        if "position_group" not in data.columns:
            data["position_group"] = data["position"].apply(map_position_to_group)
        else:
            data["position_group"] = data["position_group"].fillna(data["position"].apply(map_position_to_group))

    # Fill defaults and enforce data types
    for col, col_type in PLAYER_SCHEMA_TYPES.items():
        if col not in data.columns:
            if col_type == int:
                data[col] = 0
            elif col_type == float:
                data[col] = 0.0
            else:
                data[col] = "Unknown"
        else:
            if col_type == int:
                data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0).astype(int)
            elif col_type == float:
                data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0.0).round(2)
            else:
                data[col] = data[col].fillna("Unknown").astype(str)

    return data.reset_index(drop=True)

def compute_shot_distance_angle(x: float, y: float, pitch_length: float = 120.0, pitch_width: float = 80.0) -> tuple:
    """
    Computes distance (meters/yards) and angle (radians) to goal center (pitch_length, pitch_width/2).
    Goal center is at x=pitch_length, y=pitch_width/2.
    Goal width is standard 8 yards / 7.32 meters (y between pitch_width/2 - 4 and pitch_width/2 + 4).
    """
    goal_x = pitch_length
    goal_y = pitch_width / 2.0
    dx = max(0.1, goal_x - x)
    dy = abs(goal_y - y)
    
    distance = np.sqrt(dx**2 + dy**2)
    
    # Visible goal angle between posts
    post1_y = goal_y - 3.66
    post2_y = goal_y + 3.66
    
    angle1 = np.arctan2(abs(post1_y - y), dx)
    angle2 = np.arctan2(abs(post2_y - y), dx)
    
    if (y >= post1_y) and (y <= post2_y):
        angle = np.arctan2(post2_y - y, dx) + np.arctan2(y - post1_y, dx)
    else:
        angle = abs(np.arctan2(post2_y - y, dx) - np.arctan2(post1_y - y, dx))
        
    return float(distance), float(angle)
