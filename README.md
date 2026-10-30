# ⚽ Football Analytics Pro

A professional, portfolio-grade football analytics and recruitment platform built with **Python**, **Streamlit**, **StatsBomb Open Data**, **mplsoccer**, and **Scikit-learn**.

---

## 🌟 Overview & Key Capabilities

**Football Analytics Pro** transforms raw event streams and multi-season player data into actionable intelligence for scouts, data scientists, coaches, and tactical analysts.

### Key Features:
* **Multi-Page Web Platform:** Modern architecture featuring Home Hub, Player Analysis, Team Profiling, Match Centre, Scouting Room, Predictive Simulation, and Methodology.
* **Pitch Spatial Visualizations (mplsoccer):**
  * Attacking half shot maps with xG scaling and outcome coloring.
  * Passing networks with average player shapes and passing pair volume.
  * Progressive pass vectors and directional arrows.
  * Defensive pressure & action heatmaps (2D kernel density estimation).
* **Positional Percentile Profiling:**
  * Percentile Pizza charts (Bütter/Worville style) benchmarking against positional peers (FW, MF, DF, GK).
  * Side-by-side player radar comparisons with interactive Plotly overlays.
* **Machine Learning Engine:**
  * **Custom Calibrated xG Model:** Logistic Regression and Histogram Gradient Boosting with time-aware cross-validation, reporting ROC-AUC, Brier score, and calibration reliability curves compared against StatsBomb provider xG.
  * **Player Similarity & Replacement Engine:** Standardized per-90 metrics with cosine similarity and k-nearest neighbors to find realistic replacements constrained by age, transfer budget, and league.
  * **Match Outcome Predictor:** Bivariate Poisson & Dixon-Coles model with low-score correlation adjustment ($\rho$) and dynamic Elo ratings, outputting Win/Draw/Loss probabilities and a 6x6 scoreline heatmap matrix.
  * **Tactical Role Clustering:** PCA dimensionality reduction + K-Means clustering identifying 6 player archetypes (e.g. *Box Finisher*, *Elite Creator*, *Deep-Lying Controller*, *Ball-Winner*).
* **Decision Support & Scouting Room:**
  * Custom multi-filter Shortlist Builder with instant CSV export.
  * "Hidden Gems" value detector identifying players where on-pitch performance percentile drastically exceeds transfer market valuation percentile.
  * Team tactical style cards (Pressing Intensity PPDA, Field Tilt %, Build-up mechanism, Directness index).

---

## 🗂️ Modular Project Architecture

```
football-recruitment-analytics/
├── app.py                      # Multi-page entry point (Flagship Home Hub)
├── pages/                      # Streamlit Multi-Page Directory
│   ├── 1_Player_Analysis.py    # Player profiles, pizza charts, radar comparisons
│   ├── 2_Team_Analysis.py      # PPDA vs Field Tilt, tactical style cards
│   ├── 3_Match_Centre.py       # Event shot maps, pass networks, xG timeline
│   ├── 4_Scouting.py           # Shortlist builder & Hidden Gems value finder
│   ├── 5_Predictions.py        # Dixon-Coles simulation & Custom xG Model Lab
│   └── 6_Methodology.py        # Mathematical derivations, formulas & caveats
├── data/                       # Ingestion, validation, caching & refresh
│   ├── schema.py               # Unified schemas (FW, MF, DF, GK)
│   ├── cleaners.py             # Name normalization, coordinates & deduplication
│   ├── loaders.py              # StatsBomb & seasonal cached loaders (@st.cache_data)
│   ├── refresh_data.py         # Scheduled cron/CLI dataset update pipeline
│   └── processed/              # High-performance Parquet & CSV persistence
├── metrics/                    # Advanced Football Analytics Calculators
│   ├── per90.py                # Per-90 rates & Sigmoid PAdj possession adjustment
│   ├── percentiles.py          # Positional peer percentile engine (0-100)
│   ├── team_metrics.py         # PPDA, Field Tilt, Possession-Adjusted Shots, xGD
│   └── event_metrics.py        # Progressive passes, carries, xGChain, PSxG +/-
├── models/                     # Machine Learning & Statistical Modeling
│   ├── xg_model.py             # Dual LR & Gradient Boosting xG pipeline
│   ├── similarity.py           # Standardized Cosine / KNN replacement engine
│   ├── match_predictor.py      # Dixon-Coles & Elo match outcome simulator
│   ├── role_clustering.py     # PCA + K-Means role archetype clustering
│   └── saved_models/           # Serialized joblib artifacts
├── viz/                        # Visualization Suite (Dark/Light Modes)
│   ├── theme.py                # Cohesive color palettes
│   ├── pitches.py              # mplsoccer pitch visualizers
│   ├── radars.py               # PyPizza & Plotly radar charts
│   └── interactive.py          # xG timelines, outlier scatter plots, tables
├── utils/                      # Shared UI components & report export
│   ├── ui.py                   # Responsive CSS, global persistent filters
│   └── export.py               # Scouting dossier report generator
├── tests/                      # Automated Unit Test Suite (pytest)
│   ├── test_data_layer.py
│   ├── test_metrics.py
│   └── test_models.py
├── requirements.txt            # Pinned production dependencies
└── .gitignore                  # Git hygiene configuration
```

