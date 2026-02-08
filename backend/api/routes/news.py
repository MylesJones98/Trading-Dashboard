"""
News + Sentiment Routes
"""

from fastapi import APIRouter

from backend.services.news_service import get_news
from backend.services.sentiment import analyze_articles
from backend.models.schemas import NewsSentimentResponse

router = APIRouter(prefix="/news", tags=["news"])


@router.get("/{ticker}", response_model=NewsSentimentResponse)
async def get_news_sentiment(ticker: str):
    """
    Fetch news for a ticker and return articles with sentiment scores.
    """
    ticker = ticker.upper()
    articles = await get_news(ticker)
    return analyze_articles(ticker, articles)
