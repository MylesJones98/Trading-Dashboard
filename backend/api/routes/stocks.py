"""
Stock Screener & Quote Routes
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Query
from typing import Optional

from backend.config import MAX_PRICE_THRESHOLD
from backend.services.market_data import get_screener_stocks, get_quote, get_historical_data
from backend.models.schemas import ScreenerResponse, StockQuote

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("/screener", response_model=ScreenerResponse)
async def screener(
    threshold: float = Query(default=MAX_PRICE_THRESHOLD, le=100, ge=0.01),
    tickers: Optional[str] = Query(default=None, description="Comma-separated ticker list"),
):
    """
    Screen stocks at or below a price threshold.
    Returns filtered, sorted stock quotes.
    """
    ticker_list = [t.strip().upper() for t in tickers.split(",")] if tickers else None
    stocks = await get_screener_stocks(tickers=ticker_list, threshold=threshold)

    return ScreenerResponse(
        stocks=stocks,
        threshold=threshold,
        totalCount=len(stocks),
        lastUpdated=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/quote/{ticker}", response_model=Optional[StockQuote])
async def quote(ticker: str):
    """Fetch a single stock quote."""
    result = await get_quote(ticker.upper())
    if result is None:
        return {"error": f"No data found for {ticker}"}
    return result


@router.get("/history/{ticker}")
async def history(
    ticker: str,
    period: str = Query(default="3mo", description="Period: 1mo, 3mo, 6mo, 1y"),
):
    """Fetch historical OHLCV data for charting."""
    data = await get_historical_data(ticker.upper(), period)
    return {"ticker": ticker.upper(), "period": period, "data": data}
