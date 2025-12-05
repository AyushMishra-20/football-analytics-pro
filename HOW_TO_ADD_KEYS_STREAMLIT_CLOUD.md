# 🔐 How to Add API Keys to Streamlit Cloud

## ⚠️ Important: Two Different Settings

### 1. Streamlit's Settings (What you see in the image)
- **Location:** Hamburger menu (☰) → Settings
- **Purpose:** Appearance, theme, wide mode
- **Cannot add API keys here**

### 2. Streamlit Cloud Secrets (What you need)
- **Location:** Streamlit Cloud website (not in the app)
- **Purpose:** Add API keys securely
- **This is where you add your keys**

## 🚀 Step-by-Step: Add Keys to Streamlit Cloud

### Method 1: Via Streamlit Cloud Website (Recommended)

1. **Go to Streamlit Cloud Dashboard:**
   - Visit: **https://share.streamlit.io**
   - Sign in with GitHub

2. **Find Your App:**
   - Look for: `football-analytics-pro`
   - Click on it

3. **Open App Settings:**
   - Click **"⋮"** (three dots menu) in the top right
   - Select **"Settings"**

4. **Go to Secrets Tab:**
   - Click **"Secrets"** tab (not "General" or "Advanced")

5. **Add Your Keys:**
   - Click in the text area
   - Paste this exactly:

```toml
SPORTMONKS_API_KEY = "d7s83T8YvBGXwTKt9xdskrw3ISDpDl63rSYbIwqEii1g6rslKEL48OOacVKH"
FOOTBALL_DATA_API_KEY = "d5b864fa73cd4dfca9a126cc279856a8"
RAPID_API_KEY = ""
```

6. **Save:**
   - Click **"Save"** button
   - App will automatically restart (~30 seconds)

7. **Verify:**
   - Refresh your app (F5)
   - Should now show "✅ OK" for APIs

### Method 2: Via App's Settings Page (For Localhost Only)

**Note:** This only works for localhost. For Streamlit Cloud, you MUST use Method 1.

1. **In the app sidebar:**
   - Click **"⚙️ Settings"** page

2. **Add API Keys:**
   - Paste keys in the input fields
   - Click **"💾 Save to .env"**

3. **Restart app:**
   - Press **"R"** to rerun
   - Or restart Streamlit

## 📸 Visual Guide

### Where to Find Streamlit Cloud Settings:

```
Streamlit Cloud Website
  └── Your Apps
      └── football-analytics-pro
          └── ⋮ (three dots)
              └── Settings
                  └── Secrets tab ← ADD KEYS HERE
```

### What the Secrets Page Looks Like:

```
┌─────────────────────────────────────┐
│ Secrets                             │
├─────────────────────────────────────┤
│                                     │
│ SPORTMONKS_API_KEY = "your_key"    │
│ FOOTBALL_DATA_API_KEY = "your_key" │
│                                     │
│ [Save]                              │
└─────────────────────────────────────┘
```

## ✅ Verification

After adding secrets, check:

1. **API Status Panel** (in your app):
   - Should show "✅ OK" for Sportmonks
   - Should show "✅ OK" for Football-Data.org

2. **Dashboard:**
   - Active Competitions: > 0
   - Teams Available: > 0
   - API Status: "✅ Connected"

3. **No more errors:**
   - No "Key missing" warnings
   - No "403 Forbidden" errors
   - Real data displayed

## 🆘 Common Issues

### "I don't see Secrets tab"
- Make sure you're on **Streamlit Cloud website** (share.streamlit.io)
- Not in the app itself
- You need to be the app owner

### "Keys not working after saving"
- Wait 30 seconds for app restart
- Press "R" in app to rerun
- Refresh browser (Ctrl+F5)
- Check for typos in keys

### "Still showing Key missing"
- Verify secrets are saved (go back to Secrets tab)
- Check key format (quotes around values)
- Make sure no extra spaces

## 🎯 Quick Checklist

- [ ] Went to https://share.streamlit.io
- [ ] Found my app: football-analytics-pro
- [ ] Clicked ⋮ → Settings
- [ ] Clicked "Secrets" tab
- [ ] Added SPORTMONKS_API_KEY
- [ ] Added FOOTBALL_DATA_API_KEY
- [ ] Clicked "Save"
- [ ] Waited for restart (~30 sec)
- [ ] Refreshed browser
- [ ] Verified APIs show "✅ OK"

---

**Remember: Streamlit Cloud Secrets ≠ App Settings Page**

**For Streamlit Cloud: Use share.streamlit.io → App Settings → Secrets** 🔐
