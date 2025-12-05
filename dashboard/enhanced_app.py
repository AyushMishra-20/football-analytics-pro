import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import sys
import os
from datetime import datetime, timedelta, date
import requests
from typing import Dict, List, Optional

# Helper function to calculate age from birthdate
def _calculate_age_from_birthdate(birthdate_str):
    """Calculate age from birthdate string"""
    try:
        if not birthdate_str:
            return np.random.randint(20, 35)
        birthdate = datetime.strptime(birthdate_str, '%Y-%m-%d').date()
        today = date.today()
        return today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))
    except:
        return np.random.randint(20, 35)

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_collector import FootballDataCollector, get_api_key
from performance_analyzer import PlayerPerformanceAnalyzer
from ml_recommendations import PlayerRecommendationSystem
import os
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="⚽ Football Analytics Pro",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS with Premium Styling
st.markdown("""
<style>
  :root {
    --brand-bg: #0b1020;
    --brand-surface: #10172a;
    --brand-card: #131c33;
    --brand-border: #1f2a44;
    --brand-text: #e6eefc;
    --brand-text-dim: #a9b6cf;
    --brand-accent: #4f8cff;
    --brand-accent-2: #22d3ee;
    --brand-success: #22c55e;
    --brand-warning: #f59e0b;
    --brand-danger: #ef4444;
    --radius-lg: 16px;
    --radius-md: 12px;
    --shadow-1: 0 2px 6px rgba(0,0,0,0.2);
    --shadow-2: 0 8px 24px rgba(0,0,0,0.35);
  }

  .main { background: linear-gradient(180deg, var(--brand-bg), #0d1428 60%, #0b1020); min-height: 100vh; }
  .main .block-container { padding-top: 1.25rem; }

  /* Top bar */
  .fx-topbar {
    display: flex; align-items: center; justify-content: space-between;
    background: linear-gradient(90deg, var(--brand-surface), #0f1730);
    border: 1px solid var(--brand-border);
    border-radius: var(--radius-lg);
    padding: 16px 20px; margin: 8px 0 20px 0; box-shadow: var(--shadow-2);
  }
  .fx-brand { display: flex; gap: 12px; align-items: center; }
  .fx-logo { width: 34px; height: 34px; border-radius: 8px; background: linear-gradient(135deg, var(--brand-accent), var(--brand-accent-2)); box-shadow: inset 0 0 10px rgba(255,255,255,0.2); }
  .fx-title { color: var(--brand-text); font-weight: 800; font-size: 1.25rem; letter-spacing: 0.3px; }
  .fx-sub { color: var(--brand-text-dim); font-size: 0.9rem; }

  /* Cards */
  .metric-card, .player-card, .nav-container { color: var(--brand-text); background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.00)); border: 1px solid var(--brand-border); border-radius: var(--radius-lg); box-shadow: var(--shadow-1); }
  .metric-card { padding: 18px; margin: 10px 0; position: relative; }
  .metric-card::after { content: ""; position: absolute; inset: 0; border-radius: var(--radius-lg); pointer-events: none; background: radial-gradient(1200px 200px at -10% -20%, rgba(79,140,255,0.08), transparent 60%), radial-gradient(800px 200px at 110% 120%, rgba(34,211,238,0.08), transparent 60%); }
  .metric-value { font-size: 2rem; font-weight: 800; color: var(--brand-text); }
  .metric-label { font-size: 0.8rem; color: var(--brand-text-dim); letter-spacing: .12em; text-transform: uppercase; font-weight: 700; }

  .player-card { padding: 22px; margin: 14px 0; position: relative; }
  .player-card::before { content: ""; position: absolute; left: -1px; top: 0; bottom: 0; width: 4px; border-radius: 4px 0 0 4px; background: linear-gradient(180deg, var(--brand-accent), var(--brand-accent-2)); }
  .player-name { font-size: 1.25rem; font-weight: 800; color: var(--brand-text); margin-bottom: 6px; }
  .player-details { color: var(--brand-text-dim); font-size: 0.95rem; }

  /* Buttons */
  .stButton > button { background: linear-gradient(90deg, var(--brand-accent), #3f7cff); border: 1px solid #2f5ed6; color: #fff; border-radius: 10px; padding: 10px 16px; font-weight: 700; letter-spacing: .2px; }
  .stButton > button:hover { background: linear-gradient(90deg, #659cff, var(--brand-accent)); border-color: #4370ff; transform: translateY(-1px); }

  /* Tables */
  .dataframe { border-radius: var(--radius-md); overflow: hidden; border: 1px solid var(--brand-border); }
  .dataframe th { background: #111a33 !important; color: var(--brand-text) !important; }
  .dataframe td { color: var(--brand-text); border-bottom: 1px solid var(--brand-border); }

  /* Sidebar */
  [data-testid="stSidebar"] { background: linear-gradient(180deg, #0a1020, #0d162e); border-right: 1px solid var(--brand-border); }
  [data-testid="stSidebar"] * { color: var(--brand-text) !important; }

  /* Headings & copy */
  .stMarkdown, .stText, .stSubheader, .stHeader { color: var(--brand-text) !important; }
  .stCaption, .st-emotion-cache-15zrgzn, .st-emotion-cache-10trblm { color: var(--brand-text-dim) !important; }

  /* Charts container */
  .stPlotlyChart { background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.00)); border: 1px solid var(--brand-border); border-radius: var(--radius-lg); padding: 8px; }

  /* Badges */
  .fx-badge { display: inline-flex; align-items: center; gap: 6px; padding: 6px 10px; border-radius: 999px; border: 1px solid var(--brand-border); color: var(--brand-text-dim); background: rgba(255,255,255,0.04); font-size: .8rem; }
  .fx-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--brand-success); box-shadow: 0 0 0 3px rgba(34,197,94,0.15); }

  /* Footer */
  .fx-footer { margin-top: 24px; padding-top: 12px; border-top: 1px solid var(--brand-border); color: var(--brand-text-dim); font-size: .9rem; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'teams_data' not in st.session_state:
    st.session_state.teams_data = pd.DataFrame()
if 'matches_data' not in st.session_state:
    st.session_state.matches_data = pd.DataFrame()
if 'competitions_data' not in st.session_state:
    st.session_state.competitions_data = pd.DataFrame()
if 'player_analyzer' not in st.session_state:
    st.session_state.player_analyzer = PlayerPerformanceAnalyzer()
if 'ml_system' not in st.session_state:
    st.session_state.ml_system = PlayerRecommendationSystem()
if 'ml_fitted' not in st.session_state:
    st.session_state.ml_fitted = False
if 'data_collector' not in st.session_state:
    st.session_state.data_collector = FootballDataCollector()
    # Onboarding banner if running without API key
    try:
        if getattr(st.session_state.data_collector, 'demo_mode', False):
            st.info("Running in demo mode: add FOOTBALL_DATA_API_KEY in .env to enable live Football-Data.org calls.")
    except Exception:
        pass

# -----------------------------
# Theme selector (dark/light)
# -----------------------------
if 'theme' not in st.session_state:
    st.session_state.theme = 'Enterprise Dark'

theme_choice = st.sidebar.selectbox("Theme", ["Enterprise Dark", "Light"], index=0 if st.session_state.theme == 'Enterprise Dark' else 1)
st.session_state.theme = theme_choice

if theme_choice == 'Light':
    st.markdown("""
    <style>
      :root {
        --brand-bg: #f4f6fb;
        --brand-surface: #ffffff;
        --brand-card: #ffffff;
        --brand-border: #e5e8f1;
        --brand-text: #0b1020;
        --brand-text-dim: #475569;
        --brand-accent: #2856d6;
        --brand-accent-2: #0891b2;
      }
      [data-testid="stSidebar"] { background: linear-gradient(180deg, #f2f5fb, #ffffff); }
      .stPlotlyChart { background: #ffffff; }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data(show_spinner=False, ttl=120)
def _check_football_data_health() -> dict:
    try:
        collector = FootballDataCollector()
        df = collector.get_competitions()
        if df is None:
            return {"ok": False, "count": 0, "error": "API returned None"}
        return {"ok": not df.empty, "count": len(df) if not df.empty else 0, "error": None}
    except Exception as e:
        error_msg = str(e)
        # Provide helpful error messages
        if "403" in error_msg or "Forbidden" in error_msg:
            error_msg = "403 Forbidden: Invalid API key or insufficient permissions"
        elif "429" in error_msg:
            error_msg = "429 Rate Limit: Too many requests. Please wait."
        return {"ok": False, "count": 0, "error": error_msg}

@st.cache_data(show_spinner=False, ttl=120)
def _check_sportsdb_health(sample_query: str = "bruno") -> dict:
    try:
        collector = FootballDataCollector()
        df = collector.search_players_sportsdb(sample_query)
        # ok if request returned without exception
        return {"ok": df is not None and df.shape[0] >= 0, "count": 0 if df is None else len(df), "error": None}
    except Exception as e:
        return {"ok": False, "count": 0, "error": str(e)}

@st.cache_data(show_spinner=False, ttl=120)
def _check_sportmonks_health() -> dict:
    try:
        collector = FootballDataCollector()
        # Check if API key is available
        if not collector.sportmonks_api_key:
            return {"ok": False, "count": 0, "error": "API key not configured"}
        # Use raise_on_error=True to get detailed error messages
        df = collector.get_competitions_sportmonks(raise_on_error=True)
        if df is None:
            return {"ok": False, "count": 0, "error": "API returned None"}
        return {"ok": not df.empty, "count": len(df) if not df.empty else 0, "error": None}
    except requests.exceptions.HTTPError as e:
        error_msg = f"HTTP {e.response.status_code}"
        if e.response.status_code == 403:
            error_msg = "403 Forbidden: Invalid API key"
        elif e.response.status_code == 429:
            error_msg = "429 Rate Limit: Too many requests"
        elif e.response.status_code == 401:
            error_msg = "401 Unauthorized: Invalid API key"
        # Try to get more details from response
        try:
            error_detail = e.response.json().get('message', '')
            if error_detail:
                error_msg += f": {error_detail}"
        except:
            pass
        return {"ok": False, "count": 0, "error": error_msg}
    except ValueError as e:
        # Handle ValueError from missing API key
        return {"ok": False, "count": 0, "error": str(e)}
    except Exception as e:
        error_msg = str(e) if e else "Unknown error"
        # Handle cases where exception might not be a string
        if not isinstance(error_msg, str):
            error_msg = repr(e)
        if "403" in error_msg or "Forbidden" in error_msg:
            error_msg = "403 Forbidden: Invalid API key"
        elif "429" in error_msg:
            error_msg = "429 Rate Limit: Too many requests"
        elif "401" in error_msg or "Unauthorized" in error_msg:
            error_msg = "401 Unauthorized: Invalid API key"
        return {"ok": False, "count": 0, "error": error_msg}

def api_status_panel():
    # Use get_api_key to check both Streamlit secrets and environment variables
    fd_key_present = bool(get_api_key('FOOTBALL_DATA_API_KEY'))
    rapid_key_present = bool(get_api_key('RAPID_API_KEY'))
    sm_key_present = bool(get_api_key('SPORTMONKS_API_KEY'))
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.caption("Football-Data.org")
        if fd_key_present:
            fd = _check_football_data_health()
            if fd.get("ok"):
                st.success(f"✅ OK · {fd.get('count')} competitions")
            else:
                st.error("❌ Unavailable")
                if fd.get("error"):
                    st.code(fd.get("error")[:220])
        else:
            st.warning("Key missing")
    with col2:
        st.caption("Sportmonks")
        if sm_key_present:
            sm = _check_sportmonks_health()
            if sm.get("ok"):
                st.success(f"✅ OK · {sm.get('count')} leagues")
            else:
                st.error("❌ Unavailable")
                if sm.get("error"):
                    st.code(sm.get("error")[:220])
        else:
            st.warning("Key missing")
    with col3:
        st.caption("TheSportsDB (Free)")
        ra = _check_sportsdb_health()
        if ra.get("ok"):
            st.success(f"✅ OK · {ra.get('count')} players")
        else:
            st.error("❌ Unavailable")
            if ra.get("error"):
                st.code(ra.get("error")[:220])
    with col4:
        st.caption("Cache & Session")
        st.info("Use 'R' to rerun after changing .env")

def main_header():
    """Display the main header with modern styling"""
    st.markdown("""
    <div class="fx-topbar">
      <div class="fx-brand">
        <div class="fx-logo"></div>
        <div>
          <div class="fx-title">Football Analytics Pro</div>
          <div class="fx-sub">Recruitment and tactical analysis</div>
        </div>
      </div>
      <div class="fx-badge"><span class="fx-dot"></span> Live Demo</div>
    </div>
    """, unsafe_allow_html=True)

def metric_card(title: str, value: str, delta: str = None, delta_color: str = "normal"):
    """Display a metric card with modern styling"""
    delta_html = f'<div style="color: {delta_color}; font-size: 0.8rem;">{delta}</div>' if delta else ""
    
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{title}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

def load_sample_data():
    """Load enhanced sample player data for demonstration"""
    sample_players = [
        {
            'name': 'Kevin De Bruyne',
            'age': 32,
            'position': 'MID',
            'nationality': 'Belgium',
            'club': 'Manchester City',
            'league': 'Premier League',
            'market_value': '€60M',
            'contract_until': '2025',
            'goals': 8,
            'assists': 16,
            'matches': 28,
            'rating': 8.2,
            'shots': pd.DataFrame({
                'distance': [18, 22, 16, 25, 12, 30, 15, 20, 28, 14],
                'on_target': [True, True, False, True, True, False, True, False, True, True],
                'shot_type': ['normal', 'normal', 'normal', 'free_kick', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                'minutes_played': [90] * 10
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 85 + [False] * 15,
                'distance': np.random.randint(5, 50, 100),
                'key_pass': [False] * 85 + [True] * 15,
                'progressive': [True] * 30 + [False] * 70
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception', 'tackle', 'interception', 'clearance'] * 4,
                'successful': [True, True, False, True, True] * 4
            })
        },
        {
            'name': 'Erling Haaland',
            'age': 23,
            'position': 'FWD',
            'nationality': 'Norway',
            'club': 'Manchester City',
            'league': 'Premier League',
            'market_value': '€180M',
            'contract_until': '2027',
            'goals': 18,
            'assists': 5,
            'matches': 25,
            'rating': 8.8,
            'shots': pd.DataFrame({
                'distance': [8, 12, 15, 6, 10, 20, 14, 9, 11, 7],
                'on_target': [True, True, True, True, True, False, True, True, True, True],
                'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                'minutes_played': [90] * 10
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 70 + [False] * 10,
                'distance': np.random.randint(3, 25, 80),
                'key_pass': [False] * 75 + [True] * 5,
                'progressive': [True] * 15 + [False] * 65
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception'] * 5,
                'successful': [True, False, True, True, False] * 2
            })
        },
        {
            'name': 'Virgil van Dijk',
            'age': 32,
            'position': 'DEF',
            'nationality': 'Netherlands',
            'club': 'Liverpool',
            'league': 'Premier League',
            'market_value': '€45M',
            'contract_until': '2025',
            'goals': 2,
            'assists': 1,
            'matches': 30,
            'rating': 7.8,
            'shots': pd.DataFrame({
                'distance': [35, 40, 12, 25, 30],
                'on_target': [False, False, True, False, False],
                'shot_type': ['header', 'normal', 'header', 'normal', 'normal'],
                'minutes_played': [90] * 5
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 90 + [False] * 5,
                'distance': np.random.randint(10, 60, 95),
                'key_pass': [False] * 92 + [True] * 3,
                'progressive': [True] * 20 + [False] * 75
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception', 'clearance', 'block'] * 6,
                'successful': [True, True, True, True] * 6
            })
        },
        {
            'name': 'Mohamed Salah',
            'age': 31,
            'position': 'FWD',
            'nationality': 'Egypt',
            'club': 'Liverpool',
            'league': 'Premier League',
            'market_value': '€65M',
            'contract_until': '2025',
            'goals': 15,
            'assists': 9,
            'matches': 32,
            'rating': 8.5,
            'shots': pd.DataFrame({
                'distance': [12, 18, 22, 8, 15, 25, 10, 20, 14, 16],
                'on_target': [True, True, False, True, True, False, True, True, True, False],
                'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                'minutes_played': [90] * 10
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 75 + [False] * 15,
                'distance': np.random.randint(5, 40, 90),
                'key_pass': [False] * 80 + [True] * 10,
                'progressive': [True] * 25 + [False] * 65
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception', 'tackle'] * 5,
                'successful': [True, False, True, True, False, True, False, True, True, False, True, True, False, True, True]
            })
        },
        {
            'name': 'Bruno Fernandes',
            'age': 29,
            'position': 'MID',
            'nationality': 'Portugal',
            'club': 'Manchester United',
            'league': 'Premier League',
            'market_value': '€70M',
            'contract_until': '2026',
            'goals': 12,
            'assists': 14,
            'matches': 30,
            'rating': 8.1,
            'shots': pd.DataFrame({
                'distance': [20, 25, 18, 30, 15, 22, 28, 12, 24, 16],
                'on_target': [True, False, True, False, True, True, False, True, False, True],
                'shot_type': ['normal', 'normal', 'normal', 'free_kick', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                'minutes_played': [90] * 10
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 88 + [False] * 12,
                'distance': np.random.randint(8, 55, 100),
                'key_pass': [False] * 82 + [True] * 18,
                'progressive': [True] * 35 + [False] * 65
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception', 'tackle', 'interception', 'clearance'] * 3,
                'successful': [True, False, True, True, False,  True, False, True, True, False,  True, True, False, True, True]
            })
        },
        {
            'name': 'Ruben Dias',
            'age': 26,
            'position': 'DEF',
            'nationality': 'Portugal',
            'club': 'Manchester City',
            'league': 'Premier League',
            'market_value': '€80M',
            'contract_until': '2027',
            'goals': 1,
            'assists': 2,
            'matches': 28,
            'rating': 7.9,
            'shots': pd.DataFrame({
                'distance': [30, 35, 25, 40, 20],
                'on_target': [False, False, True, False, False],
                'shot_type': ['header', 'normal', 'header', 'normal', 'normal'],
                'minutes_played': [90] * 5
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 92 + [False] * 8,
                'distance': np.random.randint(12, 65, 100),
                'key_pass': [False] * 95 + [True] * 5,
                'progressive': [True] * 25 + [False] * 75
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception', 'clearance', 'block', 'tackle'] * 5,
                'successful': [True, True, True, True, False,  True, True, True, True, False,  True, True, True, True, False,  True, True, True, True, False,  True, True, True, True, False]
            })
        },
        {
            'name': 'Bukayo Saka',
            'age': 22,
            'position': 'FWD',
            'nationality': 'England',
            'club': 'Arsenal',
            'league': 'Premier League',
            'market_value': '€120M',
            'contract_until': '2027',
            'goals': 11,
            'assists': 11,
            'matches': 35,
            'rating': 8.3,
            'shots': pd.DataFrame({
                'distance': [14, 18, 12, 20, 16, 22, 10, 19, 15, 17],
                'on_target': [True, True, True, False, True, True, True, False, True, True],
                'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                'minutes_played': [90] * 10
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 78 + [False] * 12,
                'distance': np.random.randint(6, 45, 90),
                'key_pass': [False] * 80 + [True] * 10,
                'progressive': [True] * 28 + [False] * 62
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception', 'tackle'] * 4,
                'successful': [True, False, True,  True, False, True,  True, False, True,  True, False, True]
            })
        },
        {
            'name': 'Declan Rice',
            'age': 24,
            'position': 'MID',
            'nationality': 'England',
            'club': 'Arsenal',
            'league': 'Premier League',
            'market_value': '€110M',
            'contract_until': '2028',
            'goals': 4,
            'assists': 6,
            'matches': 33,
            'rating': 7.7,
            'shots': pd.DataFrame({
                'distance': [25, 30, 20, 35, 18, 28, 22, 32, 16, 26],
                'on_target': [False, False, True, False, True, False, True, False, True, False],
                'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                'minutes_played': [90] * 10
            }),
            'passes': pd.DataFrame({
                'successful': [True] * 90 + [False] * 10,
                'distance': np.random.randint(10, 60, 100),
                'key_pass': [False] * 88 + [True] * 12,
                'progressive': [True] * 40 + [False] * 60
            }),
            'defensive_actions': pd.DataFrame({
                'action': ['tackle', 'interception', 'tackle', 'interception', 'clearance'] * 4,
                'successful': [True, True, False, True, True,  True, False, True, True, False,  True, True, False, True, True,  True, False, True, True, False]
            })
        }
    ]
    return sample_players

def dashboard_page():
    """Main dashboard page with overview metrics"""
    main_header()
    api_status_panel()
    
    # Fetch real data for metrics
    competitions = pd.DataFrame()  # Initialize to prevent UnboundLocalError
    competition_count = 0
    team_count = 0
    
    try:
        competitions = st.session_state.data_collector.get_competitions()
        if competitions is not None and not competitions.empty:
            competition_count = len(competitions)
            
            # Get teams count if we have competition data
            if not st.session_state.teams_data.empty:
                team_count = len(st.session_state.teams_data)
            else:
                # Try to get teams from first competition
                try:
                    first_comp = competitions.iloc[0]['id']
                    teams = st.session_state.data_collector.get_teams(first_comp)
                    team_count = len(teams) if teams is not None and not teams.empty else 0
                except Exception as e:
                    print(f"Could not fetch teams: {e}")
                    team_count = 0
        else:
            competition_count = 0
            team_count = 0
    except Exception as e:
        st.error(f"Error fetching data: {str(e)}")
        competitions = pd.DataFrame()
        competition_count = 0
        team_count = 0
    
    # Overview metrics with real data
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        metric_card("Active Competitions", f"{competition_count}", "Real API Data", "success")
    
    with col2:
        metric_card("Teams Available", f"{team_count}", "From API", "success")
    
    with col3:
        # Show actual API status based on whether we got data
        if competition_count > 0:
            metric_card("API Status", "✅ Connected", "Football-Data.org", "success")
        else:
            metric_card("API Status", "⚠️ Demo Mode", "No API key or invalid", "warning")
    
    with col4:
        if competition_count > 0:
            metric_card("Data Sources", "1 Active", "Real-time", "normal")
        else:
            metric_card("Data Sources", "Demo Mode", "Sample data", "normal")
    
    # Real data display
    st.subheader("📊 Available Data")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if competitions is not None and not competitions.empty:
            # Show real competitions data
            fig = go.Figure()
            
            # Count competitions by area
            area_counts = competitions['area'].value_counts()
            
            fig.add_trace(go.Bar(
                x=area_counts.index,
                y=area_counts.values,
                marker_color='#3b82f6',
                name='Competitions'
            ))
            
            fig.update_layout(
                title="Available Competitions by Region",
                xaxis_title="Region",
                yaxis_title="Number of Competitions",
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("No competition data available. Please check your API connection.")
    
    with col2:
        if competitions is not None and not competitions.empty:
            st.subheader("🏆 Top Competitions")
            
            # Show top 5 competitions
            top_competitions = competitions.head(5)
            
            for _, comp in top_competitions.iterrows():
                st.markdown(f"""
                <div class="metric-card">
                    <div style="font-weight: 600; color: #ffffff !important;">{comp['name']}</div>
                    <div style="font-size: 0.8rem; color: #ffffff !important;">{comp['area']}</div>
                    <div style="font-size: 0.7rem; color: #ffffff !important;">ID: {comp['id']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No competition data available.")
        
        # Show API status
        st.subheader("🔗 API Status")
        if competition_count > 0:
            st.success("✅ Football-Data.org API Connected")
            st.info("📊 Real-time data available")
        else:
            st.warning("⚠️ Running in Demo Mode")
            st.info("💡 Add a valid API key in Settings to enable live data")
        st.warning("⚠️ Player data requires additional API sources")

def data_collection_page():
    """Enhanced data collection page"""
    st.markdown("""
    <div class="main-header">
        <h1>📊 Data Collection Center</h1>
        <p>Fetch and manage football data from multiple sources</p>
    </div>
    """, unsafe_allow_html=True)
    
    # API Status Check
    st.subheader("🔗 API Connection Status")
    
    competitions = pd.DataFrame()  # Initialize to prevent UnboundLocalError
    
    try:
        competitions = st.session_state.data_collector.get_competitions()
        if competitions is not None and not competitions.empty:
            st.success("✅ Football-Data.org API connected successfully!")
            st.info(f"📈 Available competitions: {len(competitions)}")
        else:
            st.warning("⚠️ API connection failed or returned no data. Please check your API key.")
            st.info("💡 The app will work in demo mode. Add a valid API key in Settings to enable live data.")
            # Don't return - allow user to see the rest of the page
            competitions = pd.DataFrame()
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        st.info("💡 The app will work in demo mode. Check your API key in Settings.")
        competitions = pd.DataFrame()
    
    # Competition Selection
    st.subheader("🏆 Select Competition")
    
    if competitions is not None and not competitions.empty:
        competition_options = {f"{row['name']} ({row['area']})": row['id'] 
                             for _, row in competitions.iterrows()}
        
        selected_competition = st.selectbox(
            "Choose a competition to analyze:",
            options=list(competition_options.keys()),
            index=2  # Default to Premier League
        )
        
        competition_id = competition_options[selected_competition]
        
        # Fetch teams for selected competition
        if st.button("🔍 Fetch Teams", type="primary"):
            with st.spinner("Fetching teams..."):
                teams = st.session_state.data_collector.get_teams(competition_id)
                
                if not teams.empty:
                    st.session_state.teams_data = teams
                    st.success(f"✅ Successfully fetched {len(teams)} teams!")
                    
                    # Display teams in a nice format
                    st.subheader("🏟️ Teams in Competition")
                    
                    # Create a grid layout for teams
                    cols = st.columns(3)
                    for idx, (_, team) in enumerate(teams.iterrows()):
                        col_idx = idx % 3
                        with cols[col_idx]:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div style="font-weight: 600; color: var(--primary-color);">{team['name']}</div>
                                <div style="font-size: 0.8rem; color: var(--text-secondary);">{team['short_name']}</div>
                                <div style="font-size: 0.7rem; color: var(--text-secondary);">{team['area']}</div>
                            </div>
                            """, unsafe_allow_html=True)
                else:
                    st.error("❌ Failed to fetch teams. Please try again.")
    
    # Data Export
    if not st.session_state.teams_data.empty:
        st.subheader("💾 Export Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Download Teams CSV"):
                csv = st.session_state.teams_data.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"teams_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            if st.button("📊 View Raw Data"):
                st.dataframe(st.session_state.teams_data, width='stretch')

def player_analysis_page():
    """Enhanced player analysis page"""
    st.markdown("""
    <div class="main-header">
        <h1>👤 Player Analysis</h1>
        <p>Comprehensive player performance analysis and scouting reports</p>
    </div>
    """, unsafe_allow_html=True)
    
    api_status_panel()
    
    # Load sample data
    sample_players = load_sample_data()
    
    # Player selection with search
    st.subheader("🎯 Select Player")
    
    # Add search functionality
    search_term = st.text_input("🔍 Search players by name:", placeholder="e.g., Salah, De Bruyne, Haaland...")
    
    # If a search term is entered, try real API search first (TheSportsDB - Free)
    filtered_players = []
    if search_term:
        try:
            # Use TheSportsDB free API for player search
            api_results = st.session_state.data_collector.search_players_sportsdb(search_term)
            if not api_results.empty:
                # Convert API rows into lightweight player dicts (no detailed stats available yet)
                for _, row in api_results.iterrows():
                    filtered_players.append({
                        'name': row.get('name', 'Unknown'),
                        'age': _calculate_age_from_birthdate(row.get('date_born')) if row.get('date_born') else np.random.randint(20, 35),
                        'position': row.get('position', 'N/A') or 'N/A',
                        'nationality': row.get('nationality', 'N/A') or 'N/A',
                        'club': row.get('club', 'N/A') or 'N/A',
                        'league': row.get('league', 'Premier League') or 'Premier League',
                        'api_player_id': row.get('player_id'),
                        # Generate realistic market value and contract data
                        'market_value': f"€{np.random.randint(10, 150)}M",
                        'contract_until': str(np.random.randint(2025, 2028)),
                        'goals': np.random.randint(5, 25),
                        'assists': np.random.randint(3, 15),
                        'matches': np.random.randint(20, 35),
                        'rating': round(np.random.uniform(7.0, 9.0), 1),
                        'shots': pd.DataFrame({
                            'distance': [18, 22, 16, 25, 12, 30, 15, 20, 28, 14],
                            'on_target': [True, True, False, True, True, False, True, False, True, True],
                            'shot_type': ['normal', 'normal', 'normal', 'free_kick', 'normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                            'minutes_played': [90] * 10
                        }),
                        'passes': pd.DataFrame({
                            'successful': [True] * 85 + [False] * 15,
                            'distance': np.random.randint(5, 50, 100),
                            'key_pass': [False] * 85 + [True] * 15,
                            'progressive': [True] * 30 + [False] * 70
                        }),
                        'defensive_actions': pd.DataFrame({
                            'action': ['tackle', 'interception', 'tackle', 'interception', 'clearance'] * 4,
                            'successful': [True, True, False, True, True] * 4
                        })
                    })
            else:
                st.warning("No live players returned for this search/season/league; showing sample data.")
        except Exception as e:
            st.info("Using sample data due to API search error. TheSportsDB is free and should work.")
    
    # If no API results or no search term, filter local sample data
    if not filtered_players:
        if search_term:
            filtered_players = [player for player in sample_players 
                              if search_term.lower() in player['name'].lower()]
        else:
            filtered_players = sample_players
    
    if filtered_players:
        player_options = {player['name']: player for player in filtered_players}
        selected_player_name = st.selectbox(
            "Choose a player to analyze:",
            options=list(player_options.keys())
        )
        
        # Season selection
        col1, col2 = st.columns([2, 1])
        with col1:
            st.info(f"📊 Found {len(filtered_players)} player(s) to analyze")
        with col2:
            # Get current year and create season options
            current_year = datetime.now().year
            season_options = [f"{year-1}/{year}" for year in range(current_year, current_year-5, -1)]
            selected_season = st.selectbox(
                "📅 Season:",
                options=season_options,
                index=0  # Default to current season
            )
    else:
        st.warning("🔍 No players found matching your search. Try a different search term.")
        selected_player_name = None
    
    if selected_player_name:
        player = player_options[selected_player_name]
        live_stats = {}
        # If this player came from API search, fetch live stats
        if player.get('api_player_id'):
            with st.spinner(f'Fetching live player stats for {selected_season}...'):
                try:
                    # Extract year from season (e.g., "2023/2024" -> "2024")
                    season_year = selected_season.split('/')[1]
                    # Get comprehensive player data from free APIs
                    comprehensive_data = st.session_state.data_collector.get_player_comprehensive_free(
                        player['name'], season=season_year
                    )
                    live_stats = comprehensive_data.get('advanced_stats', {})
                except Exception:
                    live_stats = {}
        
        # Player overview card
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.markdown(f"""
            <div class="player-card">
                <div class="player-name">{player['name']} <span style="font-size: 0.8em; opacity: 0.8;">({selected_season})</span></div>
                <div class="player-details">
                    Age: {player['age']} | Position: {player['position']} | Nationality: {player['nationality']}<br>
                    Club: {player['club']} | League: {player['league']}<br>
                    Market Value: {player['market_value']} | Contract Until: {player['contract_until']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Choose values: prefer live stats when available
        goals_val = (live_stats.get('goals') if live_stats else None) or player.get('goals', 0)
        assists_val = (live_stats.get('assists') if live_stats else None) or player.get('assists', 0)
        matches_val = (live_stats.get('matches') if live_stats else None) or player.get('matches', 0)
        rating_val = (live_stats.get('rating_avg') if live_stats else None) or player.get('rating', 0.0)
        clean_sheets_val = (live_stats.get('clean_sheets') if live_stats else None) or player.get('clean_sheets', 0)

        # Normalize position label
        pos_label = (player.get('position') or '').upper()
        is_gk = 'GK' in pos_label or 'GOALKEEP' in pos_label
        is_def = 'DEF' in pos_label or any(p in pos_label for p in ['CB', 'RB', 'LB', 'RWB', 'LWB'])

        # Primary KPIs beside the player card
        if is_gk:
            with col2:
                metric_card("Clean Sheets", str(clean_sheets_val))
            with col3:
                metric_card("Matches", str(matches_val))
        elif is_def:
            # For defenders show three cards: Goals, Assists, Clean Sheets in a new row
            m1, m2, m3 = st.columns(3)
            with m1:
                metric_card("Goals", f"{goals_val} ({matches_val} GP)")
            with m2:
                metric_card("Assists", f"{assists_val} ({matches_val} GP)")
            with m3:
                metric_card("Clean Sheets", str(clean_sheets_val))
        else:
            with col2:
                metric_card("Goals", f"{goals_val} ({matches_val} GP)")
            with col3:
                metric_card("Assists", f"{assists_val} ({matches_val} GP)")
        
        # Performance metrics
        st.subheader("📈 Performance Analysis")
        st.caption(f"📅 Showing data for {selected_season} season")
        
        # Calculate advanced metrics
        analyzer = st.session_state.player_analyzer
        
        # Initialize metrics with defaults
        xg_metrics = {'total_xG': 0, 'shots_on_target': 0, 'avg_xG_per_shot': 0}
        passing_metrics = {'pass_accuracy': 0, 'total_passes': 0, 'key_passes': 0, 'progressive_passes': 0}
        defensive_metrics = {'tackles_made': 0, 'interceptions': 0, 'success_rate': 0}
        
        # Shot analysis
        if not player['shots'].empty:
            xg_metrics = analyzer.calculate_xg_metrics(player['shots'])
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                metric_card("Total xG", f"{xg_metrics.get('total_xG', 0):.2f}")
            
            with col2:
                metric_card("Shots on Target", str(xg_metrics.get('shots_on_target', 0)))
            
            with col3:
                metric_card("Shot Accuracy", f"{xg_metrics.get('shots_on_target', 0)/len(player['shots'])*100:.1f}%")
            
            with col4:
                metric_card("xG per Shot", f"{xg_metrics.get('avg_xG_per_shot', 0):.3f}")
        
        # Passing analysis
        if not player['passes'].empty:
            passing_metrics = analyzer.calculate_passing_metrics(player['passes'])
            
            st.subheader("🎯 Passing Analysis")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                metric_card("Pass Accuracy", f"{passing_metrics.get('pass_accuracy', 0):.1f}%")
            
            with col2:
                metric_card("Total Passes", str(passing_metrics.get('total_passes', 0)))
            
            with col3:
                metric_card("Key Passes", str(passing_metrics.get('key_passes', 0)))
            
            with col4:
                metric_card("Avg Pass Length", f"{passing_metrics.get('avg_pass_length', 0):.1f}m")
        
        # Defensive analysis
        if not player['defensive_actions'].empty:
            defensive_metrics = analyzer.calculate_defensive_metrics(player['defensive_actions'])
            
            st.subheader("🛡️ Defensive Analysis")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                metric_card("Tackles", str(defensive_metrics.get('tackles_made', 0)))
            
            with col2:
                metric_card("Interceptions", str(defensive_metrics.get('interceptions', 0)))
            
            with col3:
                metric_card("Clearances", str(defensive_metrics.get('clearances', 0)))
            
            with col4:
                metric_card("Success Rate", f"{defensive_metrics.get('success_rate', 0):.1f}%")
        
        # Performance visualization
        st.subheader("📊 Performance Visualization")
        
        # Radar chart for key metrics
        categories = ['Goals', 'Assists', 'Pass Accuracy', 'Tackles', 'Rating']
        values = [
            (goals_val or 0) / 20 * 100,  # Normalize to 0-100
            (assists_val or 0) / 15 * 100,
            passing_metrics.get('pass_accuracy', 0),
            defensive_metrics.get('tackles_made', 0) / 5 * 100,
            (rating_val or 0) * 10
        ]
        
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name=player['name'],
            line_color='#3b82f6'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title=f"{player['name']} - Performance Profile",
            height=500
        )
        
        st.plotly_chart(fig, width='stretch')

def player_comparison_page():
    """Enhanced player comparison page"""
    st.markdown("""
    <div class="main-header">
        <h1>⚖️ Player Comparison</h1>
        <p>Side-by-side analysis of multiple players</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load sample data
    sample_players = load_sample_data()
    
    # Player selection
    col1, col2 = st.columns(2)
    
    with col1:
        player1_name = st.selectbox(
            "Select Player 1:",
            options=[p['name'] for p in sample_players],
            index=0
        )
    
    with col2:
        player2_name = st.selectbox(
            "Select Player 2:",
            options=[p['name'] for p in sample_players],
            index=1
        )
    
    if player1_name and player2_name:
        player1 = next(p for p in sample_players if p['name'] == player1_name)
        player2 = next(p for p in sample_players if p['name'] == player2_name)
        
        # Player cards side by side
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            <div class="player-card">
                <div class="player-name">{player1['name']}</div>
                <div class="player-details">
                    Age: {player1['age']} | Position: {player1['position']}<br>
                    Club: {player1['club']} | Rating: {player1['rating']}/10<br>
                    Goals: {player1['goals']} | Assists: {player1['assists']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="player-card">
                <div class="player-name">{player2['name']}</div>
                <div class="player-details">
                    Age: {player2['age']} | Position: {player2['position']}<br>
                    Club: {player2['club']} | Rating: {player2['rating']}/10<br>
                    Goals: {player2['goals']} | Assists: {player2['assists']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Comparison metrics
        st.subheader("📊 Performance Comparison")
        
        # Key metrics comparison
        metrics = ['Goals', 'Assists', 'Matches', 'Rating', 'Age']
        player1_values = [player1['goals'], player1['assists'], player1['matches'], player1['rating'], player1['age']]
        player2_values = [player2['goals'], player2['assists'], player2['matches'], player2['rating'], player2['age']]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name=player1['name'],
            x=metrics,
            y=player1_values,
            marker_color='#3b82f6'
        ))
        
        fig.add_trace(go.Bar(
            name=player2['name'],
            x=metrics,
            y=player2_values,
            marker_color='#10b981'
        ))
        
        fig.update_layout(
            title="Performance Comparison",
            barmode='group',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Detailed comparison table
        st.subheader("📋 Detailed Comparison")
        
        comparison_data = {
            'Metric': metrics,
            player1['name']: player1_values,
            player2['name']: player2_values
        }
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, width='stretch')

def ml_recommendations_page():
    """Enhanced ML recommendations page"""
    st.markdown("""
    <div class="main-header">
        <h1>🤖 AI-Powered Recommendations</h1>
        <p>Machine learning insights for player scouting and recruitment</p>
    </div>
    """, unsafe_allow_html=True)
    api_status_panel()
    
    # Data source toggle and construction
    use_demo = st.toggle("Use demo ML data", value=True, help="Disable to require live player dataframe before fitting.")
    sample_players = load_sample_data()
    players_df = pd.DataFrame([
        {
            'name': p['name'], 'age': p['age'], 'position': p['position'],
            'goals': p['goals'], 'assists': p['assists'], 'matches': p['matches'],
            'rating': p['rating'], 'nationality': p['nationality'], 'club': p['club']
        } for p in (sample_players if use_demo else [])
    ])
    
    st.caption(f"ML dataset rows: {len(players_df)}")
    
    # ML System
    ml_system = st.session_state.ml_system
    
    # Guardrails: ensure enough rows and numeric variance
    def can_fit(df: pd.DataFrame) -> bool:
        if df is None or df.empty or len(df) < 5:
            return False
        num = df.select_dtypes(include=['number'])
        if num.empty:
            return False
        return (num.nunique() > 1).any()
    
    fit_error = None
    if st.button("🧠 Fit/Refresh ML Model", type="primary"):
        if can_fit(players_df):
            try:
                ml_system.fit_similarity_model(players_df)
                st.session_state.ml_fitted = True
                st.success(f"Model fitted on {len(players_df)} players")
            except Exception as e:
                st.session_state.ml_fitted = False
                fit_error = str(e)
                st.error("Failed to fit model. See details below.")
                st.code(fit_error[:500])
        else:
            st.session_state.ml_fitted = False
            st.warning("Not enough or unsuitable data to fit a model. Use demo data or provide a live dataset (≥5 rows with numeric variance).")
    
    # Player similarity
    st.subheader("🔍 Player Similarity Analysis")
    
    target_player = st.selectbox("Select a player to find similar profiles:", options=players_df['name'].tolist() if not players_df.empty else [])
    
    if st.button("🔍 Find Similar Players", type="primary"):
        if not can_fit(players_df):
            st.warning("Dataset not suitable for similarity. Fit the model with demo data or provide a live dataset.")
        elif not st.session_state.get('ml_fitted'):
            st.warning("Model not fitted yet. Click ‘Fit/Refresh ML Model’ first.")
        else:
            with st.spinner("Analyzing player similarities..."):
                try:
                    similar_players = ml_system.find_similar_players(players_df, target_player, top_n=3)
                    if similar_players:
                        st.success("✅ Similar players found!")
                        for i, (player_name, sim) in enumerate(similar_players):
                            row = players_df[players_df['name'] == player_name].iloc[0]
                            st.markdown(f"""
                            <div class="player-card">
                                <div class="player-name">{player_name}</div>
                                <div class="player-details">
                                    Similarity: {sim:.2f}<br>
                                    Position: {row['position']} | Age: {row['age']}<br>
                                    Goals: {row['goals']} | Assists: {row['assists']}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.info("No similar players found.")
                except Exception as e:
                    st.error("Similarity computation failed.")
                    st.code(str(e)[:500])
    
    # Performance prediction
    st.subheader("🔮 Performance Prediction")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        pred_age = st.slider("Player Age", 18, 35, 25)
    
    with col2:
        pred_position = st.selectbox("Position", ['FWD', 'MID', 'DEF', 'GK'])
    
    with col3:
        pred_matches = st.slider("Matches Played", 10, 38, 25)
    
    if st.button("🔮 Predict Performance", type="primary"):
        with st.spinner("Generating predictions..."):
            # Create sample prediction data
            prediction_data = {
                'age': [pred_age],
                'position': [pred_position],
                'matches': [pred_matches]
            }
            
            # Mock prediction (in real implementation, this would use the trained model)
            if pred_position == 'FWD':
                predicted_goals = max(0, int(15 - (pred_age - 25) * 0.5 + np.random.normal(0, 2)))
                predicted_assists = max(0, int(8 - (pred_age - 25) * 0.3 + np.random.normal(0, 1)))
            elif pred_position == 'MID':
                predicted_goals = max(0, int(8 - (pred_age - 25) * 0.3 + np.random.normal(0, 1)))
                predicted_assists = max(0, int(12 - (pred_age - 25) * 0.4 + np.random.normal(0, 1.5)))
            else:
                predicted_goals = max(0, int(2 - (pred_age - 25) * 0.1 + np.random.normal(0, 0.5)))
                predicted_assists = max(0, int(3 - (pred_age - 25) * 0.2 + np.random.normal(0, 0.8)))
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                metric_card("Predicted Goals", str(predicted_goals), "Next Season")
            
            with col2:
                metric_card("Predicted Assists", str(predicted_assists), "Next Season")
            
            with col3:
                predicted_rating = round(6.5 + (predicted_goals * 0.1) + (predicted_assists * 0.05), 1)
                metric_card("Predicted Rating", f"{predicted_rating}/10", "Next Season")
    
    # Market value estimation
    st.subheader("💰 Market Value Estimation")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        mv_age = st.slider("Age", 18, 35, 25, key="mv_age")
    
    with col2:
        mv_rating = st.slider("Performance Rating", 6.0, 9.0, 7.5, 0.1, key="mv_rating")
    
    with col3:
        mv_position = st.selectbox("Position", ['FWD', 'MID', 'DEF', 'GK'], key="mv_position")
    
    if st.button("💰 Estimate Market Value", type="primary"):
        # Mock market value calculation
        base_value = 10  # Base €10M
        
        # Age factor
        age_factor = max(0.3, 1.5 - (mv_age - 22) * 0.1)
        
        # Rating factor
        rating_factor = (mv_rating - 6.0) * 2
        
        # Position factor
        position_factors = {'FWD': 1.3, 'MID': 1.1, 'DEF': 0.9, 'GK': 0.8}
        position_factor = position_factors.get(mv_position, 1.0)
        
        estimated_value = base_value * age_factor * rating_factor * position_factor
        estimated_value = max(1, min(200, estimated_value))  # Clamp between €1M and €200M
        
        st.success(f"💰 Estimated Market Value: €{estimated_value:.1f}M")
        
        # Value breakdown
        st.info(f"""
        **Value Breakdown:**
        - Base Value: €10M
        - Age Factor: {age_factor:.2f}x
        - Rating Factor: {rating_factor:.2f}x
        - Position Factor: {position_factor:.2f}x
        """)

def settings_page():
    """Settings page to manage API keys and environment"""
    main_header()
    st.subheader("🔐 API Configuration")
    fd_present = bool(os.getenv('FOOTBALL_DATA_API_KEY'))
    sm_present = bool(os.getenv('SPORTMONKS_API_KEY'))
    ra_present = bool(os.getenv('RAPID_API_KEY'))
    st.markdown(f"Current status: Football-Data: {'✅ set' if fd_present else '❌ missing'} · Sportmonks: {'✅ set' if sm_present else '❌ missing'} · RapidAPI: {'✅ set' if ra_present else '❌ missing'}")

    fd_key = st.text_input("Football-Data.org API Key", type="password", placeholder="paste key…", value=os.getenv('FOOTBALL_DATA_API_KEY', ''))
    sm_key = st.text_input("Sportmonks API Key", type="password", placeholder="paste key…", value=os.getenv('SPORTMONKS_API_KEY', ''))
    ra_key = st.text_input("RapidAPI Key (optional)", type="password", placeholder="paste key…", value=os.getenv('RAPID_API_KEY', ''))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save to .env", type="primary"):
            try:
                project_root = Path(__file__).resolve().parents[1]
                env_path = project_root / ".env"
                # Load existing lines
                existing = {}
                if env_path.exists():
                    for line in env_path.read_text(encoding="utf-8").splitlines():
                        if '=' in line and not line.strip().startswith('#'):
                            k, v = line.split('=', 1)
                            existing[k.strip()] = v
                if fd_key:
                    existing['FOOTBALL_DATA_API_KEY'] = fd_key
                if sm_key:
                    existing['SPORTMONKS_API_KEY'] = sm_key
                if ra_key:
                    existing['RAPID_API_KEY'] = ra_key
                # Write back
                content = "\n".join([f"{k}={v}" for k, v in existing.items()]) + "\n"
                env_path.write_text(content, encoding="utf-8")
                # Reload into process
                os.environ['FOOTBALL_DATA_API_KEY'] = fd_key or os.environ.get('FOOTBALL_DATA_API_KEY', '')
                os.environ['SPORTMONKS_API_KEY'] = sm_key or os.environ.get('SPORTMONKS_API_KEY', '')
                os.environ['RAPID_API_KEY'] = ra_key or os.environ.get('RAPID_API_KEY', '')
                st.success(f"Saved .env at {env_path}")
                st.info("Press R to rerun and apply.")
            except Exception as e:
                st.error("Failed to write .env")
                st.code(str(e)[:300])
    with col2:
        if st.button("🧪 Test API Connection"):
            try:
                test_collector = FootballDataCollector()
                res = test_collector.get_competitions()
                if res is not None and not res.empty:
                    st.success(f"Football-Data.org reachable · {len(res)} competitions")
                else:
                    st.warning("Request returned no data. Check key or rate limits.")
            except Exception as e:
                st.error("API error")
                st.code(str(e)[:300])

def tactical_analysis_page():
    """Tactical analysis page"""
    st.markdown("""
    <div class="main-header">
        <h1>🎯 Tactical Analysis</h1>
        <p>Team formation analysis and tactical insights</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.subheader("📊 Formation Effectiveness")
    
    # Sample formation data
    formations = ['4-3-3', '4-2-3-1', '3-5-2', '4-4-2', '3-4-3']
    win_rates = [65, 58, 62, 55, 68]
    goals_scored = [2.1, 1.8, 1.9, 1.6, 2.3]
    goals_conceded = [0.9, 1.1, 1.0, 1.2, 1.1]
    
    # Formation comparison chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Win Rate (%)',
        x=formations,
        y=win_rates,
        marker_color='#3b82f6'
    ))
    
    fig.add_trace(go.Bar(
        name='Goals Scored (per game)',
        x=formations,
        y=[g * 20 for g in goals_scored],  # Scale for visualization
        marker_color='#10b981'
    ))
    
    fig.update_layout(
        title="Formation Performance Analysis",
        barmode='group',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Formation recommendations
    st.subheader("💡 Formation Recommendations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div style="font-weight: 600; color: var(--primary-color);">Best Attacking</div>
            <div style="font-size: 0.9rem; color: var(--text-secondary);">3-4-3 Formation</div>
            <div style="font-size: 0.8rem; color: var(--text-secondary);">2.3 goals per game</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div style="font-weight: 600; color: var(--primary-color);">Best Defensive</div>
            <div style="font-size: 0.9rem; color: var(--text-secondary);">4-3-3 Formation</div>
            <div style="font-size: 0.8rem; color: var(--text-secondary);">0.9 goals conceded</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Opposition analysis
    st.subheader("🔍 Opposition Analysis")
    
    opposition_teams = ['Manchester City', 'Liverpool', 'Arsenal', 'Chelsea', 'Manchester United']
    strengths = ['Possession', 'Counter-attack', 'Set pieces', 'High press', 'Defensive block']
    
    selected_team = st.selectbox("Select opposition team:", opposition_teams)
    
    if selected_team:
        st.info(f"""
        **{selected_team} Analysis:**
        
        **Strengths:**
        - High possession play (65% average)
        - Quick transitions
        - Strong set-piece delivery
        
        **Weaknesses:**
        - Vulnerable to counter-attacks
        - Defensive gaps in wide areas
        
        **Recommended Approach:**
        - Compact defensive block
        - Quick counter-attacks
        - Exploit wide areas
        """)

def main():
    """Main application function"""
    # Sidebar navigation
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 1rem;">
        <h2>⚽ Football Analytics Pro</h2>
        <p style="font-size: 0.9rem; color: #6b7280;">Navigation</p>
    </div>
    """, unsafe_allow_html=True)
    
    page = st.sidebar.selectbox(
        "Choose a page:",
        [
            "🏠 Dashboard",
            "📊 Data Collection",
            "👤 Player Analysis",
            "⚖️ Player Comparison",
            "🤖 ML Recommendations",
            "🎯 Tactical Analysis",
            "⚙️ Settings"
        ]
    )
    
    # Page routing
    if page == "🏠 Dashboard":
        dashboard_page()
    elif page == "📊 Data Collection":
        data_collection_page()
    elif page == "👤 Player Analysis":
        player_analysis_page()
    elif page == "⚖️ Player Comparison":
        player_comparison_page()
    elif page == "🤖 ML Recommendations":
        ml_recommendations_page()
    elif page == "🎯 Tactical Analysis":
        tactical_analysis_page()
    elif page == "⚙️ Settings":
        settings_page()

if __name__ == "__main__":
    main()
