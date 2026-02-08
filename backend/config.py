"""
Configuration module - loads settings from environment variables.
All API keys and tunable parameters are centralized here.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = BASE_DIR / "cache"
DATA_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)

WATCHLIST_FILE = DATA_DIR / "watchlist.json"

# --- API Keys (all optional - free tiers) ---
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY", "")

# --- Stock Screener Settings ---
MAX_PRICE_THRESHOLD = float(os.getenv("MAX_PRICE_THRESHOLD", "25.0"))
DEFAULT_SCREENER_TICKERS = [
    "SOFI", "PLTR", "NIO", "LCID", "RIVN", "SNAP", "HOOD", "DKNG",
    "MARA", "RIOT", "SIRI", "F", "T", "WBD", "PARA", "DNA", "OPEN",
    "SKLZ", "WISH", "CLNE", "PLUG", "FCEL", "BB", "NOK", "AMC",
    "TELL", "GSAT", "ASTS", "LUNR", "JOBY", "GRAB", "NU", "HIMS",
    "CELH", "AFRM", "CRSP", "PATH", "AI", "IONQ", "RKLB",
]

# --- Cache Settings ---
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "300"))  # 5 minutes
NEWS_CACHE_TTL_SECONDS = int(os.getenv("NEWS_CACHE_TTL_SECONDS", "600"))  # 10 minutes

# --- Rate Limiting ---
API_CALL_DELAY_SECONDS = float(os.getenv("API_CALL_DELAY_SECONDS", "0.25"))

# --- Server ---
BACKEND_HOST = os.getenv("BACKEND_HOST", "0.0.0.0")
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
