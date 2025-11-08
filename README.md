# ⚽ Football Player Recruitment & Tactical Analysis

A comprehensive Python-based data analytics application for football player recruitment and tactical analysis. Built for fans, scouts, coaches, and anyone interested in football analytics.

## 🚀 Features

- **Player Database & Profiles**: Comprehensive player information and statistics
- **Performance Tracking**: Advanced metrics including xG, pass completion, defensive actions
- **Player Comparison**: Side-by-side analysis of multiple players
- **Interactive Dashboard**: Web-based interface built with Streamlit
- **Recruitment Scoring**: Algorithmic player rating system based on custom criteria
- **Data Visualization**: Radar charts, performance graphs, and statistical comparisons

## 🛠️ Technologies Used

- **Python 3.8+**
- **Streamlit** - Interactive web dashboard
- **Pandas & NumPy** - Data manipulation and analysis
- **Plotly** - Interactive visualizations
- **Matplotlib & Seaborn** - Statistical plotting
- **Scikit-learn** - Machine learning algorithms
- **Requests** - API data collection

## 📦 Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd football-recruitment-analytics
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# On Windows
venv\\Scripts\\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
cp .env.example .env
# Edit .env file with your API keys
```

## 🏃‍♂️ Quick Start

### Run the Dashboard
```bash
streamlit run dashboard/app.py
```

The application will open in your default web browser at `http://localhost:8501`

### Run Data Collection Script
```bash
python src/data_collector.py
```

### Run Performance Analysis
```bash
python src/performance_analyzer.py
```

## 📊 Usage Guide

### 1. Dashboard Navigation
- **Dashboard**: Overview of available data and quick statistics
- **Player Analysis**: Detailed analysis of individual players
- **Player Comparison**: Side-by-side comparison of multiple players
- **Data Collection**: Configure and collect data from football APIs
- **Recruitment Scoring**: Define criteria and score players for recruitment

### 2. Data Sources

#### Football-Data.org (Free Tier)
- Team information and match results
- League standings and fixtures
- Limited to 10 API calls per minute

#### Premium Data Sources
- Player-level statistics require paid API access
- Alternative sources: FBref, Understat, RapidAPI

### 3. Player Analysis Features

#### Performance Metrics
- **Expected Goals (xG)**: Shot quality analysis
- **Passing Analysis**: Accuracy, key passes, progressive passes
- **Defensive Actions**: Tackles, interceptions, clearances
- **Position-Specific Ratings**: Customized by player role

#### Visualization
- Radar charts for performance profiles
- Time-series analysis of player development
- Comparative visualizations

## 🗂️ Project Structure

```
football-recruitment-analytics/
├── dashboard/
│   └── app.py                 # Streamlit web application
├── src/
│   ├── data_collector.py      # API data collection
│   └── performance_analyzer.py # Analytics engine
├── notebooks/
│   └── exploratory_analysis.ipynb  # Jupyter notebooks
├── data/
│   ├── raw/                   # Raw data files
│   └── processed/             # Cleaned data
├── tests/
│   └── test_*.py             # Unit tests
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## 🔧 Configuration

### API Keys Setup
1. Get free API key from [Football-Data.org](https://www.football-data.org/)
2. (Optional) Get RapidAPI key for additional data sources
3. Add keys to `.env` file:

```env
FOOTBALL_DATA_API_KEY=your_key_here
RAPID_API_KEY=your_key_here
```

### Data Collection
The application supports multiple data sources:

1. **Football-Data.org**: Teams, matches, competitions
2. **Web Scraping**: FBref for detailed player statistics
3. **Manual Upload**: CSV files with custom data

## 📈 Advanced Analytics

### Expected Goals (xG)
Simplified xG model based on:
- Shot distance from goal
- Shot type (header, volley, penalty)
- Shot angle and difficulty

### Player Rating System
Position-specific weighted scoring:
- **Forwards**: Goals, shots on target, key passes
- **Midfielders**: Pass accuracy, key passes, tackles
- **Defenders**: Tackles, interceptions, clearances, clean sheets

### Recruitment Algorithm
Multi-factor scoring system considering:
- Performance metrics vs. league averages
- Age and potential development
- Position-specific requirements
- Custom criteria weighting

## 🧪 Sample Data

The application includes sample data for demonstration:
- Kevin De Bruyne (Midfielder)
- Virgil van Dijk (Defender)
- Erling Haaland (Forward)

## 🚀 Future Enhancements

### Planned Features
- [ ] Real-time match data integration
- [ ] Machine learning player valuation
- [ ] Team formation analysis
- [ ] Injury risk prediction
- [ ] Market value estimation
- [ ] Mobile app version

### Advanced Analytics
- [ ] Heat maps and position tracking
- [ ] Pass network analysis
- [ ] Set piece analysis
- [ ] Player similarity matching
- [ ] Performance trend prediction

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This application is for educational and analysis purposes. Player data and statistics are sourced from public APIs and may not reflect real-time accuracy. For professional scouting and recruitment decisions, please use certified data providers and combine with professional assessment.

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation in `/docs`

## 🙏 Acknowledgments

- Football-Data.org for providing free football data
- The Python data science community
- Streamlit for the excellent web framework
- All contributors and testers

---

**Built with ❤️ for football analytics enthusiasts**
