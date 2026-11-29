#!/usr/bin/env python3
"""Crypto Market Tracker — daily prices, trading activity and liquidity.

Pulls live market data for the top 20 crypto assets by market cap from the
CoinGecko public API (no key needed), computes a liquidity proxy
(24h volume / market cap), flags large 24h movers and volume surges, and
writes a dated snapshot plus a daily-summary row.

Usage:
    python tracker.py [--coins 20] [--out data]

Run once a day (e.g. cron) to build a daily history in data/daily_summary.csv.
"""
import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

API_URL = "https://api.coingecko.com/api/v3/coins/markets"
MOVER_THRESHOLD_PCT = 5.0   # |24h change| at or above this counts as a big mover
HIGH_TURNOVER = 0.10        # 24h volume / market cap at or above this = high turnover


def fetch_markets(per_page=20, vs_currency="usd"):
    """Fetch live market data from CoinGecko. Returns a list of coin dicts."""
    params = {
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": 1,
        "sparkline": False,
        "price_change_percentage": "24h",
    }
    resp = requests.get(API_URL, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def normalise(coins, fetched_at):
    """Keep the fields the tracker reports, and add the liquidity proxy."""
    rows = []
    for c in coins:
        market_cap = c.get("market_cap") or 0
        volume = c.get("total_volume") or 0
        change = c.get("price_change_percentage_24h")
        rows.append({
            "id": c["id"],
            "symbol": c["symbol"].upper(),
            "name": c["name"],
            "rank": c.get("market_cap_rank"),
            "price_usd": c.get("current_price"),
            "market_cap_usd": market_cap,
            "volume_24h_usd": volume,
            "high_24h_usd": c.get("high_24h"),
            "low_24h_usd": c.get("low_24h"),
            "price_change_24h_pct": round(change, 2) if change is not None else None,
            # Liquidity proxy: share of market cap that changed hands in 24h.
            "liquidity_turnover_24h": round(volume / market_cap, 4) if market_cap else None,
            "fetched_at": fetched_at,
        })
    return rows


def daily_summary(rows, fetched_at):
    """One-row daily summary: market breadth, movers, gainers/losers."""
    priced = [r for r in rows if r["price_change_24h_pct"] is not None]
    movers = [r for r in priced if abs(r["price_change_24h_pct"]) >= MOVER_THRESHOLD_PCT]
    high_turnover = [r for r in rows
                     if r["liquidity_turnover_24h"] is not None
                     and r["liquidity_turnover_24h"] >= HIGH_TURNOVER]
    gainer = max(priced, key=lambda r: r["price_change_24h_pct"]) if priced else None
    loser = min(priced, key=lambda r: r["price_change_24h_pct"]) if priced else None
    btc = next((r for r in rows if r["id"] == "bitcoin"), None)
    return {
        "date": fetched_at[:10],
        "fetched_at": fetched_at,
        "assets_tracked": len(rows),
        "total_market_cap_usd": sum(r["market_cap_usd"] for r in rows),
        "total_volume_24h_usd": sum(r["volume_24h_usd"] for r in rows),
        "movers_ge_5pct": len(movers),
        "mover_symbols": ",".join(sorted(r["symbol"] for r in movers)),
        "high_turnover_assets": len(high_turnover),
        "top_gainer": f"{gainer['symbol']} {gainer['price_change_24h_pct']}%" if gainer else "",
        "top_loser": f"{loser['symbol']} {loser['price_change_24h_pct']}%" if loser else "",
        "btc_price_usd": btc["price_usd"] if btc else "",
        "btc_change_24h_pct": btc["price_change_24h_pct"] if btc else "",
    }


def main():
    parser = argparse.ArgumentParser(description="Track crypto prices, volume and liquidity.")
    parser.add_argument("--coins", type=int, default=20, help="assets to track (default 20)")
    parser.add_argument("--out", default="data", help="output directory (default data)")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    try:
        coins = fetch_markets(per_page=args.coins)
    except requests.RequestException as exc:
        print(f"ERROR: CoinGecko request failed: {exc}", file=sys.stderr)
        return 1
    rows = normalise(coins, fetched_at)
    summary = daily_summary(rows, fetched_at)

    stamp = fetched_at[:10] + "_" + fetched_at[11:13] + fetched_at[14:16]
    snapshot_path = out_dir / f"snapshot_{stamp}.json"
    snapshot_path.write_text(json.dumps(
        {"fetched_at": fetched_at, "source": "CoinGecko public API",
         "vs_currency": "usd", "assets": rows}, indent=2))

    csv_path = out_dir / "daily_summary.csv"
    write_header = not csv_path.exists()
    with csv_path.open("a", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(summary.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(summary)

    print(f"Fetched {len(rows)} assets at {fetched_at} (UTC)")
    print(f"Total tracked market cap: ${summary['total_market_cap_usd']:,}")
    print(f"Total 24h volume:        ${summary['total_volume_24h_usd']:,}")
    print(f"Big movers (|24h| >= {MOVER_THRESHOLD_PCT}%): "
          f"{summary['movers_ge_5pct']} ({summary['mover_symbols'] or 'none'})")
    print(f"High-turnover assets:    {summary['high_turnover_assets']}")
    print(f"Top gainer: {summary['top_gainer']} | Top loser: {summary['top_loser']}")
    print(f"Snapshot: {snapshot_path}")
    print(f"Daily log: {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
