"""
Sentiment Analysis Module - scores financial news headlines.

Uses VADER (Valence Aware Dictionary for sEntiment Reasoning) which is
specifically tuned for social media and news text. Falls back to TextBlob
if VADER is unavailable.

This module is isolated so it can be swapped for a transformer-based
model (e.g., FinBERT) without affecting the rest of the system.
"""

import logging
from typing import Optional

from backend.models.schemas import SentimentLabel, NewsArticle, NewsSentimentResponse

logger = logging.getLogger(__name__)

# Lazy-loaded analyzers
_vader_analyzer = None
_textblob_available = False


def _get_vader():
    global _vader_analyzer
    if _vader_analyzer is None:
        try:
            import nltk
            nltk.download("vader_lexicon", quiet=True)
            from nltk.sentiment.vader import SentimentIntensityAnalyzer
            _vader_analyzer = SentimentIntensityAnalyzer()
        except ImportError:
            logger.warning("VADER not available, falling back to TextBlob")
    return _vader_analyzer


def _score_vader(text: str) -> float:
    """Score text using VADER. Returns compound score in [-1, 1]."""
    analyzer = _get_vader()
    if analyzer is None:
        return _score_textblob(text)
    scores = analyzer.polarity_scores(text)
    return scores["compound"]


def _score_textblob(text: str) -> float:
    """Fallback: score text using TextBlob polarity [-1, 1]."""
    try:
        from textblob import TextBlob
        blob = TextBlob(text)
        return blob.sentiment.polarity
    except ImportError:
        logger.warning("TextBlob not available, returning neutral score")
        return 0.0


def score_text(text: str) -> float:
    """
    Score a piece of text for sentiment.
    Returns a float in [-1, 1] where:
      -1 = very bearish/negative
       0 = neutral
       1 = very bullish/positive
    """
    if not text or not text.strip():
        return 0.0
    return _score_vader(text)


def label_from_score(score: float) -> SentimentLabel:
    """Convert a numeric sentiment score to a categorical label."""
    if score >= 0.15:
        return SentimentLabel.BULLISH
    elif score <= -0.15:
        return SentimentLabel.BEARISH
    return SentimentLabel.NEUTRAL


def analyze_articles(ticker: str, articles: list[dict]) -> NewsSentimentResponse:
    """
    Analyze a list of news articles and return scored results.
    Each article gets a sentiment score; an overall average is computed.
    """
    scored_articles: list[NewsArticle] = []

    for article in articles:
        # Score on headline + summary combined for better context
        text = f"{article.get('title', '')} {article.get('summary', '')}".strip()
        score = score_text(text)
        label = label_from_score(score)

        scored_articles.append(NewsArticle(
            title=article.get("title", ""),
            url=article.get("url", ""),
            source=article.get("source"),
            publishedAt=article.get("publishedAt"),
            summary=article.get("summary"),
            sentimentScore=round(score, 3),
            sentimentLabel=label,
        ))

    # Compute overall sentiment
    if scored_articles:
        avg = sum(a.sentiment_score for a in scored_articles) / len(scored_articles)
    else:
        avg = 0.0

    return NewsSentimentResponse(
        ticker=ticker,
        articles=scored_articles,
        avgSentiment=round(avg, 3),
        overallLabel=label_from_score(avg),
    )
