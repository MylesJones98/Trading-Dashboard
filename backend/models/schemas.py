"""
Pydantic models for request/response validation and serialization.
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class SignalBias(str, Enum):
    BULLISH = "bullish"
    NEUTRAL = "neutral"
    BEARISH = "bearish"


class SentimentLabel(str, Enum):
    BULLISH = "bullish"
    NEUTRAL = "neutral"
    BEARISH = "bearish"


# --- Stock Data ---

class StockQuote(BaseModel):
    ticker: str
    price: float
    change_percent: float = Field(alias="changePercent", default=0.0)
    volume: int = 0
    market_cap: Optional[float] = Field(alias="marketCap", default=None)
    name: Optional[str] = None
    prev_close: Optional[float] = Field(alias="prevClose", default=None)
    day_high: Optional[float] = Field(alias="dayHigh", default=None)
    day_low: Optional[float] = Field(alias="dayLow", default=None)

    model_config = {"populate_by_name": True}


class ScreenerResponse(BaseModel):
    stocks: list[StockQuote]
    threshold: float
    total_count: int = Field(alias="totalCount")
    last_updated: str = Field(alias="lastUpdated")

    model_config = {"populate_by_name": True}


# --- Watchlist ---

class WatchlistItem(BaseModel):
    ticker: str
    added_at: str = Field(alias="addedAt", default="")
    notes: Optional[str] = None
    alert_price: Optional[float] = Field(alias="alertPrice", default=None)

    model_config = {"populate_by_name": True}


class WatchlistResponse(BaseModel):
    items: list[WatchlistItem]


class AddTickerRequest(BaseModel):
    ticker: str
    notes: Optional[str] = None
    alert_price: Optional[float] = Field(alias="alertPrice", default=None)

    model_config = {"populate_by_name": True}


# --- News + Sentiment ---

class NewsArticle(BaseModel):
    title: str
    url: str
    source: Optional[str] = None
    published_at: Optional[str] = Field(alias="publishedAt", default=None)
    summary: Optional[str] = None
    sentiment_score: float = Field(alias="sentimentScore", default=0.0)
    sentiment_label: SentimentLabel = Field(alias="sentimentLabel", default=SentimentLabel.NEUTRAL)

    model_config = {"populate_by_name": True}


class NewsSentimentResponse(BaseModel):
    ticker: str
    articles: list[NewsArticle]
    avg_sentiment: float = Field(alias="avgSentiment", default=0.0)
    overall_label: SentimentLabel = Field(alias="overallLabel", default=SentimentLabel.NEUTRAL)

    model_config = {"populate_by_name": True}


# --- Technical Indicators / Signals ---

class IndicatorValue(BaseModel):
    name: str
    value: Optional[float] = None
    signal: SignalBias = SignalBias.NEUTRAL
    explanation: str = ""


class SignalSummary(BaseModel):
    ticker: str
    overall_bias: SignalBias = Field(alias="overallBias", default=SignalBias.NEUTRAL)
    confidence: float = 0.0
    indicators: list[IndicatorValue] = []
    explanation: str = ""

    model_config = {"populate_by_name": True}


# --- Price Alerts ---

class PriceAlert(BaseModel):
    ticker: str
    current_price: float = Field(alias="currentPrice")
    alert_price: float = Field(alias="alertPrice")
    triggered: bool = False
    direction: str = ""  # "above" or "below"

    model_config = {"populate_by_name": True}
