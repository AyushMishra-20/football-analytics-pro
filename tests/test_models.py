"""
Unit Tests for Machine Learning Models: Custom xG, Similarity, Match Predictor, and Role Clusterer.
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.xg_model import CustomXGModel
from models.similarity import PlayerSimilarityEngine
from models.match_predictor import DixonColesMatchPredictor
from models.role_clustering import PlayerArchetypeClusterer
from data.loaders import load_unified_player_season_stats, load_unified_team_season_stats


def test_custom_xg_model():
    model = CustomXGModel()
    metrics = model.fit(pd.DataFrame())
    assert model.is_fitted is True
    assert "logistic_regression" in metrics
    assert "gradient_boosting" in metrics
    assert metrics["gradient_boosting"]["roc_auc"] > 0.40

    test_shot = pd.DataFrame([{
        "location": [112.0, 40.0],
        "shot_body_part": "Right Foot",
        "shot_type": "Open Play",
        "shot_first_time": True,
        "shot_outcome": "Saved"
    }])
    preds = model.predict_xg(test_shot)
    assert len(preds) == 1
    assert 0.0 <= preds[0] <= 1.0


def test_player_similarity_engine():
    engine = PlayerSimilarityEngine()
    players = load_unified_player_season_stats()
    engine.fit(players)
    assert engine.is_fitted is True

    replacements = engine.find_replacements("Erling Haaland", n_recommendations=3)
    assert not replacements.empty
    assert len(replacements) <= 3
    assert "similarity_score" in replacements.columns
    assert "player" in replacements.columns


def test_dixon_coles_match_predictor():
    predictor = DixonColesMatchPredictor()
    teams = load_unified_team_season_stats()
    predictor.fit_from_team_stats(teams)
    assert predictor.is_fitted is True

    pred = predictor.predict_match("Manchester City", "Liverpool")
    assert "p_home_win" in pred
    assert "p_draw" in pred
    assert "p_away_win" in pred
    assert "grid" in pred
    # Sum of probabilities approximately 100%
    total_prob = pred["p_home_win"] + pred["p_draw"] + pred["p_away_win"]
    assert 98.0 <= total_prob <= 102.0


def test_player_archetype_clusterer():
    clusterer = PlayerArchetypeClusterer()
    players = load_unified_player_season_stats()
    clusterer.fit(players)
    assert clusterer.is_fitted is True

    sample_stats = {
        "goals_per90": 0.95,
        "xg_per90": 0.90,
        "key_passes_per90": 0.8,
        "progressive_passes_per90": 1.2,
        "progressive_carries_per90": 2.5,
        "tackles_interceptions_padj_per90": 0.5,
        "clearances_per90": 0.4,
        "pass_accuracy": 78.0
    }
    result = clusterer.predict_player_archetype(sample_stats)
    assert "archetype" in result
    assert "cluster_id" in result
    assert isinstance(result["archetype"], str)
