import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity, euclidean_distances
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings('ignore')

class PlayerRecommendationSystem:
    """
    Machine Learning system for player recommendations and scouting analysis
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.similarity_model = None
        self.performance_predictor = None
        self.player_clusters = None
        self.is_fitted = False
        
        # Define key features for different positions
        self.position_features = {
            'FWD': ['goals', 'shots', 'shots_on_target', 'total_xG', 'key_passes', 
                   'dribble_success_rate', 'aerial_duels_won', 'conversion_rate'],
            'MID': ['pass_accuracy', 'key_passes', 'total_xA', 'progressive_passes',
                   'tackles_made', 'interceptions', 'dribble_success_rate', 'ball_retention'],
            'DEF': ['tackles_made', 'interceptions', 'clearances', 'aerial_duels_won',
                   'pass_accuracy', 'blocks', 'successful_defensive_actions'],
            'GK': ['saves', 'clean_sheets', 'goals_conceded', 'distribution']
        }
    
    def prepare_player_data(self, players_df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare and clean player data for ML models
        """
        # Handle missing values
        players_df = players_df.fillna(0)
        
        # Add derived features
        if 'goals' in players_df.columns and 'games_played' in players_df.columns:
            players_df['goals_per_game'] = players_df['goals'] / players_df['games_played'].replace(0, 1)
        
        if 'assists' in players_df.columns and 'games_played' in players_df.columns:
            players_df['assists_per_game'] = players_df['assists'] / players_df['games_played'].replace(0, 1)
        
        # Calculate goal involvement for forwards/midfielders
        if 'goals' in players_df.columns and 'assists' in players_df.columns:
            players_df['goal_involvement'] = players_df['goals'] + players_df['assists']
        
        # Add age categories
        if 'age' in players_df.columns:
            players_df['age_category'] = pd.cut(players_df['age'], 
                                              bins=[0, 21, 25, 29, 35, 50],
                                              labels=['Youth', 'Young', 'Peak', 'Experienced', 'Veteran'])
        
        return players_df
    
    def extract_features_for_position(self, players_df: pd.DataFrame, position: str) -> pd.DataFrame:
        """
        Extract relevant features for a specific position
        """
        if position not in self.position_features:
            position = 'MID'  # Default
        
        relevant_features = self.position_features[position]
        available_features = [col for col in relevant_features if col in players_df.columns]
        
        # Add common features
        common_features = ['age', 'games_played']
        available_features.extend([col for col in common_features if col in players_df.columns])
        
        return players_df[available_features + ['name', 'position'] if 'name' in players_df.columns else available_features]
    
    def fit_similarity_model(self, players_df: pd.DataFrame):
        """
        Fit the player similarity model using unsupervised learning
        """
        # Prepare data
        players_df = self.prepare_player_data(players_df)
        
        # Get numerical features only
        numerical_features = players_df.select_dtypes(include=[np.number]).columns.tolist()
        if 'player_id' in numerical_features:
            numerical_features.remove('player_id')
        
        self.feature_columns = numerical_features
        
        # Scale features
        X = self.scaler.fit_transform(players_df[numerical_features])
        
        # Store for similarity calculations
        self.similarity_model = X
        self.players_data = players_df.copy()
        
        # Perform clustering to identify player archetypes
        optimal_clusters = min(8, len(players_df) // 3)  # Dynamic cluster size
        kmeans = KMeans(n_clusters=optimal_clusters, random_state=42)
        self.player_clusters = kmeans.fit_predict(X)
        self.players_data['cluster'] = self.player_clusters
        
        # Dimensionality reduction for visualization
        if len(numerical_features) > 2:
            pca = PCA(n_components=2, random_state=42)
            self.pca_components = pca.fit_transform(X)
            self.players_data['pca_x'] = self.pca_components[:, 0]
            self.players_data['pca_y'] = self.pca_components[:, 1]
        
        self.is_fitted = True
        print(f"Similarity model fitted with {len(players_df)} players and {len(numerical_features)} features")
    
    def find_similar_players(self, target_player_name: str, n_similar: int = 5, 
                           position_filter: str = None) -> List[Dict]:
        """
        Find players similar to the target player
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted first. Call fit_similarity_model()")
        
        # Find target player
        target_idx = None
        for idx, name in enumerate(self.players_data['name']):
            if target_player_name.lower() in name.lower():
                target_idx = idx
                break
        
        if target_idx is None:
            print(f"Player '{target_player_name}' not found in database")
            return []
        
        # Get target player features
        target_features = self.similarity_model[target_idx].reshape(1, -1)
        
        # Calculate similarities
        similarities = cosine_similarity(target_features, self.similarity_model)[0]
        
        # Get similar player indices (excluding the target player)
        similar_indices = np.argsort(similarities)[::-1][1:n_similar+1]
        
        similar_players = []
        for idx in similar_indices:
            player_data = self.players_data.iloc[idx]
            
            # Apply position filter if specified
            if position_filter and player_data['position'] != position_filter:
                continue
            
            similar_players.append({
                'name': player_data['name'],
                'position': player_data['position'],
                'similarity_score': similarities[idx] * 100,
                'cluster': player_data.get('cluster', 'Unknown'),
                'age': player_data.get('age', 'Unknown'),
                'key_stats': {col: player_data.get(col, 0) for col in self.feature_columns[:5]}
            })
        
        return similar_players
    
    def recommend_players_for_team_needs(self, team_requirements: Dict, 
                                       budget_range: Tuple[float, float] = None,
                                       age_range: Tuple[int, int] = None,
                                       n_recommendations: int = 10) -> List[Dict]:
        """
        Recommend players based on specific team needs and constraints
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted first. Call fit_similarity_model()")
        
        recommendations = []
        
        # Filter players based on constraints
        filtered_players = self.players_data.copy()
        
        if age_range:
            filtered_players = filtered_players[
                (filtered_players['age'] >= age_range[0]) & 
                (filtered_players['age'] <= age_range[1])
            ]
        
        # Score players based on requirements
        for idx, player in filtered_players.iterrows():
            score = 0
            max_score = 0
            
            for requirement, target_specs in team_requirements.items():
                if requirement in player:
                    target_value = target_specs.get('target', 0)
                    weight = target_specs.get('weight', 1.0)
                    tolerance = target_specs.get('tolerance', target_value * 0.2)
                    
                    actual_value = player[requirement]
                    
                    # Calculate score based on how close to target
                    if abs(actual_value - target_value) <= tolerance:
                        score += weight
                    else:
                        # Partial score based on distance from target
                        distance = abs(actual_value - target_value)
                        partial_score = max(0, 1 - (distance / (target_value + tolerance)))
                        score += partial_score * weight
                    
                    max_score += weight
            
            # Normalize score to percentage
            final_score = (score / max_score * 100) if max_score > 0 else 0
            
            if final_score > 30:  # Minimum threshold
                recommendations.append({
                    'name': player['name'],
                    'position': player['position'],
                    'age': player['age'],
                    'fit_score': final_score,
                    'cluster': player.get('cluster', 'Unknown'),
                    'key_stats': {col: player.get(col, 0) for col in self.feature_columns[:5]}
                })
        
        # Sort by fit score and return top recommendations
        recommendations.sort(key=lambda x: x['fit_score'], reverse=True)
        return recommendations[:n_recommendations]
    
    def predict_player_potential(self, player_data: Dict) -> Dict:
        """
        Predict player potential and future performance using ML
        This is a simplified version - real implementation would use historical data
        """
        if not self.is_fitted:
            return {'error': 'Model not fitted'}
        
        # Create feature vector for the player
        feature_vector = []
        for col in self.feature_columns:
            feature_vector.append(player_data.get(col, 0))
        
        # Scale the features
        scaled_features = self.scaler.transform([feature_vector])
        
        # Simple potential calculation based on age and current performance
        age = player_data.get('age', 25)
        
        # Peak age curves for different positions
        peak_ages = {'FWD': 27, 'MID': 29, 'DEF': 30, 'GK': 32}
        position = player_data.get('position', 'MID')
        peak_age = peak_ages.get(position, 28)
        
        # Calculate potential multiplier based on age
        if age <= peak_age:
            potential_multiplier = 1 + ((peak_age - age) * 0.02)  # 2% improvement per year to peak
        else:
            potential_multiplier = 1 - ((age - peak_age) * 0.01)  # 1% decline per year after peak
        
        potential_multiplier = max(0.8, min(1.3, potential_multiplier))  # Cap between 80% and 130%
        
        # Calculate predicted metrics
        current_rating = sum(feature_vector[:3]) / 3 if len(feature_vector) >= 3 else 5
        predicted_rating = current_rating * potential_multiplier
        
        return {
            'current_rating': current_rating,
            'predicted_peak_rating': predicted_rating,
            'potential_multiplier': potential_multiplier,
            'years_to_peak': max(0, peak_age - age),
            'improvement_potential': (predicted_rating - current_rating) / current_rating * 100 if current_rating > 0 else 0
        }
    
    def analyze_player_archetype(self, player_name: str) -> Dict:
        """
        Analyze what type of player archetype the player represents
        """
        if not self.is_fitted:
            return {'error': 'Model not fitted'}
        
        # Find player
        player_data = None
        for idx, name in enumerate(self.players_data['name']):
            if player_name.lower() in name.lower():
                player_data = self.players_data.iloc[idx]
                break
        
        if player_data is None:
            return {'error': f'Player {player_name} not found'}
        
        cluster = player_data.get('cluster', 'Unknown')
        
        # Analyze cluster characteristics
        cluster_players = self.players_data[self.players_data['cluster'] == cluster]
        cluster_stats = cluster_players[self.feature_columns].mean()
        
        # Determine archetype based on top stats
        top_stats = cluster_stats.nlargest(3)
        
        # Simple archetype naming based on position and top stats
        position = player_data['position']
        archetype_name = f"{position} - "
        
        if position == 'FWD':
            if 'total_xG' in top_stats.index:
                archetype_name += "Clinical Finisher"
            elif 'key_passes' in top_stats.index:
                archetype_name += "Creative Forward"
            else:
                archetype_name += "All-around Striker"
        elif position == 'MID':
            if 'pass_accuracy' in top_stats.index:
                archetype_name += "Deep Playmaker"
            elif 'tackles_made' in top_stats.index:
                archetype_name += "Box-to-box"
            else:
                archetype_name += "Creative Midfielder"
        elif position == 'DEF':
            if 'aerial_duels_won' in top_stats.index:
                archetype_name += "Aerial Defender"
            elif 'pass_accuracy' in top_stats.index:
                archetype_name += "Ball-playing Defender"
            else:
                archetype_name += "Traditional Defender"
        
        return {
            'player_name': player_data['name'],
            'archetype': archetype_name,
            'cluster_id': cluster,
            'cluster_size': len(cluster_players),
            'top_strengths': top_stats.to_dict(),
            'similar_players_count': len(cluster_players) - 1
        }
    
    def generate_scouting_report(self, player_name: str) -> Dict:
        """
        Generate a comprehensive scouting report for a player
        """
        report = {
            'player_name': player_name,
            'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d')
        }
        
        # Get similar players
        similar_players = self.find_similar_players(player_name, n_similar=3)
        report['similar_players'] = similar_players
        
        # Get archetype analysis
        archetype = self.analyze_player_archetype(player_name)
        report['archetype'] = archetype
        
        # Get potential prediction
        player_data = None
        for idx, name in enumerate(self.players_data['name']):
            if player_name.lower() in name.lower():
                player_data = self.players_data.iloc[idx].to_dict()
                break
        
        if player_data:
            potential = self.predict_player_potential(player_data)
            report['potential_analysis'] = potential
            report['current_stats'] = {col: player_data.get(col, 0) for col in self.feature_columns}
        
        return report

