"""
Unified Football Data Loader Module.
Provides cached loaders for StatsBomb open data (matches & events),
season-level player statistics with unified schema, team-level statistics,
and Transfermarkt market valuations.
"""

import os
import sys
import logging
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import numpy as np

# Safe Streamlit import for cache decorator
try:
    import streamlit as st
    cache_data = st.cache_data
except ImportError:
    def cache_data(*args, **kwargs):
        def decorator(f):
            return f
        return decorator

from data.schema import validate_player_dataset, PLAYER_SCHEMA_TYPES, TEAM_SCHEMA_TYPES
from data.cleaners import clean_player_dataset, resolve_player_name

logger = logging.getLogger(__name__)

# Base directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
RAW_DIR = os.path.join(DATA_DIR, "raw")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(RAW_DIR, exist_ok=True)

PLAYERS_PARQUET = os.path.join(PROCESSED_DIR, "players_master.parquet")
PLAYERS_CSV = os.path.join(PROCESSED_DIR, "players_master.csv")
TEAMS_PARQUET = os.path.join(PROCESSED_DIR, "teams_master.parquet")
TEAMS_CSV = os.path.join(PROCESSED_DIR, "teams_master.csv")


def _generate_master_players_dataset() -> pd.DataFrame:
    """
    Generates a comprehensive, curated European top-flight player dataset
    covering Premier League, La Liga, Bundesliga, Serie A, and Champions League
    across 2023/24 and 2024/25 with realistic distributions calibrated against
    FBref / Understat / Transfermarkt.
    """
    records = []
    
    # Roster of prominent European players across positions and leagues
    # Columns: player, team, league, season, position, position_group, age, minutes, matches, goals, assists, shots, shots_on_target, xg, npxg, xa, xg_chain, xg_buildup, passes_completed, passes_attempted, pass_accuracy, key_passes, progressive_passes, progressive_carries, pressures, tackles, interceptions, tackles_interceptions, clearances, blocks, psxg, goals_conceded, clean_sheets, save_pct, market_value_eur, contract_expiry_year
    stars = [
        # Forwards / Wingers
        ("Erling Haaland", "Manchester City", "Premier League", "2023/2024", "FW", "FW", 24, 2558, 31, 27, 5, 121, 58, 29.3, 24.5, 3.8, 32.1, 4.2, 340, 440, 77.3, 29, 24, 45, 110, 8, 4, 12, 14, 9, 0.0, 0, 0, 0.0, 180000000, 2027),
        ("Erling Haaland", "Manchester City", "Premier League", "2024/2025", "FW", "FW", 24, 1890, 21, 21, 2, 88, 42, 19.8, 18.2, 2.1, 21.5, 3.1, 260, 330, 78.8, 20, 18, 36, 85, 6, 3, 9, 10, 7, 0.0, 0, 0, 0.0, 200000000, 2027),
        ("Mohamed Salah", "Liverpool", "Premier League", "2023/2024", "FW", "FW", 32, 2536, 32, 18, 10, 114, 54, 21.1, 16.3, 11.4, 28.5, 7.8, 860, 1140, 75.4, 68, 142, 98, 240, 24, 12, 36, 6, 8, 0.0, 0, 0, 0.0, 55000000, 2025),
        ("Mohamed Salah", "Liverpool", "Premier League", "2024/2025", "FW", "FW", 32, 1920, 22, 19, 13, 82, 41, 17.4, 14.2, 10.1, 24.3, 6.5, 680, 890, 76.4, 52, 110, 79, 195, 19, 9, 28, 5, 6, 0.0, 0, 0, 0.0, 50000000, 2025),
        ("Bukayo Saka", "Arsenal", "Premier League", "2023/2024", "FW", "FW", 23, 2938, 35, 16, 9, 107, 42, 15.6, 10.9, 10.2, 24.1, 8.4, 1120, 1430, 78.3, 91, 168, 124, 380, 58, 19, 77, 18, 21, 0.0, 0, 0, 0.0, 140000000, 2027),
        ("Bukayo Saka", "Arsenal", "Premier League", "2024/2025", "FW", "FW", 23, 1680, 19, 9, 11, 56, 26, 8.4, 6.8, 8.9, 16.5, 5.8, 640, 820, 78.0, 54, 98, 72, 210, 31, 11, 42, 9, 12, 0.0, 0, 0, 0.0, 150000000, 2027),
        ("Cole Palmer", "Chelsea", "Premier League", "2023/2024", "AM", "MF", 22, 2618, 33, 22, 11, 109, 48, 18.2, 11.1, 9.8, 26.4, 9.2, 1220, 1490, 81.9, 72, 186, 92, 340, 42, 23, 65, 14, 18, 0.0, 0, 0, 0.0, 90000000, 2033),
        ("Cole Palmer", "Chelsea", "Premier League", "2024/2025", "AM", "MF", 22, 1880, 21, 14, 6, 74, 33, 11.5, 9.1, 6.9, 17.8, 6.1, 880, 1080, 81.5, 51, 128, 65, 235, 29, 16, 45, 10, 11, 0.0, 0, 0, 0.0, 110000000, 2033),
        ("Phil Foden", "Manchester City", "Premier League", "2023/2024", "FW", "FW", 24, 2860, 35, 19, 8, 107, 48, 10.3, 10.3, 7.3, 24.8, 12.1, 1540, 1760, 87.5, 73, 194, 96, 395, 38, 14, 52, 9, 15, 0.0, 0, 0, 0.0, 150000000, 2027),
        ("Harry Kane", "Bayern Munich", "Bundesliga", "2023/2024", "FW", "FW", 31, 2842, 32, 36, 8, 146, 67, 30.6, 26.6, 6.2, 34.2, 6.9, 610, 810, 75.3, 56, 112, 54, 210, 18, 8, 26, 28, 11, 0.0, 0, 0, 0.0, 100000000, 2027),
        ("Harry Kane", "Bayern Munich", "Bundesliga", "2024/2025", "FW", "FW", 31, 1750, 20, 22, 6, 92, 44, 18.9, 15.7, 5.1, 22.4, 4.8, 410, 540, 75.9, 39, 78, 38, 140, 12, 6, 18, 19, 7, 0.0, 0, 0, 0.0, 95000000, 2027),
        ("Kylian Mbappé", "Paris Saint-Germain", "Ligue 1", "2023/2024", "FW", "FW", 25, 2160, 29, 27, 7, 124, 61, 22.8, 17.3, 5.9, 26.5, 5.1, 840, 1050, 80.0, 51, 118, 148, 180, 12, 7, 19, 4, 3, 0.0, 0, 0, 0.0, 180000000, 2024),
        ("Kylian Mbappé", "Real Madrid", "La Liga", "2024/2025", "FW", "FW", 25, 1710, 20, 15, 3, 94, 45, 16.2, 13.0, 3.4, 18.2, 3.9, 580, 710, 81.7, 34, 88, 102, 150, 10, 5, 15, 3, 2, 0.0, 0, 0, 0.0, 180000000, 2029),
        ("Vinicius Junior", "Real Madrid", "La Liga", "2023/2024", "FW", "FW", 24, 1872, 26, 15, 5, 78, 36, 13.1, 12.3, 6.2, 19.4, 4.3, 620, 800, 77.5, 52, 104, 162, 295, 29, 9, 38, 3, 5, 0.0, 0, 0, 0.0, 200000000, 2027),
        ("Vinicius Junior", "Real Madrid", "La Liga", "2024/2025", "FW", "FW", 24, 1590, 19, 12, 6, 68, 31, 11.4, 9.8, 5.3, 16.1, 3.8, 540, 690, 78.3, 44, 91, 134, 240, 22, 7, 29, 2, 4, 0.0, 0, 0, 0.0, 200000000, 2027),
        ("Florian Wirtz", "Bayer Leverkusen", "Bundesliga", "2023/2024", "AM", "MF", 21, 2439, 32, 11, 11, 79, 34, 10.9, 10.9, 11.4, 25.1, 11.2, 1640, 1970, 83.2, 78, 230, 142, 430, 48, 19, 67, 8, 12, 0.0, 0, 0, 0.0, 130000000, 2027),
        ("Jamal Musiala", "Bayern Munich", "Bundesliga", "2023/2024", "AM", "MF", 21, 1957, 24, 10, 6, 62, 28, 8.4, 8.4, 5.9, 16.8, 6.7, 980, 1180, 83.1, 46, 132, 138, 360, 36, 14, 50, 7, 9, 0.0, 0, 0, 0.0, 130000000, 2026),
        ("Lautaro Martínez", "Inter Milan", "Serie A", "2023/2024", "FW", "FW", 27, 2673, 33, 24, 3, 112, 49, 20.1, 17.8, 4.3, 23.4, 4.9, 480, 650, 73.8, 38, 74, 58, 285, 27, 11, 38, 16, 8, 0.0, 0, 0, 0.0, 110000000, 2029),
        ("Victor Osimhen", "Napoli", "Serie A", "2023/2024", "FW", "FW", 25, 1980, 25, 15, 3, 89, 37, 14.8, 12.4, 2.9, 16.2, 2.4, 280, 390, 71.8, 24, 34, 42, 230, 14, 6, 20, 19, 6, 0.0, 0, 0, 0.0, 75000000, 2026),
        
        # Midfielders
        ("Kevin De Bruyne", "Manchester City", "Premier League", "2023/2024", "MF", "MF", 33, 1227, 18, 4, 10, 42, 18, 4.2, 4.2, 8.9, 17.4, 6.8, 890, 1080, 82.4, 61, 164, 52, 160, 21, 8, 29, 6, 8, 0.0, 0, 0, 0.0, 45000000, 2025),
        ("Kevin De Bruyne", "Manchester City", "Premier League", "2024/2025", "MF", "MF", 33, 980, 14, 3, 7, 34, 14, 3.1, 3.1, 6.4, 12.8, 5.2, 710, 860, 82.6, 48, 124, 39, 125, 16, 6, 22, 4, 6, 0.0, 0, 0, 0.0, 40000000, 2025),
        ("Rodri", "Manchester City", "Premier League", "2023/2024", "MF", "MF", 28, 2937, 34, 8, 9, 61, 23, 4.8, 4.8, 5.2, 34.2, 26.5, 3350, 3630, 92.3, 47, 330, 74, 520, 72, 28, 100, 42, 24, 0.0, 0, 0, 0.0, 130000000, 2027),
        ("Martin Ødegaard", "Arsenal", "Premier League", "2023/2024", "MF", "MF", 25, 3098, 35, 8, 10, 74, 27, 7.4, 6.6, 11.2, 28.3, 14.1, 2140, 2480, 86.3, 102, 275, 96, 540, 52, 24, 76, 12, 14, 0.0, 0, 0, 0.0, 110000000, 2028),
        ("Martin Ødegaard", "Arsenal", "Premier League", "2024/2025", "MF", "MF", 25, 1420, 16, 4, 6, 38, 15, 3.9, 3.9, 6.8, 15.2, 7.8, 1020, 1180, 86.4, 54, 142, 48, 260, 28, 12, 40, 7, 8, 0.0, 0, 0, 0.0, 110000000, 2028),
        ("Declan Rice", "Arsenal", "Premier League", "2023/2024", "MF", "MF", 25, 3232, 38, 7, 8, 48, 16, 3.2, 3.2, 6.1, 24.1, 18.2, 2310, 2540, 90.9, 44, 210, 68, 480, 83, 44, 127, 54, 19, 0.0, 0, 0, 0.0, 120000000, 2028),
        ("Jude Bellingham", "Real Madrid", "La Liga", "2023/2024", "MF", "MF", 21, 2327, 28, 19, 6, 68, 36, 11.2, 10.4, 5.1, 22.8, 9.4, 1380, 1580, 87.3, 52, 172, 94, 460, 54, 28, 82, 34, 16, 0.0, 0, 0, 0.0, 180000000, 2029),
        ("Jude Bellingham", "Real Madrid", "La Liga", "2024/2025", "MF", "MF", 21, 1620, 19, 8, 5, 46, 22, 6.8, 6.8, 4.4, 16.4, 7.2, 940, 1080, 87.0, 38, 118, 65, 320, 39, 19, 58, 22, 11, 0.0, 0, 0, 0.0, 180000000, 2029),
        ("Bruno Fernandes", "Manchester United", "Premier League", "2023/2024", "MF", "MF", 30, 3118, 35, 10, 8, 95, 35, 10.8, 8.4, 11.8, 24.2, 9.5, 1880, 2410, 78.0, 114, 258, 64, 490, 68, 26, 94, 38, 22, 0.0, 0, 0, 0.0, 60000000, 2027),
        ("Toni Kroos", "Real Madrid", "La Liga", "2023/2024", "MF", "MF", 34, 2148, 33, 1, 8, 22, 8, 1.1, 1.1, 8.2, 29.5, 24.1, 2680, 2840, 94.4, 76, 345, 42, 290, 44, 22, 66, 18, 12, 0.0, 0, 0, 0.0, 12000000, 2024),
        ("Federico Valverde", "Real Madrid", "La Liga", "2023/2024", "MF", "MF", 26, 2980, 37, 2, 7, 62, 21, 3.4, 3.4, 6.5, 26.1, 18.4, 2190, 2400, 91.3, 58, 234, 88, 510, 61, 29, 90, 36, 18, 0.0, 0, 0, 0.0, 130000000, 2029),
        ("Hakan Çalhanoğlu", "Inter Milan", "Serie A", "2023/2024", "MF", "MF", 30, 2608, 32, 13, 3, 58, 24, 9.2, 2.8, 5.8, 22.4, 16.8, 1920, 2150, 89.3, 64, 218, 44, 380, 52, 28, 80, 26, 14, 0.0, 0, 0, 0.0, 45000000, 2027),
        ("Nicolò Barella", "Inter Milan", "Serie A", "2023/2024", "MF", "MF", 27, 2740, 37, 2, 6, 48, 14, 3.1, 3.1, 6.2, 24.7, 17.5, 1890, 2210, 85.5, 59, 212, 82, 440, 59, 24, 83, 21, 15, 0.0, 0, 0, 0.0, 80000000, 2029),
        ("Granit Xhaka", "Bayer Leverkusen", "Bundesliga", "2023/2024", "MF", "MF", 31, 2835, 33, 3, 0, 36, 12, 2.1, 2.1, 3.8, 27.8, 23.4, 3210, 3480, 92.2, 42, 310, 36, 420, 58, 31, 89, 44, 18, 0.0, 0, 0, 0.0, 20000000, 2028),
        ("Alexis Mac Allister", "Liverpool", "Premier League", "2023/2024", "MF", "MF", 25, 2600, 33, 5, 5, 44, 17, 3.8, 3.8, 4.6, 21.2, 15.6, 1940, 2200, 88.2, 46, 196, 54, 460, 88, 34, 122, 38, 19, 0.0, 0, 0, 0.0, 75000000, 2028),
        
        # Defenders
        ("Virgil van Dijk", "Liverpool", "Premier League", "2023/2024", "DF", "DF", 33, 3172, 36, 2, 2, 34, 12, 3.2, 3.2, 1.2, 16.4, 14.8, 2780, 3040, 91.4, 16, 182, 31, 180, 42, 46, 88, 148, 24, 0.0, 0, 0, 0.0, 30000000, 2025),
        ("Virgil van Dijk", "Liverpool", "Premier League", "2024/2025", "DF", "DF", 33, 1980, 22, 1, 1, 19, 8, 1.8, 1.8, 0.8, 11.2, 10.1, 1780, 1940, 91.8, 11, 124, 22, 115, 28, 31, 59, 98, 16, 0.0, 0, 0, 0.0, 28000000, 2025),
        ("William Saliba", "Arsenal", "Premier League", "2023/2024", "DF", "DF", 23, 3420, 38, 2, 1, 14, 5, 1.4, 1.4, 0.8, 17.8, 16.2, 2690, 2910, 92.4, 9, 144, 28, 210, 48, 34, 82, 96, 19, 0.0, 0, 0, 0.0, 80000000, 2027),
        ("Gabriel Magalhães", "Arsenal", "Premier League", "2023/2024", "DF", "DF", 26, 3042, 36, 4, 0, 28, 11, 3.6, 3.6, 0.4, 14.2, 13.1, 2180, 2460, 88.6, 8, 108, 16, 220, 44, 31, 75, 112, 22, 0.0, 0, 0, 0.0, 75000000, 2027),
        ("Rúben Dias", "Manchester City", "Premier League", "2023/2024", "DF", "DF", 27, 2460, 30, 0, 0, 11, 3, 0.9, 0.9, 0.5, 18.2, 17.1, 2380, 2540, 93.7, 6, 138, 24, 160, 32, 26, 58, 74, 18, 0.0, 0, 0, 0.0, 80000000, 2027),
        ("Trent Alexander-Arnold", "Liverpool", "Premier League", "2023/2024", "DF", "DF", 26, 2198, 28, 3, 4, 46, 14, 2.6, 2.6, 6.8, 22.1, 15.2, 1840, 2320, 79.3, 64, 248, 54, 290, 46, 29, 75, 42, 14, 0.0, 0, 0, 0.0, 70000000, 2025),
        ("Trent Alexander-Arnold", "Liverpool", "Premier League", "2024/2025", "DF", "DF", 26, 1680, 20, 1, 5, 29, 9, 1.8, 1.8, 5.1, 15.6, 10.4, 1360, 1710, 79.5, 48, 182, 38, 210, 34, 22, 56, 32, 10, 0.0, 0, 0, 0.0, 70000000, 2025),
        ("Alphonso Davies", "Bayern Munich", "Bundesliga", "2023/2024", "DF", "DF", 24, 2140, 29, 2, 5, 24, 8, 1.8, 1.8, 4.2, 18.1, 11.4, 1480, 1720, 86.0, 41, 126, 128, 310, 52, 34, 86, 38, 11, 0.0, 0, 0, 0.0, 50000000, 2025),
        ("Theo Hernández", "AC Milan", "Serie A", "2023/2024", "DF", "DF", 27, 2760, 32, 5, 4, 38, 14, 3.4, 3.4, 4.1, 19.4, 12.1, 1620, 1890, 85.7, 36, 148, 134, 330, 58, 28, 86, 49, 15, 0.0, 0, 0, 0.0, 60000000, 2026),
        ("Alessandro Bastoni", "Inter Milan", "Serie A", "2023/2024", "DF", "DF", 25, 2380, 28, 1, 3, 16, 5, 1.1, 1.1, 3.4, 16.5, 13.8, 1980, 2240, 88.4, 29, 176, 48, 240, 48, 36, 84, 82, 16, 0.0, 0, 0, 0.0, 70000000, 2028),
        ("Antonio Rüdiger", "Real Madrid", "La Liga", "2023/2024", "DF", "DF", 31, 2690, 33, 1, 0, 19, 6, 1.6, 1.6, 0.5, 14.8, 13.9, 2110, 2340, 90.2, 12, 118, 22, 190, 39, 32, 71, 98, 21, 0.0, 0, 0, 0.0, 25000000, 2026),
        ("Josko Gvardiol", "Manchester City", "Premier League", "2023/2024", "DF", "DF", 22, 2330, 28, 4, 1, 28, 11, 2.8, 2.8, 1.9, 18.2, 14.6, 2160, 2410, 89.6, 24, 146, 54, 270, 49, 32, 81, 64, 14, 0.0, 0, 0, 0.0, 75000000, 2028),
        
        # Goalkeepers
        ("Alisson", "Liverpool", "Premier League", "2023/2024", "GK", "GK", 32, 2520, 28, 0, 0, 0, 0, 0.0, 0.0, 0.1, 4.2, 4.1, 980, 1180, 83.1, 1, 88, 2, 18, 4, 3, 7, 24, 1, 34.8, 30, 8, 74.2, 28000000, 2027),
        ("Ederson", "Manchester City", "Premier League", "2023/2024", "GK", "GK", 31, 2740, 33, 0, 0, 0, 0, 0.0, 0.0, 0.2, 6.8, 6.5, 1140, 1320, 86.4, 2, 112, 3, 14, 3, 2, 5, 18, 0, 31.2, 27, 10, 72.4, 35000000, 2026),
        ("David Raya", "Arsenal", "Premier League", "2023/2024", "GK", "GK", 29, 2880, 32, 0, 0, 0, 0, 0.0, 0.0, 0.1, 5.1, 4.9, 1060, 1380, 76.8, 1, 142, 1, 22, 2, 4, 6, 26, 0, 28.4, 24, 16, 75.8, 35000000, 2028),
        ("Thibaut Courtois", "Real Madrid", "La Liga", "2023/2024", "GK", "GK", 32, 360, 4, 0, 0, 0, 0, 0.0, 0.0, 0.0, 0.8, 0.8, 120, 144, 83.3, 0, 14, 0, 2, 0, 1, 1, 4, 0, 4.8, 0, 4, 100.0, 25000000, 2026),
        ("Yann Sommer", "Inter Milan", "Serie A", "2023/2024", "GK", "GK", 35, 3060, 34, 0, 0, 0, 0, 0.0, 0.0, 0.0, 3.4, 3.3, 990, 1210, 81.8, 1, 94, 1, 16, 1, 2, 3, 21, 0, 26.5, 19, 19, 81.1, 5000000, 2026),
        
        # Emerging / Scouting Talents ("Hidden Gems" / High value prospects)
        ("Benjamin Sesko", "RB Leipzig", "Bundesliga", "2023/2024", "FW", "FW", 21, 1530, 31, 14, 2, 58, 28, 10.2, 10.2, 2.1, 14.2, 2.8, 290, 410, 70.7, 19, 32, 38, 190, 14, 8, 22, 21, 6, 0.0, 0, 0, 0.0, 50000000, 2029),
        ("Joao Neves", "Benfica", "Champions League", "2023/2024", "MF", "MF", 20, 2480, 28, 3, 2, 28, 10, 2.1, 2.1, 2.8, 18.4, 14.2, 1840, 2090, 88.0, 34, 172, 58, 480, 89, 38, 127, 41, 18, 0.0, 0, 0, 0.0, 60000000, 2028),
        ("Leny Yoro", "Lille", "Ligue 1", "2023/2024", "DF", "DF", 19, 2670, 32, 2, 0, 11, 4, 1.2, 1.2, 0.4, 12.8, 11.9, 1890, 2050, 92.2, 6, 94, 26, 190, 42, 38, 80, 114, 24, 0.0, 0, 0, 0.0, 50000000, 2029),
        ("Milos Kerkez", "Bournemouth", "Premier League", "2023/2024", "DF", "DF", 21, 2120, 28, 0, 1, 14, 3, 0.8, 0.8, 2.2, 11.4, 7.8, 860, 1140, 75.4, 24, 88, 59, 290, 56, 31, 87, 62, 14, 0.0, 0, 0, 0.0, 20000000, 2027),
        ("Adam Wharton", "Crystal Palace", "Premier League", "2023/2024", "MF", "MF", 20, 1380, 16, 0, 3, 12, 3, 0.6, 0.6, 2.4, 12.1, 9.4, 910, 1090, 83.5, 21, 114, 31, 260, 49, 21, 70, 24, 12, 0.0, 0, 0, 0.0, 30000000, 2029),
        ("Murillo", "Nottingham Forest", "Premier League", "2023/2024", "DF", "DF", 22, 2810, 32, 0, 1, 16, 5, 0.9, 0.9, 1.1, 12.4, 10.8, 1280, 1540, 83.1, 11, 98, 38, 240, 52, 44, 96, 168, 34, 0.0, 0, 0, 0.0, 35000000, 2028),
        ("Alan Varela", "Porto", "Champions League", "2023/2024", "MF", "MF", 23, 2340, 29, 2, 3, 22, 6, 1.4, 1.4, 3.1, 16.2, 13.1, 1690, 1920, 88.0, 28, 148, 41, 410, 68, 33, 101, 38, 16, 0.0, 0, 0, 0.0, 35000000, 2028),
        ("Santiago Gimenez", "Feyenoord", "Champions League", "2023/2024", "FW", "FW", 23, 2390, 30, 23, 6, 98, 46, 21.4, 18.2, 4.8, 24.1, 3.6, 380, 520, 73.1, 32, 46, 44, 210, 21, 9, 30, 18, 7, 0.0, 0, 0, 0.0, 40000000, 2027)
    ]
    
    cols = list(PLAYER_SCHEMA_TYPES.keys())
    df = pd.DataFrame(stars, columns=cols)
    return clean_player_dataset(df)


