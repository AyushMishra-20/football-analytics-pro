"""
Player Similarity & Replacement Engine.
Uses standardized per-90 metrics and cosine similarity / k-nearest neighbors
to identify replacements for any target player with customizable recruitment filters.
"""

import os
import joblib
from typing import List, Optional, Dict, Tuple
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
from metrics.per90 import compute_per90_metrics, apply_possession_adjustment

SAVED_MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_models")
os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
SIMILARITY_MODEL_PATH = os.path.join(SAVED_MODELS_DIR, "similarity_engine.joblib")

SIMILARITY_FEATURES = [
    "goals_per90", "assists_per90", "xg_per90", "xa_per90",
    "key_passes_per90", "progressive_passes_per90", "progressive_carries_per90",
    "tackles_interceptions_padj_per90", "pressures_padj_per90", "pass_accuracy"
]

class PlayerSimilarityEngine:
    """
    Standardized Cosine Similarity / KNN Player Matching Engine.
    """

    def __init__(self):
        self.scaler = StandardScaler()
        self.nn_model = NearestNeighbors(metric="cosine", algorithm="brute")
        self.feature_cols = SIMILARITY_FEATURES
        self.players_df = pd.DataFrame()
        self.scaled_features = None
        self.is_fitted = False

    def fit(self, df: pd.DataFrame):
        """
        Fits StandardScaler and NearestNeighbors on player database.
        """
        if df.empty:
            return

        # Prepare per90 & possession-adjusted metrics
        enriched = compute_per90_metrics(df)
        enriched = apply_possession_adjustment(enriched)

        # Ensure all similarity feature columns exist
        for col in self.feature_cols:
            if col not in enriched.columns:
                enriched[col] = 0.0

        self.players_df = enriched.reset_index(drop=True)
        feat_matrix = self.players_df[self.feature_cols].fillna(0.0).values

        self.scaled_features = self.scaler.fit_transform(feat_matrix)
        self.nn_model.fit(self.scaled_features)
        self.is_fitted = True

        self.save()

    def find_replacements(
        self,
        target_player_name: str,
        n_recommendations: int = 5,
        max_age: Optional[int] = None,
        max_market_value_eur: Optional[float] = None,
        league: Optional[str] = None,
        same_position_only: bool = True
    ) -> pd.DataFrame:
        """
        Finds the most statistically similar replacement players for target_player_name,
        applying recruitment constraints (budget, age ceiling, league).
        """
        if not self.is_fitted:
            self.load_or_fit()

        target_idx_matches = self.players_df.index[
            self.players_df["player"].str.lower() == target_player_name.lower()
        ].tolist()

        if not target_idx_matches:
            return pd.DataFrame()

        target_idx = target_idx_matches[0]
        target_vec = self.scaled_features[target_idx].reshape(1, -1)
        target_pos_group = self.players_df.loc[target_idx, "position_group"]

        # Search nearest neighbors across entire pool
        n_neighbors = min(len(self.players_df), 50)
        distances, indices = self.nn_model.kneighbors(target_vec, n_neighbors=n_neighbors)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == target_idx:
                continue  # Skip target player themselves

            row = self.players_df.iloc[idx]

            # Filters
            if same_position_only and row["position_group"] != target_pos_group:
                continue
            if max_age is not None and row["age"] > max_age:
                continue
            if max_market_value_eur is not None and row.get("market_value_eur", 0) > max_market_value_eur:
                continue
            if league and league != "All Leagues" and row.get("league") != league:
                continue

            similarity_pct = round(max(0.0, (1.0 - dist) * 100.0), 1)

            results.append({
                "player": row["player"],
                "team": row["team"],
                "league": row["league"],
                "position": row["position"],
                "position_group": row["position_group"],
                "age": int(row["age"]),
                "minutes": int(row["minutes"]),
                "similarity_score": similarity_pct,
                "market_value_eur": float(row.get("market_value_eur", 0.0)),
                "contract_expiry": int(row.get("contract_expiry_year", 2026)),
                "goals_per90": float(row.get("goals_per90", 0.0)),
                "assists_per90": float(row.get("assists_per90", 0.0)),
                "xg_per90": float(row.get("xg_per90", 0.0)),
                "xa_per90": float(row.get("xa_per90", 0.0)),
                "prog_passes_per90": float(row.get("progressive_passes_per90", 0.0)),
                "prog_carries_per90": float(row.get("progressive_carries_per90", 0.0)),
                "tackles_padj_per90": float(row.get("tackles_interceptions_padj_per90", 0.0))
            })

            if len(results) >= n_recommendations:
                break

        return pd.DataFrame(results)

    def save(self, filepath: str = SIMILARITY_MODEL_PATH):
        """Saves similarity engine artifacts with joblib."""
        payload = {
            "scaler": self.scaler,
            "nn_model": self.nn_model,
            "feature_cols": self.feature_cols,
            "players_df": self.players_df,
            "scaled_features": self.scaled_features,
            "is_fitted": self.is_fitted
        }
        joblib.dump(payload, filepath)

    def load_or_fit(self, filepath: str = SIMILARITY_MODEL_PATH):
        """Loads serialized similarity model or fits on master player dataset."""
        if os.path.exists(filepath):
            try:
                payload = joblib.load(filepath)
                self.scaler = payload["scaler"]
                self.nn_model = payload["nn_model"]
                self.feature_cols = payload["feature_cols"]
                self.players_df = payload["players_df"]
                self.scaled_features = payload["scaled_features"]
                self.is_fitted = payload["is_fitted"]
                return
            except Exception:
                pass

        from data.loaders import load_unified_player_season_stats
        df = load_unified_player_season_stats()
        self.fit(df)
