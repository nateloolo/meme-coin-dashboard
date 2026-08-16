# MemScope — Meme Coin Dashboard

A single-page browser dashboard for meme coin analysis (DOGE, SHIB, PEPE, BONK, WIF, and more), with technical indicators and an in-browser prediction model — no backend database, no build step.

## Features

- Price data from **CoinGecko** and/or **Binance**, switchable per-source or overlaid side by side
- Client-side technical indicators: **RSI, MACD, Bollinger Bands, EMA (9/21/50), volume SMA**
- A small **logistic regression model trained in-browser** on those indicators for a 3-day bullish/bearish probability with a confidence bar
- Charts rendered with [Chart.js](https://www.chartjs.org/)
- Quick-select chips for common meme coins, plus free-text coin search

## Running it

CoinGecko and browser CORS policy mean you need a tiny local proxy to run this smoothly:

```bash
pip install requests
python server.py --cgkey CG-xxxxxxxxxxxxxxxxxxxx
```

Then open **http://localhost:8765**. Binance data works with no key. Get a free CoinGecko demo key at [coingecko.com/api](https://www.coingecko.com/en/api).

Opening `meme_coin_dashboard.html` directly as a `file://` URL also works, but you'll need to paste a CoinGecko key into the banner at the top (Binance-only mode still works fine without one) — the server mode above avoids that entirely.

## Disclaimer

Educational purposes only. Meme coins are extremely volatile. Nothing here is financial advice — always do your own research.
