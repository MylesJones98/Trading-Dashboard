"""
FastAPI application entry point.

Serves the Stock Intelligence Dashboard backend with:
  - Stock screener (≤$25 filter)
  - Watchlist management
  - News + sentiment analysis
  - Technical indicator signals
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import CORS_ORIGINS, BACKEND_HOST, BACKEND_PORT
from backend.api.routes import stocks, watchlist, news, signals

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Stock Intelligence Dashboard backend starting...")
    yield
    logger.info("Backend shutting down.")


app = FastAPI(
    title="Stock Intelligence Dashboard",
    description="Real-time stock screener, watchlist, news sentiment, and technical signals",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS for frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route modules
app.include_router(stocks.router, prefix="/api")
app.include_router(watchlist.router, prefix="/api")
app.include_router(news.router, prefix="/api")
app.include_router(signals.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "stock-intelligence-dashboard"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host=BACKEND_HOST, port=BACKEND_PORT, reload=True)
