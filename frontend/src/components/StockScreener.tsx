import { useState, useMemo } from "react";
import { RefreshCw, ArrowUpDown, Search } from "lucide-react";
import { getScreener } from "../api/client";
import { useAsync } from "../hooks/useStockData";
import type { StockQuote } from "../types";

type SortKey = "ticker" | "price" | "changePercent" | "volume" | "marketCap";
type SortDir = "asc" | "desc";

interface Props {
  onSelectTicker: (ticker: string) => void;
  selectedTicker: string | null;
}

function formatVolume(v: number): string {
  if (v >= 1_000_000_000) return (v / 1_000_000_000).toFixed(1) + "B";
  if (v >= 1_000_000) return (v / 1_000_000).toFixed(1) + "M";
  if (v >= 1_000) return (v / 1_000).toFixed(1) + "K";
  return v.toString();
}

function formatMarketCap(v: number | null): string {
  if (v == null) return "—";
  if (v >= 1_000_000_000) return "$" + (v / 1_000_000_000).toFixed(1) + "B";
  if (v >= 1_000_000) return "$" + (v / 1_000_000).toFixed(1) + "M";
  return "$" + v.toLocaleString();
}

export default function StockScreener({ onSelectTicker, selectedTicker }: Props) {
  const [search, setSearch] = useState("");
  const [sortKey, setSortKey] = useState<SortKey>("changePercent");
  const [sortDir, setSortDir] = useState<SortDir>("desc");

  const { data, loading, error, refresh } = useAsync(() => getScreener(25), []);

  const stocks = useMemo(() => {
    if (!data?.stocks) return [];
    let filtered = data.stocks;
    if (search) {
      const q = search.toUpperCase();
      filtered = filtered.filter(
        (s) => s.ticker.includes(q) || (s.name && s.name.toUpperCase().includes(q))
      );
    }
    return [...filtered].sort((a, b) => {
      const aVal = a[sortKey] ?? 0;
      const bVal = b[sortKey] ?? 0;
      if (typeof aVal === "string" && typeof bVal === "string")
        return sortDir === "asc" ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal);
      return sortDir === "asc"
        ? (aVal as number) - (bVal as number)
        : (bVal as number) - (aVal as number);
    });
  }, [data, search, sortKey, sortDir]);

  const toggleSort = (key: SortKey) => {
    if (sortKey === key) setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    else {
      setSortKey(key);
      setSortDir("desc");
    }
  };

  const sortIcon = (key: SortKey) =>
    sortKey === key ? (sortDir === "asc" ? " ↑" : " ↓") : "";

  return (
    <div className="card">
      <div className="card-header">
        <span>Stock Screener ≤ $25</span>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          {data && (
            <span style={{ fontSize: 11, color: "var(--text-muted)", fontWeight: 400, textTransform: "none" }}>
              {data.totalCount} stocks
            </span>
          )}
          <button className="btn btn-sm" onClick={refresh} disabled={loading}>
            <RefreshCw size={12} className={loading ? "spinner-icon" : ""} />
            Refresh
          </button>
        </div>
      </div>
      <div style={{ padding: "8px 16px" }}>
        <div style={{ position: "relative" }}>
          <Search
            size={14}
            style={{ position: "absolute", left: 8, top: 8, color: "var(--text-muted)" }}
          />
          <input
            type="text"
            placeholder="Search ticker or name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{ width: "100%", paddingLeft: 28 }}
          />
        </div>
      </div>

      {error && <div className="error" style={{ margin: "0 16px 12px" }}>{error}</div>}

      <div className="scroll-y" style={{ maxHeight: 480 }}>
        <table className="data-table">
          <thead>
            <tr>
              <th onClick={() => toggleSort("ticker")}>Ticker{sortIcon("ticker")}</th>
              <th onClick={() => toggleSort("price")}>Price{sortIcon("price")}</th>
              <th onClick={() => toggleSort("changePercent")}>Change{sortIcon("changePercent")}</th>
              <th onClick={() => toggleSort("volume")}>Volume{sortIcon("volume")}</th>
              <th onClick={() => toggleSort("marketCap")}>Mkt Cap{sortIcon("marketCap")}</th>
            </tr>
          </thead>
          <tbody>
            {loading && !data ? (
              <tr>
                <td colSpan={5}>
                  <div className="loading">
                    <div className="spinner" />
                    Loading stock data...
                  </div>
                </td>
              </tr>
            ) : stocks.length === 0 ? (
              <tr>
                <td colSpan={5} style={{ textAlign: "center", color: "var(--text-muted)", padding: 24 }}>
                  No stocks found
                </td>
              </tr>
            ) : (
              stocks.map((s) => (
                <tr
                  key={s.ticker}
                  className={`clickable ${selectedTicker === s.ticker ? "ticker-selected" : ""}`}
                  onClick={() => onSelectTicker(s.ticker)}
                >
                  <td>
                    <strong>{s.ticker}</strong>
                    {s.name && (
                      <div style={{ fontSize: 10, color: "var(--text-muted)" }}>{s.name}</div>
                    )}
                  </td>
                  <td>${s.price.toFixed(2)}</td>
                  <td className={s.changePercent >= 0 ? "positive" : "negative"}>
                    {s.changePercent >= 0 ? "+" : ""}
                    {s.changePercent.toFixed(2)}%
                  </td>
                  <td>{formatVolume(s.volume)}</td>
                  <td>{formatMarketCap(s.marketCap)}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
