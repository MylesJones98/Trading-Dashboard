import { useState } from "react";
import { Plus, Trash2, Bell } from "lucide-react";
import { getWatchlist, addToWatchlist, removeFromWatchlist } from "../api/client";
import { useAsync } from "../hooks/useStockData";

interface Props {
  onSelectTicker: (ticker: string) => void;
  selectedTicker: string | null;
}

export default function Watchlist({ onSelectTicker, selectedTicker }: Props) {
  const [newTicker, setNewTicker] = useState("");
  const [adding, setAdding] = useState(false);

  const { data, loading, error, refresh } = useAsync(() => getWatchlist(), []);

  const handleAdd = async () => {
    const ticker = newTicker.trim().toUpperCase();
    if (!ticker) return;
    setAdding(true);
    try {
      await addToWatchlist(ticker);
      setNewTicker("");
      refresh();
    } catch (e) {
      alert(e instanceof Error ? e.message : "Failed to add ticker");
    } finally {
      setAdding(false);
    }
  };

  const handleRemove = async (ticker: string) => {
    try {
      await removeFromWatchlist(ticker);
      refresh();
    } catch (e) {
      console.error(e);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") handleAdd();
  };

  return (
    <div className="card">
      <div className="card-header">
        <span>Watchlist</span>
        {data && (
          <span style={{ fontSize: 11, color: "var(--text-muted)", fontWeight: 400, textTransform: "none" }}>
            {data.items.length} tickers
          </span>
        )}
      </div>

      <div className="add-ticker-form">
        <input
          type="text"
          placeholder="Add ticker..."
          value={newTicker}
          onChange={(e) => setNewTicker(e.target.value.toUpperCase())}
          onKeyDown={handleKeyDown}
          maxLength={10}
        />
        <button className="btn btn-primary btn-sm" onClick={handleAdd} disabled={adding || !newTicker.trim()}>
          <Plus size={12} />
          Add
        </button>
      </div>

      {error && <div className="error" style={{ margin: "8px 16px" }}>{error}</div>}

      <div className="scroll-y" style={{ maxHeight: 300 }}>
        {loading && !data ? (
          <div className="loading">
            <div className="spinner" />
            Loading...
          </div>
        ) : data?.items.length === 0 ? (
          <div style={{ padding: 20, textAlign: "center", color: "var(--text-muted)", fontSize: 12 }}>
            No tickers in watchlist. Add one above.
          </div>
        ) : (
          data?.items.map((item) => (
            <div
              key={item.ticker}
              className={`indicator-row ${selectedTicker === item.ticker ? "ticker-selected" : ""}`}
              style={{ padding: "8px 16px", cursor: "pointer" }}
              onClick={() => onSelectTicker(item.ticker)}
            >
              <div>
                <strong>{item.ticker}</strong>
                {item.notes && (
                  <div style={{ fontSize: 10, color: "var(--text-muted)" }}>{item.notes}</div>
                )}
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                {item.alertPrice && (
                  <span style={{ fontSize: 10, color: "var(--accent-yellow)", display: "flex", alignItems: "center", gap: 2 }}>
                    <Bell size={10} />${item.alertPrice}
                  </span>
                )}
                <button
                  className="btn btn-sm btn-danger"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleRemove(item.ticker);
                  }}
                >
                  <Trash2 size={11} />
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
