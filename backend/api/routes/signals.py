"""
Technical Signals / Indicator Routes
"""

from fastapi import APIRouter, Query

from backend.services.market_data import get_historical_data
from backend.services.indicators import compute_signals
from backend.models.schemas import SignalSummary

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("/{ticker}", response_model=SignalSummary)
async def get_signals(
    ticker: str,
    period: str = Query(default="3mo", description="Historical period for indicators"),
):
    """
    Compute technical indicator signals for a given ticker.
    Returns individual indicator readings and an overall bias.
    """
    ticker = ticker.upper()
    historical = await get_historical_data(ticker, period)
    return compute_signals(ticker, historical)
