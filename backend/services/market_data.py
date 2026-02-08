"""
Market Data Service - API abstraction layer for fetching stock quotes.

Uses yfinance as the primary (free) data source with Finnhub as fallback.
All provider-specific logic is encapsulated here so swapping providers
only requires changes in this module.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import yfinance as yf

from backend.config import (
    CACHE_DIR,
    CACHE_TTL_SECONDS,
    API_CALL_DELAY_SECONDS,
    MAX_PRICE_THRESHOLD,
    DEFAULT_SCREENER_TICKERS,
    FINNHUB_API_KEY,
)
from backend.models.schemas import StockQuote

logger = logging.getLogger(__name__)

QUOTE_CACHE_FILE = CACHE_DIR / "quotes_cache.json"


def _load_cache() -> dict:
    if QUOTE_CACHE_FILE.exists():
        try:
            data = json.loads(QUOTE_CACHE_FILE.read_text())
            if time.time() - data.get("timestamp", 0) < CACHE_TTL_SECONDS:
                return data
        except (json.JSONDecodeError, KeyError):
            pass
    return {}


def _save_cache(data: dict) -> None:
    data["timestamp"] = time.time()
    QUOTE_CACHE_FILE.write_text(json.dumps(data))


async def fetch_quotes_yfinance(tickers: list[str]) -> list[StockQuote]:
    """Fetch quotes from yfinance in batch (runs in thread pool to avoid blocking)."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _fetch_quotes_yfinance_sync, tickers)


def _fetch_quotes_yfinance_sync(tickers: list[str]) -> list[StockQuote]:
    quotes: list[StockQuote] = []
    ticker_str = " ".join(tickers)

    try:
        data = yf.download(ticker_str, period="1d", group_by="ticker", progress=False, threads=True)
    except Exception as e:
        logger.error(f"yfinance download error: {e}")
        return quotes

    for ticker in tickers:
        try:
            if len(tickers) == 1:
                df = data
            else:
                df = data[ticker] if ticker in data.columns.get_level_values(0) else None

            if df is None or df.empty:
                continue

            close = float(df["Close"].iloc[-1])
            open_price = float(df["Open"].iloc[-1])
            volume = int(df["Volume"].iloc[-1]) if "Volume" in df.columns else 0
            high = float(df["High"].iloc[-1]) if "High" in df.columns else None
            low = float(df["Low"].iloc[-1]) if "Low" in df.columns else None

            change_pct = ((close - open_price) / open_price * 100) if open_price else 0.0

            # Fetch additional info for market cap
            info = _get_ticker_info(ticker)

            quotes.append(StockQuote(
                ticker=ticker,
                price=round(close, 2),
                changePercent=round(change_pct, 2),
                volume=volume,
                marketCap=info.get("marketCap"),
                name=info.get("shortName", ticker),
                prevClose=info.get("previousClose"),
                dayHigh=high,
                dayLow=low,
            ))
        except Exception as e:
            logger.warning(f"Error processing {ticker}: {e}")
            continue

    return quotes


def _get_ticker_info(ticker: str) -> dict:
    """Get additional ticker info (market cap, name). Cached to reduce API calls."""
    cache = _load_cache()
    info_key = f"info_{ticker}"
    if info_key in cache:
        return cache[info_key]

    try:
        t = yf.Ticker(ticker)
        info = t.info or {}
        result = {
            "marketCap": info.get("marketCap"),
            "shortName": info.get("shortName", ticker),
            "previousClose": info.get("previousClose"),
        }
        cache[info_key] = result
        _save_cache(cache)
        return result
    except Exception:
        return {"shortName": ticker}


async def fetch_quotes_finnhub(tickers: list[str]) -> list[StockQuote]:
    """Fallback: fetch quotes from Finnhub (requires API key)."""
    if not FINNHUB_API_KEY:
        return []

    import httpx

    quotes: list[StockQuote] = []
    async with httpx.AsyncClient() as client:
        for ticker in tickers:
            try:
                resp = await client.get(
                    "https://finnhub.io/api/v1/quote",
                    params={"symbol": ticker, "token": FINNHUB_API_KEY},
                )
                if resp.status_code == 200:
                    d = resp.json()
                    if d.get("c", 0) > 0:
                        quotes.append(StockQuote(
                            ticker=ticker,
                            price=round(d["c"], 2),
                            changePercent=round(d.get("dp", 0), 2),
                            volume=0,
                            prevClose=d.get("pc"),
                            dayHigh=d.get("h"),
                            dayLow=d.get("l"),
                        ))
                await asyncio.sleep(API_CALL_DELAY_SECONDS)
            except Exception as e:
                logger.warning(f"Finnhub error for {ticker}: {e}")
                continue
    return quotes


async def get_screener_stocks(
    tickers: Optional[list[str]] = None,
    threshold: float = MAX_PRICE_THRESHOLD,
) -> list[StockQuote]:
    """
    Main entry point: fetch quotes and filter to those at or below the threshold.
    Tries yfinance first, falls back to Finnhub.
    """
    target_tickers = tickers or DEFAULT_SCREENER_TICKERS

    # Check cache first
    cache = _load_cache()
    cache_key = f"screener_{threshold}"
    if cache_key in cache:
        cached = cache[cache_key]
        return [StockQuote(**q) for q in cached]

    # Primary: yfinance
    quotes = await fetch_quotes_yfinance(target_tickers)

    # Fallback: Finnhub
    if not quotes:
        logger.info("yfinance returned no data, trying Finnhub fallback")
        quotes = await fetch_quotes_finnhub(target_tickers)

    # Filter by price threshold
    filtered = [q for q in quotes if q.price <= threshold and q.price > 0]
    filtered.sort(key=lambda q: q.price)

    # Cache results
    cache[cache_key] = [q.model_dump(by_alias=True) for q in filtered]
    _save_cache(cache)

    return filtered


async def get_quote(ticker: str) -> Optional[StockQuote]:
    """Fetch a single stock quote."""
    quotes = await fetch_quotes_yfinance([ticker])
    return quotes[0] if quotes else None


async def get_historical_data(ticker: str, period: str = "3mo") -> list[dict]:
    """Fetch historical OHLCV data for charting and indicator calculation."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _get_historical_sync, ticker, period)


def _get_historical_sync(ticker: str, period: str) -> list[dict]:
    try:
        t = yf.Ticker(ticker)
        df = t.history(period=period)
        if df.empty:
            return []
        records = []
        for date, row in df.iterrows():
            records.append({
                "date": date.strftime("%Y-%m-%d"),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "close": round(float(row["Close"]), 2),
                "volume": int(row["Volume"]),
            })
        return records
    except Exception as e:
        logger.error(f"Historical data error for {ticker}: {e}")
        return []
