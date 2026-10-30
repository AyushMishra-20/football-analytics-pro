"""
Match Outcome Prediction Engine: Poisson / Dixon-Coles & Elo Rating System.
Predicts match outcome probabilities (Home Win, Draw, Away Win)
and computes a full scoreline probability matrix with Dixon-Coles correlation adjustment.
"""

import os
import joblib
from typing import Dict, Tuple, List, Optional, Any
import numpy as np
import pandas as pd
from scipy.stats import poisson
import plotly.graph_objects as go
from viz.theme import get_theme

SAVED_MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_models")
os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
MATCH_MODEL_PATH = os.path.join(SAVED_MODELS_DIR, "match_predictor.joblib")


class DixonColesMatchPredictor:
    """
    Dixon-Coles & Poisson Match Prediction Model.
    """

    def __init__(self, rho: float = -0.05, home_advantage: float = 1.25):
        self.rho = rho  # Dixon-Coles low-score parameter
        self.home_advantage = home_advantage
        self.team_ratings: Dict[str, Dict[str, float]] = {}
        self.elo_ratings: Dict[str, float] = {}
        self.is_fitted = False

    def _dixon_coles_tau(self, x: int, y: int, lambda_param: float, mu_param: float) -> float:
        """Low-score joint probability adjustment factor."""
        if x == 0 and y == 0:
            return 1.0 - (lambda_param * mu_param * self.rho)
        elif x == 0 and y == 1:
            return 1.0 + (lambda_param * self.rho)
        elif x == 1 and y == 0:
            return 1.0 + (mu_param * self.rho)
        elif x == 1 and y == 1:
            return 1.0 - self.rho
        else:
            return 1.0

    def fit_from_team_stats(self, teams_df: pd.DataFrame):
        """
        Estimates attack and defense strength parameters from team season records.
        """
        if teams_df.empty:
            return

        avg_goals_for = teams_df["goals_for"].sum() / max(1, teams_df["matches"].sum())

        for _, row in teams_df.iterrows():
            team = row["team"]
            matches = max(1, int(row["matches"]))
            gf_per_match = float(row["goals_for"]) / matches
            ga_per_match = float(row["goals_against"]) / matches

            # Attack rating: relative to league average
            attack = gf_per_match / max(0.5, avg_goals_for)
            # Defense rating: relative to league average (lower is stronger defense)
            defense = ga_per_match / max(0.5, avg_goals_for)

            self.team_ratings[team] = {
                "attack": round(attack, 3),
                "defense": round(defense, 3),
                "matches": matches
            }

            # Initialize Elo rating (baseline 1500 + points delta)
            pts = int(row.get("points", 40))
            self.elo_ratings[team] = 1500.0 + (pts - 38) * 15.0

        self.is_fitted = True
        self.save()

    def predict_match(
        self,
        home_team: str,
        away_team: str,
        max_goals: int = 5
    ) -> Dict[str, Any]:
        """
        Predicts match outcome probabilities and generates scoreline probability grid.
        """
        if not self.is_fitted:
            self.load_or_fit()

        home_stats = self.team_ratings.get(home_team, {"attack": 1.1, "defense": 0.95})
        away_stats = self.team_ratings.get(away_team, {"attack": 1.0, "defense": 1.05})

        # Expected goals for home and away
        # Baseline average goals per match ~ 1.35 per team
        base_rate = 1.35
        lambda_home = base_rate * home_stats["attack"] * away_stats["defense"] * self.home_advantage
        mu_away = base_rate * away_stats["attack"] * home_stats["defense"]

        # Ensure realistic positive rates
        lambda_home = max(0.3, min(4.5, lambda_home))
        mu_away = max(0.3, min(4.0, mu_away))

        # Compute (max_goals + 1) x (max_goals + 1) joint distribution grid
        grid = np.zeros((max_goals + 1, max_goals + 1))
        p_home_win = 0.0
        p_draw = 0.0
        p_away_win = 0.0

        for h in range(max_goals + 1):
            for a in range(max_goals + 1):
                p_h = poisson.pmf(h, lambda_home)
                p_a = poisson.pmf(a, mu_away)
                tau = self._dixon_coles_tau(h, a, lambda_home, mu_away)
                prob = max(0.0, p_h * p_a * tau)
                grid[h, a] = prob

        # Normalize grid to sum to 1.0
        grid = grid / grid.sum()

        for h in range(max_goals + 1):
            for a in range(max_goals + 1):
                prob = grid[h, a]
                if h > a:
                    p_home_win += prob
                elif h == a:
                    p_draw += prob
                else:
                    p_away_win += prob

        # Most likely scoreline
        unravel_idx = np.unravel_index(np.argmax(grid), grid.shape)
        top_score = (int(unravel_idx[0]), int(unravel_idx[1]))

        # Elo expectation
        home_elo = self.elo_ratings.get(home_team, 1500.0)
        away_elo = self.elo_ratings.get(away_team, 1500.0)
        elo_home_win_prob = 1.0 / (1.0 + 10 ** ((away_elo - home_elo - 65.0) / 400.0))

        return {
            "home_team": home_team,
            "away_team": away_team,
            "lambda_home_xg": round(lambda_home, 2),
            "mu_away_xg": round(mu_away, 2),
            "p_home_win": round(float(p_home_win) * 100.0, 1),
            "p_draw": round(float(p_draw) * 100.0, 1),
            "p_away_win": round(float(p_away_win) * 100.0, 1),
            "most_likely_score": f"{top_score[0]} - {top_score[1]}",
            "most_likely_score_prob": round(float(grid[top_score]) * 100.0, 1),
            "grid": grid,
            "home_elo": round(home_elo, 0),
            "away_elo": round(away_elo, 0),
            "elo_home_win_prob": round(elo_home_win_prob * 100.0, 1)
        }

    def plot_scoreline_grid(
        self,
        prediction: Dict[str, Any],
        theme: str = "dark"
    ) -> go.Figure:
        """
        Renders the joint scoreline probability matrix as an interactive heatmap.
        """
        th = get_theme(theme)
        grid = prediction["grid"] * 100.0  # Convert to percent
        home = prediction["home_team"]
        away = prediction["away_team"]

        max_g = grid.shape[0]
        x_labels = [f"{away} {i}" for i in range(max_g)]
        y_labels = [f"{home} {i}" for i in range(max_g)]

        # Custom text format
        text_matrix = [[f"{val:.1f}%" for val in row] for row in grid]

        fig = go.Figure(data=go.Heatmap(
            z=grid,
            x=x_labels,
            y=y_labels,
            text=text_matrix,
            texttemplate="%{text}",
            colorscale="Viridis" if theme == "dark" else "Blues",
            showscale=True,
            colorbar=dict(title="Prob %", tickfont=dict(color=th["text_secondary"]))
        ))

        fig.update_layout(
            template=th["plotly_template"],
            title=dict(
                text=f"Scoreline Probability Matrix: {home} vs {away}",
                font=dict(color=th["text_primary"], size=15)
            ),
            xaxis=dict(title=f"{away} Goals (Away)", tickfont=dict(color=th["text_primary"])),
            yaxis=dict(title=f"{home} Goals (Home)", tickfont=dict(color=th["text_primary"])),
            paper_bgcolor=th["bg_color"],
            plot_bgcolor=th["bg_color"],
            margin=dict(l=50, r=40, t=60, b=50)
        )

        return fig

    def save(self, filepath: str = MATCH_MODEL_PATH):
        """Saves Dixon-Coles predictor state."""
        payload = {
            "team_ratings": self.team_ratings,
            "elo_ratings": self.elo_ratings,
            "rho": self.rho,
            "home_advantage": self.home_advantage,
            "is_fitted": self.is_fitted
        }
        joblib.dump(payload, filepath)

    def load_or_fit(self, filepath: str = MATCH_MODEL_PATH):
        """Loads serialized model or fits from master team records."""
        if os.path.exists(filepath):
            try:
                payload = joblib.load(filepath)
                self.team_ratings = payload["team_ratings"]
                self.elo_ratings = payload["elo_ratings"]
                self.rho = payload["rho"]
                self.home_advantage = payload["home_advantage"]
                self.is_fitted = payload["is_fitted"]
                return
            except Exception:
                pass

        from data.loaders import load_unified_team_season_stats
        teams_df = load_unified_team_season_stats()
        self.fit_from_team_stats(teams_df)