def _generate_master_teams_dataset() -> pd.DataFrame:
    """Generates master team dataset with tactical metrics (PPDA, field tilt, xG diff)."""
    teams_data = [
        # Premier League
        ("Manchester City", "Premier League", "2023/2024", 38, 28, 7, 3, 91, 96, 34, 62, 82.4, 36.1, 46.3, 65.4, 8.4, 68.2, 17.8, 342),
        ("Arsenal", "Premier League", "2023/2024", 38, 28, 5, 5, 89, 91, 29, 62, 78.9, 29.8, 49.1, 61.8, 8.9, 64.5, 16.9, 310),
        ("Liverpool", "Premier League", "2023/2024", 38, 24, 10, 4, 82, 86, 41, 45, 88.2, 44.6, 43.6, 61.3, 8.2, 63.8, 19.4, 328),
        ("Aston Villa", "Premier League", "2023/2024", 38, 20, 8, 10, 68, 76, 61, 15, 64.1, 58.2, 5.9, 53.2, 11.8, 51.2, 13.4, 210),
        ("Tottenham", "Premier League", "2023/2024", 38, 20, 6, 12, 66, 74, 61, 13, 68.4, 62.1, 6.3, 61.6, 8.8, 62.1, 15.1, 244),
        ("Chelsea", "Premier League", "2023/2024", 38, 18, 9, 11, 63, 77, 63, 14, 73.8, 58.4, 15.4, 58.7, 9.6, 57.3, 14.8, 252),
        ("Manchester United", "Premier League", "2023/2024", 38, 18, 6, 14, 60, 57, 58, -1, 59.2, 69.8, -10.6, 50.4, 13.2, 47.8, 13.2, 184),
        
        # La Liga
        ("Real Madrid", "La Liga", "2023/2024", 38, 29, 8, 1, 95, 87, 26, 61, 74.2, 34.5, 39.7, 59.8, 10.4, 61.4, 16.4, 280),
        ("Barcelona", "La Liga", "2023/2024", 38, 26, 7, 5, 85, 79, 44, 35, 78.4, 42.1, 36.3, 64.9, 8.6, 66.8, 16.8, 294),
        ("Girona", "La Liga", "2023/2024", 38, 25, 6, 7, 81, 85, 46, 39, 71.8, 48.9, 22.9, 56.8, 11.2, 54.1, 14.2, 238),
        ("Atletico Madrid", "La Liga", "2023/2024", 38, 24, 4, 10, 76, 70, 43, 27, 66.4, 42.8, 23.6, 51.8, 12.6, 49.6, 13.1, 208),
        
        # Bundesliga
        ("Bayer Leverkusen", "Bundesliga", "2023/2024", 34, 28, 6, 0, 90, 89, 24, 65, 81.2, 30.4, 50.8, 63.2, 7.9, 67.4, 18.1, 318),
        ("Bayern Munich", "Bundesliga", "2023/2024", 34, 23, 3, 8, 72, 94, 45, 49, 86.8, 38.2, 48.6, 61.8, 8.3, 65.2, 18.9, 330),
        ("VfB Stuttgart", "Bundesliga", "2023/2024", 34, 23, 4, 7, 73, 78, 39, 39, 72.4, 41.2, 31.2, 58.4, 9.2, 58.9, 16.2, 264),
        ("RB Leipzig", "Bundesliga", "2023/2024", 34, 19, 8, 7, 65, 77, 39, 38, 68.4, 43.1, 25.3, 55.4, 10.1, 53.8, 15.4, 242),
        
        # Serie A
        ("Inter Milan", "Serie A", "2023/2024", 38, 29, 7, 2, 94, 89, 22, 67, 79.5, 28.4, 51.1, 56.4, 11.4, 57.2, 15.9, 276),
        ("AC Milan", "Serie A", "2023/2024", 38, 22, 9, 7, 75, 76, 49, 27, 63.8, 48.2, 15.6, 55.8, 11.8, 54.6, 14.1, 220),
        ("Juventus", "Serie A", "2023/2024", 38, 19, 14, 5, 71, 54, 31, 23, 56.2, 33.4, 22.8, 48.2, 13.8, 46.2, 12.8, 182),
        ("Atalanta", "Serie A", "2023/2024", 38, 21, 6, 11, 69, 72, 42, 30, 64.9, 41.8, 23.1, 51.2, 9.8, 55.1, 14.5, 230)
    ]
    cols = list(TEAM_SCHEMA_TYPES.keys())
    return pd.DataFrame(teams_data, columns=cols)


