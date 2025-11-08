# 🪟 Windows Deployment Guide - Streamlit Cloud

Step-by-step guide for Windows users to deploy to Streamlit Cloud.

## 📍 Where to Run Commands

**You need to run commands in this directory:**
```
C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics
```

## 🚀 Quick Start (3 Options)

### Option 1: Using PowerShell Script (Easiest) ⭐

1. **Open PowerShell in the project folder:**
   - Navigate to: `C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics`
   - Right-click in the folder → "Open in Terminal" or "Open PowerShell window here"
   - Or press `Shift + Right-click` → "Open PowerShell window here"

2. **Run the deployment script:**
   ```powershell
   .\deploy-to-streamlit.ps1
   ```

3. **Follow the instructions shown**

### Option 2: Using Command Prompt

1. **Open Command Prompt:**
   - Press `Windows + R`
   - Type: `cmd` and press Enter

2. **Navigate to project folder:**
   ```cmd
   cd C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics
   ```

3. **Run commands:**
   ```cmd
   git init
   git add .
   git commit -m "Ready for Streamlit Cloud"
   ```

### Option 3: Using Git Bash

1. **Open Git Bash** (if you have Git installed)
2. **Navigate to project:**
   ```bash
   cd /c/Users/ayush/Downloads/football-recruitment-analytics-20251022T081652Z-1-001/football-recruitment-analytics
   ```
3. **Run commands:**
   ```bash
   git init
   git add .
   git commit -m "Ready for Streamlit Cloud"
   ```

## 📋 Step-by-Step Instructions

### Step 1: Install Git (if not installed)

1. **Download Git:**
   - Go to: https://git-scm.com/download/win
   - Download and install Git for Windows
   - Use default settings

2. **Verify installation:**
   - Open PowerShell or Command Prompt
   - Run: `git --version`
   - You should see: `git version 2.x.x`

### Step 2: Open Terminal in Project Folder

**Method 1: File Explorer**
1. Open File Explorer
2. Navigate to: `C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics`
3. Click in the address bar and type: `powershell` or `cmd`
4. Press Enter

**Method 2: Right-click Menu**
1. Navigate to the folder in File Explorer
2. Right-click in the folder
3. Select "Open in Terminal" or "Open PowerShell window here"

**Method 3: Command Line**
1. Open PowerShell or Command Prompt
2. Run:
   ```powershell
   cd "C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics"
   ```

### Step 3: Initialize Git Repository

**In PowerShell/Command Prompt:**
```powershell
git init
git add .
git commit -m "Ready for Streamlit Cloud deployment"
```

### Step 4: Create GitHub Repository

1. **Go to GitHub:**
   - Visit: https://github.com/new
   - Sign in (or create account if needed)

2. **Create Repository:**
   - Repository name: `football-analytics-pro`
   - Description: "Football Analytics Pro - Recruitment and Tactical Analysis"
   - Make it **PUBLIC** (required for free Streamlit Cloud)
   - **Don't** initialize with README (you already have files)
   - Click "Create repository"

### Step 5: Push to GitHub

**In your terminal (replace YOUR_USERNAME with your GitHub username):**
```powershell
git remote add origin https://github.com/YOUR_USERNAME/football-analytics-pro.git
git branch -M main
git push -u origin main
```

**Note:** You'll be prompted for GitHub username and password/token.

### Step 6: Deploy on Streamlit Cloud

1. **Go to Streamlit Cloud:**
   - Visit: https://share.streamlit.io
   - Sign in with GitHub

2. **Create New App:**
   - Click "New app"
   - Select your GitHub account
   - Repository: `football-analytics-pro`
   - Branch: `main`
   - Main file path: `dashboard/enhanced_app.py`
   - Click "Deploy"

3. **Wait for deployment** (takes ~30 seconds)

### Step 7: Add API Keys (Optional)

1. **Open App Settings:**
   - Click on your deployed app
   - Click "⋮" (three dots) → "Settings"

2. **Add Secrets:**
   - Click "Secrets" tab
   - Add:
     ```toml
     FOOTBALL_DATA_API_KEY = "your_key_here"
     RAPID_API_KEY = "your_key_here"
     ```
   - Click "Save"
   - App restarts automatically

## 🔍 Verify Your Location

**To check if you're in the right folder, run:**
```powershell
pwd
# or
Get-Location
```

**You should see:**
```
C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics
```

**To list files in current directory:**
```powershell
ls
# or
dir
```

**You should see:**
- dashboard/
- src/
- requirements.txt
- README.md
- etc.

## 🆘 Troubleshooting

### "git is not recognized"

**Solution:**
1. Install Git from: https://git-scm.com/download/win
2. Restart your terminal
3. Verify: `git --version`

### "Cannot find the file specified"

**Solution:**
- Make sure you're in the correct directory
- Check the path: `pwd` or `Get-Location`
- Navigate to the folder first: `cd "C:\Users\ayush\Downloads\..."`

### "Permission denied" or "Access denied"

**Solution:**
- Run PowerShell as Administrator
- Or check file permissions
- Make sure the folder is not read-only

### "Repository not found" when pushing

**Solution:**
- Make sure you created the GitHub repository first
- Check the repository name matches
- Verify your GitHub username is correct
- Make sure repository is public

## ✅ Quick Command Reference

```powershell
# Navigate to project
cd "C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics"

# Initialize Git
git init

# Add all files
git add .

# Commit
git commit -m "Ready for Streamlit Cloud"

# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/football-analytics-pro.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## 🎯 Visual Guide

1. **Open File Explorer**
2. **Navigate to:** `C:\Users\ayush\Downloads\football-recruitment-analytics-20251022T081652Z-1-001\football-recruitment-analytics`
3. **In the address bar, type:** `powershell` and press Enter
4. **You'll see a PowerShell window open in that folder**
5. **Run the commands from there**

## 📞 Need Help?

- Check: `DEPLOY_TO_STREAMLIT.md` for quick guide
- Check: `STREAMLIT_CLOUD.md` for detailed guide
- Run: `.\deploy-to-streamlit.ps1` for automated script

---

**You're all set! Follow the steps above and your app will be live on Streamlit Cloud! 🚀**
