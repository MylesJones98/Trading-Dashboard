/**
 * API client - centralized HTTP layer for backend communication.
 * All endpoints go through the Vite proxy (/api -> localhost:8000/api).
 */

import type {
  ScreenerResponse,
  WatchlistResponse,
  WatchlistItem,
  NewsSentimentResponse,
  SignalSummary,
  PriceAlert,
  HistoricalPoint,
  StockQuote,
} from "../types";

const BASE = "/api";

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API error ${res.status}: ${body}`);
  }
  return res.json();
}

// --- Stocks ---

export async function getScreener(threshold = 25): Promise<ScreenerResponse> {
  return fetchJSON(`${BASE}/stocks/screener?threshold=${threshold}`);
}

export async function getQuote(ticker: string): Promise<StockQuote> {
  return fetchJSON(`${BASE}/stocks/quote/${ticker}`);
}

export async function getHistory(
  ticker: string,
  period = "3mo"
): Promise<{ ticker: string; period: string; data: HistoricalPoint[] }> {
  return fetchJSON(`${BASE}/stocks/history/${ticker}?period=${period}`);
}

// --- Watchlist ---

export async function getWatchlist(): Promise<WatchlistResponse> {
  return fetchJSON(`${BASE}/watchlist`);
}

export async function addToWatchlist(
  ticker: string,
  notes?: string,
  alertPrice?: number
): Promise<WatchlistItem> {
  return fetchJSON(`${BASE}/watchlist`, {
    method: "POST",
    body: JSON.stringify({ ticker, notes, alertPrice }),
  });
}

export async function removeFromWatchlist(ticker: string): Promise<void> {
  await fetchJSON(`${BASE}/watchlist/${ticker}`, { method: "DELETE" });
}

export async function getAlerts(): Promise<PriceAlert[]> {
  return fetchJSON(`${BASE}/watchlist/alerts`);
}

// --- News + Sentiment ---

export async function getNewsSentiment(
  ticker: string
): Promise<NewsSentimentResponse> {
  return fetchJSON(`${BASE}/news/${ticker}`);
}

// --- Signals ---

export async function getSignals(
  ticker: string,
  period = "3mo"
): Promise<SignalSummary> {
  return fetchJSON(`${BASE}/signals/${ticker}?period=${period}`);
}