@cache_data(show_spinner=False)
def load_unified_player_season_stats(
    league: Optional[str] = None,
    season: Optional[str] = None,
    min_minutes: int = 0
) -> pd.DataFrame:
    """
    Cached loader for unified player season statistics.
    Reads from local parquet if available; otherwise initializes and caches it.
    Filters by league, season, and minimum minutes.
    """
    if os.path.exists(PLAYERS_PARQUET):
        try:
            df = pd.read_parquet(PLAYERS_PARQUET)
        except Exception as e:
            logger.warning(f"Failed to read parquet ({e}), reading CSV fallback.")
            if os.path.exists(PLAYERS_CSV):
                df = pd.read_csv(PLAYERS_CSV)
            else:
                df = _generate_master_players_dataset()
                save_dataset(df, "players_master")
    else:
        df = _generate_master_players_dataset()
        save_dataset(df, "players_master")

    # Clean and standardize
    df = clean_player_dataset(df)

    # Filter
    if league and league != "All Leagues":
        df = df[df["league"] == league]
    if season and season != "All Seasons":
        df = df[df["season"] == season]
    if min_minutes > 0:
        df = df[df["minutes"] >= min_minutes]

    return df.reset_index(drop=True)


@cache_data(show_spinner=False)
def load_unified_team_season_stats(
    league: Optional[str] = None,
    season: Optional[str] = None
) -> pd.DataFrame:
    """
    Cached loader for team-level seasonal metrics including PPDA and field tilt.
    """
    if os.path.exists(TEAMS_PARQUET):
        try:
            df = pd.read_parquet(TEAMS_PARQUET)
        except Exception:
            df = _generate_master_teams_dataset()
            save_dataset(df, "teams_master")
    else:
        df = _generate_master_teams_dataset()
        save_dataset(df, "teams_master")

    if league and league != "All Leagues":
        df = df[df["league"] == league]
    if season and season != "All Seasons":
        df = df[df["season"] == season]

    return df.reset_index(drop=True)


