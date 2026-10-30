"""
Scouting and Decision Support Module.
Provides shortlist builders, hidden gems value detectors,
and tactical team style profiling.
"""

from scouting.shortlist import build_scouting_shortlist
from scouting.hidden_gems import find_hidden_gems
from scouting.team_profiling import generate_team_style_profile

__all__ = [
    "build_scouting_shortlist",
    "find_hidden_gems",
    "generate_team_style_profile"
]