# Example usage and testing
if __name__ == "__main__":
    # Create sample player data for testing
    sample_data = pd.DataFrame([
        {'name': 'Player A', 'position': 'FWD', 'age': 24, 'goals': 20, 'assists': 5, 'shots': 80, 'pass_accuracy': 75},
        {'name': 'Player B', 'position': 'FWD', 'age': 26, 'goals': 18, 'assists': 7, 'shots': 75, 'pass_accuracy': 78},
        {'name': 'Player C', 'position': 'MID', 'age': 28, 'goals': 8, 'assists': 15, 'shots': 45, 'pass_accuracy': 88},
        {'name': 'Player D', 'position': 'MID', 'age': 25, 'goals': 6, 'assists': 12, 'shots': 35, 'pass_accuracy': 85},
        {'name': 'Player E', 'position': 'DEF', 'age': 29, 'goals': 2, 'assists': 1, 'shots': 10, 'pass_accuracy': 90},
    ])
    
    # Initialize and test the system
    ml_system = PlayerRecommendationSystem()
    ml_system.fit_similarity_model(sample_data)
    
    print("Testing similarity search...")
    similar = ml_system.find_similar_players("Player A", n_similar=2)
    print(f"Players similar to Player A: {[p['name'] for p in similar]}")
    
    print("\nTesting scouting report...")
    report = ml_system.generate_scouting_report("Player A")
    print(f"Scouting report generated for: {report['player_name']}")
