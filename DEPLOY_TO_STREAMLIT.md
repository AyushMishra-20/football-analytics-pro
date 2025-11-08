# 🚀 Quick Deploy to Streamlit Cloud

**Fastest way to get your app live!**

## ⚡ 5-Minute Setup

### Step 1: Initialize Git (if needed)

```bash
cd football-recruitment-analytics
git init
git add .
git commit -m "Initial commit - Football Analytics Pro"
```

### Step 2: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `football-analytics-pro` (or your choice)
3. Make it **Public** (required for free Streamlit Cloud)
4. Click "Create repository"

### Step 3: Push to GitHub

```bash
git remote add origin https://github.com/YOUR_USERNAME/football-analytics-pro.git
git branch -M main
git push -u origin main
```

**Replace `YOUR_USERNAME` with your GitHub username!**

### Step 4: Deploy on Streamlit Cloud

1. **Go to:** https://share.streamlit.io
2. **Sign in** with GitHub
3. **Click:** "New app"
4. **Select:**
   - Repository: `football-analytics-pro`
   - Branch: `main`
   - Main file: `dashboard/enhanced_app.py`
5. **Click:** "Deploy"

### Step 5: Add API Keys (Optional)

1. **Click:** "⋮" (three dots) → "Settings"
2. **Click:** "Secrets" tab
3. **Add:**
   ```toml
   FOOTBALL_DATA_API_KEY = "your_key_here"
   RAPID_API_KEY = "your_key_here"
   ```
4. **Click:** "Save"

**App restarts automatically!**

## 🎉 Done!

Your app is live at: `https://YOUR_APP_NAME.streamlit.app`

## 🔑 Get API Keys (Free)

- **Football-Data.org:** https://www.football-data.org/client/register
- **RapidAPI:** https://rapidapi.com (optional)

## 📋 What You Need

- ✅ GitHub account (free)
- ✅ Streamlit Cloud account (free)
- ✅ API keys (optional - app works in demo mode)

## 🆘 Troubleshooting

**App won't deploy?**
- Check that `dashboard/enhanced_app.py` exists
- Verify `requirements.txt` is in root
- Check deployment logs

**API keys not working?**
- Verify secrets are saved correctly
- Restart app after adding secrets
- App works without keys (demo mode)

## 📚 More Help

- Full guide: `STREAMLIT_CLOUD.md`
- Checklist: `STREAMLIT_DEPLOY_CHECKLIST.md`
- Deployment docs: `DEPLOYMENT.md`

---

**Ready? Follow the steps above and you'll be live in 5 minutes! 🚀**