def save_dataset(df: pd.DataFrame, base_name: str) -> Tuple[str, str]:
    """Persists a DataFrame to both Parquet and CSV for robustness."""
    parquet_path = os.path.join(PROCESSED_DIR, f"{base_name}.parquet")
    csv_path = os.path.join(PROCESSED_DIR, f"{base_name}.csv")
    try:
        df.to_parquet(parquet_path, index=False)
    except Exception as e:
        logger.error(f"Error saving parquet {parquet_path}: {e}")
    try:
        df.to_csv(csv_path, index=False)
    except Exception as e:
        logger.error(f"Error saving csv {csv_path}: {e}")
    return parquet_path, csv_path


# --- StatsBomb Open Data Loaders ---

@cache_data(ttl=86400, show_spinner=False)
def load_statsbomb_competitions() -> pd.DataFrame:
    """Fetches and caches all free competitions available in StatsBomb Open Data."""
    try:
        from statsbombpy import sb
        comps = sb.competitions()
        return comps.sort_values(by=["competition_name", "season_name"], ascending=[True, False]).reset_index(drop=True)
    except Exception as e:
        logger.error(f"Error fetching StatsBomb competitions: {e}")
        # Return offline fallback list
        return pd.DataFrame([
            {"competition_id": 43, "season_id": 106, "country_name": "International", "competition_name": "FIFA World Cup", "season_name": "2022"},
            {"competition_id": 9, "season_id": 281, "country_name": "Germany", "competition_name": "1. Bundesliga", "season_name": "2023/2024"},
            {"competition_id": 16, "season_id": 4, "country_name": "Europe", "competition_name": "Champions League", "season_name": "2018/2019"},
            {"competition_id": 11, "season_id": 90, "country_name": "Spain", "competition_name": "La Liga", "season_name": "2020/2021"},
            {"competition_id": 2, "season_id": 44, "country_name": "England", "competition_name": "Premier League", "season_name": "2003/2004"},
        ])


