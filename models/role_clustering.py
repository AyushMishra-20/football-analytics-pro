"""
Player Role Clustering & Archetype Labeling Pipeline.
Combines Principal Component Analysis (PCA) and K-Means Clustering
to segment players into tactical archetypes based on normalized per-90 metrics.
"""

import os
import joblib
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from metrics.per90 import compute_per90_metrics, apply_possession_adjustment

SAVED_MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_models")
os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
CLUSTER_MODEL_PATH = os.path.join(SAVED_MODELS_DIR, "role_clusterer.joblib")

CLUSTER_FEATURES = [
    "goals_per90", "xg_per90", "assists_per90", "xa_per90",
    "key_passes_per90", "progressive_passes_per90", "progressive_carries_per90",
    "tackles_interceptions_padj_per90", "clearances_per90", "pass_accuracy"
]

# Canonical archetype semantic descriptions
ARCHETYPE_DESCRIPTIONS = {
    "Box Finisher / Pure Striker": "Specializes in penalty box movement, high shot conversion, and clinical finishing off minimal touches.",
    "Elite Creator / Playmaker": "Operates between the lines, delivering incisive through balls, key passes, and high expected assists (xA).",
    "Dynamic Ball-Carrier / Inside Forward": "Attacks open space with direct dribbling, high progressive carries, and shot creation from wide areas.",
    "Deep-Lying Controller": "Dictates tempo from midfield with exceptional pass completion, ball circulation, and forward progression.",
    "Defensive Ball-Winner / Anchor": "Disrupts opponent possession sequences through high-volume tackles, interceptions, and aggressive pressing.",
    "Stopper / Defensive Anchor": "Guards the penalty area with dominant clearances, blocked shots, and aerial command."
}


class PlayerArchetypeClusterer:
    """
    Unsupervised PCA + K-Means Role Archetype Classifier.
    """

    def __init__(self, n_clusters: int = 6):
        self.n_clusters = n_clusters
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=3, random_state=42)
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.feature_cols = CLUSTER_FEATURES
        self.cluster_labels_map: Dict[int, str] = {}
        self.is_fitted = False

    def _assign_cluster_names(self, centers_orig_scale: np.ndarray):
        """
        Interprets cluster centroids based on feature dominance to assign tactical labels.
        """
        # Feature indices
        idx_goals = self.feature_cols.index("goals_per90")
        idx_keypass = self.feature_cols.index("key_passes_per90")
        idx_prog_carry = self.feature_cols.index("progressive_carries_per90")
        idx_prog_pass = self.feature_cols.index("progressive_passes_per90")
        idx_tackles = self.feature_cols.index("tackles_interceptions_padj_per90")
        idx_clear = self.feature_cols.index("clearances_per90")

        assigned = {}
        available_labels = list(ARCHETYPE_DESCRIPTIONS.keys())

        for k in range(self.n_clusters):
            c = centers_orig_scale[k]
            # Determine distinguishing signature
            if c[idx_goals] > 0.45:
                label = "Box Finisher / Pure Striker"
            elif c[idx_clear] > 2.5:
                label = "Stopper / Defensive Anchor"
            elif c[idx_tackles] > 3.0:
                label = "Defensive Ball-Winner / Anchor"
            elif c[idx_prog_carry] > 4.5:
                label = "Dynamic Ball-Carrier / Inside Forward"
            elif c[idx_keypass] > 2.0:
                label = "Elite Creator / Playmaker"
            else:
                label = "Deep-Lying Controller"

            assigned[k] = label

        self.cluster_labels_map = assigned

    def fit(self, df: pd.DataFrame):
        """
        Trains scaler, PCA, and KMeans clustering on player database.
        """
        if df.empty:
            return

        enriched = compute_per90_metrics(df)
        enriched = apply_possession_adjustment(enriched)

        for col in self.feature_cols:
            if col not in enriched.columns:
                enriched[col] = 0.0

        feat_matrix = enriched[self.feature_cols].fillna(0.0).values
        scaled = self.scaler.fit_transform(feat_matrix)
        pca_transformed = self.pca.fit_transform(scaled)
        self.kmeans.fit(pca_transformed)

        # Unscale centroids to interpret real-world metrics
        centroids_pca = self.kmeans.cluster_centers_
        centroids_scaled = self.pca.inverse_transform(centroids_pca)
        centroids_orig = self.scaler.inverse_transform(centroids_scaled)

        self._assign_cluster_names(centroids_orig)
        self.is_fitted = True
        self.save()

    def predict_player_archetype(self, player_stats: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predicts tactical archetype for an individual player given their stats dictionary.
        """
        if not self.is_fitted:
            self.load_or_fit()

        vec = []
        for col in self.feature_cols:
            vec.append(float(player_stats.get(col, 0.0)))

        arr = np.array(vec).reshape(1, -1)
        scaled = self.scaler.transform(arr)
        pca_vec = self.pca.transform(scaled)
        cluster_id = int(self.kmeans.predict(pca_vec)[0])
        label = self.cluster_labels_map.get(cluster_id, "Tactical Hybrid")

        return {
            "cluster_id": cluster_id,
            "archetype": label,
            "description": ARCHETYPE_DESCRIPTIONS.get(label, "Balanced multi-faceted tactical profile."),
            "pca_coords": pca_vec[0].round(2).tolist()
        }

    def save(self, filepath: str = CLUSTER_MODEL_PATH):
        """Saves role clusterer model state."""
        payload = {
            "scaler": self.scaler,
            "pca": self.pca,
            "kmeans": self.kmeans,
            "feature_cols": self.feature_cols,
            "cluster_labels_map": self.cluster_labels_map,
            "is_fitted": self.is_fitted
        }
        joblib.dump(payload, filepath)

    def load_or_fit(self, filepath: str = CLUSTER_MODEL_PATH):
        """Loads serialized clusterer or fits from master player records."""
        if os.path.exists(filepath):
            try:
                payload = joblib.load(filepath)
                self.scaler = payload["scaler"]
                self.pca = payload["pca"]
                self.kmeans = payload["kmeans"]
                self.feature_cols = payload["feature_cols"]
                self.cluster_labels_map = payload["cluster_labels_map"]
                self.is_fitted = payload["is_fitted"]
                return
            except Exception:
                pass

        from data.loaders import load_unified_player_season_stats
        df = load_unified_player_season_stats()
        self.fit(df)
