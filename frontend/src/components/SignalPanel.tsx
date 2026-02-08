import { getSignals } from "../api/client";
import { useAsync } from "../hooks/useStockData";
import type { SignalBias } from "../types";

interface Props {
  ticker: string | null;
}

function biasClass(bias: SignalBias): string {
  return `badge badge-${bias}`;
}

function confidenceColor(bias: SignalBias): string {
  if (bias === "bullish") return "var(--accent-green)";
  if (bias === "bearish") return "var(--accent-red)";
  return "var(--text-muted)";
}

export default function SignalPanel({ ticker }: Props) {
  const { data, loading, error } = useAsync(
    () => (ticker ? getSignals(ticker) : Promise.resolve(null)),
    [ticker]
  );

  if (!ticker) {
    return (
      <div className="card">
        <div className="card-header">Technical Signals</div>
        <div className="card-body" style={{ color: "var(--text-muted)", fontSize: 12, textAlign: "center", padding: 24 }}>
          Select a ticker to view signals
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <span>Signals: {ticker}</span>
        {data && <span className={biasClass(data.overallBias)}>{data.overallBias}</span>}
      </div>

      {error && <div className="error" style={{ margin: "8px 16px" }}>{error}</div>}

      <div className="card-body">
        {loading ? (
          <div className="loading">
            <div className="spinner" />
            Computing indicators...
          </div>
        ) : !data ? (
          <div style={{ color: "var(--text-muted)", fontSize: 12 }}>No signal data</div>
        ) : (
          <>
            {/* Overall summary */}
            <div style={{ marginBottom: 12, fontSize: 12 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span>{data.explanation}</span>
                <span style={{ color: "var(--text-muted)", fontSize: 11 }}>
                  {(data.confidence * 100).toFixed(0)}% confidence
                </span>
              </div>
              <div className="confidence-bar">
                <div
                  className="confidence-fill"
                  style={{
                    width: `${data.confidence * 100}%`,
                    background: confidenceColor(data.overallBias),
                  }}
                />
              </div>
            </div>

            {/* Individual indicators */}
            {data.indicators.map((ind, i) => (
              <div key={i} className="indicator-row">
                <span className="indicator-name">{ind.name}</span>
                <span className={biasClass(ind.signal)}>{ind.signal}</span>
                <span className="indicator-explanation" title={ind.explanation}>
                  {ind.explanation}
                </span>
              </div>
            ))}

            <div
              style={{
                marginTop: 12,
                padding: "8px 0",
                borderTop: "1px solid var(--border)",
                fontSize: 10,
                color: "var(--text-muted)",
              }}
            >
              Indicators are for informational purposes only. Not financial advice.
            </div>
          </>
        )}
      </div>
    </div>
  );
}
