"""
Advanced Football Metrics Module.
Calculates per-90 rates, possession adjustments (PAdj),
positional percentiles, team dominance indicators, and match event metrics.
"""

from metrics.per90 import (
    DEFAULT_PER90_METRICS,
    DEFENSIVE_PADJ_METRICS,
    filter_sample_size,
    compute_per90_metrics,
    apply_possession_adjustment
)

from metrics.percentiles import (
    POSITION_KEY_METRICS,
    compute_positional_percentiles,
    get_player_percentile_profile
)

from metrics.team_metrics import (
    compute_ppda,
    compute_field_tilt,
    compute_possession_adjusted_shots,
    compute_xg_difference,
    enrich_team_metrics
)

from metrics.event_metrics import (
    extract_shot_features,
    is_progressive_pass,
    is_progressive_carry,
    compute_match_xg_chains,
    compute_goalkeeper_psxg_differential
)

__all__ = [
    "DEFAULT_PER90_METRICS",
    "DEFENSIVE_PADJ_METRICS",
    "filter_sample_size",
    "compute_per90_metrics",
    "apply_possession_adjustment",
    "POSITION_KEY_METRICS",
    "compute_positional_percentiles",
    "get_player_percentile_profile",
    "compute_ppda",
    "compute_field_tilt",
    "compute_possession_adjusted_shots",
    "compute_xg_difference",
    "enrich_team_metrics",
    "extract_shot_features",
    "is_progressive_pass",
    "is_progressive_carry",
    "compute_match_xg_chains",
    "compute_goalkeeper_psxg_differential"
]
