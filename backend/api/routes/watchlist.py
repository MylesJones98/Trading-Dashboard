"""
Watchlist CRUD Routes - persists to local JSON file.
"""

import json
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from backend.config import WATCHLIST_FILE
from backend.models.schemas import WatchlistItem, WatchlistResponse, AddTickerRequest, PriceAlert
from backend.services.market_data import get_quote

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


def _load_watchlist() -> list[dict]:
    if WATCHLIST_FILE.exists():
        try:
            data = json.loads(WATCHLIST_FILE.read_text())
            return data.get("items", [])
        except (json.JSONDecodeError, KeyError):
            pass
    return []


def _save_watchlist(items: list[dict]) -> None:
    WATCHLIST_FILE.write_text(json.dumps({"items": items}, indent=2))


@router.get("", response_model=WatchlistResponse)
async def get_watchlist():
    """Get all watchlist items."""
    items = _load_watchlist()
    return WatchlistResponse(items=[WatchlistItem(**i) for i in items])


@router.post("", response_model=WatchlistItem)
async def add_ticker(req: AddTickerRequest):
    """Add a ticker to the watchlist."""
    items = _load_watchlist()
    ticker = req.ticker.upper()

    # Check for duplicates
    if any(i["ticker"] == ticker for i in items):
        raise HTTPException(status_code=409, detail=f"{ticker} already in watchlist")

    new_item = {
        "ticker": ticker,
        "addedAt": datetime.now(timezone.utc).isoformat(),
        "notes": req.notes,
        "alertPrice": req.alert_price,
    }
    items.append(new_item)
    _save_watchlist(items)

    return WatchlistItem(**new_item)


@router.delete("/{ticker}")
async def remove_ticker(ticker: str):
    """Remove a ticker from the watchlist."""
    items = _load_watchlist()
    ticker = ticker.upper()
    original_len = len(items)
    items = [i for i in items if i["ticker"] != ticker]

    if len(items) == original_len:
        raise HTTPException(status_code=404, detail=f"{ticker} not found in watchlist")

    _save_watchlist(items)
    return {"message": f"{ticker} removed from watchlist"}


@router.put("/{ticker}")
async def update_ticker(ticker: str, req: AddTickerRequest):
    """Update notes or alert price for a watchlist item."""
    items = _load_watchlist()
    ticker = ticker.upper()

    for item in items:
        if item["ticker"] == ticker:
            if req.notes is not None:
                item["notes"] = req.notes
            if req.alert_price is not None:
                item["alertPrice"] = req.alert_price
            _save_watchlist(items)
            return WatchlistItem(**item)

    raise HTTPException(status_code=404, detail=f"{ticker} not found in watchlist")


@router.get("/alerts", response_model=list[PriceAlert])
async def check_alerts():
    """Check all watchlist items for price alerts and $25 threshold crossings."""
    items = _load_watchlist()
    alerts: list[PriceAlert] = []

    for item in items:
        ticker = item["ticker"]
        alert_price = item.get("alertPrice")
        quote = await get_quote(ticker)

        if quote is None:
            continue

        # Check custom alert price
        if alert_price is not None:
            triggered = quote.price <= alert_price
            alerts.append(PriceAlert(
                ticker=ticker,
                currentPrice=quote.price,
                alertPrice=alert_price,
                triggered=triggered,
                direction="below" if triggered else "above",
            ))

        # Check $25 threshold crossing
        if quote.prev_close and quote.prev_close <= 25.0 < quote.price:
            alerts.append(PriceAlert(
                ticker=ticker,
                currentPrice=quote.price,
                alertPrice=25.0,
                triggered=True,
                direction="above $25 threshold",
            ))

    return alerts
