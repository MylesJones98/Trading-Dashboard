"""
Technical Indicators Module - calculates trading signals from historical price data.

Computes:
  - SMA (Simple Moving Average)
  - EMA (Exponential Moving Average)
  - RSI (Relative Strength Index)
  - Momentum
  - Volume spike detection

Outputs a bias (bullish/neutral/bearish) with explanations.

This module is structured so ML models can be plugged in later by
implementing the same SignalSummary interface.
"""

import logging
from typing import Optional

import numpy as np

from backend.models.schemas import SignalBias, IndicatorValue, SignalSummary

logger = logging.getLogger(__name__)


def _to_np(data: list[dict], key: str) -> np.ndarray:
    """Extract a column from OHLCV records as a numpy array."""
    return np.array([d[key] for d in data], dtype=float)


# --- Individual Indicators ---

def sma(closes: np.ndarray, period: int) -> Optional[float]:
    """Simple Moving Average over the last `period` data points."""
    if len(closes) < period:
        return None
    return float(np.mean(closes[-period:]))


def ema(closes: np.ndarray, period: int) -> Optional[float]:
    """Exponential Moving Average over the last `period` data points."""
    if len(closes) < period:
        return None
    multiplier = 2 / (period + 1)
    ema_val = float(closes[0])
    for price in closes[1:]:
        ema_val = (float(price) - ema_val) * multiplier + ema_val
    return ema_val


def rsi(closes: np.ndarray, period: int = 14) -> Optional[float]:
    """Relative Strength Index (0-100)."""
    if len(closes) < period + 1:
        return None
    deltas = np.diff(closes)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)

    avg_gain = float(np.mean(gains[:period]))
    avg_loss = float(np.mean(losses[:period]))

    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + float(gains[i])) / period
        avg_loss = (avg_loss * (period - 1) + float(losses[i])) / period

    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 2)


def momentum(closes: np.ndarray, period: int = 10) -> Optional[float]:
    """Price momentum: percentage change over `period` bars."""
    if len(closes) < period + 1:
        return None
    old = float(closes[-period - 1])
    current = float(closes[-1])
    if old == 0:
        return None
    return round(((current - old) / old) * 100, 2)


def volume_spike(volumes: np.ndarray, lookback: int = 20, threshold: float = 2.0) -> tuple[bool, float]:
    """
    Detect if the latest volume is a spike relative to the moving average.
    Returns (is_spike, ratio).
    """
    if len(volumes) < lookback + 1:
        return False, 1.0
    avg_vol = float(np.mean(volumes[-lookback - 1:-1]))
    if avg_vol == 0:
        return False, 1.0
    latest = float(volumes[-1])
    ratio = latest / avg_vol
    return ratio >= threshold, round(ratio, 2)


# --- Signal Aggregation ---

def _sma_signal(closes: np.ndarray) -> IndicatorValue:
    """SMA crossover signal: price vs SMA-20."""
    sma_20 = sma(closes, 20)
    sma_50 = sma(closes, 50)
    current = float(closes[-1])

    if sma_20 is None:
        return IndicatorValue(name="SMA-20", value=None, signal=SignalBias.NEUTRAL,
                              explanation="Insufficient data for SMA-20")

    if current > sma_20:
        signal = SignalBias.BULLISH
        explanation = f"Price ({current:.2f}) is above SMA-20 ({sma_20:.2f})"
    elif current < sma_20:
        signal = SignalBias.BEARISH
        explanation = f"Price ({current:.2f}) is below SMA-20 ({sma_20:.2f})"
    else:
        signal = SignalBias.NEUTRAL
        explanation = f"Price is at SMA-20 ({sma_20:.2f})"

    if sma_50 is not None:
        if sma_20 > sma_50:
            explanation += f" | SMA-20 > SMA-50 ({sma_50:.2f}) — bullish crossover"
        elif sma_20 < sma_50:
            explanation += f" | SMA-20 < SMA-50 ({sma_50:.2f}) — bearish crossover"

    return IndicatorValue(name="SMA-20", value=round(sma_20, 2), signal=signal, explanation=explanation)


def _ema_signal(closes: np.ndarray) -> IndicatorValue:
    """EMA signal: price vs EMA-12."""
    ema_12 = ema(closes, 12)
    current = float(closes[-1])

    if ema_12 is None:
        return IndicatorValue(name="EMA-12", value=None, signal=SignalBias.NEUTRAL,
                              explanation="Insufficient data for EMA-12")

    if current > ema_12:
        signal = SignalBias.BULLISH
        explanation = f"Price ({current:.2f}) above EMA-12 ({ema_12:.2f}) — short-term uptrend"
    elif current < ema_12:
        signal = SignalBias.BEARISH
        explanation = f"Price ({current:.2f}) below EMA-12 ({ema_12:.2f}) — short-term downtrend"
    else:
        signal = SignalBias.NEUTRAL
        explanation = f"Price at EMA-12 ({ema_12:.2f})"

    return IndicatorValue(name="EMA-12", value=round(ema_12, 2), signal=signal, explanation=explanation)


