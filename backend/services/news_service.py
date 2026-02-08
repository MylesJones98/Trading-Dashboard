"""
News Service - fetches financial news for given tickers.

Uses Finnhub news API (free tier) as primary source.
Falls back to yfinance news if Finnhub key is not set.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta, timezone

import httpx
import yfinance as yf

from backend.config import (
    FINNHUB_API_KEY,
    CACHE_DIR,
    NEWS_CACHE_TTL_SECONDS,
    API_CALL_DELAY_SECONDS,
)

logger = logging.getLogger(__name__)

NEWS_CACHE_FILE = CACHE_DIR / "news_cache.json"


def _load_news_cache() -> dict:
    if NEWS_CACHE_FILE.exists():
        try:
            return json.loads(NEWS_CACHE_FILE.read_text())
        except (json.JSONDecodeError, KeyError):
            pass
    return {}


def _save_news_cache(data: dict) -> None:
    NEWS_CACHE_FILE.write_text(json.dumps(data))


def _is_cache_fresh(cache: dict, ticker: str) -> bool:
    ts = cache.get(f"{ticker}_ts", 0)
    return (time.time() - ts) < NEWS_CACHE_TTL_SECONDS


async def fetch_news_finnhub(ticker: str) -> list[dict]:
    """Fetch company news from Finnhub free API."""
    if not FINNHUB_API_KEY:
        return []

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://finnhub.io/api/v1/company-news",
                params={
                    "symbol": ticker,
                    "from": week_ago,
                    "to": today,
                    "token": FINNHUB_API_KEY,
                },
                timeout=10.0,
            )
            if resp.status_code == 200:
                articles = resp.json()
                return [
                    {
                        "title": a.get("headline", ""),
                        "url": a.get("url", ""),
                        "source": a.get("source", ""),
                        "publishedAt": datetime.fromtimestamp(
                            a.get("datetime", 0), tz=timezone.utc
                        ).isoformat() if a.get("datetime") else None,
                        "summary": a.get("summary", ""),
                    }
                    for a in articles[:15]  # Limit to 15 articles
                ]
    except Exception as e:
        logger.warning(f"Finnhub news error for {ticker}: {e}")

    return []


async def fetch_news_yfinance(ticker: str) -> list[dict]:
    """Fallback: fetch news from yfinance."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _fetch_news_yfinance_sync, ticker)


def _fetch_news_yfinance_sync(ticker: str) -> list[dict]:
    try:
        t = yf.Ticker(ticker)
        news = t.news or []
        articles = []
        for item in news[:15]:
            articles.append({
                "title": item.get("title", ""),
                "url": item.get("link", ""),
                "source": item.get("publisher", ""),
                "publishedAt": datetime.fromtimestamp(
                    item.get("providerPublishTime", 0), tz=timezone.utc
                ).isoformat() if item.get("providerPublishTime") else None,
                "summary": "",
            })
        return articles
    except Exception as e:
        logger.warning(f"yfinance news error for {ticker}: {e}")
        return []


async def get_news(ticker: str) -> list[dict]:
    """
    Main entry point for news fetching with caching.
    Tries Finnhub first, then yfinance.
    """
    cache = _load_news_cache()

    if _is_cache_fresh(cache, ticker) and ticker in cache:
        return cache[ticker]

    articles = await fetch_news_finnhub(ticker)

    if not articles:
        articles = await fetch_news_yfinance(ticker)

    # Update cache
    cache[ticker] = articles
    cache[f"{ticker}_ts"] = time.time()
    _save_news_cache(cache)

    return articles
