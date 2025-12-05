# 🔐 Add API Keys to Streamlit Cloud

Your app is deployed but needs API keys configured in Streamlit Cloud Secrets.

## ✅ Current Status

**Localhost:** ✅ Working perfectly
- Football-Data.org: OK - 4 competitions
- Sportmonks: OK - 4 leagues
- All APIs connected

**Streamlit Cloud:** ⚠️ Keys missing
- Football-Data.org: Key missing
- Sportmonks: Key missing
- Running in demo mode

## 🚀 Quick Fix - Add Secrets to Streamlit Cloud

### Step 1: Go to Your App Settings

1. **Open your Streamlit Cloud app:**
   - Go to: https://football-analytics-pro-wicz4uyjpi5hxdsm3cce3h.streamlit.app
   - Or visit: https://share.streamlit.io

2. **Open Settings:**
   - Click "⋮" (three dots) in the top right
   - Select "Settings"

### Step 2: Add Secrets

1. **Click "Secrets" tab**

2. **Add these secrets:**

```toml
SPORTMONKS_API_KEY = "d7s83T8YvBGXwTKt9xdskrw3ISDpDl63rSYbIwqEii1g6rslKEL48OOacVKH"
FOOTBALL_DATA_API_KEY = "d5b864fa73cd4dfca9a126cc279856a8"
RAPID_API_KEY = ""
```

3. **Click "Save"**

4. **App will automatically restart** (takes ~30 seconds)

### Step 3: Verify

1. **Refresh your browser** (F5)
2. **Check API Status Panel:**
   - Should show "✅ OK" for Sportmonks
   - Should show "✅ OK" for Football-Data.org
3. **Check Dashboard:**
   - Should show competitions count > 0
   - Should display real data

## 📋 Secrets Format

Make sure your secrets file looks exactly like this:

```toml
SPORTMONKS_API_KEY = "d7s83T8YvBGXwTKt9xdskrw3ISDpDl63rSYbIwqEii1g6rslKEL48OOacVKH"
FOOTBALL_DATA_API_KEY = "d5b864fa73cd4dfca9a126cc279856a8"
RAPID_API_KEY = ""
```

**Important:**
- No quotes around the key names
- Quotes around the key values
- No spaces around the `=` sign
- Each key on its own line

## 🎯 Expected Result

After adding secrets, you should see:
- ✅ Sportmonks: OK - 4 leagues (or more)
- ✅ Football-Data.org: OK - 4 competitions (or more)
- ✅ Active Competitions: > 0
- ✅ API Status: Connected
- ✅ Real data displayed

## 🆘 Troubleshooting

### Still showing "Key missing"?

1. **Verify secrets are saved:**
   - Go to Settings → Secrets
   - Make sure keys are there
   - Check for typos

2. **Restart app:**
   - Click "⋮" → "Reboot app"
   - Or wait for auto-restart after saving secrets

3. **Clear cache:**
   - Press "R" in the app to rerun
   - Or refresh browser (Ctrl+F5)

### Still getting 403 errors?

- Check if keys are correct (no extra spaces)
- Verify keys are active
- Check API rate limits
- App will work in demo mode as fallback

## ✅ Success Checklist

- [ ] Secrets added in Streamlit Cloud
- [ ] App restarted after saving secrets
- [ ] API Status shows "✅ OK" for Sportmonks
- [ ] API Status shows "✅ OK" for Football-Data.org
- [ ] Dashboard shows competitions > 0
- [ ] Real data is displayed

---

**Once you add the secrets, your Streamlit Cloud app will work just like localhost!** 🚀
