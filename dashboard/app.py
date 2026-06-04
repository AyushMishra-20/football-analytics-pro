import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import sys
import os
from dotenv import load_dotenv
import os
# Load environment variables from the repository .env file in the parent folder
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Load environment variables from .env file
# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_collector import FootballDataCollector
from performance_analyzer import PlayerPerformanceAnalyzer
from ml_recommendations import PlayerRecommendationSystem

# Page configuration
st.set_page_config(
    page_title="Football Recruitment Analytics",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Main theme colors - Enhanced color palette */
    :root {
        --primary: #1e40af;
        --primary-light: #3b82f6;
        --primary-dark: #1e3a8a;
        --secondary: #0ea5e9;
        --secondary-light: #38bdf8;
        --secondary-dark: #0369a1;
        --accent: #8b5cf6;
        --accent-light: #a78bfa;
        --background: #f1f5f9;
        --text: #1e293b;
        --text-light: #64748b;
        --success: #10b981;
        --warning: #f59e0b;
        --error: #ef4444;
        --card-bg: #ffffff;
        --sidebar-bg: #1e3a8a;
        --sidebar-text: #f8fafc;
    }
    
    /* Global styles */
    .main {
        background-color: var(--background);
        color: var(--text);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        background-image: linear-gradient(to bottom right, rgba(59, 130, 246, 0.05), rgba(139, 92, 246, 0.05));
    }
    
    /* Headers */
    .main-header {
        font-size: 3rem;
        color: var(--primary);
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 700;
        text-shadow: 0px 2px 4px rgba(0, 0, 0, 0.1);
        background: linear-gradient(90deg, var(--primary), var(--accent));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    h1, h2, h3, h4 {
        color: var(--primary);
        font-weight: 600;
    }
    
    /* Cards and containers */
    .metric-card {
        background-color: var(--card-bg);
        padding: 1.5rem;
        border-radius: 0.75rem;
        margin: 0.75rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s, box-shadow 0.2s;
        border-left: 4px solid var(--secondary);
        position: relative;
        overflow: hidden;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
    
    .metric-card::after {
        content: '';
        position: absolute;
        top: 0;
        right: 0;
        width: 5px;
        height: 100%;
        background: linear-gradient(to bottom, var(--secondary), var(--accent));
        opacity: 0.7;
    }
    
    /* Form elements */
    .stSelectbox > label, .stSlider > label, .stRadio > label {
        font-weight: 600;
        color: var(--primary);
        font-size: 1rem;
    }
    
    .stButton button {
        background-color: var(--secondary);
        color: white;
        border-radius: 0.5rem;
        font-weight: 600;
        padding: 0.5rem 1rem;
        border: none;
        transition: all 0.2s ease;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .stButton button:hover {
        background-color: var(--primary);
        transform: translateY(-2px);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.15);
        cursor: pointer !important;
    }
    
    /* Fix cursor on hover for all interactive elements */
    .stSelectbox, .stMultiselect, .stSlider, .stRadio, 
    .stCheckbox, .stButton, .stSidebar, .stTabs, 
    button, select, [role="button"], [role="tab"], a {
        cursor: pointer !important;
    }
    
    /* Sidebar styling */
    .css-1d391kg, .css-1wrcr25 {
        background-color: var(--sidebar-bg) !important;
    }
    
    .css-1d391kg .sidebar-content, .css-1wrcr25 .sidebar-content {
        background-color: var(--sidebar-bg) !important;
        color: var(--sidebar-text) !important;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: var(--card-bg);
        border-radius: 4px 4px 0 0;
        padding: 10px 16px;
        border: none;
        color: var(--text);
        transition: all 0.2s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: var(--primary-light) !important;
        color: white !important;
    }
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 3rem;
        white-space: pre-wrap;
        background-color: white;
        border-radius: 0.5rem 0.5rem 0 0;
        border: 1px solid #e2e8f0;
        border-bottom: none;
        color: var(--text);
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: var(--secondary) !important;
        color: white !important;
    }
    
    /* Status messages */
    .element-container div[data-testid="stAlert"] {
        border-radius: 0.5rem;
        border: none;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: var(--primary);
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p, 
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
        color: white;
    }
    
    /* DataFrames */
    .dataframe {
        border-collapse: collapse;
        width: 100%;
        border-radius: 0.5rem;
        overflow: hidden;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .dataframe th {
        background-color: var(--primary);
        color: white;
        text-align: left;
        padding: 0.75rem 1rem;
        font-weight: 600;
    }
    
    .dataframe td {
        padding: 0.75rem 1rem;
        border-bottom: 1px solid #e2e8f0;
    }
    
    .dataframe tr:nth-child(even) {
        background-color: #f8fafc;
    }
    
    .dataframe tr:hover {
        background-color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# Define sample data function first
def load_sample_data():
    """Load sample player data for demonstration"""
    return [
        {
            'name': 'Marcus Rashford',
            'age': 25,
            'position': 'Forward',
            'club': 'Manchester United',
            'nationality': 'England',
            'market_value': '£85m',
            'contract_until': '2025-06-30',
            'stats': {
                'goals': 17,
                'assists': 5,
                'minutes_played': 2800,
                'pass_accuracy': 78.5,
                'shots_per_game': 2.8,
                'dribbles_per_game': 2.1,
                'key_passes_per_game': 1.3,
                'tackles_per_game': 0.5,
                'interceptions_per_game': 0.3
            }
        },
        {
            'name': 'Jude Bellingham',
            'age': 20,
            'position': 'Midfielder',
            'club': 'Real Madrid',
            'nationality': 'England',
            'market_value': '£120m',
            'contract_until': '2029-06-30',
            'stats': {
                'goals': 8,
                'assists': 9,
                'minutes_played': 2700,
                'pass_accuracy': 89.2,
                'shots_per_game': 1.5,
                'dribbles_per_game': 1.8,
                'key_passes_per_game': 2.4,
                'tackles_per_game': 2.1,
                'interceptions_per_game': 1.7
            }
        },
        {
            'name': 'Virgil van Dijk',
            'age': 32,
            'position': 'Defender',
            'club': 'Liverpool',
            'nationality': 'Netherlands',
            'market_value': '£58m',
            'contract_until': '2025-06-30',
            'stats': {
                'goals': 3,
                'assists': 1,
                'minutes_played': 2900,
                'pass_accuracy': 92.1,
                'shots_per_game': 0.8,
                'dribbles_per_game': 0.3,
                'key_passes_per_game': 0.5,
                'tackles_per_game': 1.8,
                'interceptions_per_game': 1.9
            }
        }
    ]

# Initialize session state
if 'teams_data' not in st.session_state:
    st.session_state.teams_data = pd.DataFrame()
if 'matches_data' not in st.session_state:
    st.session_state.matches_data = pd.DataFrame()
if 'player_analyzer' not in st.session_state:
    st.session_state.player_analyzer = PlayerPerformanceAnalyzer()
if 'ml_system' not in st.session_state:
    st.session_state.ml_system = PlayerRecommendationSystem()
if 'ml_fitted' not in st.session_state:
    st.session_state.ml_fitted = False
if 'sample_players' not in st.session_state:
    st.session_state.sample_players = load_sample_data()

# allow override in the UI; falls back to .env
default_api_key = os.getenv("FOOTBALL_DATA_API_KEY", "")
api_key = st.sidebar.text_input("Football-Data API key (optional)", value=default_api_key, type="password")

def load_real_data():
    """Load real data from Football-Data.org API with fallback to sample data"""
    with st.spinner("Loading real data from Football-Data.org API..."):
        try:
            # Initialize data collector
            collector = FootballDataCollector(api_key=api_key)
            
            # Display API key status (masked for security)
            resolved_api_key = collector.api_key
            if resolved_api_key:
                masked_key = f"{resolved_api_key[:4]}...{resolved_api_key[-4:]}" if len(resolved_api_key) > 8 else "****"
                st.info(f"Using API key: {masked_key}")
            else:
                st.warning("API key not found. Falling back to sample data.")
                st.info("To use real data, register for a free API key at https://www.football-data.org/ and add it to your .env file.")
                return load_sample_data()
            
            # Get competitions with detailed error logging
            st.info("Fetching competition data...")
            competitions_df = collector.get_competitions()
            
            if competitions_df.empty:
                st.warning("Failed to fetch competitions data. API rate limit may have been reached or there's an issue with the API key.")
                st.info("Falling back to sample data...")
                return load_sample_data()
            
            # Get Premier League teams
            st.info("Fetching team data for Premier League...")
            teams_df = collector.get_teams(2021)  # Premier League competition ID
            
            if teams_df.empty:
                st.warning("Failed to fetch team data. API rate limit may have been reached or there's an issue with the API key.")
                st.info("Falling back to sample data...")
                return load_sample_data()
            
            st.success("Data loaded successfully from Football-Data.org API!")
            return competitions_df, teams_df
            
        except Exception as e:
            st.warning(f"Error connecting to Football-Data.org API: {e}")
            st.info("The API connection failed likely due to one of these reasons:")
            st.info("1. Invalid or expired API key")
            st.info("2. API rate limit exceeded (free tier has limited requests)")
            st.info("3. Network connectivity issues")
            st.info("4. API service may be temporarily unavailable")
            st.info("Falling back to sample data...")
            return load_sample_data()
            
            st.success(f"Successfully loaded {len(competitions_df)} competitions")
            st.session_state.competitions_data = competitions_df
            
            # Get teams from Premier League (ID: 2021)
            premier_league_id = 2021
            st.info(f"Fetching Premier League (ID: {premier_league_id}) teams...")
            teams_df = collector.get_teams(premier_league_id)
            
            if teams_df.empty:
                st.error("Failed to fetch Premier League teams. The API may be rate-limited or experiencing issues.")
                return False
            
            st.success(f"Successfully loaded {len(teams_df)} Premier League teams")
            st.session_state.teams_data = teams_df
            return True
            
        except Exception as e:
            st.error(f"Error loading real data: {str(e)}")
            import traceback
            st.code(traceback.format_exc(), language="python")
            return False

def load_sample_data():
    """Load sample player data for demonstration"""
    # Create seasons data for each player
    seasons = ['2020/21', '2021/22', '2022/23', '2023/24']
    
    sample_players = [
        {
            'name': 'Kevin De Bruyne',
            'age': 32,
            'position': 'MID',
            'nationality': 'Belgium',
            'club': 'Manchester City',
            'seasons': seasons,
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [18, 22, 16, 25, 12, 30],
                        'on_target': [True, True, False, True, True, False],
                        'shot_type': ['normal', 'normal', 'normal', 'free_kick', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 85 + [False] * 15,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 85 + [True] * 15
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 3,
                        'successful': [True, True, False, True] * 3
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [15, 20, 18, 22, 10, 28],
                        'on_target': [True, True, True, False, True, False],
                        'shot_type': ['normal', 'normal', 'free_kick', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 90 + [False] * 10,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 80 + [True] * 20
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 4,
                        'successful': [True, True, True, True] * 4
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [16, 24, 18, 20, 14, 32],
                        'on_target': [True, False, True, True, True, False],
                        'shot_type': ['normal', 'normal', 'free_kick', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 88 + [False] * 12,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 82 + [True] * 18
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 3,
                        'successful': [True, True, False, True] * 3
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [18, 22, 16, 25, 12, 30],
                        'on_target': [True, True, False, True, True, False],
                        'shot_type': ['normal', 'normal', 'normal', 'free_kick', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 85 + [False] * 15,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 85 + [True] * 15
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 3,
                        'successful': [True, True, False, True] * 3
                    })
                }
            }
        },
        {
            'name': 'Virgil van Dijk',
            'age': 32,
            'position': 'DEF',
            'nationality': 'Netherlands',
            'club': 'Liverpool',
            'seasons': seasons,
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [35, 40, 12],
                        'on_target': [False, False, True],
                        'shot_type': ['header', 'normal', 'header'],
                        'minutes_played': [90] * 3
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 90 + [False] * 5,
                        'distance': np.random.randint(10, 60, 95),
                        'key_pass': [False] * 92 + [True] * 3
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'clearance', 'aerial_duel', 'block'] * 8,
                        'successful': [True, True, True, True, True, False, True, True] + [True] * 32
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [30, 38, 15],
                        'on_target': [True, False, True],
                        'shot_type': ['header', 'normal', 'header'],
                        'minutes_played': [90] * 3
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 92 + [False] * 3,
                        'distance': np.random.randint(10, 60, 95),
                        'key_pass': [False] * 90 + [True] * 5
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'clearance', 'aerial_duel', 'block'] * 9,
                        'successful': [True, True, True, True, True, True, True, True] + [True] * 37
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [32, 36, 14],
                        'on_target': [False, True, True],
                        'shot_type': ['header', 'normal', 'header'],
                        'minutes_played': [90] * 3
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 91 + [False] * 4,
                        'distance': np.random.randint(10, 60, 95),
                        'key_pass': [False] * 91 + [True] * 4
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'clearance', 'aerial_duel', 'block'] * 8,
                        'successful': [True, True, True, True, True, False, True, True] + [True] * 32
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [35, 40, 12],
                        'on_target': [False, False, True],
                        'shot_type': ['header', 'normal', 'header'],
                        'minutes_played': [90] * 3
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 90 + [False] * 5,
                        'distance': np.random.randint(10, 60, 95),
                        'key_pass': [False] * 92 + [True] * 3
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'clearance', 'aerial_duel', 'block'] * 8,
                        'successful': [True, True, True, True, True, False, True, True] + [True] * 32
                    })
                }
            }
        },
        {
            'name': 'Erling Haaland',
            'age': 23,
            'position': 'FWD',
            'nationality': 'Norway',
            'club': 'Manchester City',
            'seasons': seasons,
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [6, 10, 14, 8, 16, 12, 15, 20],
                        'on_target': [True, True, False, True, False, True, True, False],
                        'shot_type': ['normal', 'header', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 22 + [False] * 8,
                        'distance': np.random.randint(5, 25, 30),
                        'key_pass': [False] * 27 + [True] * 3
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 2,
                        'successful': [False, False, True, True]
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [7, 11, 15, 7, 17, 11, 13, 21],
                        'on_target': [True, True, True, True, False, True, False, False],
                        'shot_type': ['normal', 'header', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 24 + [False] * 6,
                        'distance': np.random.randint(5, 25, 30),
                        'key_pass': [False] * 26 + [True] * 4
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 2,
                        'successful': [True, False, False, True]
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [8, 12, 16, 6, 18, 10, 14, 22],
                        'on_target': [True, True, True, True, False, True, True, False],
                        'shot_type': ['normal', 'header', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 25 + [False] * 8,
                        'distance': np.random.randint(5, 25, 33),
                        'key_pass': [False] * 30 + [True] * 3
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 2,
                        'successful': [True, False, True, True]
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [8, 12, 16, 6, 18, 10, 14, 22],
                        'on_target': [True, True, True, True, False, True, True, False],
                        'shot_type': ['normal', 'header', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 25 + [False] * 8,
                        'distance': np.random.randint(5, 25, 33),
                        'key_pass': [False] * 30 + [True] * 3
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 2,
                        'successful': [True, False, True, True]
                    })
                }
            }
        },
        {
            'name': 'Mohamed Salah',
            'age': 31,
            'position': 'FWD',
            'nationality': 'Egypt',
            'club': 'Liverpool',
            'seasons': seasons,
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [10, 14, 18, 8, 16, 12, 20, 22],
                        'on_target': [True, True, False, True, True, True, False, False],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 60 + [False] * 15,
                        'distance': np.random.randint(5, 40, 75),
                        'key_pass': [False] * 65 + [True] * 10
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 3,
                        'successful': [True, False, True, True, False, True]
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [12, 15, 17, 9, 14, 11, 19, 21],
                        'on_target': [True, True, True, True, True, False, False, True],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 65 + [False] * 10,
                        'distance': np.random.randint(5, 40, 75),
                        'key_pass': [False] * 60 + [True] * 15
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 3,
                        'successful': [True, True, True, False, False, True]
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [11, 16, 19, 7, 15, 13, 18, 20],
                        'on_target': [True, False, True, True, True, True, False, True],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 62 + [False] * 13,
                        'distance': np.random.randint(5, 40, 75),
                        'key_pass': [False] * 63 + [True] * 12
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 3,
                        'successful': [True, False, True, True, True, False]
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [10, 14, 18, 8, 16, 12, 20, 22],
                        'on_target': [True, True, False, True, True, True, False, False],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'volley', 'normal', 'normal'],
                        'minutes_played': [90] * 8
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 60 + [False] * 15,
                        'distance': np.random.randint(5, 40, 75),
                        'key_pass': [False] * 65 + [True] * 10
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception'] * 3,
                        'successful': [True, False, True, True, False, True]
                    })
                }
            }
        },
        {
            'name': 'Bruno Fernandes',
            'age': 29,
            'position': 'MID',
            'nationality': 'Portugal',
            'club': 'Manchester United',
            'seasons': seasons,
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [20, 24, 18, 22, 16, 28],
                        'on_target': [True, False, True, True, True, False],
                        'shot_type': ['normal', 'normal', 'free_kick', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 80 + [False] * 20,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 80 + [True] * 20
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 2,
                        'successful': [True, False, True, True] * 2
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [18, 22, 20, 24, 14, 26],
                        'on_target': [True, True, False, True, True, False],
                        'shot_type': ['normal', 'normal', 'free_kick', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 82 + [False] * 18,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 78 + [True] * 22
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 2,
                        'successful': [True, True, False, True] * 2
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [19, 23, 17, 21, 15, 27],
                        'on_target': [True, False, True, True, True, False],
                        'shot_type': ['normal', 'normal', 'free_kick', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 81 + [False] * 19,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 79 + [True] * 21
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 2,
                        'successful': [True, False, True, True] * 2
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [20, 24, 18, 22, 16, 28],
                        'on_target': [True, False, True, True, True, False],
                        'shot_type': ['normal', 'normal', 'free_kick', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 80 + [False] * 20,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 80 + [True] * 20
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 2,
                        'successful': [True, False, True, True] * 2
                    })
                }
            }
        },
        {
            'name': 'Rodri',
            'age': 27,
            'position': 'MID',
            'nationality': 'Spain',
            'club': 'Manchester City',
            'seasons': seasons,
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [22, 26, 20, 28, 18, 30],
                        'on_target': [False, False, True, False, True, False],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 95 + [False] * 5,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 95 + [True] * 5
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 5,
                        'successful': [True, True, True, True] * 5
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [20, 24, 22, 26, 16, 28],
                        'on_target': [False, True, False, False, True, False],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 96 + [False] * 4,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 94 + [True] * 6
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 6,
                        'successful': [True, True, True, True] * 6
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [21, 25, 19, 27, 17, 29],
                        'on_target': [True, False, True, False, True, False],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 94 + [False] * 6,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 93 + [True] * 7
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 5,
                        'successful': [True, True, False, True] * 5
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [22, 26, 20, 28, 18, 30],
                        'on_target': [False, False, True, False, True, False],
                        'shot_type': ['normal', 'normal', 'normal', 'normal', 'normal', 'normal'],
                        'minutes_played': [90] * 6
                    }),
                    'passes': pd.DataFrame({
                        'successful': [True] * 95 + [False] * 5,
                        'distance': np.random.randint(5, 50, 100),
                        'key_pass': [False] * 95 + [True] * 5
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action': ['tackle', 'interception', 'tackle', 'interception'] * 5,
                        'successful': [True, True, True, True] * 5
                    })
                }
            }
        }
    ]
    return sample_players

