import { useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  BarChart,
  Bar,
} from "recharts";
import { getHistory } from "../api/client";
import { useAsync } from "../hooks/useStockData";

interface Props {
  ticker: string | null;
}

const PERIODS = ["1mo", "3mo", "6mo", "1y"] as const;

export default function PriceChart({ ticker }: Props) {
  const [period, setPeriod] = useState<string>("3mo");

  const { data, loading, error } = useAsync(
    () => (ticker ? getHistory(ticker, period) : Promise.resolve(null)),
    [ticker, period]
  );

  if (!ticker) {
    return (
      <div className="card">
        <div className="card-header">Price Chart</div>
        <div className="card-body" style={{ color: "var(--text-muted)", fontSize: 12, textAlign: "center", padding: 24 }}>
          Select a ticker to view chart
        </div>
      </div>
    );
  }

  const chartData = data?.data ?? [];

  return (
    <div className="card">
      <div className="card-header">
        <span>Chart: {ticker}</span>
        <div style={{ display: "flex", gap: 4 }}>
          {PERIODS.map((p) => (
            <button
              key={p}
              className={`btn btn-sm ${period === p ? "btn-primary" : ""}`}
              onClick={() => setPeriod(p)}
            >
              {p}
            </button>
          ))}
        </div>
      </div>

      {error && <div className="error" style={{ margin: "8px 16px" }}>{error}</div>}

      <div className="card-body">
        {loading ? (
          <div className="loading">
            <div className="spinner" />
            Loading chart...
          </div>
        ) : chartData.length === 0 ? (
          <div style={{ color: "var(--text-muted)", fontSize: 12, textAlign: "center" }}>
            No chart data available
          </div>
        ) : (
          <>
            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 5, right: 5, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(46,51,72,0.5)" />
                  <XAxis
                    dataKey="date"
                    tick={{ fontSize: 10, fill: "#5c6178" }}
                    tickFormatter={(d: string) => {
                      const date = new Date(d);
                      return `${date.getMonth() + 1}/${date.getDate()}`;
                    }}
                    interval="preserveStartEnd"
                  />
                  <YAxis
                    tick={{ fontSize: 10, fill: "#5c6178" }}
                    domain={["auto", "auto"]}
                    tickFormatter={(v: number) => `$${v.toFixed(0)}`}
                    width={48}
                  />
                  <Tooltip
                    contentStyle={{
                      background: "#21253a",
                      border: "1px solid #2e3348",
                      borderRadius: 6,
                      fontSize: 12,
                    }}
                    labelFormatter={(d: string) => new Date(d).toLocaleDateString()}
                    formatter={(value: number) => [`$${value.toFixed(2)}`, "Close"]}
                  />
                  <Line
                    type="monotone"
                    dataKey="close"
                    stroke="#4d8df7"
                    strokeWidth={2}
                    dot={false}
                    activeDot={{ r: 4, fill: "#4d8df7" }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>

            {/* Volume bars */}
            <div style={{ height: 80 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 0, right: 5, left: 0, bottom: 0 }}>
                  <XAxis dataKey="date" hide />
                  <YAxis hide />
                  <Tooltip
                    contentStyle={{
                      background: "#21253a",
                      border: "1px solid #2e3348",
                      borderRadius: 6,
                      fontSize: 12,
                    }}
                    formatter={(value: number) => [value.toLocaleString(), "Volume"]}
                    labelFormatter={(d: string) => new Date(d).toLocaleDateString()}
                  />
                  <Bar dataKey="volume" fill="rgba(77,141,247,0.3)" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
