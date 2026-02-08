import { getNewsSentiment } from "../api/client";
import { useAsync } from "../hooks/useStockData";
import type { SentimentLabel } from "../types";

interface Props {
  ticker: string | null;
}

function labelClass(label: SentimentLabel): string {
  return `badge badge-${label}`;
}

function formatDate(iso: string | null): string {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleDateString("en-US", { month: "short", day: "numeric" });
  } catch {
    return "";
  }
}

export default function NewsSentiment({ ticker }: Props) {
  const { data, loading, error } = useAsync(
    () => (ticker ? getNewsSentiment(ticker) : Promise.resolve(null)),
    [ticker]
  );

  if (!ticker) {
    return (
      <div className="card">
        <div className="card-header">News + Sentiment</div>
        <div className="card-body" style={{ color: "var(--text-muted)", fontSize: 12, textAlign: "center", padding: 24 }}>
          Select a ticker to view news
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <span>News + Sentiment: {ticker}</span>
        {data && (
          <span className={labelClass(data.overallLabel)}>
            {data.overallLabel} ({data.avgSentiment >= 0 ? "+" : ""}
            {data.avgSentiment.toFixed(2)})
          </span>
        )}
      </div>

      {error && <div className="error" style={{ margin: "8px 16px" }}>{error}</div>}

      <div className="scroll-y card-body" style={{ maxHeight: 350, padding: 0 }}>
        {loading ? (
          <div className="loading">
            <div className="spinner" />
            Analyzing sentiment...
          </div>
        ) : !data || data.articles.length === 0 ? (
          <div style={{ padding: 20, textAlign: "center", color: "var(--text-muted)", fontSize: 12 }}>
            No recent news found for {ticker}
          </div>
        ) : (
          <div style={{ padding: "0 16px" }}>
            {data.articles.map((article, i) => (
              <div key={i} className="news-item">
                <a href={article.url} target="_blank" rel="noopener noreferrer">
                  {article.title}
                </a>
                <div className="news-meta">
                  <span className={labelClass(article.sentimentLabel)}>
                    {article.sentimentLabel} {article.sentimentScore.toFixed(2)}
                  </span>
                  {article.source && <span>{article.source}</span>}
                  {article.publishedAt && <span>{formatDate(article.publishedAt)}</span>}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
