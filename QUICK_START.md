# ⚡ Quick Start Deployment

## 🐳 Docker (Fastest)

### 1. Build and Run

```bash
# Set your API keys
export FOOTBALL_DATA_API_KEY="your_key_here"
export RAPID_API_KEY="your_key_here"

# Build and run with Docker Compose
docker-compose up -d

# Or use the deployment script
chmod +x deploy.sh
./deploy.sh
```

### 2. Access

Open http://localhost:8501 in your browser

## ☁️ Streamlit Cloud (Easiest)

1. Push code to GitHub
2. Go to https://share.streamlit.io
3. Connect your repository
4. Set main file: `dashboard/enhanced_app.py`
5. Add secrets:
   - `FOOTBALL_DATA_API_KEY`
   - `RAPID_API_KEY`
6. Deploy!

## 🚀 Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run dashboard/enhanced_app.py
```

## 📝 Environment Setup

1. Copy `.env.example` to `.env`
2. Add your API keys to `.env`
3. The app will automatically load them

## 🔗 Get API Keys

- **Football-Data.org**: https://www.football-data.org/client/register (Free)
- **RapidAPI**: https://rapidapi.com (Optional)

## 🆘 Need Help?

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed deployment options.
