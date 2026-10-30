"""
Unit Tests for Advanced Metrics: Per-90, PAdj, Percentiles, Event Analytics, and Team Indicators.
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from metrics.per90 import compute_per90_metrics, apply_possession_adjustment, filter_sample_size
from metrics.percentiles import compute_positional_percentiles, get_player_percentile_profile
from metrics.team_metrics import compute_ppda, compute_field_tilt, compute_xg_difference, compute_possession_adjusted_shots
from metrics.event_metrics import is_progressive_pass, is_progressive_carry, compute_goalkeeper_psxg_differential


def test_compute_per90_metrics():
    df = pd.DataFrame([{
        "player": "Test Striker",
        "minutes": 1800,  # 20 full 90s
        "goals": 10,
        "xg": 8.0
    }])
    res = compute_per90_metrics(df)
    assert res["goals_per90"].iloc[0] == 0.50
    assert res["xg_per90"].iloc[0] == 0.40


def test_apply_possession_adjustment():
    df = pd.DataFrame([{
        "player": "Test Defender",
        "team_possession": 60.0,
        "tackles": 40,
        "tackles_per90": 2.0
    }])
    res = apply_possession_adjustment(df, padj_metrics=["tackles"])
    # 2.0 * (50 / (100 - 60)) = 2.0 * (50 / 40) = 2.50
    assert res["tackles_padj_per90"].iloc[0] == 2.50


def test_filter_sample_size():
    df = pd.DataFrame([
        {"player": "Player A", "minutes": 1200},
        {"player": "Player B", "minutes": 400}
    ])
    filtered = filter_sample_size(df, min_minutes=900)
    assert len(filtered) == 1
    assert filtered["player"].iloc[0] == "Player A"


def test_compute_positional_percentiles():
    df = pd.DataFrame([
        {"player": "Striker A", "position_group": "FW", "minutes": 1500, "goals_per90": 0.8},
        {"player": "Striker B", "position_group": "FW", "minutes": 1500, "goals_per90": 0.5},
        {"player": "Striker C", "position_group": "FW", "minutes": 1500, "goals_per90": 0.2},
    ])
    res = compute_positional_percentiles(df, benchmark_metrics=["goals_per90"])
    a_pct = res[res["player"] == "Striker A"]["goals_per90_pctile"].iloc[0]
    c_pct = res[res["player"] == "Striker C"]["goals_per90_pctile"].iloc[0]
    assert a_pct > c_pct
    assert a_pct == 100.0


def test_team_metrics():
    # PPDA: Opponent passes / Defensive actions
    ppda = compute_ppda(opponent_passes_allowed=200, defensive_actions=25)
    assert ppda == 8.0

    # Field Tilt
    ft = compute_field_tilt(team_final_third_passes=120, opponent_final_third_passes=60)
    assert ft == 66.7

    # xG Difference
    xgd = compute_xg_difference(xg_for=65.4, xg_against=24.1)
    assert xgd == 41.3


def test_event_metrics_progressive():
    # Defensive half pass from x=65 (opponent half) moving from distance 55 to distance 35
    assert is_progressive_pass(start_x=65.0, start_y=40.0, end_x=85.0, end_y=40.0) is True
    # Pass backward
    assert is_progressive_pass(start_x=85.0, start_y=40.0, end_x=65.0, end_y=40.0) is False

    # Progressive carry
    assert is_progressive_carry(start_x=50.0, start_y=40.0, end_x=70.0, end_y=40.0) is True


def test_goalkeeper_psxg():
    gk = compute_goalkeeper_psxg_differential(shots_faced_psxg=35.0, goals_conceded=30)
    assert gk["psxg_differential"] == 5.0
    assert gk["psxg_ratio"] > 1.0
