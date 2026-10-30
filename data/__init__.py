"""
Data Layer Module for Football Analytics Pro.
Provides unified schemas, cleaning pipelines, and cached loaders.
"""

from data.schema import (
    POSITION_GROUPS,
    PLAYER_SCHEMA_TYPES,
    TEAM_SCHEMA_TYPES,
    map_position_to_group,
    validate_player_dataset
)

from data.cleaners import (
    normalize_text,
    resolve_player_name,
    clean_player_dataset,
    compute_shot_distance_angle
)

from data.loaders import (
    load_unified_player_season_stats,
    load_unified_team_season_stats,
    load_statsbomb_competitions,
    load_statsbomb_matches,
    load_statsbomb_events,
    load_sample_match_events,
    save_dataset
)

__all__ = [
    "POSITION_GROUPS",
    "PLAYER_SCHEMA_TYPES",
    "TEAM_SCHEMA_TYPES",
    "map_position_to_group",
    "validate_player_dataset",
    "normalize_text",
    "resolve_player_name",
    "clean_player_dataset",
    "compute_shot_distance_angle",
    "load_unified_player_season_stats",
    "load_unified_team_season_stats",
    "load_statsbomb_competitions",
    "load_statsbomb_matches",
    "load_statsbomb_events",
    "load_sample_match_events",
    "save_dataset"
]
