# Crypto Market Tracker

A small daily tracker for cryptocurrency markets: live prices, 24h trading
activity (volume) and a liquidity proxy for the top 20 crypto assets by
market cap, with a daily summary and alerts for big 24h movers. Built to
evidence hands-on daily tracking of crypto prices, trading activity and
liquidity — the day-to-day work of a digital-assets operations analyst.

## What it tracks

- **Prices** — current USD price, 24h high/low and 24h change for each asset.
- **Trading activity** — 24h trading volume in USD per asset, plus totals.
- **Liquidity** — a simple proxy: 24h volume divided by market cap. (This is
  a turnover proxy, not order-book depth — see Limits.)
- **Daily summary** — total tracked market cap and volume, top gainer/loser,
  count of assets moving ≥5% in 24h, high-turnover assets.
- **Alerts** — any asset moving ≥5% in 24h is flagged.

## Live data actually fetched

Data comes from the **CoinGecko public API** (no key needed). Real run on
29 Nov 2026, 07:46 UTC (`data/snapshot_2026-11-29_0746.json`, 20 assets):

- BTC $59,488 (−0.40% / 24h), ETH $1,651.64 (−0.24% / 24h)
- Total tracked market cap: $1,961,040,899,998
- Total 24h volume: $48,957,609,454
- Big movers (≥5% / 24h): 1 — FIGR_HELOC +5.69%
- High-turnover assets (24h volume ≥10% of market cap): 1

## How to run

```bash
pip install -r requirements.txt
python tracker.py            # fetches live data, writes data/snapshot_*.json
                             # and appends a row to data/daily_summary.csv
python tracker.py --coins 10 # track the top 10 instead of 20
```

Run `tracker.py` once a day (e.g. cron) to build a daily history in
`data/daily_summary.csv`.

## Live dashboard

- **Streamlit app** (`app.py`) — run locally with `streamlit run app.py`, or
  deploy on Streamlit Community Cloud from this repo (entry point `app.py`).
  It fetches live data on load (cached 5 min) and falls back to the latest
  committed snapshot if the API is unreachable.
- **Static dashboard** (`docs/index.html`, served via GitHub Pages) — the
  same view, fetching live CoinGecko data directly in the browser.
  Live: https://praveens0310.github.io/crypto-market-tracker/

## Honest limits

- Prices come from CoinGecko's free public API: rate-limited (roughly
  10–30 calls/minute) and occasionally slow; the app falls back to the last
  snapshot when the API is unreachable.
- "Liquidity" here is 24h volume / market cap — a turnover proxy. It is not
  order-book depth, bid–ask spread, or slippage, which need exchange
  order-book data.
- Stablecoins (USDT, USDC) sit in the top 20 by market cap; their prices
  barely move, which is expected.
- Market data only — nothing here is investment advice.
