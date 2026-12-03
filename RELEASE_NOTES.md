# Release Notes — Crypto Market Tracker

Repo: https://github.com/Praveens0310/crypto-market-tracker
Live dashboard: https://praveens0310.github.io/crypto-market-tracker/
Every entry below matches the repo's actual git history and shipped files. Nothing here is planned or promised — only what is in the repo.

---

## Unreleased

Nothing pending. Add new entries here first, then move them under a versioned heading on release.

---

## v1.0.0 — 29 November 2026 (initial release)

First public release. Two commits: `cb00bd7` (initial build — tracker, Streamlit app, static dashboard, first snapshot) and `f0297ab` (README: live GitHub Pages dashboard link).

### Added

- **Daily tracker (`tracker.py`)** — pulls live market data for the top 20 crypto assets by market cap from the CoinGecko public API (no API key needed).
  - Per asset: USD price, 24h high/low, 24h change, 24h trading volume, market cap.
  - Liquidity proxy: 24h volume divided by market cap.
  - Big-mover alerts: any asset moving ≥ 5% in 24h is flagged.
  - High-turnover flag: 24h volume ≥ 10% of market cap.
  - Writes a dated snapshot (`data/snapshot_YYYY-MM-DD_HHMM.json`) and appends one row per run to `data/daily_summary.csv`.
  - Flags: `--coins N` to track a different number of assets (default 20), `--out DIR` to change the output directory (default `data`).
- **Streamlit dashboard (`app.py`)** — live view of the same data: four summary cards (tracked market cap, 24h volume, big movers, BTC price), daily summary (top gainer/loser, high-turnover count), the top-20 table, and the big-movers alert list.
  - Fetches live data on load, cached for 5 minutes; falls back to the latest committed snapshot if the CoinGecko API is unreachable.
  - Run locally with `streamlit run app.py`; deployable on Streamlit Community Cloud from this repo (entry point `app.py`).
- **Static dashboard (`docs/index.html`, GitHub Pages)** — the same view as a single static page, fetching live CoinGecko data directly in the browser. Live at https://praveens0310.github.io/crypto-market-tracker/
- **First verified run (29 Nov 2026, 07:46 UTC)** — 20 assets tracked, committed as `data/snapshot_2026-11-29_0746.json` and the first row of `data/daily_summary.csv`:
  - BTC $59,488 (−0.40% / 24h); ETH $1,651.64 (−0.24% / 24h)
  - Total tracked market cap: $1,961,040,899,998
  - Total 24h volume: $48,957,609,454
  - Big movers (≥ 5% / 24h): 1 — FIGR_HELOC +5.69%
  - Top loser: ZEC −2.6%
  - High-turnover assets (24h volume ≥ 10% of market cap): 1
- **Dependencies (`requirements.txt`)** — `requests`, `streamlit`, `pandas`.

### Known limits (carried from the README — not fixed in this release)

- Prices come from CoinGecko's free public API: rate-limited (roughly 10–30 calls/minute) and occasionally slow; the app falls back to the last snapshot when the API is unreachable.
- "Liquidity" is 24h volume / market cap — a turnover proxy. It is not order-book depth, bid–ask spread, or slippage, which need exchange order-book data.
- Stablecoins (USDT, USDC) sit in the top 20 by market cap; their prices barely move, which is expected.
- Market data only — nothing here is investment advice.

### How to run (from the README)

```bash
pip install -r requirements.txt
python tracker.py            # fetches live data, writes data/snapshot_*.json
                             # and appends a row to data/daily_summary.csv
python tracker.py --coins 10 # track the top 10 instead of 20
```

Run `tracker.py` once a day (e.g. cron) to build a daily history in `data/daily_summary.csv`.

---

## How this file is maintained

- One heading per released version, newest first; date in `DD Month YYYY`.
- Each bullet names the file(s) changed and what a user can now do — no internal-only notes without a user-facing effect.
- Numbers quoted here must come from a committed snapshot or CSV row, never from memory.
- The `Unreleased` section holds merged-but-unreleased work; it is emptied into a versioned heading on release.
