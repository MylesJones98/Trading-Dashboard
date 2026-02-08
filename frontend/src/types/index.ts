export interface StockQuote {
  ticker: string;
  price: number;
  changePercent: number;
  volume: number;
  marketCap: number | null;
  name: string | null;
  prevClose: number | null;
  dayHigh: number | null;
  dayLow: number | null;
}

export interface ScreenerResponse {
  stocks: StockQuote[];
  threshold: number;
  totalCount: number;
  lastUpdated: string;
}

export interface WatchlistItem {
  ticker: string;
  addedAt: string;
  notes: string | null;
  alertPrice: number | null;
}

export interface WatchlistResponse {
  items: WatchlistItem[];
}

export type SentimentLabel = "bullish" | "neutral" | "bearish";
export type SignalBias = "bullish" | "neutral" | "bearish";

export interface NewsArticle {
  title: string;
  url: string;
  source: string | null;
  publishedAt: string | null;
  summary: string | null;
  sentimentScore: number;
  sentimentLabel: SentimentLabel;
}

export interface NewsSentimentResponse {
  ticker: string;
  articles: NewsArticle[];
  avgSentiment: number;
  overallLabel: SentimentLabel;
}

export interface IndicatorValue {
  name: string;
  value: number | null;
  signal: SignalBias;
  explanation: string;
}

export interface SignalSummary {
  ticker: string;
  overallBias: SignalBias;
  confidence: number;
  indicators: IndicatorValue[];
  explanation: string;
}

export interface PriceAlert {
  ticker: string;
  currentPrice: number;
  alertPrice: number;
  triggered: boolean;
  direction: string;
}

export interface HistoricalPoint {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}
