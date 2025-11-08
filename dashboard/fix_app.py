import streamlit as st
import pandas as pd
import os
import traceback
from dotenv import load_dotenv

# Load the sample players data
def load_sample_players():
    """Load sample player data for the dashboard"""
    # Sample player data with multi-season statistics
    sample_players = [
        {
            'name': 'Kevin De Bruyne',
            'age': 31,
            'position': 'Midfielder',
            'nationality': 'Belgium',
            'club': 'Manchester City',
            'shots': pd.DataFrame({
                'distance': [12, 18, 25, 8, 20],
                'xG': [0.12, 0.08, 0.05, 0.35, 0.06],
                'result': ['Goal', 'Saved', 'Missed', 'Goal', 'Blocked']
            }),
            'passes': pd.DataFrame({
                'distance': [15, 25, 5, 30, 10],
                'completion': [1, 1, 1, 0, 1],
                'key_pass': [1, 0, 1, 0, 1]
            }),
            'defensive_actions': pd.DataFrame({
                'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                'success': [1, 1, 1, 1, 0],
                'position_x': [30, 45, 25, 15, 40],
                'position_y': [30, 50, 20, 10, 60]
            }),
            'seasons': ['2020/21', '2021/22', '2022/23', '2023/24'],
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [10, 15, 22, 9, 18],
                        'xG': [0.15, 0.09, 0.04, 0.30, 0.08],
                        'result': ['Goal', 'Saved', 'Missed', 'Goal', 'Saved']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [12, 22, 6, 28, 8],
                        'completion': [1, 0, 1, 1, 1],
                        'key_pass': [0, 0, 1, 1, 0]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 0, 1, 1, 1],
                        'position_x': [32, 42, 22, 18, 38],
                        'position_y': [28, 48, 25, 12, 58]
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [11, 16, 24, 7, 19],
                        'xG': [0.14, 0.10, 0.03, 0.38, 0.07],
                        'result': ['Goal', 'Blocked', 'Missed', 'Goal', 'Saved']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [14, 24, 4, 32, 9],
                        'completion': [1, 1, 1, 0, 1],
                        'key_pass': [1, 0, 0, 0, 1]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [0, 1, 1, 1, 0],
                        'position_x': [31, 44, 26, 16, 39],
                        'position_y': [29, 51, 21, 11, 59]
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [13, 17, 26, 6, 21],
                        'xG': [0.11, 0.09, 0.02, 0.40, 0.05],
                        'result': ['Saved', 'Goal', 'Missed', 'Goal', 'Blocked']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [16, 26, 3, 34, 11],
                        'completion': [1, 0, 1, 1, 1],
                        'key_pass': [1, 0, 1, 0, 0]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 1, 0, 1, 1],
                        'position_x': [29, 46, 24, 14, 41],
                        'position_y': [31, 49, 19, 9, 61]
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [12, 18, 25, 8, 20],
                        'xG': [0.12, 0.08, 0.05, 0.35, 0.06],
                        'result': ['Goal', 'Saved', 'Missed', 'Goal', 'Blocked']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [15, 25, 5, 30, 10],
                        'completion': [1, 1, 1, 0, 1],
                        'key_pass': [1, 0, 1, 0, 1]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 1, 1, 1, 0],
                        'position_x': [30, 45, 25, 15, 40],
                        'position_y': [30, 50, 20, 10, 60]
                    })
                }
            }
        },
        {
            'name': 'Harry Kane',
            'age': 29,
            'position': 'Forward',
            'nationality': 'England',
            'club': 'Tottenham Hotspur',
            'shots': pd.DataFrame({
                'distance': [10, 15, 20, 6, 18],
                'xG': [0.15, 0.10, 0.07, 0.45, 0.08],
                'result': ['Goal', 'Goal', 'Saved', 'Goal', 'Missed']
            }),
            'passes': pd.DataFrame({
                'distance': [10, 20, 8, 25, 15],
                'completion': [1, 0, 1, 1, 1],
                'key_pass': [0, 0, 1, 1, 0]
            }),
            'defensive_actions': pd.DataFrame({
                'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                'success': [0, 1, 1, 1, 0],
                'position_x': [60, 55, 65, 50, 70],
                'position_y': [30, 40, 35, 25, 45]
            }),
            'seasons': ['2020/21', '2021/22', '2022/23', '2023/24'],
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [9, 14, 19, 7, 17],
                        'xG': [0.16, 0.11, 0.08, 0.40, 0.09],
                        'result': ['Goal', 'Saved', 'Saved', 'Goal', 'Missed']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [9, 19, 9, 24, 14],
                        'completion': [1, 1, 0, 1, 1],
                        'key_pass': [0, 0, 0, 1, 0]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 0, 1, 1, 0],
                        'position_x': [59, 54, 64, 51, 69],
                        'position_y': [31, 41, 36, 26, 44]
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [11, 16, 21, 5, 19],
                        'xG': [0.14, 0.09, 0.06, 0.50, 0.07],
                        'result': ['Goal', 'Blocked', 'Saved', 'Goal', 'Goal']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [11, 21, 7, 26, 16],
                        'completion': [1, 0, 1, 1, 0],
                        'key_pass': [1, 0, 0, 1, 0]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [0, 1, 1, 0, 1],
                        'position_x': [61, 56, 66, 49, 71],
                        'position_y': [29, 39, 34, 24, 46]
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [8, 13, 18, 7, 16],
                        'xG': [0.18, 0.12, 0.09, 0.42, 0.10],
                        'result': ['Goal', 'Goal', 'Saved', 'Goal', 'Blocked']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [8, 18, 10, 23, 13],
                        'completion': [1, 1, 1, 0, 1],
                        'key_pass': [0, 1, 1, 0, 0]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 1, 0, 1, 0],
                        'position_x': [58, 53, 63, 52, 68],
                        'position_y': [32, 42, 37, 27, 43]
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [10, 15, 20, 6, 18],
                        'xG': [0.15, 0.10, 0.07, 0.45, 0.08],
                        'result': ['Goal', 'Goal', 'Saved', 'Goal', 'Missed']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [10, 20, 8, 25, 15],
                        'completion': [1, 0, 1, 1, 1],
                        'key_pass': [0, 0, 1, 1, 0]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [0, 1, 1, 1, 0],
                        'position_x': [60, 55, 65, 50, 70],
                        'position_y': [30, 40, 35, 25, 45]
                    })
                }
            }
        },
        {
            'name': 'Mohamed Salah',
            'age': 30,
            'position': 'Forward',
            'nationality': 'Egypt',
            'club': 'Liverpool',
            'shots': pd.DataFrame({
                'distance': [11, 16, 22, 7, 19],
                'xG': [0.14, 0.09, 0.06, 0.40, 0.07],
                'result': ['Goal', 'Saved', 'Missed', 'Goal', 'Blocked']
            }),
            'passes': pd.DataFrame({
                'distance': [12, 22, 7, 28, 15],
                'completion': [1, 0, 1, 1, 1],
                'key_pass': [1, 0, 1, 0, 1]
            }),
            'defensive_actions': pd.DataFrame({
                'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                'success': [1, 0, 1, 1, 0],
                'position_x': [50, 55, 45, 40, 60],
                'position_y': [30, 40, 35, 25, 45]
            }),
            'seasons': ['2020/21', '2021/22', '2022/23', '2023/24'],
            'current_season': '2023/24',
            'season_data': {
                '2020/21': {
                    'shots': pd.DataFrame({
                        'distance': [10, 15, 21, 8, 18],
                        'xG': [0.15, 0.10, 0.07, 0.35, 0.08],
                        'result': ['Goal', 'Saved', 'Missed', 'Goal', 'Saved']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [11, 21, 8, 27, 14],
                        'completion': [1, 1, 0, 1, 1],
                        'key_pass': [0, 0, 1, 0, 1]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [0, 1, 1, 1, 0],
                        'position_x': [51, 56, 46, 41, 61],
                        'position_y': [31, 41, 36, 26, 46]
                    })
                },
                '2021/22': {
                    'shots': pd.DataFrame({
                        'distance': [12, 17, 23, 6, 20],
                        'xG': [0.13, 0.08, 0.05, 0.45, 0.06],
                        'result': ['Goal', 'Goal', 'Missed', 'Goal', 'Blocked']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [13, 23, 6, 29, 16],
                        'completion': [1, 0, 1, 0, 1],
                        'key_pass': [1, 0, 0, 0, 1]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 0, 1, 1, 1],
                        'position_x': [49, 54, 44, 39, 59],
                        'position_y': [29, 39, 34, 24, 44]
                    })
                },
                '2022/23': {
                    'shots': pd.DataFrame({
                        'distance': [9, 14, 20, 9, 17],
                        'xG': [0.16, 0.11, 0.08, 0.30, 0.09],
                        'result': ['Goal', 'Saved', 'Goal', 'Saved', 'Missed']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [10, 20, 9, 26, 13],
                        'completion': [1, 1, 1, 1, 0],
                        'key_pass': [1, 0, 1, 1, 0]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 1, 0, 1, 0],
                        'position_x': [52, 57, 47, 42, 62],
                        'position_y': [32, 42, 37, 27, 47]
                    })
                },
                '2023/24': {
                    'shots': pd.DataFrame({
                        'distance': [11, 16, 22, 7, 19],
                        'xG': [0.14, 0.09, 0.06, 0.40, 0.07],
                        'result': ['Goal', 'Saved', 'Missed', 'Goal', 'Blocked']
                    }),
                    'passes': pd.DataFrame({
                        'distance': [12, 22, 7, 28, 15],
                        'completion': [1, 0, 1, 1, 1],
                        'key_pass': [1, 0, 1, 0, 1]
                    }),
                    'defensive_actions': pd.DataFrame({
                        'action_type': ['Tackle', 'Interception', 'Block', 'Clearance', 'Tackle'],
                        'success': [1, 0, 1, 1, 0],
                        'position_x': [50, 55, 45, 40, 60],
                        'position_y': [30, 40, 35, 25, 45]
                    })
                }
            }
        }
    ]
    
    return sample_players

# Main function to run the app
st.title("Football Analytics Dashboard - Fixed Version")
st.write("This is a fixed version of the dashboard that uses sample data instead of API data.")

# Load sample players
sample_players = load_sample_players()

# Display sample players
st.subheader("Sample Players")
for player in sample_players:
    st.write(f"**{player['name']}** - {player['position']} at {player['club']}")

st.success("The dashboard is now working with sample data!")
st.info("The original dashboard was unable to fetch from the API due to missing sample_players function.")
st.info("To use the real API, you need to register for a free API key at https://www.football-data.org/ and add it to your .env file.")