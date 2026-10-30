"""
Machine Learning & Predictive Modeling Suite for Football Analytics Pro.
Provides trained, calibrated models for:
- Expected Goals (xG) estimation and calibration benchmarking
- Player Cosine Similarity & Replacement Engine
- Poisson & Dixon-Coles Match Outcome Forecasting with Elo Ratings
- Tactical Role & Archetype Clustering (PCA + K-Means)
"""

from models.xg_model import CustomXGModel
from models.similarity import PlayerSimilarityEngine
from models.match_predictor import DixonColesMatchPredictor
from models.role_clustering import PlayerArchetypeClusterer

__all__ = [
    "CustomXGModel",
    "PlayerSimilarityEngine",
    "DixonColesMatchPredictor",
    "PlayerArchetypeClusterer"
]
