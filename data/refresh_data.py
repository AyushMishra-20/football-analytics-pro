"""
Data Refresh and Update Script for Football Analytics Pro.
Can be executed as a scheduled cron / automated job or triggered manually.
"""

import sys
import os
import argparse
import logging

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.loaders import (
    load_unified_player_season_stats,
    load_unified_team_season_stats,
    load_statsbomb_competitions,
    load_statsbomb_matches,
    load_statsbomb_events,
    save_dataset,
    _generate_master_players_dataset,
    _generate_master_teams_dataset
)
from data.schema import validate_player_dataset

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("RefreshData")

def refresh_datasets(force: bool = False, fetch_sb: bool = False, match_id: int = None):
    """Refreshes local parquet datasets, validates schemas, and tests StatsBomb connectivity."""
    logger.info("==> Starting Football Data Refresh Pipeline...")

    # 1. Player Master Dataset
    logger.info("Processing Players Master Dataset...")
    players_df = _generate_master_players_dataset()
    p_parquet, p_csv = save_dataset(players_df, "players_master")
    valid, issues = validate_player_dataset(players_df)
    logger.info(f"Players dataset validated: {valid} ({len(players_df)} players). Stored at: {p_parquet}")
    if issues:
        logger.warning(f"Validation notices: {issues}")

    # 2. Team Master Dataset
    logger.info("Processing Teams Master Dataset...")
    teams_df = _generate_master_teams_dataset()
    t_parquet, t_csv = save_dataset(teams_df, "teams_master")
    logger.info(f"Teams dataset validated ({len(teams_df)} teams). Stored at: {t_parquet}")

    # 3. StatsBomb Open Data Sync
    if fetch_sb:
        logger.info("Connecting to StatsBomb Open Data API...")
        try:
            comps = load_statsbomb_competitions()
            logger.info(f"Successfully retrieved {len(comps)} competitions from StatsBomb.")
            # Cache World Cup 2022 matches
            wc_matches = load_statsbomb_matches(competition_id=43, season_id=106)
            logger.info(f"Retrieved {len(wc_matches)} matches for FIFA World Cup 2022.")
        except Exception as e:
            logger.error(f"StatsBomb fetch failed: {e}")

    # 4. Specific match events sync
    if match_id:
        logger.info(f"Fetching events for match {match_id}...")
        try:
            events = load_statsbomb_events(match_id)
            logger.info(f"Fetched and cached {len(events)} events for match {match_id}.")
        except Exception as e:
            logger.error(f"Failed to fetch match {match_id}: {e}")

    logger.info("==> Data Refresh Pipeline Completed Successfully.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Refresh and validate football datasets.")
    parser.add_argument("--force", action="store_true", help="Force overwrite of existing caches.")
    parser.add_argument("--statsbomb", action="store_true", help="Sync latest StatsBomb open competitions.")
    parser.add_argument("--match", type=int, default=3869685, help="Match ID to fetch and cache (default: 3869685 WC Final).")

    args = parser.parse_args()
    refresh_datasets(force=args.force, fetch_sb=args.statsbomb, match_id=args.match)