def create_radar_chart(player_data, player_name):
    """Create a radar chart for player performance"""
    profile = st.session_state.player_analyzer.create_player_profile(player_data)
    
    # Extract metrics for radar chart
    metrics = []
    values = []
    
    # Get all performance metrics
    all_metrics = {}
    for category in profile['performance_metrics'].values():
        all_metrics.update(category)
    
    # Select key metrics based on position
    position = profile['basic_info']['position']
    
    if position == 'FWD':
        key_metrics = ['total_xG', 'shots_on_target', 'key_passes']
    elif position == 'MID':
        key_metrics = ['pass_accuracy', 'key_passes', 'tackles_made']
    elif position == 'DEF':
        key_metrics = ['tackles_made', 'interceptions', 'clearances', 'pass_accuracy']
    else:
        key_metrics = ['pass_accuracy', 'tackles_made', 'interceptions']
    
    for metric in key_metrics:
        if metric in all_metrics:
            metrics.append(metric.replace('_', ' ').title())
            # Normalize to 0-100 scale
            if metric == 'pass_accuracy':
                values.append(all_metrics[metric])
            else:
                values.append(min(all_metrics[metric] * 10, 100))
    
    if metrics and values:
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=metrics,
            fill='toself',
            name=player_name,
            line_color='rgb(0, 100, 200)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title=f"{player_name} - Performance Profile",
            height=400
        )
        
        return fig
    return None