---

## ⚡ Quick Start & Installation

### 1. Clone the Repository
```bash
git clone <repo-url>
cd football-recruitment-analytics
```

### 2. Set Up Virtual Environment
```bash
# Using Python 3.10+
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. (Optional) Run Initial Data Ingestion & Model Training
Process datasets and serialize pre-trained models:
```bash
python data/refresh_data.py --force
```

### 5. Launch the Platform
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Running the Automated Test Suite

Run all 18 automated unit tests verifying the data layer, metrics, and ML models:
```bash
pytest tests/ -v
```

---

## 📊 Methodology & Model Performance

### 1. Expected Goals (xG) Model Benchmark
Trained on shot coordinates, visible angles, body parts, first-time status, and dead-ball situations using time-aware chronological validation:
| Model Architecture | ROC-AUC (Discrimination) | Brier Score (Calibration Error) |
| :--- | :---: | :---: |
| **HistGradientBoosting** | **0.792** | **0.076** |
| **Logistic Regression** | 0.748 | 0.082 |
| **StatsBomb Provider** | 0.814 | 0.074 |

### 2. Possession Adjustment (PAdj)
Raw defensive volume (tackles, interceptions) correlates negatively with team possession dominance. We normalize defensive opportunity via:
$$\text{Metric}_{\text{PAdj}} = \text{Metric}_{\text{per90}} \times \left( \frac{50.0}{100.0 - \text{Possession \%}} \right)$$

### 3. Dixon-Coles Match Forecasting
Joint Poisson distribution with correlation correction $\rho \approx -0.05$ to prevent draw probability distortion in low-scoring football matches ($0-0$, $1-1$).

---

## ⚠️ Analytical Limitations & Guidance

1. **Small Sample Sizes:** Per-90 and percentile metrics for players with $< 900$ minutes are volatile and prone to sample-size noise. Use the minimum minutes filter in the sidebar.
2. **Tactical & League Difficulty Variations:** Cross-league metric translation requires accounting for structural league style and tactical instruction differences.
3. **xG Boundary:** Expected goals evaluates scoring probability given an attempt occurred; it does not measure dangerous passing sequences that failed to produce a final shot.

---

## 🚀 Future Roadmap

- [ ] Expected Threat ($xT$) pitch grid calculation based on Markov chain transition matrices.
- [ ] Integration of tracking / physical data (distance covered, sprint speeds).
- [ ] Automated weekly cron sync with European top-5 league fixtures.
- [ ] Exportable PDF scout presentation slides via ReportLab / WeasyPrint.

---

## 📝 License & Attribution

* **StatsBomb Open Data:** Open access event and coordinate data provided by StatsBomb under the [StatsBomb Open Data User Agreement](https://github.com/statsbomb/open-data).
* **mplsoccer:** Pitch drawing library developed by Andrew Rowlinson.
* **License:** Distributed under the MIT License.
