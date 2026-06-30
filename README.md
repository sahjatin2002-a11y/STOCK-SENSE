# StockSense — Your Personal Market Sentiment Watchlist

This is a simple website (works like an app on your phone) that checks
your watchlist of stocks every few hours and tells you if each one looks
Bullish, Bearish, or Neutral — based on:

1. Bulk/block deals (big buying or selling)
2. Corporate announcements (contract wins, results, major news)
3. Promoter shareholding trend

It pulls all data live from NSE's public website. Free, no paid data needed.

---

## STEP-BY-STEP: Get this live on your phone (no coding needed)

### Step 1 — Create a free GitHub account
Go to https://github.com and sign up (just an email + password).

### Step 2 — Create a new repository
1. Click the "+" icon top right → "New repository"
2. Name it `stocksense` (or anything you like)
3. Keep it "Public" or "Private" — both work
4. Click "Create repository"

### Step 3 — Upload these files
1. On your new repo page, click "uploading an existing file"
2. Drag and drop ALL the files from this folder:
   - app.py
   - requirements.txt
   - Procfile
   - templates/index.html (make sure the `templates` folder structure is kept —
     GitHub lets you drag the whole folder)
3. Click "Commit changes"

### Step 4 — Create a free Render account
Go to https://render.com and sign up (you can sign up using your GitHub
account directly — easiest option).

### Step 5 — Deploy your app
1. On Render dashboard, click "New +" → "Web Service"
2. Connect your GitHub account if asked, then select your `stocksense` repo
3. Render will auto-detect settings. Make sure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Choose the **Free** instance type
5. Click "Create Web Service"

Render will now build and launch your app. This takes 2-5 minutes the first
time. You'll see logs scrolling — that's normal.

### Step 6 — Open your app
Once it says "Live" at the top, Render gives you a URL like:
`https://stocksense-xxxx.onrender.com`

Open that link on your phone's browser.

### Step 7 — Add it to your phone home screen (so it feels like an app)
- **iPhone (Safari):** Open the link → tap Share icon → "Add to Home Screen"
- **Android (Chrome):** Open the link → tap the 3-dot menu → "Add to Home screen"

Now you have an icon on your phone that opens straight to your watchlist.

---

## Important notes

- **Free Render instances sleep after 15 mins of no traffic** and take ~30-60
  seconds to wake up on your first visit each day. This is normal for free
  hosting — totally fine for a personal tool you check once or twice a day.
- **Data refreshes every 6 hours automatically**, or tap "Force Refresh" on
  the page anytime.
- **Editing your watchlist:** Open `app.py` in GitHub (click the file, then
  the pencil/edit icon), find the `WATCHLIST` list near the top, and
  add/remove stock symbols (use the exact NSE trading symbol, e.g.
  `LAURUSLABS`, `NATCOPHARM`). Commit the change — Render auto-redeploys.
- **This is NOT investment advice.** It's a personal signal-aggregation tool
  based on public data and simple rules. Always verify before acting.

## If something breaks

The most common issue is NSE temporarily blocking requests (they rate-limit
scrapers). If the page shows "Error fetching data" for stocks, it usually
resolves on the next refresh. If it persists, come back and tell Claude
what error message you're seeing — paste it in and I'll help debug it.