def main():
    # Header
    st.markdown('<h1 class="main-header">⚽ Football Recruitment Analytics</h1>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Dashboard", "Player Analysis", "Player Comparison", "ML Recommendations", "Data Collection", "Recruitment Scoring"]
    )
    
    # Data source selection
    data_source = st.sidebar.radio("Data Source", ["Sample Data", "Real API Data"])
    
    # Initialize sample_players at the global level
    if 'sample_players' not in st.session_state:
        st.session_state.sample_players = load_sample_data()
    
    if data_source == "Real API Data":
        # Load real data from Football-Data.org API
        if 'competitions_data' not in st.session_state:
            data_loaded = load_real_data()
        else:
            data_loaded = True
        
        # If real data loading failed, fall back to sample data
        if not data_loaded:
            st.sidebar.warning("Using sample data as fallback")
    
    # Always ensure sample_players is available
    sample_players = st.session_state.sample_players
    
    if page == "Dashboard":
        st.header("📊 Analytics Dashboard")
        
        col1, col2, col3, col4 = st.columns(4)
        
        # Display real metrics if using real data
        if data_source == "Real API Data" and 'competitions_data' in st.session_state and 'teams_data' in st.session_state:
            with col1:
                st.metric(
                    label="Total Teams",
                    value=str(len(st.session_state.teams_data)),
                    delta="API Data"
                )
            
            with col2:
                st.metric(
                    label="Competitions",
                    value=str(len(st.session_state.competitions_data)),
                    delta="Football-Data.org"
                )
            
            with col3:
                st.metric(
                    label="Positions",
                    value="FWD, MID, DEF",
                    delta="All Covered"
                )
            
            with col4:
                st.metric(
                    label="API Status",
                    value="✅ Connected",
                    delta="Live Data"
                )
            
            # Display real competitions data
            st.subheader("Available Competitions")
            st.dataframe(st.session_state.competitions_data[['name', 'area', 'code']], use_container_width=True)
            
            # Display real teams data
            st.subheader("Premier League Teams")
            st.dataframe(st.session_state.teams_data[['name', 'short_name', 'area', 'founded', 'venue']], use_container_width=True)
        else:
            with col1:
                st.metric(
                    label="Total Players",
                    value="3",
                    delta="Sample Data"
                )
            
            with col2:
                st.metric(
                    label="Leagues",
                    value="Premier League",
                    delta="Demo Mode"
                )
            
            with col3:
                st.metric(
                    label="Positions",
                    value="FWD, MID, DEF",
                    delta="All Covered"
                )
            
            with col4:
                st.metric(
                    label="Analysis Ready",
                    value="✅ Active",
                    delta="Ready to use"
                )
            
            # Quick stats visualization
            st.subheader("Player Overview")
        
        # Create overview DataFrame
        overview_data = []
        for player in st.session_state.sample_players:
            profile = st.session_state.player_analyzer.create_player_profile(player)
            overview_data.append({
                'Name': profile['basic_info']['name'],
                'Age': profile['basic_info']['age'],
                'Position': profile['basic_info']['position'],
                'Club': profile['basic_info']['club'],
                'Overall Rating': f"{profile['ratings']['overall']:.1f}/10"
            })
        
        st.dataframe(pd.DataFrame(overview_data), use_container_width=True)
    
    elif page == "Player Analysis":
        st.header("🔍 Individual Player Analysis")
        
        # Player selection
        player_names = [player['name'] for player in st.session_state.sample_players]
        selected_player_name = st.selectbox("Select a player to analyze", player_names)
        
        # Find selected player data
        selected_player = next((p for p in sample_players if p['name'] == selected_player_name), None)
        
        if selected_player:
            # Season selection
            if 'seasons' in selected_player:
                selected_season = st.selectbox(
                    "Select Season", 
                    selected_player['seasons'],
                    index=selected_player['seasons'].index(selected_player.get('current_season', selected_player['seasons'][-1]))
                )
                
                # Get season-specific data
                if 'season_data' in selected_player and selected_season in selected_player['season_data']:
                    season_player_data = {
                        'name': selected_player['name'],
                        'age': selected_player['age'],
                        'position': selected_player['position'],
                        'nationality': selected_player['nationality'],
                        'club': selected_player['club'],
                        'shots': selected_player['season_data'][selected_season]['shots'],
                        'passes': selected_player['season_data'][selected_season]['passes'],
                        'defensive_actions': selected_player['season_data'][selected_season]['defensive_actions']
                    }
                    profile = st.session_state.player_analyzer.create_player_profile(season_player_data)
                else:
                    profile = st.session_state.player_analyzer.create_player_profile(selected_player)
            else:
                profile = st.session_state.player_analyzer.create_player_profile(selected_player)
            
            # Basic info
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.subheader("Player Information")
                st.write(f"**Name:** {profile['basic_info']['name']}")
                st.write(f"**Age:** {profile['basic_info']['age']}")
                st.write(f"**Position:** {profile['basic_info']['position']}")
                st.write(f"**Club:** {profile['basic_info']['club']}")
                st.write(f"**Nationality:** {profile['basic_info']['nationality']}")
                if 'seasons' in selected_player:
                    st.write(f"**Season:** {selected_season}")
                
                st.subheader("Overall Rating")
                st.metric("Rating", f"{profile['ratings']['overall']:.1f}/10")
            
            with col2:
                # Radar chart
                if 'season_data' in selected_player and selected_season in selected_player['season_data']:
                    fig = create_radar_chart(season_player_data, f"{selected_player_name} ({selected_season})")
                else:
                    fig = create_radar_chart(selected_player, selected_player_name)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
            
            # Detailed metrics
            st.subheader("Performance Metrics")
            
            # Display season information if available
            if 'seasons' in selected_player:
                st.write(f"Showing stats for **{selected_season}** season")
            
            tabs = st.tabs(["Attacking", "Passing", "Defending"])
            
            with tabs[0]:
                if 'xg_metrics' in profile['performance_metrics']:
                    metrics = profile['performance_metrics']['xg_metrics']
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total xG", f"{metrics.get('total_xG', 0):.2f}")
                    with col2:
                        st.metric("Shots on Target", metrics.get('shots_on_target', 0))
                    with col3:
                        st.metric("Total Shots", metrics.get('shots_total', 0))
                    
                    # Shot distribution visualization
                    if 'season_data' in selected_player and selected_season in selected_player['season_data']:
                        shots_df = selected_player['season_data'][selected_season]['shots']
                    else:
                        shots_df = selected_player.get('shots', pd.DataFrame())
                    
                    if not shots_df.empty:
                        st.subheader("Shot Distribution")
                        fig = px.histogram(shots_df, x="distance", color="on_target", 
                                          title=f"Shot Distance Distribution ({selected_player_name})",
                                          labels={"distance": "Distance (meters)", "count": "Number of Shots"},
                                          color_discrete_map={True: "green", False: "red"})
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No attacking data available")
            
            with tabs[1]:
                if 'passing_metrics' in profile['performance_metrics']:
                    metrics = profile['performance_metrics']['passing_metrics']
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Pass Accuracy", f"{metrics.get('pass_accuracy', 0):.1f}%")
                    with col2:
                        st.metric("Progressive Passes", metrics.get('progressive_passes', 0))
                    with col3:
                        st.metric("Key Passes", metrics.get('key_passes', 0))
                    
                    # Pass distribution visualization
                    if 'season_data' in selected_player and selected_season in selected_player['season_data']:
                        passes_df = selected_player['season_data'][selected_season]['passes']
                    else:
                        passes_df = selected_player.get('passes', pd.DataFrame())
                    
                    if not passes_df.empty:
                        st.subheader("Pass Distribution")
                        fig = px.scatter(passes_df, x="x_coordinate", y="y_coordinate", color="completed",
                                        title=f"Pass Map ({selected_player_name})",
                                        labels={"x_coordinate": "X Position", "y_coordinate": "Y Position"},
                                        color_discrete_map={True: "green", False: "red"})
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No passing data available")
            
            with tabs[2]:
                if 'defensive_metrics' in profile['performance_metrics']:
                    metrics = profile['performance_metrics']['defensive_metrics']
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Tackles Won", metrics.get('tackles_won', 0))
                    with col2:
                        st.metric("Interceptions", metrics.get('interceptions', 0))
                    with col3:
                        st.metric("Aerial Duels Won", metrics.get('aerial_duels_won', 0))
                    
                    # Defensive actions visualization
                    if 'season_data' in selected_player and selected_season in selected_player['season_data']:
                        defensive_df = selected_player['season_data'][selected_season]['defensive_actions']
                    else:
                        defensive_df = selected_player.get('defensive_actions', pd.DataFrame())
                    
                    if not defensive_df.empty:
                        st.subheader("Defensive Actions")
                        fig = px.scatter(defensive_df, x="x_coordinate", y="y_coordinate", color="action_type",
                                        title=f"Defensive Actions Map ({selected_player_name})",
                                        labels={"x_coordinate": "X Position", "y_coordinate": "Y Position"})
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No defensive data available")
    
    elif page == "Player Comparison":
        st.header("⚖️ Player Comparison")
        
        player_names = [player['name'] for player in sample_players]
        
        col1, col2 = st.columns(2)
        with col1:
            player1 = st.selectbox("Select first player", player_names, key="player1")
        with col2:
            player2 = st.selectbox("Select second player", player_names, key="player2")
        
        if player1 != player2:
            # Get player data
            player1_data = next((p for p in sample_players if p['name'] == player1), None)
            player2_data = next((p for p in sample_players if p['name'] == player2), None)
            
            if player1_data and player2_data:
                comparison_df = st.session_state.player_analyzer.compare_players([player1_data, player2_data])
                
                # Display comparison table
                st.subheader("Comparison Table")
                st.dataframe(comparison_df, use_container_width=True)
                
                # Side-by-side radar charts
                st.subheader("Performance Comparison")
                col1, col2 = st.columns(2)
                
                with col1:
                    fig1 = create_radar_chart(player1_data, player1)
                    if fig1:
                        st.plotly_chart(fig1, use_container_width=True)
                
                with col2:
                    fig2 = create_radar_chart(player2_data, player2)
                    if fig2:
                        st.plotly_chart(fig2, use_container_width=True)
        else:
            st.warning("Please select two different players to compare.")
    
    elif page == "ML Recommendations":
        st.header("🤖 AI-Powered Player Recommendations")
        
        st.info("This section uses machine learning to find similar players, recommend transfers, and provide scouting insights.")
        
        # Initialize ML system with sample data if not already done
        if not st.session_state.ml_fitted:
            with st.spinner("Training ML models with sample data..."):
                # Convert sample players to DataFrame format for ML
                ml_data = []
                for player in sample_players:
                    profile = st.session_state.player_analyzer.create_player_profile(player)
                    
                    # Flatten performance metrics for ML
                    row = {
                        'name': profile['basic_info']['name'],
                        'position': profile['basic_info']['position'],
                        'age': profile['basic_info']['age'],
                        'team': profile['basic_info']['club']
                    }
                    
                    # Add flattened metrics
                    for category, metrics in profile['performance_metrics'].items():
                        for metric, value in metrics.items():
                            row[metric] = value
                    
                    ml_data.append(row)
                
                ml_df = pd.DataFrame(ml_data)
                st.session_state.ml_system.fit_similarity_model(ml_df)
                st.session_state.ml_fitted = True
                st.success("ML models trained successfully!")
        
        # Tabs for different ML features
        tab1, tab2, tab3, tab4 = st.tabs(["Similar Players", "Team Recommendations", "Player Potential", "Scouting Report"])
        
        with tab1:
            st.subheader("Find Similar Players")
            
            player_names = [player['name'] for player in sample_players]
            selected_player = st.selectbox("Select a player to find similar players", player_names, key="ml_similar")
            
            n_similar = st.slider("Number of similar players to show", 1, 5, 3)
            
            if st.button("Find Similar Players"):
                similar_players = st.session_state.ml_system.find_similar_players(selected_player, n_similar=n_similar)
                
                if similar_players:
                    st.subheader(f"Players similar to {selected_player}:")
                    
                    for i, player in enumerate(similar_players, 1):
                        with st.expander(f"{i}. {player['name']} - Similarity: {player['similarity_score']:.1f}%"):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"**Position:** {player['position']}")
                                st.write(f"**Age:** {player['age']}")
                                st.write(f"**Player Archetype:** Cluster {player['cluster']}")
                            with col2:
                                st.write("**Key Stats:**")
                                for stat, value in player['key_stats'].items():
                                    st.write(f"- {stat}: {value:.2f}")
                else:
                    st.warning("No similar players found. Try with a different player.")
        
        with tab2:
            st.subheader("Team Need-Based Recommendations")
            
            st.write("Define your team's requirements and get AI recommendations:")
            
            position_need = st.selectbox("Position needed", ["FWD", "MID", "DEF", "GK"])
            
            col1, col2 = st.columns(2)
            with col1:
                age_min = st.number_input("Minimum age", 16, 40, 20)
                age_max = st.number_input("Maximum age", 16, 40, 30)
            
            with col2:
                if position_need == "FWD":
                    target_goals = st.number_input("Target goals per season", 0, 50, 15)
                    target_shots = st.number_input("Target shots on target", 0, 100, 30)
                elif position_need == "MID":
                    target_pass_acc = st.number_input("Target pass accuracy %", 60.0, 100.0, 85.0)
                    target_key_passes = st.number_input("Target key passes", 0, 100, 50)
                elif position_need == "DEF":
                    target_tackles = st.number_input("Target tackles", 0, 150, 80)
                    target_interceptions = st.number_input("Target interceptions", 0, 100, 60)
            
            if st.button("Get AI Recommendations"):
                # Build requirements dictionary
                requirements = {}
                if position_need == "FWD":
                    requirements = {
                        'total_xG': {'target': target_goals * 0.8, 'weight': 2.0, 'tolerance': 5},
                        'shots_on_target': {'target': target_shots, 'weight': 1.5, 'tolerance': 10}
                    }
                elif position_need == "MID":
                    requirements = {
                        'pass_accuracy': {'target': target_pass_acc, 'weight': 2.0, 'tolerance': 5},
                        'key_passes': {'target': target_key_passes, 'weight': 1.5, 'tolerance': 10}
                    }
                elif position_need == "DEF":
                    requirements = {
                        'tackles_made': {'target': target_tackles, 'weight': 2.0, 'tolerance': 15},
                        'interceptions': {'target': target_interceptions, 'weight': 1.5, 'tolerance': 10}
                    }
                
                recommendations = st.session_state.ml_system.recommend_players_for_team_needs(
                    requirements, 
                    age_range=(age_min, age_max)
                )
                
                if recommendations:
                    st.subheader("🎯 AI Recommendations")
                    
                    for i, rec in enumerate(recommendations[:5], 1):
                        with st.expander(f"{i}. {rec['name']} - Fit Score: {rec['fit_score']:.1f}%"):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"**Position:** {rec['position']}")
                                st.write(f"**Age:** {rec['age']}")
                                st.write(f"**Archetype:** Cluster {rec['cluster']}")
                            with col2:
                                st.write("**Key Performance Indicators:**")
                                for stat, value in rec['key_stats'].items():
                                    st.write(f"- {stat}: {value:.2f}")
                else:
                    st.warning("No suitable players found matching your criteria.")
        
        with tab3:
            st.subheader("Player Potential Analysis")
            
            selected_player_potential = st.selectbox("Select player for potential analysis", player_names, key="potential_analysis")
            
            if st.button("Analyze Potential"):
                # Get player data
                selected_player_data = next((p for p in sample_players if p['name'] == selected_player_potential), None)
                
                if selected_player_data:
                    profile = st.session_state.player_analyzer.create_player_profile(selected_player_data)
                    
                    # Prepare data for ML system
                    player_data = {
                        'name': profile['basic_info']['name'],
                        'position': profile['basic_info']['position'],
                        'age': profile['basic_info']['age']
                    }
                    
                    # Add flattened metrics
                    for category, metrics in profile['performance_metrics'].items():
                        for metric, value in metrics.items():
                            player_data[metric] = value
                    
                    potential_analysis = st.session_state.ml_system.predict_player_potential(player_data)
                    
                    st.subheader(f"🔮 Potential Analysis: {selected_player_potential}")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Current Rating", f"{potential_analysis['current_rating']:.1f}/10")
                    with col2:
                        st.metric("Predicted Peak Rating", f"{potential_analysis['predicted_peak_rating']:.1f}/10")
                    with col3:
                        st.metric("Years to Peak", potential_analysis['years_to_peak'])
                    
                    improvement = potential_analysis['improvement_potential']
                    if improvement > 0:
                        st.success(f"🚀 This player has {improvement:.1f}% improvement potential!")
                    else:
                        st.info(f"📊 This player is likely at or near peak performance.")
        
        with tab4:
            st.subheader("AI Scouting Report")
            
            selected_player_report = st.selectbox("Select player for scouting report", player_names, key="scouting_report")
            
            if st.button("Generate Scouting Report"):
                report = st.session_state.ml_system.generate_scouting_report(selected_player_report)
                
                st.subheader(f"📋 Scouting Report: {selected_player_report}")
                st.caption(f"Generated on {report['analysis_date']}")
                
                # Player archetype
                if 'archetype' in report and 'error' not in report['archetype']:
                    st.write("**Player Archetype:**")
                    st.info(report['archetype']['archetype'])
                    
                    with st.expander("Archetype Details"):
                        st.write(f"- Cluster ID: {report['archetype']['cluster_id']}")
                        st.write(f"- Similar players in database: {report['archetype']['similar_players_count']}")
                        st.write(f"- Cluster size: {report['archetype']['cluster_size']}")
                
                # Similar players
                if report['similar_players']:
                    st.write("**Similar Players:**")
                    for player in report['similar_players']:
                        st.write(f"- {player['name']} ({player['position']}) - {player['similarity_score']:.1f}% similar")
                
                # Potential analysis
                if 'potential_analysis' in report:
                    st.write("**Development Potential:**")
                    potential = report['potential_analysis']
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"- Current level: {potential['current_rating']:.1f}/10")
                        st.write(f"- Peak potential: {potential['predicted_peak_rating']:.1f}/10")
                    with col2:
                        st.write(f"- Years to peak: {potential['years_to_peak']}")
                        st.write(f"- Improvement potential: {potential['improvement_potential']:.1f}%")
    
    elif page == "Data Collection":
        st.header("📥 Data Collection")
        
        st.info("This section allows you to collect live data from football APIs. You'll need API keys to use this functionality.")
        
        with st.expander("API Configuration"):
            st.text_input("Football-Data.org API Key", type="password", help="Get your free API key from football-data.org")
            st.text_input("RapidAPI Key", type="password", help="Alternative API source")
        
        with st.expander("Available Data Sources"):
            st.write("**Football-Data.org:**")
            st.write("- ✅ Team information")
            st.write("- ✅ Match results")
            st.write("- ✅ League standings")
            st.write("- ❌ Individual player statistics (paid tier)")
            
            st.write("**Alternative Sources:**")
            st.write("- FBref.com (web scraping)")
            st.write("- RapidAPI Sports APIs")
            st.write("- Understat.com (xG data)")
        
        if st.button("Test API Connection"):
            st.info("Demo mode - using sample data instead of live API calls")
    
    elif page == "Recruitment Scoring":
        st.header("🎯 Recruitment Scoring System")
        
        st.write("Define your recruitment criteria and see how players match your requirements.")
        
        # Position filter
        position = st.selectbox("Target Position", ["FWD", "MID", "DEF", "GK"])
        
        # Custom requirements
        st.subheader("Define Requirements")
        
        col1, col2 = st.columns(2)
        
        with col1:
            age_min = st.number_input("Minimum Age", min_value=16, max_value=40, value=20)
            age_max = st.number_input("Maximum Age", min_value=16, max_value=40, value=30)
        
        with col2:
            if position == "FWD":
                xg_target = st.number_input("Target xG per season", min_value=0.0, value=15.0, step=0.5)
                shots_target = st.number_input("Target shots on target", min_value=0, value=30)
            elif position == "MID":
                pass_acc_target = st.number_input("Target pass accuracy %", min_value=60.0, max_value=100.0, value=85.0)
                key_passes_target = st.number_input("Target key passes", min_value=0, value=50)
            elif position == "DEF":
                tackles_target = st.number_input("Target tackles per season", min_value=0, value=80)
                interceptions_target = st.number_input("Target interceptions", min_value=0, value=60)
        
        # Calculate scores for sample players
        if st.button("Calculate Recruitment Scores"):
            st.subheader("Recruitment Scores")
            
            # Filter players by position
            position_players = [p for p in sample_players if p['position'] == position]
            
            if position_players:
                scores = []
                for player in position_players:
                    profile = st.session_state.player_analyzer.create_player_profile(player)
                    
                    # Simple age filter
                    age_score = 100 if age_min <= profile['basic_info']['age'] <= age_max else 0
                    
                    # Position-specific scoring (simplified)
                    position_score = profile['ratings']['overall'] * 10
                    
                    total_score = (age_score + position_score) / 2
                    
                    scores.append({
                        'Player': profile['basic_info']['name'],
                        'Age': profile['basic_info']['age'],
                        'Overall Rating': f"{profile['ratings']['overall']:.1f}",
                        'Age Match': "✅" if age_score == 100 else "❌",
                        'Recruitment Score': f"{total_score:.1f}%"
                    })
                
                df_scores = pd.DataFrame(scores)
                df_scores = df_scores.sort_values('Recruitment Score', ascending=False)
                st.dataframe(df_scores, use_container_width=True)
            else:
                st.warning(f"No {position} players available in sample data")
    
    # Footer
    st.markdown("---")
    st.markdown("⚽ **Football Recruitment Analytics** - Built with Streamlit and Python")

if __name__ == "__main__":
    main()
