"""
Event-Level Analytics Engine for StatsBomb and match event data.
Computes progressive passes, progressive carries, xG, npxG, xA,
xGChain, xGBuildup, and Goalkeeper PSxG +/-.
"""

from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import numpy as np

def extract_shot_features(event: pd.Series) -> Dict[str, Any]:
    """
    Extracts geometric and situational features from a single shot event.
    Standard pitch dimensions: 120 x 80.
    """
    loc = event.get("location")
    if isinstance(loc, (list, tuple)) and len(loc) >= 2:
        x, y = float(loc[0]), float(loc[1])
    else:
        x, y = 100.0, 40.0

    goal_x, goal_y = 120.0, 40.0
    dx = max(0.1, goal_x - x)
    dy = abs(goal_y - y)
    distance = np.sqrt(dx**2 + dy**2)

    # Visible goal angle
    post1_y, post2_y = 36.34, 43.66
    if (y >= post1_y) and (y <= post2_y):
        angle = np.arctan2(post2_y - y, dx) + np.arctan2(y - post1_y, dx)
    else:
        angle = abs(np.arctan2(post2_y - y, dx) - np.arctan2(post1_y - y, dx))

    body_part = str(event.get("shot_body_part", "Right Foot")).lower()
    is_header = 1 if "head" in body_part else 0
    shot_type = str(event.get("shot_type", "Open Play")).lower()
    is_penalty = 1 if "penalty" in shot_type else 0
    is_free_kick = 1 if "free kick" in shot_type else 0
    first_time = 1 if event.get("shot_first_time", False) is True else 0

    return {
        "x": x,
        "y": y,
        "distance": round(distance, 2),
        "angle": round(float(angle), 3),
        "is_header": is_header,
        "is_penalty": is_penalty,
        "is_free_kick": is_free_kick,
        "first_time": first_time
    }

def is_progressive_pass(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    pitch_length: float = 120.0,
    pitch_width: float = 80.0
) -> bool:
    """
    Evaluates whether a pass meets the industry progressive standard:
    - Originates outside the defending 40% of the pitch (start_x >= 48 in a 120-unit pitch)
    - Moves the ball at least 25% closer to goal center if from own half (start_x < 60)
    - Moves the ball at least 10 units closer to goal center if in opponent half (start_x >= 60)
    """
    if start_x < (pitch_length * 0.4):
        return False

    goal_x, goal_y = pitch_length, pitch_width / 2.0
    d_start = np.sqrt((goal_x - start_x)**2 + (goal_y - start_y)**2)
    d_end = np.sqrt((goal_x - end_x)**2 + (goal_y - end_y)**2)

    if start_x < (pitch_length * 0.5):
        # In own midfield: at least 25% reduction in distance
        return bool((d_start - d_end) >= (0.25 * d_start))
    else:
        # In attacking half: at least 10 units gain toward goal
        return bool((d_start - d_end) >= 10.0)

def is_progressive_carry(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    pitch_length: float = 120.0,
    pitch_width: float = 80.0
) -> bool:
    """
    Evaluates whether a carry meets the progressive standard:
    - Minimum 10 units forward distance toward goal center
    - Originates outside defending penalty box
    """
    if start_x < 20.0:
        return False
    goal_x, goal_y = pitch_length, pitch_width / 2.0
    d_start = np.sqrt((goal_x - start_x)**2 + (goal_y - start_y)**2)
    d_end = np.sqrt((goal_x - end_x)**2 + (goal_y - end_y)**2)
    return bool((d_start - d_end) >= 10.0)

def compute_match_xg_chains(events: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """
    Computes xGChain and xGBuildup for each player in a match.
    - xGChain: total xG of all possession sequences the player was involved in
    - xGBuildup: xGChain excluding the player's own direct shots and key passes
    """
    if events.empty or "possession" not in events.columns:
        return {}

    # Map each possession sequence to its max xG shot if one occurred
    possession_xg = {}
    shots = events[events["type"] == "Shot"]
    for _, shot in shots.iterrows():
        poss_id = shot["possession"]
        shot_xg = float(shot.get("shot_statsbomb_xg", 0.1) or 0.1)
        possession_xg[poss_id] = max(possession_xg.get(poss_id, 0.0), shot_xg)

    player_chains: Dict[str, Dict[str, float]] = {}

    for poss_id, chain_xg in possession_xg.items():
        if chain_xg <= 0:
            continue
        chain_events = events[events["possession"] == poss_id]
        players_in_chain = chain_events["player"].dropna().unique()

        # Identify who took shot or played key pass in this possession
        shot_takers = set(chain_events[chain_events["type"] == "Shot"]["player"].dropna())
        key_passers = set()
        if "pass_shot_assist" in chain_events.columns:
            key_passers = set(chain_events[chain_events["pass_shot_assist"] == True]["player"].dropna())

        for p in players_in_chain:
            if p not in player_chains:
                player_chains[p] = {"xg_chain": 0.0, "xg_buildup": 0.0}
            player_chains[p]["xg_chain"] += chain_xg

            # If player didn't take the shot and didn't make the assist pass, it counts as buildup
            if p not in shot_takers and p not in key_passers:
                player_chains[p]["xg_buildup"] += chain_xg

    # Round values
    for p in player_chains:
        player_chains[p]["xg_chain"] = round(player_chains[p]["xg_chain"], 3)
        player_chains[p]["xg_buildup"] = round(player_chains[p]["xg_buildup"], 3)

    return player_chains

def compute_goalkeeper_psxg_differential(
    shots_faced_psxg: float,
    goals_conceded: int
) -> Dict[str, float]:
    """
    Computes Post-Shot Expected Goals differential (PSxG +/-).
    Positive indicates shot stopping exceeding expected conceding baseline.
    """
    diff = shots_faced_psxg - float(goals_conceded)
    return {
        "psxg": round(shots_faced_psxg, 2),
        "goals_conceded": goals_conceded,
        "psxg_differential": round(diff, 2),
        "psxg_ratio": round(shots_faced_psxg / max(1.0, float(goals_conceded)), 2)
    }
