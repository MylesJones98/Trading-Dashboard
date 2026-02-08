# Stock Intelligence Dashboard

Real-time stock intelligence dashboard focused on monitoring stocks priced at $25 or below. Combines live market data, news sentiment analysis, and technical indicator signals.

## Architecture

```
Trading-Dashboard/
├── backend/                    # Python FastAPI backend
│   ├── main.py                 # Entry point, CORS, route registration
│   ├── config.py               # Env var loading, constants
│   ├── api/routes/
│   │   ├── stocks.py           # Stock screener & quote endpoints
│   │   ├── watchlist.py        # Watchlist CRUD + price alerts
│   │   ├── news.py             # News + sentiment endpoints
│   │   └── signals.py          # Technical indicator endpoints
│   ├── services/
│   │   ├── market_data.py      # API abstraction (yfinance + Finnhub fallback)
│   │   ├── news_service.py     # News fetching (Finnhub + yfinance fallback)
│   │   ├── sentiment.py        # VADER/TextBlob sentiment scoring
│   │   └── indicators.py       # SMA, EMA, RSI, momentum, volume spike
│   ├── models/
│   │   └── schemas.py          # Pydantic request/response models
│   └── data/
│       └── watchlist.json      # Persistent watchlist storage
├── frontend/                   # React + Vite + TypeScript frontend
│   └── src/
│       ├── api/client.ts       # Typed API client
│       ├── components/
│       │   ├── StockScreener   # Sortable, searchable stock table
│       │   ├── Watchlist        # Add/remove tickers, persist locally
│       │   ├── NewsSentiment    # Headlines with sentiment badges
│       │   ├── SignalPanel      # Technical indicator breakdown
│       │   └── PriceChart       # Recharts line + volume chart
│       ├── hooks/useStockData   # Generic async data hook
│       └── types/index.ts      # Shared TypeScript interfaces
├── requirements.txt
└── .env.example
```

## Features

| Module | Description |
|--------|-------------|
| **Stock Screener** | Pulls real-time quotes via yfinance, filters stocks ≤ $25, displays price, change %, volume, market cap. Sortable columns and ticker search. |
| **Watchlist** | Manual ticker input, JSON persistence, alerts for $25 threshold crossings. |
| **News + Sentiment** | Fetches financial news per ticker, scores headlines with VADER sentiment analysis, shows bullish/bearish/neutral badges. |
| **Technical Signals** | Calculates SMA-20/50, EMA-12, RSI-14, 10-period momentum, volume spike detection. Aggregates into an overall bias with confidence score. |
| **Price Chart** | Interactive line chart with volume bars using Recharts. Supports 1mo/3mo/6mo/1y periods. |
| **Price Alerts** | Set custom alert prices on watchlist items; checks for threshold crossings. |

## Quick Start

### 1. Clone and configure

```bash
cd Trading-Dashboard
cp .env.example .env
# Optionally add your Finnhub API key to .env for enhanced news
```

### 2. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 3. Install frontend dependencies

```bash
cd frontend
npm install
```

### 4. Run both servers

Terminal 1 — Backend (from project root):
```bash
python -m uvicorn backend.main:app --reload --port 8000
```

Terminal 2 — Frontend (from frontend/):
```bash
cd frontend
npm run dev
```

### 5. Open the dashboard

Navigate to **http://localhost:5173**

The Vite dev server proxies `/api` requests to the FastAPI backend automatically.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stocks/screener?threshold=25` | Screen stocks below threshold |
| GET | `/api/stocks/quote/{ticker}` | Single stock quote |
| GET | `/api/stocks/history/{ticker}?period=3mo` | Historical OHLCV data |
| GET | `/api/watchlist` | Get watchlist |
| POST | `/api/watchlist` | Add ticker `{ticker, notes, alertPrice}` |
| DELETE | `/api/watchlist/{ticker}` | Remove ticker |
| PUT | `/api/watchlist/{ticker}` | Update notes/alert |
| GET | `/api/watchlist/alerts` | Check triggered alerts |
| GET | `/api/news/{ticker}` | News with sentiment scores |
| GET | `/api/signals/{ticker}?period=3mo` | Technical indicator signals |
| GET | `/api/health` | Health check |

## Module Details

### Market Data Service (`services/market_data.py`)
API abstraction layer. Uses **yfinance** as the primary free data source with **Finnhub** as fallback. All provider-specific logic is encapsulated here — swapping to a paid API (Polygon, Alpha Vantage) only requires changes in this module. Includes file-based caching with configurable TTL.

### Sentiment Module (`services/sentiment.py`)
Isolated NLP module using **VADER** (optimized for financial/social text) with **TextBlob** fallback. Scores each headline on a [-1, 1] scale and labels as bullish/neutral/bearish. Structured so a transformer model (e.g., FinBERT) can be dropped in by implementing the same `score_text()` interface.

### Indicators Module (`services/indicators.py`)
Calculates SMA, EMA, RSI, momentum, and volume spikes from historical OHLCV data. Each indicator returns a signal (bullish/neutral/bearish) with a plain-English explanation. The aggregator counts indicator agreement to produce an overall bias and confidence score. Designed for ML model extension — implement the same `SignalSummary` return type.

## Configuration

All settings are controlled via environment variables (see `.env.example`). No paid APIs are required — the dashboard works entirely with free-tier data sources.

## Disclaimer

This tool is for informational and educational purposes only. It does not constitute financial advice. Technical indicators and sentiment scores are computed mechanically and should not be used as the sole basis for investment decisions.
