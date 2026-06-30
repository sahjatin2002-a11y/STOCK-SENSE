"""
StockSense - Market Sentiment Watchlist
A simple tool that pulls public NSE data (promoter trades, bulk deals,
corporate announcements) for a watchlist of stocks and produces a
Bullish / Neutral / Bearish score for each, with the reasons why.

Built for personal use. Not investment advice.
"""

import os
import json
import time
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify

app = Flask(__name__)

# ----------------------------------------------------------------------
# CONFIG: Your watchlist. Edit this list to add/remove stocks.
# Use the exact NSE trading symbol (e.g. LAURUSLABS, NATCOPHARM).
# ----------------------------------------------------------------------
WATCHLIST = [
    "LAURUSLABS",
    "GLAND",
    "NATCOPHARM",
    "AJANTPHARM",
    "JBCHEPHARM",
    "SUVENPHAR",
    "ALKEM",
    "ASTERDM",
    "GLOBALHEALTH",
    "POLYMED",
]

CACHE_FILE = "cache.json"
CACHE_TTL_SECONDS = 6 * 60 * 60  # refresh every 6 hours


# ----------------------------------------------------------------------
# DATA FETCHING
# ----------------------------------------------------------------------
def get_nse_client():
    """Lazy import + create an NSE client session."""
    from nse import NSE
    return NSE(download_folder="/tmp")


def fetch_stock_signals(nse, symbol):
    """
    Pull the three signal types for one stock:
      1. Bulk/Block deals (buying-selling pressure from big players)
      2. Corporate announcements (catalysts: orders, contracts, results)
      3. Shareholding pattern changes (promoter activity, proxy signal)
    Returns a dict of raw signal data.
    """
    signals = {"symbol": symbol, "bulk_deals": [], "announcements": [], "errors": []}

    today = datetime.now()
    week_ago = today - timedelta(days=7)

    # 1. Bulk/Block deals
    try:
        deals = nse.largeDeals(bandtype="bulk_deals")
        signals["bulk_deals"] = [d for d in deals if d.get("symbol") == symbol]
    except Exception as e:
        signals["errors"].append(f"bulk_deals: {e}")

    # 2. Corporate announcements (catalysts, results, contracts)
    try:
        ann = nse.announcements(symbol=symbol, from_date=week_ago, to_date=today)
        signals["announcements"] = ann or []
    except Exception as e:
        signals["errors"].append(f"announcements: {e}")

    # 3. Shareholding pattern (promoter holding change, quarterly so
    #    won't change daily, but flags recent promoter buy/sell trend)
    try:
        shp = nse.shareholdingPattern(symbol)
        signals["shareholding"] = shp
    except Exception as e:
        signals["errors"].append(f"shareholding: {e}")

    return signals


# ----------------------------------------------------------------------
# SCORING LOGIC
# Simple, transparent rules-based scoring (no black box).
# Each signal contributes points; total decides Bullish/Neutral/Bearish.
# You can tune the weights below as you learn what matters to you.
# ----------------------------------------------------------------------
BULLISH_KEYWORDS = [
    "order win", "contract", "awarded", "wins order", "bags order",
    "approval", "launch", "expansion", "acquisition", "stake increase",
    "buyback", "record profit", "profit growth", "promoter buy",
]
BEARISH_KEYWORDS = [
    "resignation", "investigation", "default", "downgrade", "loss",
    "fraud", "raid", "fire", "explosion", "recall", "fine", "penalty",
    "promoter sell", "pledge",
]


def score_stock(signals):
    score = 0
    reasons = []

    # --- Bulk deal direction ---
    for deal in signals.get("bulk_deals", []):
        deal_type = str(deal.get("buySell", "")).lower()
        qty = deal.get("qty", "?")
        client = deal.get("clientName", "Unknown")
        if "buy" in deal_type:
            score += 2
            reasons.append(f"Bulk BUY by {client} ({qty} shares)")
        elif "sell" in deal_type:
            score -= 2
            reasons.append(f"Bulk SELL by {client} ({qty} shares)")

    # --- Announcement keyword scan ---
    for ann in signals.get("announcements", []):
        subject = str(ann.get("attchmntText") or ann.get("subject") or "").lower()
        for kw in BULLISH_KEYWORDS:
            if kw in subject:
                score += 3
                reasons.append(f"Positive news: \"{ann.get('attchmntText', subject)[:80]}\"")
                break
        for kw in BEARISH_KEYWORDS:
            if kw in subject:
                score -= 3
                reasons.append(f"Negative news: \"{ann.get('attchmntText', subject)[:80]}\"")
                break

    # --- Classify ---
    if score >= 3:
        verdict = "Bullish"
    elif score <= -3:
        verdict = "Bearish"
    else:
        verdict = "Neutral"

    return {"score": score, "verdict": verdict, "reasons": reasons}


# ----------------------------------------------------------------------
# CACHE (avoid hammering NSE on every page load)
# ----------------------------------------------------------------------
def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE) as f:
            data = json.load(f)
        if time.time() - data.get("_fetched_at", 0) < CACHE_TTL_SECONDS:
            return data
    return None


def save_cache(data):
    data["_fetched_at"] = time.time()
    with open(CACHE_FILE, "w") as f:
        json.dump(data, f)


def build_watchlist_data(force_refresh=False):
    if not force_refresh:
        cached = load_cache()
        if cached:
            return cached

    nse = get_nse_client()
    results = {}
    for symbol in WATCHLIST:
        try:
            signals = fetch_stock_signals(nse, symbol)
            scored = score_stock(signals)
            results[symbol] = {
                "verdict": scored["verdict"],
                "score": scored["score"],
                "reasons": scored["reasons"][:5],  # cap to top 5 reasons
            }
        except Exception as e:
            results[symbol] = {
                "verdict": "Unknown",
                "score": 0,
                "reasons": [f"Error fetching data: {e}"],
            }
        time.sleep(0.5)  # be polite to NSE's rate limit

    nse.exit()
    save_cache(results)
    return results


# ----------------------------------------------------------------------
# ROUTES
# ----------------------------------------------------------------------
@app.route("/")
def home():
    data = build_watchlist_data()
    return render_template("index.html", data=data, updated=datetime.now().strftime("%d %b %Y, %I:%M %p"))


@app.route("/refresh")
def refresh():
    data = build_watchlist_data(force_refresh=True)
    return jsonify(data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
