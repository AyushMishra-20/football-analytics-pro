"""
Unit Tests for Data Layer: Schema, Cleaning, and Loaders.
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys

# Ensure root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.schema import (
    validate_player_dataset,
    map_position_to_group,
    PLAYER_SCHEMA_TYPES
)
from data.cleaners import (
    clean_player_dataset,
    resolve_player_name,
    compute_shot_distance_angle
)
from data.loaders import (
    load_unified_player_season_stats,
    load_unified_team_season_stats,
    load_sample_match_events
)


def test_map_position_to_group():
    assert map_position_to_group("Striker") == "FW"
    assert map_position_to_group("LW") == "FW"
    assert map_position_to_group("Central Midfield") == "MF"
    assert map_position_to_group("CAM") == "MF"
    assert map_position_to_group("Center Back") == "DF"
    assert map_position_to_group("Fullback") == "DF"
    assert map_position_to_group("Goalkeeper") == "GK"
    assert map_position_to_group(None) == "MF"


def test_resolve_player_name():
    assert resolve_player_name("K. De Bruyne") or resolve_player_name("Kevin De Bruyne") == "Kevin De Bruyne"
    assert resolve_player_name("Erling Haaland") == "Erling Haaland"
    assert resolve_player_name("Mohamed Salah") == "Mohamed Salah"
    assert resolve_player_name(None) == "Unknown Player"


def test_clean_player_dataset():
    raw_df = pd.DataFrame([{
        "player": "Kevin De Bruyne",
        "team": "Manchester City",
        "league": "Premier League",
        "season": "2023/2024",
        "position": "AM",
        "minutes": 1200,
        "goals": 4,
        "xg": 4.2
    }])
    cleaned = clean_player_dataset(raw_df)
    assert not cleaned.empty
    assert cleaned["position_group"].iloc[0] == "MF"
    assert "xg_chain" in cleaned.columns
    assert isinstance(cleaned["goals"].iloc[0], (int, np.integer))


def test_compute_shot_distance_angle():
    # Shot from penalty spot: x=108, y=40 on 120x80 pitch
    dist, angle = compute_shot_distance_angle(108.0, 40.0)
    assert 11.0 <= dist <= 13.0
    assert angle > 0.0


def test_load_unified_player_season_stats():
    df = load_unified_player_season_stats()
    assert not df.empty
    assert len(df) >= 30
    is_valid, issues = validate_player_dataset(df)
    assert is_valid, f"Player dataset failed schema validation: {issues}"
    assert "Erling Haaland" in df["player"].values


def test_load_unified_team_season_stats():
    teams = load_unified_team_season_stats()
    assert not teams.empty
    assert "Manchester City" in teams["team"].values
    assert "ppda" in teams.columns
    assert "field_tilt" in teams.columns


def test_load_sample_match_events():
    events, meta = load_sample_match_events()
    assert not events.empty
    assert len(events) >= 1000
    assert meta["home_team"] == "Argentina"
    assert meta["away_team"] == "France"
