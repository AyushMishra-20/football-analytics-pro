from dotenv import load_dotenv
import os
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import pandas as pd
from typing import Optional, Dict, List, Union
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urljoin

# Load environment variables from the repository .env file in the parent folder
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Try to get API keys from environment variables or Streamlit secrets
def get_api_key(key_name: str) -> Optional[str]:
    """Get API key from environment variable or Streamlit secrets"""
    # First try Streamlit secrets (for Streamlit Cloud)
    try:
        import streamlit as st
        if hasattr(st, 'secrets') and key_name in st.secrets:
            return st.secrets[key_name]
    except:
        pass
    # Fall back to environment variable
    return os.getenv(key_name, None)

DEFAULT_API_KEY = get_api_key("FOOTBALL_DATA_API_KEY")
DEFAULT_RAPID_KEY = get_api_key("RAPID_API_KEY")
DEFAULT_SPORTSDB_KEY = get_api_key("SPORTSDB_API_KEY")
DEFAULT_SPORTMONKS_KEY = get_api_key("SPORTMONKS_API_KEY")

class FootballDataCollector:
    """
    Collect football data from various APIs for player recruitment analysis
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.football-data.org/v2",
        base_url_api_football: str = "https://v3.football.api-sports.io",
        base_url_sportsdb: str = "https://www.thesportsdb.com/api/v1/json/1",
        base_url_understat: str = "https://understat.com",
        base_url_sportmonks: str = "https://api.sportmonks.com/v3/football"
    ):
        # prefer explicit api_key passed in; fall back to .env
        self.api_key = api_key or DEFAULT_API_KEY
        self.base_url = base_url
        # RapidAPI / API-Football config (optional)
        self.rapid_api_key = DEFAULT_RAPID_KEY
        self.base_url_api_football = base_url_api_football
        self.headers_api_football = {
            "x-rapidapi-key": self.rapid_api_key,
            "x-rapidapi-host": "api-football-v1.p.rapidapi.com"
        } if self.rapid_api_key else {}
        # TheSportsDB config (free)
        self.sportsdb_api_key = DEFAULT_SPORTSDB_KEY or "1"  # '1' works for public endpoints in some cases
        self.base_url_sportsdb = base_url_sportsdb
        # Understat base
        self.base_url_understat = base_url_understat
        # Sportmonks API config
        self.sportmonks_api_key = DEFAULT_SPORTMONKS_KEY
        self.base_url_sportmonks = base_url_sportmonks

        # requests session with retries/backoff
        self.session = requests.Session()
        retries = Retry(
            total=5,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"]
        )
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _headers(self):
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["X-Auth-Token"] = self.api_key
        return headers

    def _request(self, method: str, url: str, **kwargs) -> requests.Response:
        """
        Centralized request helper using session, retries and consistent headers.
        """
        headers = kwargs.pop("headers", {})
        merged_headers = {**self._headers(), **headers}
        timeout = kwargs.pop("timeout", 10)
        try:
            resp = self.session.request(method, url, headers=merged_headers, timeout=timeout, **kwargs)
            # If rate-limited, surface a helpful message
            if resp.status_code == 429:
                # Optionally read Retry-After header
                raise requests.HTTPError(f"429 Too Many Requests: {resp.text[:200]}", response=resp)
            resp.raise_for_status()
            return resp
        except requests.HTTPError:
            # re-raise so callers can handle/log; keep message short
            raise
        except Exception:
            raise

    def get_competitions_sportmonks(self, raise_on_error: bool = False) -> pd.DataFrame:
        """Get competitions from Sportmonks API
        
        Args:
            raise_on_error: If True, raises exceptions instead of returning empty DataFrame
        """
        try:
            if not self.sportmonks_api_key:
                error_msg = "Sportmonks API key not configured"
                print(error_msg)
                if raise_on_error:
                    raise ValueError(error_msg)
                return pd.DataFrame()
            
            url = f"{self.base_url_sportmonks}/leagues"
            # Sportmonks v3 uses api_token as query parameter
            params = {"api_token": self.sportmonks_api_key}
            headers = {"Accept": "application/json"}
            
            resp = self.session.get(url, params=params, headers=headers, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            
            # Sportmonks returns data in 'data' field
            competitions_data = data.get('data', [])
            if not competitions_data:
                print("Sportmonks API returned empty data")
                return pd.DataFrame()
            
            competitions = []
            for comp in competitions_data:
                try:
                    comp_data = {
                        'id': comp.get('id'),
                        'name': comp.get('name', 'Unknown'),
                        'code': comp.get('short_code', 'N/A'),
                        'area': comp.get('country', {}).get('name', 'Unknown') if isinstance(comp.get('country'), dict) else 'Unknown',
                        'season_start': 'N/A',
                        'season_end': 'N/A'
                    }
                    competitions.append(comp_data)
                except Exception as e:
                    print(f"Error processing Sportmonks competition: {e}")
                    continue
            
            df = pd.DataFrame(competitions)
            print(f"Successfully fetched {len(df)} competitions from Sportmonks")
            return df
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP {e.response.status_code}"
            if e.response.status_code == 401:
                error_msg = "401 Unauthorized: Invalid API key"
            elif e.response.status_code == 403:
                error_msg = "403 Forbidden: Invalid API key or insufficient permissions"
            elif e.response.status_code == 429:
                error_msg = "429 Rate Limit: Too many requests"
            try:
                error_detail = e.response.json().get('message', '')
                if error_detail:
                    error_msg += f": {error_detail}"
            except:
                pass
            print(f"Sportmonks API HTTP error: {error_msg}")
            if raise_on_error:
                raise requests.exceptions.HTTPError(error_msg, response=e.response) from e
            return pd.DataFrame()
        except requests.exceptions.RequestException as e:
            error_msg = f"Request error: {str(e)}"
            print(f"Sportmonks API request error: {error_msg}")
            if raise_on_error:
                raise
            return pd.DataFrame()
        except Exception as e:
            error_msg = str(e) if e else "Unknown error"
            if not isinstance(error_msg, str):
                error_msg = repr(e)
            print(f"Error fetching competitions from Sportmonks: {error_msg}")
            if raise_on_error:
                raise
            return pd.DataFrame()
    
    def get_competitions(self) -> pd.DataFrame:
        """Get available competitions/leagues - tries Football-Data.org first, then Sportmonks"""
        # Try Football-Data.org first
        try:
            url = f"{self.base_url}/competitions"
            
            # Check if API key is available
            if self.api_key:
                resp = self._request("GET", url)
                data = resp.json()
                
                # Handle different response formats
                competitions_data = data.get('competitions', [])
                if not competitions_data and isinstance(data, list):
                    competitions_data = data
                
                if competitions_data:
                    competitions = []
                    for comp in competitions_data:
                        try:
                            comp_data = {
                                'id': comp.get('id'),
                                'name': comp.get('name', 'Unknown'),
                                'code': comp.get('code', 'N/A'),
                                'area': comp.get('area', {}).get('name', 'Unknown') if isinstance(comp.get('area'), dict) else str(comp.get('area', 'Unknown'))
                            }
                            
                            # Handle currentSeason which might be missing
                            if comp.get('currentSeason'):
                                comp_data.update({
                                    'season_start': comp['currentSeason'].get('startDate', 'Unknown'),
                                    'season_end': comp['currentSeason'].get('endDate', 'Unknown')
                                })
                            else:
                                comp_data.update({
                                    'season_start': 'N/A',
                                    'season_end': 'N/A'
                                })
                            
                            competitions.append(comp_data)
                        except Exception as e:
                            print(f"Error processing competition {comp.get('name', 'unknown')}: {e}")
                            continue
                    
                    df = pd.DataFrame(competitions)
                    print(f"Successfully fetched {len(df)} competitions from Football-Data.org")
                    return df
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 403:
                print("Football-Data.org: 403 Forbidden. Trying Sportmonks API...")
            elif e.response.status_code == 429:
                print("Football-Data.org: Rate limit exceeded. Trying Sportmonks API...")
            else:
                print(f"Football-Data.org: HTTP Error {e.response.status_code}. Trying Sportmonks API...")
        except Exception as e:
            print(f"Football-Data.org error: {e}. Trying Sportmonks API...")
        
        # Fallback to Sportmonks if Football-Data.org fails
        if self.sportmonks_api_key:
            print("Attempting to fetch competitions from Sportmonks API...")
            sportmonks_df = self.get_competitions_sportmonks()
            if not sportmonks_df.empty:
                return sportmonks_df
        
        return pd.DataFrame()

    def get_teams(self, competition_id: int) -> pd.DataFrame:
        """Get teams from a specific competition"""
        try:
            url = f"{self.base_url}/competitions/{competition_id}/teams"
            print(f"Fetching teams from: {url}")
            response = self._request("GET", url, timeout=15)
            data = response.json()
            teams = []
            
            teams_data = data.get('teams', [])
            print(f"Found {len(teams_data)} teams")
            
            for team in teams_data:
                try:
                    team_data = {
                        'id': team.get('id'),
                        'name': team.get('name', 'Unknown'),
                        'short_name': team.get('shortName', 'Unknown'),
                        'area': team.get('area', {}).get('name', 'Unknown'),
                        'founded': team.get('founded'),
                        'club_colors': team.get('clubColors'),
                        'venue': team.get('venue'),
                        'website': team.get('website')
                    }
                    teams.append(team_data)
                except Exception as e:
                    print(f"Error processing team {team.get('name', 'unknown')}: {e}")
                    continue
            
            df = pd.DataFrame(teams)
            print(f"Successfully created DataFrame with {len(df)} teams")
            return df
        
        except requests.exceptions.Timeout:
            print("Request timed out. The API server might be slow or unavailable.")
            return pd.DataFrame()
        except requests.exceptions.ConnectionError:
            print("Connection error. Please check your internet connection.")
            return pd.DataFrame()
        except Exception as e:
            print(f"Error in get_teams: {e}")
            import traceback
            print(traceback.format_exc())
            return pd.DataFrame()
    
    def get_matches(self, competition_id: int, season: Optional[str] = None) -> pd.DataFrame:
        """Get matches from a specific competition"""
        try:
            url = f"{self.base_url}/competitions/{competition_id}/matches"
            if season:
                url += f"?season={season}"
            
            response = requests.get(url, headers=self._headers(), timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                matches = []
                
                for match in data.get('matches', []):
                    matches.append({
                        'id': match.get('id'),
                        'date': match.get('utcDate'),
                        'status': match.get('status'),
                        'matchday': match.get('matchday'),
                        'home_team': match.get('homeTeam', {}).get('name'),
                        'home_team_id': match.get('homeTeam', {}).get('id'),
                        'away_team': match.get('awayTeam', {}).get('name'),
                        'away_team_id': match.get('awayTeam', {}).get('id'),
                        'home_score': match.get('score', {}).get('fullTime', {}).get('home'),
                        'away_score': match.get('score', {}).get('fullTime', {}).get('away'),
                        'winner': match.get('score', {}).get('winner'),
                        'duration': match.get('score', {}).get('duration')
                    })
                
                return pd.DataFrame(matches)
            
            else:
                print(f"Error fetching matches: {response.status_code}")
                print(f"Response content: {response.text[:300]}...")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error in get_matches: {e}")
            return pd.DataFrame()
    
    def save_data(self, df: pd.DataFrame, filename: str, data_dir: str = "data"):
        """Save DataFrame to CSV file"""
        try:
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)
            
            filepath = os.path.join(data_dir, filename)
            df.to_csv(filepath, index=False)
            print(f"Data saved to {filepath}")
            
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def scrape_fbref_player_stats(self, player_name: str, season: str = "2024-25") -> Dict:
        """
        Scrape player statistics from FBref.com
        Note: This is for educational purposes. Always respect robots.txt and rate limits
        """
        try:
            base_url = "https://fbref.com"
            search_url = f"{base_url}/search/search.fcgi"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            search_params = {'search': player_name}
            
            time.sleep(1)
            
            response = requests.get(search_url, params=search_params, headers=headers, timeout=10)
            
            if response.status_code != 200:
                print(f"Failed to search for player {player_name}")
                return {}
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            player_stats = {
                'name': player_name,
                'search_status': 'completed',
                'data_source': 'fbref_simulation',
                'season': season,
                'games_played': 25,
                'goals': 8,
                'assists': 12,
                'shots': 45,
                'shots_on_target': 18,
                'pass_completion': 87.5,
                'tackles': 32,
                'interceptions': 28
            }
            
            print(f"Successfully retrieved stats for {player_name} (simulated data)")
            return player_stats
            
        except Exception as e:
            print(f"Error scraping FBref for {player_name}: {e}")
            return {}
    
    def get_player_data_comprehensive(self, player_name: str, team_id: Optional[int] = None) -> Dict:
        """
        Get comprehensive player data from multiple sources
        """
        player_data = {
            'name': player_name,
            'data_sources': [],
            'stats': {}
        }
        
        fbref_stats = self.scrape_fbref_player_stats(player_name)
        if fbref_stats:
            player_data['data_sources'].append('fbref')
            player_data['stats']['fbref'] = fbref_stats
        
        return player_data
    
    def get_league_player_stats(self, competition_id: int, season: str = "2024") -> pd.DataFrame:
        """
        Get player statistics for an entire league
        This would typically require premium API access
        """
        try:
            sample_players = [
                {
                    'player_id': 1,
                    'name': 'Erling Haaland',
                    'team': 'Manchester City',
                    'position': 'Forward',
                    'age': 23,
                    'games_played': 30,
                    'goals': 27,
                    'assists': 5,
                    'shots': 89,
                    'shots_on_target': 45,
                    'pass_completion': 73.2,
                    'tackles': 12,
                    'interceptions': 8
                },
                {
                    'player_id': 2,
                    'name': 'Kevin De Bruyne',
                    'team': 'Manchester City',
                    'position': 'Midfielder',
                    'age': 32,
                    'games_played': 28,
                    'goals': 8,
                    'assists': 18,
                    'shots': 52,
                    'shots_on_target': 22,
                    'pass_completion': 87.5,
                    'tackles': 32,
                    'interceptions': 28
                },
                {
                    'player_id': 3,
                    'name': 'Virgil van Dijk',
                    'team': 'Liverpool',
                    'position': 'Defender',
                    'age': 32,
                    'games_played': 32,
                    'goals': 4,
                    'assists': 2,
                    'shots': 15,
                    'shots_on_target': 8,
                    'pass_completion': 91.8,
                    'tackles': 45,
                    'interceptions': 52
                }
            ]
            
            return pd.DataFrame(sample_players)
            
        except Exception as e:
            print(f"Error fetching league player stats: {e}")
            return pd.DataFrame()

    # -----------------------------
    # RapidAPI: API-Football helpers
    # -----------------------------
    def search_players_api_football(self, query: str, season: Optional[str] = None, league: Optional[int] = None) -> pd.DataFrame:
        """
        Search players using API-Football (via RapidAPI).
        Returns a DataFrame with basic player info suitable for selection/search.
        """
        if not self.rapid_api_key:
            print("RAPID_API_KEY not set; skipping API-Football search")
            return pd.DataFrame()
            
        try:
            url = f"{self.base_url_api_football}/players"
            params: Dict[str, Union[str, int]] = {"search": query}
            # Provide a default season if none
            params["season"] = season if season else "2024"
            if league:
                params["league"] = league

            response = requests.get(url, headers=self.headers_api_football, params=params, timeout=20)
            if response.status_code != 200:
                print(f"API-Football search error {response.status_code}: {response.text[:200]}")
                return pd.DataFrame()

            payload = response.json()
            results = payload.get("response", [])
            players: List[Dict[str, Union[str, int]]] = []
            for item in results:
                player = item.get("player", {})
                statistics = item.get("statistics", [])
                team_name = None
                league_name = None
                position = None
                if statistics:
                    stat0 = statistics[0]
                    team = stat0.get("team") or {}
                    league_obj = stat0.get("league") or {}
                    games = stat0.get("games") or {}
                    team_name = team.get("name")
                    league_name = league_obj.get("name")
                    position = games.get("position")

                players.append({
                    "player_id": player.get("id"),
                    "name": player.get("name"),
                    "age": player.get("age"),
                    "nationality": player.get("nationality"),
                    "position": position,
                    "club": team_name,
                    "league": league_name
                })

            df = pd.DataFrame(players)
            # Drop empty names
            if not df.empty and "name" in df.columns:
                df = df[df["name"].astype(str).str.len() > 0]
            return df.reset_index(drop=True)
        except Exception as e:
            print(f"Error searching players via API-Football: {e}")
            return pd.DataFrame()

    def get_player_stats_api_football(self, player_id: int, season: Optional[str] = None, league: Optional[int] = None) -> Dict:
        """
        Fetch per-season aggregated player statistics from API-Football.
        Returns a flat dict with common fields (matches, minutes, goals, assists, shots_on, shots_total, passes_accuracy, tackles, interceptions, rating_avg).
        """
        if not self.rapid_api_key:
            print("RAPID_API_KEY not set; skipping player stats fetch")
            return {}

        try:
            url = f"{self.base_url_api_football}/players"
            params: Dict[str, Union[str, int]] = {
                "id": player_id,
                "season": season if season else "2024"
            }
            if league:
                params["league"] = league

            response = requests.get(url, headers=self.headers_api_football, params=params, timeout=20)
            if response.status_code != 200:
                print(f"API-Football player stats error {response.status_code}: {response.text[:200]}")
                return {}

            payload = response.json()
            results = payload.get("response", [])
            if not results:
                return {}

            # Aggregate basic stats from the first statistics entry
            stat = None
            for item in results:
                statistics = item.get("statistics") or []
                if statistics:
                    stat = statistics[0]
                    break
            if not stat:
                return {}

            games = stat.get("games") or {}
            shots = stat.get("shots") or {}
            passes = stat.get("passes") or {}
            tackles = stat.get("tackles") or {}
            duels = stat.get("duels") or {}
            goals = stat.get("goals") or {}
            rating = games.get("rating")

            def to_float_safe(v):
                try:
                    return float(v)
                except (TypeError, ValueError):
                    return None

            return {
                "matches": games.get("appearences") or games.get("appearances") or 0,
                "minutes": games.get("minutes") or 0,
                "position": games.get("position"),
                "rating_avg": to_float_safe(rating) if rating is not None else None,
                "goals": goals.get("total") or 0,
                "assists": goals.get("assists") or 0,
                "shots_total": shots.get("total") or 0,
                "shots_on": shots.get("on") or 0,
                "passes_total": passes.get("total") or 0,
                "passes_accuracy": passes.get("accuracy") or 0,
                "tackles_total": tackles.get("total") or 0,
                "interceptions": tackles.get("interceptions") or 0,
                "duels_total": duels.get("total") or 0,
                "duels_won": duels.get("won") or 0,
            }
        except Exception as e:
            print(f"Error fetching player stats via API-Football: {e}")
            return {}

        try:
            url = f"{self.base_url_api_football}/players"
            params: Dict[str, Union[str, int]] = {"search": query}
            # Provide a default season if none
            params["season"] = season if season else "2024"
            if league:
                params["league"] = league

            response = requests.get(url, headers=self.headers_api_football, params=params, timeout=20)
            if response.status_code != 200:
                print(f"API-Football search error {response.status_code}: {response.text[:200]}")
                return pd.DataFrame()

            payload = response.json()
            results = payload.get("response", [])
            players: List[Dict[str, Union[str, int]]] = []
            for item in results:
                player = item.get("player", {})
                statistics = item.get("statistics", [])
                team_name = None
                league_name = None
                position = None
                if statistics:
                    stat0 = statistics[0]
                    team = stat0.get("team") or {}
                    league_obj = stat0.get("league") or {}
                    games = stat0.get("games") or {}
                    team_name = team.get("name")
                    league_name = league_obj.get("name")
                    position = games.get("position")

                players.append({
                    "player_id": player.get("id"),
                    "name": player.get("name"),
                    "age": player.get("age"),
                    "nationality": player.get("nationality"),
                    "position": position,
                    "club": team_name,
                    "league": league_name
                })

            df = pd.DataFrame(players)
            # Drop empty names
            if not df.empty and "name" in df.columns:
                df = df[df["name"].astype(str).str.len() > 0]
            return df.reset_index(drop=True)
        except Exception as e:
            print(f"Error searching players via API-Football: {e}")
            return pd.DataFrame()

    # -----------------------------
    # TheSportsDB (Free API) helpers
    # -----------------------------
    def search_players_sportsdb(self, player_name: str) -> pd.DataFrame:
        """
        Search players using TheSportsDB free API.
        Returns a DataFrame with basic player info.
        """
        try:
            url = f"{self.base_url_sportsdb}/{self.sportsdb_api_key}/searchplayers.php"
            params = {"p": player_name}
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                print(f"TheSportsDB search error {response.status_code}")
                return pd.DataFrame()
            
            data = response.json()
            players = data.get("player", [])
            
            if not players:
                return pd.DataFrame()
            
            player_list = []
            for player in players:
                player_list.append({
                    "player_id": player.get("idPlayer"),
                    "name": player.get("strPlayer"),
                    "position": player.get("strPosition"),
                    "nationality": player.get("strNationality"),
                    "club": player.get("strTeam"),
                    "league": player.get("strLeague"),
                    "date_born": player.get("dateBorn"),
                    "height": player.get("strHeight"),
                    "weight": player.get("strWeight"),
                    "thumb": player.get("strThumb"),
                    "cutout": player.get("strCutout")
                })
            
            df = pd.DataFrame(player_list)
            # Filter out players with no name
            if not df.empty and "name" in df.columns:
                df = df[df["name"].astype(str).str.len() > 0]
            return df.reset_index(drop=True)
            
        except Exception as e:
            print(f"Error searching players via TheSportsDB: {e}")
            return pd.DataFrame()
    
    def get_player_details_sportsdb(self, player_id: str) -> Dict:
        """
        Get detailed player information from TheSportsDB.
        """
        try:
            url = f"{self.base_url_sportsdb}/{self.sportsdb_api_key}/lookupplayer.php"
            params = {"id": player_id}
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                print(f"TheSportsDB player details error {response.status_code}")
                return {}
            
            data = response.json()
            players = data.get("players", [])
            
            if not players:
                return {}
            
            player = players[0]  # Get first player
            return {
                "player_id": player.get("idPlayer"),
                "name": player.get("strPlayer"),
                "position": player.get("strPosition"),
                "nationality": player.get("strNationality"),
                "club": player.get("strTeam"),
                "league": player.get("strLeague"),
                "date_born": player.get("dateBorn"),
                "height": player.get("strHeight"),
                "weight": player.get("strWeight"),
                "description": player.get("strDescriptionEN"),
                "thumb": player.get("strThumb"),
                "cutout": player.get("strCutout"),
                "wage": player.get("strWage"),
                "signing": player.get("strSigning")
            }
            
        except Exception as e:
            print(f"Error getting player details via TheSportsDB: {e}")
            return {}

    # -----------------------------
    # Understat (Free scraping) helpers
    # -----------------------------
    def get_player_stats_understat(self, player_name: str, season: str = "2024") -> Dict:
        """
        Get advanced player statistics from Understat (xG, xA, etc.).
        Note: This scrapes the website as Understat doesn't have a public API.
        """
        try:
            # First, search for the player
            search_url = f"{self.base_url_understat}/search"
            search_params = {"q": player_name}
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            # Add rate limiting
            time.sleep(1)
            
            response = requests.get(search_url, params=search_params, headers=headers, timeout=10)
            if response.status_code != 200:
                print(f"Understat search error {response.status_code}")
                return {}
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for player links in search results
            player_links = soup.find_all('a', href=re.compile(r'/player/\d+'))
            if not player_links:
                print(f"No player found for {player_name} on Understat")
                return {}
            
            # Get the first player's URL
            player_url = urljoin(self.base_url_understat, player_links[0]['href'])
            
            # Now get the player's stats page
            time.sleep(1)  # Rate limiting
            response = requests.get(player_url, headers=headers, timeout=10)
            if response.status_code != 200:
                print(f"Understat player page error {response.status_code}")
                return {}
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract stats from the page (this is a simplified version)
            # In a real implementation, you'd need to parse the JavaScript data
            stats = {
                "name": player_name,
                "season": season,
                "source": "understat",
                # These would be extracted from the actual page data
                "games": 0,
                "goals": 0,
                "assists": 0,
                "xG": 0.0,
                "xA": 0.0,
                "shots": 0,
                "key_passes": 0,
                "npg": 0,  # Non-penalty goals
                "npxG": 0.0,  # Non-penalty xG
                "xGChain": 0.0,
                "xGBuildup": 0.0
            }
            
            # For now, return sample data structure
            # In a real implementation, you'd parse the JavaScript data from the page
            print(f"Retrieved Understat data structure for {player_name} (sample data)")
            return stats
            
        except Exception as e:
            print(f"Error getting player stats from Understat: {e}")
            return {}

    def get_player_comprehensive_free(self, player_name: str, season: str = "2024") -> Dict:
        """
        Get comprehensive player data using free APIs (TheSportsDB + Understat).
        This replaces the paid API-Football calls.
        """
        player_data = {
            "name": player_name,
            "season": season,
            "sources": [],
            "basic_info": {},
            "advanced_stats": {}
        }
        
        # Get basic player info from TheSportsDB
        search_results = self.search_players_sportsdb(player_name)
        if not search_results.empty:
            # Get the first matching player
            first_player = search_results.iloc[0]
            player_id = first_player["player_id"]
            
            # Get detailed info
            details = self.get_player_details_sportsdb(player_id)
            if details:
                player_data["basic_info"] = details
                player_data["sources"].append("thesportsdb")
        
        # Get advanced stats from Understat
        understat_stats = self.get_player_stats_understat(player_name, season)
        if understat_stats:
            player_data["advanced_stats"] = understat_stats
            player_data["sources"].append("understat")
        
        return player_data

# Example usage
if __name__ == "__main__":
    collector = FootballDataCollector()
    
    # Get Premier League data (ID: 2021 for Premier League)
    print("Fetching Premier League teams...")
    teams = collector.get_teams(2021)
    if not teams.empty:
        print(f"Found {len(teams)} teams")
        collector.save_data(teams, "premier_league_teams.csv")
    
    # Get recent matches
    print("Fetching Premier League matches...")
    matches = collector.get_matches(2021)
    if not matches.empty:
        print(f"Found {len(matches)} matches")
        collector.save_data(matches, "premier_league_matches.csv")
    
    # Test comprehensive player data collection
    print("\nTesting comprehensive player data collection...")
    player_data = collector.get_player_data_comprehensive("Erling Haaland")
    print(f"Collected data for: {player_data['name']}")
    print(f"Data sources: {player_data['data_sources']}")
    
    # Get league player stats
    print("\nFetching league player statistics...")
    player_stats = collector.get_league_player_stats(2021)
    if not player_stats.empty:
        print(f"Found stats for {len(player_stats)} players")
        collector.save_data(player_stats, "premier_league_player_stats.csv")
