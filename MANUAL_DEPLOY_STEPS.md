# 🚀 Manual Deployment Steps (No Script Needed)

Since PowerShell scripts are disabled, use these manual commands instead.

## 📍 Step 1: Open PowerShell in Project Folder

1. **Open File Explorer**
2. **Navigate to:** `C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics`
3. **Click in address bar**, type `powershell`, press Enter

## 📋 Step 2: Run These Commands One by One

### Initialize Git Repository

```powershell
git init
```

### Add All Files

```powershell
git add .
```

### Commit Files

```powershell
git commit -m "Ready for Streamlit Cloud deployment"
```

**Note:** If you get an error about user name/email, run these first:
```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## 🌐 Step 3: Create GitHub Repository

1. **Go to:** https://github.com/new
2. **Repository name:** `football-analytics-pro`
3. **Make it PUBLIC** (required for free Streamlit Cloud)
4. **Don't** check "Initialize with README"
5. **Click:** "Create repository"

## 📤 Step 4: Push to GitHub

**Replace `YOUR_USERNAME` with your actual GitHub username:**

```powershell
git remote add origin https://github.com/YOUR_USERNAME/football-analytics-pro.git
git branch -M main
git push -u origin main
```

**You'll be prompted for:**
- GitHub username
- Password (use a Personal Access Token, not your password)

## ☁️ Step 5: Deploy on Streamlit Cloud

1. **Go to:** https://share.streamlit.io
2. **Sign in** with GitHub
3. **Click:** "New app"
4. **Select:**
   - Repository: `football-analytics-pro`
   - Branch: `main`
   - Main file: `dashboard/enhanced_app.py`
5. **Click:** "Deploy"

## 🔑 Step 6: Add API Keys (Optional)

1. **Click:** "⋮" (three dots) → "Settings"
2. **Click:** "Secrets" tab
3. **Add:**
   ```toml
   FOOTBALL_DATA_API_KEY = "your_key_here"
   RAPID_API_KEY = "your_key_here"
   ```
4. **Click:** "Save"

## ✅ Done!

Your app will be live at: `https://YOUR_APP_NAME.streamlit.app`

---

## 🆘 Troubleshooting

### "git is not recognized"
- Install Git: https://git-scm.com/download/win
- Restart PowerShell after installation

### "Please tell me who you are"
Run:
```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### "Authentication failed" when pushing
- Use a Personal Access Token instead of password
- Create token: https://github.com/settings/tokens
- Use token as password when prompted

### "Repository not found"
- Make sure you created the GitHub repository first
- Check the repository name matches exactly
- Verify it's set to Public