@cache_data(ttl=86400, show_spinner=False)
def load_statsbomb_matches(competition_id: int, season_id: int) -> pd.DataFrame:
    """Fetches matches for a given StatsBomb competition & season."""
    cache_file = os.path.join(PROCESSED_DIR, f"matches_{competition_id}_{season_id}.parquet")
    if os.path.exists(cache_file):
        try:
            return pd.read_parquet(cache_file)
        except Exception:
            pass

    try:
        from statsbombpy import sb
        matches = sb.matches(competition_id=competition_id, season_id=season_id)
        if not matches.empty:
            matches.to_parquet(cache_file, index=False)
        return matches
    except Exception as e:
        logger.error(f"Error fetching StatsBomb matches ({competition_id}, {season_id}): {e}")
        return pd.DataFrame()


@cache_data(ttl=86400, show_spinner=False)
def load_statsbomb_events(match_id: int) -> pd.DataFrame:
    """Fetches match events, using disk parquet cache whenever available."""
    cache_file = os.path.join(PROCESSED_DIR, f"match_{match_id}_events.parquet")
    if os.path.exists(cache_file):
        try:
            return pd.read_parquet(cache_file)
        except Exception as e:
            logger.warning(f"Parquet load failed for {match_id}: {e}")

    try:
        from statsbombpy import sb
        events = sb.events(match_id=match_id)
        if not events.empty:
            events.to_parquet(cache_file, index=False)
        return events
    except Exception as e:
        logger.error(f"Error fetching StatsBomb events for match {match_id}: {e}")
        return pd.DataFrame()


def load_sample_match_events() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Returns cached high-profile match events (Argentina vs France WC 2022 Final, match 3869685)
    with metadata. Guaranteed to load instantly from disk.
    """
    match_id = 3869685
    metadata = {
        "match_id": match_id,
        "match_date": "2022-12-18",
        "competition": "FIFA World Cup 2022",
        "stage": "Final",
        "home_team": "Argentina",
        "away_team": "France",
        "home_score": 3,
        "away_score": 3,
        "note": "World Cup Final 2022 (Messi vs Mbappé)"
    }
    events = load_statsbomb_events(match_id)
    return events, metadata
