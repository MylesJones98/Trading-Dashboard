import { useState } from "react";
import { Activity } from "lucide-react";
import StockScreener from "./components/StockScreener";
import Watchlist from "./components/Watchlist";
import NewsSentiment from "./components/NewsSentiment";
import SignalPanel from "./components/SignalPanel";
import PriceChart from "./components/PriceChart";

export default function App() {
  const [selectedTicker, setSelectedTicker] = useState<string | null>(null);

  return (
    <div className="dashboard">
      {/* Header */}
      <header className="dashboard-header">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Activity size={20} color="var(--accent-blue)" />
          <div>
            <h1>Stock Intelligence Dashboard</h1>
            <span className="subtitle">
              Real-time screener, sentiment analysis, and technical signals — stocks ≤ $25
            </span>
          </div>
        </div>
        <div style={{ fontSize: 11, color: "var(--text-muted)" }}>
          {selectedTicker ? (
            <span>
              Viewing: <strong style={{ color: "var(--accent-blue)" }}>{selectedTicker}</strong>
            </span>
          ) : (
            "Click a ticker to explore"
          )}
        </div>
      </header>

      {/* Main content area */}
      <main className="main-content">
        <StockScreener onSelectTicker={setSelectedTicker} selectedTicker={selectedTicker} />
        <PriceChart ticker={selectedTicker} />
        <SignalPanel ticker={selectedTicker} />
      </main>

      {/* Sidebar */}
      <aside className="sidebar">
        <Watchlist onSelectTicker={setSelectedTicker} selectedTicker={selectedTicker} />
        <NewsSentiment ticker={selectedTicker} />
      </aside>
    </div>
  );
}
