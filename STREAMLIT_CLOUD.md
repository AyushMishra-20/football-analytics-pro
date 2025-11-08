# ☁️ Streamlit Cloud Deployment Guide

Complete step-by-step guide to deploy Football Analytics Pro on Streamlit Cloud.

## 📋 Prerequisites

1. **GitHub Account** - Free account works
2. **Streamlit Cloud Account** - Sign up at https://share.streamlit.io
3. **API Keys** (Optional but recommended):
   - Football-Data.org API key: https://www.football-data.org/client/register
   - RapidAPI key (optional): https://rapidapi.com

## 🚀 Step-by-Step Deployment

### Step 1: Prepare Your Code

1. **Ensure all files are committed:**
   ```bash
   git status
   git add .
   git commit -m "Ready for Streamlit Cloud deployment"
   ```

2. **Verify your project structure:**
   ```
   football-recruitment-analytics/
   ├── dashboard/
   │   └── enhanced_app.py  ← Main app file
   ├── src/
   │   ├── data_collector.py
   │   ├── performance_analyzer.py
   │   └── ml_recommendations.py
   ├── requirements.txt
   └── README.md
   ```

### Step 2: Push to GitHub

1. **Create a new repository on GitHub:**
   - Go to https://github.com/new
   - Name your repository (e.g., `football-analytics-pro`)
   - Make it Public (Streamlit Cloud free tier requires public repos)
   - Click "Create repository"

2. **Push your code:**
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/football-analytics-pro.git
   git branch -M main
   git push -u origin main
   ```

### Step 3: Deploy on Streamlit Cloud

1. **Go to Streamlit Cloud:**
   - Visit https://share.streamlit.io
   - Sign in with your GitHub account

2. **Create New App:**
   - Click "New app" button
   - Select your GitHub account
   - Choose your repository: `football-analytics-pro`
   - Select branch: `main`
   - Set main file path: `dashboard/enhanced_app.py`
   - Click "Deploy"

### Step 4: Configure Secrets (API Keys)

1. **Open App Settings:**
   - Click on your deployed app
   - Click "⋮" (three dots) → "Settings"

2. **Add Secrets:**
   - Click "Secrets" tab
   - Add the following secrets:

   ```toml
   FOOTBALL_DATA_API_KEY = "your_football_data_api_key_here"
   RAPID_API_KEY = "your_rapidapi_key_here"
   ```

   **Note:** Replace with your actual API keys.

3. **Save and Restart:**
   - Click "Save"
   - Your app will automatically restart with the new secrets

### Step 5: Access Your App

- Your app will be available at: `https://YOUR_APP_NAME.streamlit.app`
- Share this URL with others!

## 🔑 Getting API Keys

### Football-Data.org API Key (Free)

1. Visit: https://www.football-data.org/client/register
2. Fill in the registration form
3. Confirm your email
4. Log in and copy your API key
5. Add to Streamlit Cloud secrets

### RapidAPI Key (Optional)

1. Visit: https://rapidapi.com
2. Sign up for free account
3. Navigate to your account settings
4. Copy your API key
5. Add to Streamlit Cloud secrets (optional)

## ✅ Verification Checklist

- [ ] Code pushed to GitHub
- [ ] Repository is public (for free tier)
- [ ] App deployed on Streamlit Cloud
- [ ] API keys added to Secrets
- [ ] App is accessible via URL
- [ ] App loads without errors
- [ ] API connections work (if keys provided)

## 🔧 Troubleshooting

### App Won't Deploy

**Issue:** Deployment fails
**Solution:**
- Check that `dashboard/enhanced_app.py` exists
- Verify `requirements.txt` is in root directory
- Check deployment logs for errors

### API Keys Not Working

**Issue:** "API key not found" error
**Solution:**
- Verify secrets are added correctly in Streamlit Cloud
- Check secret names match exactly: `FOOTBALL_DATA_API_KEY` and `RAPID_API_KEY`
- Restart the app after adding secrets
- App works in demo mode without keys

### Import Errors

**Issue:** Module not found errors
**Solution:**
- Verify all dependencies in `requirements.txt`
- Check Python version (Streamlit Cloud uses Python 3.11)
- Ensure all imports are correct

### App Crashes on Load

**Issue:** App crashes immediately
**Solution:**
- Check deployment logs
- Verify all file paths are correct
- Test app locally first
- Check for syntax errors

## 📊 Updating Your App

1. **Make changes to your code**
2. **Commit and push to GitHub:**
   ```bash
   git add .
   git commit -m "Update app"
   git push
   ```
3. **Streamlit Cloud automatically redeploys** (takes ~30 seconds)
4. **Check deployment status** in Streamlit Cloud dashboard

## 🔒 Security Notes

1. **Never commit API keys** to GitHub
2. **Use Streamlit Secrets** for sensitive data
3. **Keep repository public** (free tier requirement)
4. **Review access permissions** regularly

## 🎨 Custom Domain (Optional)

1. Go to app Settings
2. Click "Custom domain"
3. Follow instructions to add your domain
4. Update DNS records as instructed

## 📈 Monitoring

- **View logs:** Click "Manage app" → "Logs"
- **Check usage:** View analytics in Streamlit Cloud dashboard
- **Monitor errors:** Check logs for any issues

## 🆘 Need Help?

- **Streamlit Cloud Docs:** https://docs.streamlit.io/streamlit-community-cloud
- **Streamlit Community:** https://discuss.streamlit.io
- **GitHub Issues:** Create an issue in your repository

## 🎉 Success!

Your app is now live on Streamlit Cloud! Share it with others and enjoy your deployed Football Analytics Pro application.

---

**Quick Deploy Checklist:**
1. ✅ Push code to GitHub
2. ✅ Deploy on Streamlit Cloud
3. ✅ Add API keys to Secrets
4. ✅ Share your app URL!

**Your app URL will be:** `https://YOUR_APP_NAME.streamlit.app`
