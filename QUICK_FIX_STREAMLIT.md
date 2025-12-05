# ⚡ Quick Fix: Add API Keys to Streamlit Cloud

## 🎯 Problem
Your Streamlit Cloud app shows "Key missing" for APIs, but localhost works perfectly.

## ✅ Solution (2 minutes)

### Step 1: Open Streamlit Cloud
Go to: **https://share.streamlit.io**

### Step 2: Open Your App Settings
1. Find your app: `football-analytics-pro`
2. Click **"⋮"** (three dots) → **"Settings"**

### Step 3: Add Secrets
1. Click **"Secrets"** tab
2. Paste this exactly:

```toml
SPORTMONKS_API_KEY = "d7s83T8YvBGXwTKt9xdskrw3ISDpDl63rSYbIwqEii1g6rslKEL48OOacVKH"
FOOTBALL_DATA_API_KEY = "d5b864fa73cd4dfca9a126cc279856a8"
```

3. Click **"Save"**

### Step 4: Wait & Refresh
- App restarts automatically (~30 seconds)
- Refresh your browser (F5)
- Should now show "✅ OK" for both APIs!

## 🎉 Expected Result

After adding secrets:
- ✅ Sportmonks: OK - 4 leagues
- ✅ Football-Data.org: OK - 4 competitions  
- ✅ Active Competitions: 4
- ✅ Real data displayed

---

**That's it! Your Streamlit Cloud app will work just like localhost.** 🚀
