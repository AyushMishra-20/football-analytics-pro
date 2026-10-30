import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import percentileofscore

class PlayerPerformanceAnalyzer:
    """
    Advanced football analytics for player performance analysis and recruitment
    """
    
    def __init__(self):
        self.position_weights = {
            'GK': {'saves': 0.3, 'clean_sheets': 0.25, 'goals_conceded': -0.2, 'distribution': 0.25},
            'DEF': {'tackles': 0.2, 'interceptions': 0.15, 'clearances': 0.15, 'aerial_duels': 0.15, 
                    'pass_accuracy': 0.15, 'clean_sheets': 0.2},
            'MID': {'pass_accuracy': 0.2, 'key_passes': 0.2, 'tackles': 0.15, 'dribbles': 0.15,
                    'shots_on_target': 0.15, 'distance_covered': 0.15},
            'FWD': {'goals': 0.3, 'shots_on_target': 0.2, 'key_passes': 0.15, 'dribbles': 0.15,
                    'aerial_duels': 0.1, 'offsides': -0.1}
        }
    
    def calculate_xg_metrics(self, shots_data: pd.DataFrame) -> Dict:
        """
        Calculate Expected Goals (xG) metrics
        This is a simplified version - real xG models use machine learning with shot location, 
        defender positions, etc.
        """
        if shots_data.empty:
            return {}
        
        # Simplified xG calculation based on shot position and type
        def simple_xg(row):
            base_xg = 0.1  # Base probability
            
            # Distance factor (closer = higher xG)
            if 'distance' in row:
                distance_factor = max(0, (30 - row['distance']) / 30)
                base_xg *= (1 + distance_factor)
            
            # Shot type factor
            if 'shot_type' in row:
                if row['shot_type'] == 'penalty':
                    base_xg = 0.8
                elif row['shot_type'] == 'header':
                    base_xg *= 0.7
                elif row['shot_type'] == 'volley':
                    base_xg *= 1.2
            
            return min(base_xg, 0.9)  # Cap at 90%
        
        shots_data['xG'] = shots_data.apply(simple_xg, axis=1)
        
        return {
            'total_xG': shots_data['xG'].sum(),
            'avg_xG_per_shot': shots_data['xG'].mean(),
            'xG_per_90': (shots_data['xG'].sum() / max(1.0, shots_data['minutes_played'].sum() if 'minutes_played' in shots_data.columns else 90.0)) * 90,
            'shots_total': len(shots_data),
            'shots_on_target': len(shots_data[shots_data['on_target'] == True]) if 'on_target' in shots_data.columns else 0
        }
    
    def calculate_passing_metrics(self, passes_data: pd.DataFrame) -> Dict:
        """Calculate advanced passing metrics"""
        if passes_data.empty:
            return {}
        
        total_passes = len(passes_data)
        successful_passes = len(passes_data[passes_data['successful'] == True]) if 'successful' in passes_data.columns else 0
        
        metrics = {
            'pass_accuracy': (successful_passes / total_passes) * 100 if total_passes > 0 else 0,
            'total_passes': total_passes,
            'successful_passes': successful_passes
        }
        
        # Key passes (passes leading to shots)
        if 'key_pass' in passes_data.columns:
            metrics['key_passes'] = len(passes_data[passes_data['key_pass'] == True])
        
        # Progressive passes (passes that advance play)
        if 'progressive' in passes_data.columns:
            metrics['progressive_passes'] = len(passes_data[passes_data['progressive'] == True])
        
        # Pass length analysis
        if 'distance' in passes_data.columns:
            metrics['avg_pass_length'] = passes_data['distance'].mean()
            metrics['long_passes'] = len(passes_data[passes_data['distance'] > 30])
        
        return metrics
    
    def calculate_defensive_metrics(self, defensive_data: pd.DataFrame) -> Dict:
        """Calculate defensive performance metrics"""
        if defensive_data.empty:
            return {}
        
        return {
            'tackles_made': len(defensive_data[defensive_data['action'] == 'tackle']) if 'action' in defensive_data.columns else 0,
            'interceptions': len(defensive_data[defensive_data['action'] == 'interception']) if 'action' in defensive_data.columns else 0,
            'clearances': len(defensive_data[defensive_data['action'] == 'clearance']) if 'action' in defensive_data.columns else 0,
            'blocks': len(defensive_data[defensive_data['action'] == 'block']) if 'action' in defensive_data.columns else 0,
            'aerial_duels_won': len(defensive_data[
                (defensive_data['action'] == 'aerial_duel') & 
                (defensive_data['successful'] == True)
            ]) if all(col in defensive_data.columns for col in ['action', 'successful']) else 0
        }
    
    def calculate_player_rating(self, player_stats: Dict, position: str) -> float:
        """
        Calculate overall player rating based on position-specific weights
        Scale: 0-10
        """
        if position not in self.position_weights:
            position = 'MID'  # Default to midfielder weights
        
        weights = self.position_weights[position]
        rating = 5.0  # Base rating
        
        for stat, weight in weights.items():
            if stat in player_stats:
                # Normalize stats to 0-1 scale (this would need league averages in real implementation)
                normalized_stat = min(player_stats[stat] / 100, 1.0) if weight > 0 else max(1 - (player_stats[stat] / 100), 0)
                rating += (normalized_stat * weight * 5)
        
        return min(max(rating, 0), 10)  # Ensure rating is between 0-10
    
    def calculate_expected_assists(self, passes_data: pd.DataFrame, shots_data: pd.DataFrame = None) -> Dict:
        """
        Calculate Expected Assists (xA) - simplified model
        In reality, this would consider shot quality from the receiving player
        """
        if passes_data.empty:
            return {}
        
        def calculate_xA_value(row):
            base_xa = 0.02  # Base xA value for a key pass
            
            if 'key_pass' in row and row['key_pass']:
                # Increase xA based on pass location/type (simplified)
                if 'distance' in row:
                    # Shorter key passes in final third = higher xA
                    if row['distance'] < 20:
                        base_xa = 0.08
                    elif row['distance'] < 30:
                        base_xa = 0.05
                
                return base_xa
            return 0
        
        passes_data['xA'] = passes_data.apply(calculate_xA_value, axis=1)
        
        return {
            'total_xA': passes_data['xA'].sum(),
            'xA_per_90': (passes_data['xA'].sum() / passes_data.shape[0]) * 90 if not passes_data.empty else 0,
            'key_passes_xA': passes_data[passes_data['xA'] > 0]['xA'].sum() if 'xA' in passes_data.columns else 0
        }
    
    def calculate_progressive_passes(self, passes_data: pd.DataFrame) -> Dict:
        """
        Calculate progressive passing metrics
        Progressive passes: passes that move the ball significantly closer to goal
        """
        if passes_data.empty:
            return {}
        
        # Simplified progressive pass detection
        def is_progressive(row):
            if 'distance' in row and 'successful' in row:
                return row['successful'] and row['distance'] >= 15
            return False
        
        passes_data['progressive'] = passes_data.apply(is_progressive, axis=1)
        
        progressive_passes = passes_data[passes_data['progressive'] == True]
        total_passes = len(passes_data)
        
        return {
            'progressive_passes': len(progressive_passes),
            'progressive_pass_percentage': (len(progressive_passes) / total_passes * 100) if total_passes > 0 else 0,
            'progressive_passes_per_90': (len(progressive_passes) / total_passes * 90) if total_passes > 0 else 0
        }
    
    def calculate_defensive_actions_per_90(self, defensive_data: pd.DataFrame, minutes_played: int = 90) -> Dict:
        """
        Calculate defensive actions normalized per 90 minutes
        """
        if defensive_data.empty or minutes_played == 0:
            return {}
        
        base_metrics = self.calculate_defensive_metrics(defensive_data)
        per_90_metrics = {}
        
        for metric, value in base_metrics.items():
            per_90_metrics[f"{metric}_per_90"] = (value / minutes_played) * 90
        
        # Additional advanced defensive metrics
        per_90_metrics.update({
            'defensive_actions_per_90': sum(base_metrics.values()) / minutes_played * 90,
            'successful_defensive_actions': len(defensive_data[
                defensive_data.get('successful', pd.Series([True] * len(defensive_data))) == True
            ]) if 'successful' in defensive_data.columns else len(defensive_data)
        })
        
        return per_90_metrics
    
    def calculate_shot_quality_metrics(self, shots_data: pd.DataFrame) -> Dict:
        """
        Calculate advanced shot quality metrics
        """
        if shots_data.empty:
            return {}
        
        def calculate_shot_quality(row):
            """Rate shot quality from 0-1"""
            quality = 0.5  # Base quality
            
            if 'distance' in row:
                # Closer shots = higher quality
                if row['distance'] <= 12:
                    quality = 0.8
                elif row['distance'] <= 18:
                    quality = 0.6
                elif row['distance'] > 25:
                    quality = 0.3
            
            if 'shot_type' in row:
                if row['shot_type'] == 'penalty':
                    quality = 0.9
                elif row['shot_type'] == 'header':
                    quality *= 0.7
                elif row['shot_type'] == 'volley':
                    quality *= 1.2
            
            return min(quality, 1.0)
        
        shots_data['shot_quality'] = shots_data.apply(calculate_shot_quality, axis=1)
        
        return {
            'avg_shot_quality': shots_data['shot_quality'].mean(),
            'high_quality_shots': len(shots_data[shots_data['shot_quality'] >= 0.7]),
            'shot_quality_score': shots_data['shot_quality'].sum(),
            'conversion_rate': (len(shots_data[shots_data.get('on_target', False) == True]) / len(shots_data) * 100) if len(shots_data) > 0 else 0
        }
    
    def calculate_possession_metrics(self, actions_data: Dict) -> Dict:
        """
        Calculate possession-based metrics from various action types
        """
        metrics = {}
        
        # Ball retention
        if 'passes' in actions_data:
            passes = actions_data['passes']
            total_passes = len(passes)
            successful_passes = len(passes[passes.get('successful', True) == True]) if 'successful' in passes.columns else total_passes
            
            metrics['ball_retention'] = (successful_passes / total_passes * 100) if total_passes > 0 else 0
        
        # Dribble success rate (if dribble data available)
        if 'dribbles' in actions_data:
            dribbles = actions_data['dribbles']
            if not dribbles.empty:
                successful_dribbles = len(dribbles[dribbles.get('successful', True) == True])
                metrics['dribble_success_rate'] = (successful_dribbles / len(dribbles) * 100) if len(dribbles) > 0 else 0
        
        return metrics
    
    def calculate_player_percentiles(self, player_stats: Dict, league_averages: Dict = None) -> Dict:
        """
        Calculate player percentiles compared to league averages
        For now, uses dummy league averages - in real implementation would use actual data
        """
        # Dummy league averages for demonstration
        default_averages = {
            'goals': 5,
            'assists': 3,
            'pass_accuracy': 82.0,
            'tackles_made': 25,
            'interceptions': 20,
            'total_xG': 4.5,
            'total_xA': 2.8
        }
        
        if league_averages is None:
            league_averages = default_averages
        
        percentiles = {}
        for stat, value in player_stats.items():
            if stat in league_averages:
                # Simple percentile calculation (would use scipy.stats.percentileofscore with real data)
                league_avg = league_averages[stat]
                if value > league_avg:
                    percentile = min(50 + ((value - league_avg) / league_avg * 30), 99)
                else:
                    percentile = max(50 - ((league_avg - value) / league_avg * 40), 1)
                
                percentiles[f"{stat}_percentile"] = percentile
        
        return percentiles
    
    def create_player_profile(self, player_data: Dict) -> Dict:
        """Create comprehensive player profile with all metrics"""
        profile = {
            'basic_info': {
                'name': player_data.get('name', ''),
                'age': player_data.get('age', 0),
                'position': player_data.get('position', ''),
                'nationality': player_data.get('nationality', ''),
                'club': player_data.get('club', '')
            },
            'performance_metrics': {},
            'ratings': {},
            'percentiles': {}
        }
        
        # Calculate various metrics based on available data
        if 'shots' in player_data:
            profile['performance_metrics']['xg_metrics'] = self.calculate_xg_metrics(player_data['shots'])
            profile['performance_metrics']['shot_quality_metrics'] = self.calculate_shot_quality_metrics(player_data['shots'])
        
        if 'passes' in player_data:
            profile['performance_metrics']['passing_metrics'] = self.calculate_passing_metrics(player_data['passes'])
            profile['performance_metrics']['progressive_passing'] = self.calculate_progressive_passes(player_data['passes'])
            
            # Calculate xA if shots data is also available
            shots_data = player_data.get('shots', pd.DataFrame())
            profile['performance_metrics']['expected_assists'] = self.calculate_expected_assists(player_data['passes'], shots_data)
        
        if 'defensive_actions' in player_data:
            profile['performance_metrics']['defensive_metrics'] = self.calculate_defensive_metrics(player_data['defensive_actions'])
            # Calculate per-90 metrics (assuming 90 minutes played per match)
            minutes_played = player_data.get('minutes_played', 90)
            profile['performance_metrics']['defensive_per_90'] = self.calculate_defensive_actions_per_90(player_data['defensive_actions'], minutes_played)
        
        # Calculate possession metrics if multiple action types available
        if any(key in player_data for key in ['passes', 'dribbles', 'touches']):
            actions_data = {k: v for k, v in player_data.items() if k in ['passes', 'dribbles', 'touches']}
            profile['performance_metrics']['possession_metrics'] = self.calculate_possession_metrics(actions_data)
        
        # Calculate overall rating
        all_stats = {}
        for category in profile['performance_metrics'].values():
            all_stats.update(category)
        
        profile['ratings']['overall'] = self.calculate_player_rating(all_stats, profile['basic_info']['position'])
        
        # Calculate percentiles
        profile['percentiles'] = self.calculate_player_percentiles(all_stats)
        
        return profile
    
    def compare_players(self, players_data: List[Dict]) -> pd.DataFrame:
        """Compare multiple players across key metrics"""
        comparison_data = []
        
        for player_data in players_data:
            profile = self.create_player_profile(player_data)
            
            row = {
                'name': profile['basic_info']['name'],
                'age': profile['basic_info']['age'],
                'position': profile['basic_info']['position'],
                'overall_rating': profile['ratings']['overall']
            }
            
            # Add performance metrics
            for category, metrics in profile['performance_metrics'].items():
                for metric, value in metrics.items():
                    row[f"{category}_{metric}"] = value
            
            comparison_data.append(row)
        
        return pd.DataFrame(comparison_data)
    
    def calculate_recruitment_score(self, player_profile: Dict, requirements: Dict) -> float:
        """
        Calculate recruitment score based on specific requirements
        """
        score = 0.0
        max_score = 0.0
        
        for requirement, target_value in requirements.items():
            max_score += target_value.get('weight', 1.0)
            
            # Find the actual value in player profile
            actual_value = None
            for category in player_profile.get('performance_metrics', {}).values():
                if requirement in category:
                    actual_value = category[requirement]
                    break
            
            if actual_value is not None:
                # Calculate score based on how close to target
                target = target_value.get('target', 0)
                tolerance = target_value.get('tolerance', target * 0.1)
                
                if abs(actual_value - target) <= tolerance:
                    score += target_value.get('weight', 1.0)
                else:
                    # Partial score based on distance from target
                    distance = abs(actual_value - target)
                    partial_score = max(0, 1 - (distance / (target + tolerance)))
                    score += partial_score * target_value.get('weight', 1.0)
        
        return (score / max_score) * 100 if max_score > 0 else 0

    def create_performance_visualization(self, player_data: Dict, save_path: Optional[str] = None):
        """Create radar chart for player performance visualization"""
        profile = self.create_player_profile(player_data)
        
        # Extract key metrics for radar chart
        metrics = []
        values = []
        
        # Get performance metrics and normalize to 0-100 scale
        all_metrics = {}
        for category in profile['performance_metrics'].values():
            all_metrics.update(category)
        
        # Select key metrics for visualization (adjust based on available data)
        key_metrics = ['pass_accuracy', 'total_xG', 'tackles_made', 'key_passes', 'interceptions']
        
        for metric in key_metrics:
            if metric in all_metrics:
                metrics.append(metric.replace('_', ' ').title())
                # Normalize value (this would use league averages in real implementation)
                normalized_value = min(all_metrics[metric] / 10, 10) * 10  # Simple normalization
                values.append(normalized_value)
        
        if metrics and values:
            # Create radar chart
            angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
            values += values[:1]  # Complete the circle
            angles += angles[:1]
            
            fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))
            ax.plot(angles, values, 'o-', linewidth=2, label=profile['basic_info']['name'])
            ax.fill(angles, values, alpha=0.25)
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(metrics)
            ax.set_ylim(0, 10)
            ax.set_title(f"{profile['basic_info']['name']} - Performance Profile", size=16, y=1.08)
            ax.legend(loc='upper right', bbox_to_anchor=(1.2, 1.0))
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
            
            return fig
        
        return None

# Example usage
if __name__ == "__main__":
    analyzer = PlayerPerformanceAnalyzer()
    
    # Example player data structure
    sample_player = {
        'name': 'Sample Player',
        'age': 25,
        'position': 'MID',
        'nationality': 'England',
        'club': 'Sample FC',
        'shots': pd.DataFrame({
            'distance': [15, 20, 25, 12],
            'on_target': [True, False, True, True],
            'shot_type': ['normal', 'header', 'normal', 'volley'],
            'minutes_played': [90, 90, 90, 90]
        }),
        'passes': pd.DataFrame({
            'successful': [True] * 45 + [False] * 5,
            'distance': [10, 15, 20, 25, 30] * 10,
            'key_pass': [False] * 47 + [True] * 3
        })
    }
    
    # Create player profile
    profile = analyzer.create_player_profile(sample_player)
    print("Player Profile Created:")
    print(f"Overall Rating: {profile['ratings']['overall']:.1f}/10")
    
    # Create visualization
    fig = analyzer.create_performance_visualization(sample_player)
    if fig:
        plt.show()
