"""Crypto Market Tracker — live Streamlit dashboard.

Shows the top 20 crypto assets by market cap with live prices, 24h changes,
24h trading volume and a liquidity proxy (24h volume / market cap), plus a
daily summary (top gainer/loser, big movers, high-turnover assets).

Data: CoinGecko public API (no key needed). Refreshes from the API on load
and every 5 minutes; falls back to the latest committed snapshot in
data/ if the API is unreachable.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

from tracker import MOVER_THRESHOLD_PCT, daily_summary, fetch_markets, normalise

st.set_page_config(page_title="Crypto Market Tracker", page_icon="📈",
                   layout="wide")
st.title("📈 Crypto Market Tracker")
st.caption("Daily prices, trading activity and liquidity for the top 20 crypto "
           "assets by market cap — live from the CoinGecko public API.")

DATA_DIR = Path(__file__).parent / "data"


@st.cache_data(ttl=300)
def load_live():
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    coins = fetch_markets(per_page=20)
    rows = normalise(coins, fetched_at)
    return rows, fetched_at, "live"


def load_snapshot():
    snapshots = sorted(DATA_DIR.glob("snapshot_*.json"))
    if not snapshots:
        return None, None, "none"
    latest = json.loads(snapshots[-1].read_text())
    return latest["assets"], latest["fetched_at"], "snapshot"


try:
    rows, fetched_at, source = load_live()
    st.success(f"Live data from CoinGecko — fetched {fetched_at} UTC")
except Exception as exc:  # noqa: BLE001 — API down: show the last snapshot
    rows, fetched_at, source = load_snapshot()
    if rows is None:
        st.error(f"CoinGecko API unreachable ({exc}) and no snapshot on disk.")
        st.stop()
    st.warning(f"CoinGecko API unreachable ({exc}) — showing last snapshot "
               f"from {fetched_at} UTC")

summary = daily_summary(rows, fetched_at)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Tracked market cap", f"${summary['total_market_cap_usd']:,.0f}")
col2.metric("24h trading volume", f"${summary['total_volume_24h_usd']:,.0f}")
col3.metric("Big movers (≥5% / 24h)", summary["movers_ge_5pct"])
col4.metric("BTC price", f"${summary['btc_price_usd']:,.2f}",
            f"{summary['btc_change_24h_pct']}% (24h)")

st.subheader("Daily summary")
st.write(f"Top gainer: **{summary['top_gainer']}** · "
         f"Top loser: **{summary['top_loser']}** · "
         f"High-turnover assets (24h volume ≥10% of market cap): "
         f"**{summary['high_turnover_assets']}**")

st.subheader("Top 20 assets — price, trading activity, liquidity")
table = [{
    "#": r["rank"],
    "Asset": f"{r['name']} ({r['symbol']})",
    "Price (USD)": r["price_usd"],
    "24h change %": r["price_change_24h_pct"],
    "24h volume (USD)": r["volume_24h_usd"],
    "Market cap (USD)": r["market_cap_usd"],
    "Liquidity: 24h volume / mkt cap": r["liquidity_turnover_24h"],
} for r in rows]
st.dataframe(table, width="stretch", hide_index=True)

movers = [r for r in rows
          if r["price_change_24h_pct"] is not None
          and abs(r["price_change_24h_pct"]) >= MOVER_THRESHOLD_PCT]
if movers:
    st.subheader("⚠️ Alerts — big 24h movers (≥5%)")
    for r in movers:
        st.write(f"- **{r['name']} ({r['symbol']})**: "
                 f"{r['price_change_24h_pct']}% in 24h "
                 f"(price ${r['price_usd']:,}, volume "
                 f"${r['volume_24h_usd']:,})")
else:
    st.subheader("⚠️ Alerts — big 24h movers (≥5%)")
    st.write("No asset moved 5% or more in the last 24h.")

st.caption("Source: CoinGecko public API (api.coingecko.com). Prices are market "
           "data, not investment advice. Liquidity here is a simple proxy — "
           "24h trading volume divided by market cap — not order-book depth.")