def _rsi_signal(closes: np.ndarray) -> IndicatorValue:
    """RSI overbought/oversold signal."""
    rsi_val = rsi(closes)

    if rsi_val is None:
        return IndicatorValue(name="RSI-14", value=None, signal=SignalBias.NEUTRAL,
                              explanation="Insufficient data for RSI")

    if rsi_val >= 70:
        signal = SignalBias.BEARISH
        explanation = f"RSI at {rsi_val:.1f} — overbought territory, potential pullback"
    elif rsi_val <= 30:
        signal = SignalBias.BULLISH
        explanation = f"RSI at {rsi_val:.1f} — oversold territory, potential bounce"
    elif rsi_val >= 60:
        signal = SignalBias.BULLISH
        explanation = f"RSI at {rsi_val:.1f} — bullish momentum"
    elif rsi_val <= 40:
        signal = SignalBias.BEARISH
        explanation = f"RSI at {rsi_val:.1f} — bearish momentum"
    else:
        signal = SignalBias.NEUTRAL
        explanation = f"RSI at {rsi_val:.1f} — neutral range"

    return IndicatorValue(name="RSI-14", value=rsi_val, signal=signal, explanation=explanation)


def _momentum_signal(closes: np.ndarray) -> IndicatorValue:
    """Momentum signal: 10-period rate of change."""
    mom = momentum(closes)

    if mom is None:
        return IndicatorValue(name="Momentum-10", value=None, signal=SignalBias.NEUTRAL,
                              explanation="Insufficient data for momentum")

    if mom > 5:
        signal = SignalBias.BULLISH
        explanation = f"10-period momentum is +{mom:.1f}% — strong upward push"
    elif mom > 0:
        signal = SignalBias.BULLISH
        explanation = f"10-period momentum is +{mom:.1f}% — mild upward bias"
    elif mom < -5:
        signal = SignalBias.BEARISH
        explanation = f"10-period momentum is {mom:.1f}% — strong downward push"
    elif mom < 0:
        signal = SignalBias.BEARISH
        explanation = f"10-period momentum is {mom:.1f}% — mild downward bias"
    else:
        signal = SignalBias.NEUTRAL
        explanation = "Momentum is flat"

    return IndicatorValue(name="Momentum-10", value=mom, signal=signal, explanation=explanation)


def _volume_signal(volumes: np.ndarray) -> IndicatorValue:
    """Volume spike detection signal."""
    is_spike, ratio = volume_spike(volumes)

    if ratio >= 3.0:
        signal = SignalBias.BULLISH  # High conviction: something is happening
        explanation = f"Volume spike detected ({ratio:.1f}x avg) — significant interest"
    elif is_spike:
        signal = SignalBias.NEUTRAL  # Spike but moderate
        explanation = f"Volume elevated ({ratio:.1f}x avg) — above-average interest"
    else:
        signal = SignalBias.NEUTRAL
        explanation = f"Volume normal ({ratio:.1f}x avg)"

    return IndicatorValue(name="Volume Spike", value=ratio, signal=signal, explanation=explanation)


def compute_signals(ticker: str, historical_data: list[dict]) -> SignalSummary:
    """
    Compute all technical indicators and aggregate into a signal summary.

    Args:
        ticker: Stock symbol
        historical_data: List of OHLCV dicts with keys: date, open, high, low, close, volume

    Returns:
        SignalSummary with individual indicators and an overall bias
    """
    if not historical_data or len(historical_data) < 5:
        return SignalSummary(
            ticker=ticker,
            overallBias=SignalBias.NEUTRAL,
            confidence=0.0,
            indicators=[],
            explanation="Insufficient historical data for analysis",
        )

    closes = _to_np(historical_data, "close")
    volumes = _to_np(historical_data, "volume")

    indicators = [
        _sma_signal(closes),
        _ema_signal(closes),
        _rsi_signal(closes),
        _momentum_signal(closes),
        _volume_signal(volumes),
    ]

    # Aggregate: count bullish/bearish/neutral signals
    bullish = sum(1 for i in indicators if i.signal == SignalBias.BULLISH)
    bearish = sum(1 for i in indicators if i.signal == SignalBias.BEARISH)
    total = len(indicators)

    if bullish > bearish and bullish >= 3:
        overall = SignalBias.BULLISH
        confidence = bullish / total
        explanation = f"{bullish}/{total} indicators bullish — overall bullish bias"
    elif bearish > bullish and bearish >= 3:
        overall = SignalBias.BEARISH
        confidence = bearish / total
        explanation = f"{bearish}/{total} indicators bearish — overall bearish bias"
    elif bullish > bearish:
        overall = SignalBias.BULLISH
        confidence = bullish / total * 0.7
        explanation = f"{bullish}/{total} indicators lean bullish — weak bullish signal"
    elif bearish > bullish:
        overall = SignalBias.BEARISH
        confidence = bearish / total * 0.7
        explanation = f"{bearish}/{total} indicators lean bearish — weak bearish signal"
    else:
        overall = SignalBias.NEUTRAL
        confidence = 0.5
        explanation = "Mixed signals — no clear directional bias"

    return SignalSummary(
        ticker=ticker,
        overallBias=overall,
        confidence=round(confidence, 2),
        indicators=indicators,
        explanation=explanation,
    )
