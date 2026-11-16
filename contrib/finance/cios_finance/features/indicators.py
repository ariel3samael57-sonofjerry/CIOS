"""Indicators merged from every source bot.

These replace the ``pandas_ta`` dependency that GQS V1-V4 imported only
for RSI/EMA/ATR.

Origins:
  rsi, macd, bollinger      kraken_ai_bot.py, forex_com_ai_trade_bot.py
  ema, atr                  GQS V2/V3 (via pandas_ta)
  hurst_exponent            GQS V1 AI_Brain / V2 / V3 / V4 (same formula)
  dominant_cycle            GQS V3 fourier_cycle_analysis / V4 brain
  fractal_dimension,
  volatility_ratio          kraken_price_predictor.py CryptoPredictor
  whale_imbalance           NeoCortex V3 MarketCortex
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
import pandas as pd


def rsi(close: pd.Series, length: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(length).mean()
    loss = (-delta.clip(upper=0)).rolling(length).mean()
    rs = gain / loss.replace(0, np.nan)
    out = 100 - (100 / (1 + rs))
    # all gains and no losses -> RSI 100
    return out.where(~(loss == 0) | gain.isna(), 100.0)


def ema(close: pd.Series, length: int = 20) -> pd.Series:
    return close.ewm(span=length, adjust=False).mean()


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    line = ema(close, fast) - ema(close, slow)
    sig = line.ewm(span=signal, adjust=False).mean()
    return pd.DataFrame({"macd": line, "signal": sig, "hist": line - sig})


def atr(high: pd.Series, low: pd.Series, close: pd.Series, length: int = 14) -> pd.Series:
    prev = close.shift(1)
    tr = pd.concat([high - low, (high - prev).abs(), (low - prev).abs()], axis=1).max(axis=1)
    return tr.rolling(length).mean()


def bollinger(close: pd.Series, length: int = 20, k: float = 2.0) -> pd.DataFrame:
    mid = close.rolling(length).mean()
    std = close.rolling(length).std()
    return pd.DataFrame({"mid": mid, "upper": mid + k * std, "lower": mid - k * std})


def hurst_exponent(prices: Sequence[float], max_lag: int = 20) -> float:
    """GQS Hurst estimate. > 0.5 trending, < 0.5 mean reverting.

    Returns 0.5 (random walk) when there is not enough data or the series is
    flat; the originals raised or returned NaN there.
    """
    p = np.asarray(prices, dtype=float)
    if p.size < max_lag + 2:
        return 0.5
    lags = np.arange(2, max_lag)
    tau = np.array([np.sqrt(np.std(p[lag:] - p[:-lag])) for lag in lags])
    if np.any(tau <= 0) or not np.all(np.isfinite(tau)):
        return 0.5
    return float(np.polyfit(np.log(lags), np.log(tau), 1)[0] * 2.0)


def dominant_cycle(prices: Sequence[float]) -> float:
    """Signed dominant FFT frequency (GQS V3/V4).

    The originals took argmax over the whole spectrum, which always picks
    the DC term (frequency 0). Here the mean is removed and DC is skipped.
    """
    p = np.asarray(prices, dtype=float)
    if p.size < 4:
        return 0.0
    p = p - p.mean()
    spec = np.abs(np.fft.fft(p))
    freq = np.fft.fftfreq(p.size)
    spec[0] = 0.0
    return float(freq[int(np.argmax(spec))])


def fractal_dimension(prices: Sequence[float]) -> float:
    p = np.asarray(prices, dtype=float)
    if p.size < 3:
        return 1.0
    rng = p.max() - p.min()
    if rng == 0:
        return 1.0
    return float(min(1.0 + np.mean(np.abs(np.diff(p))) / rng, 2.0))


def volatility_ratio(prices: Sequence[float], window: int = 14) -> float:
    p = np.asarray(prices, dtype=float)
    if p.size < window or p[-1] == 0:
        return 0.0
    return float(np.std(p[-window:]) / p[-1])


def whale_imbalance(order_book: dict[str, Any] | None, depth: int = 10) -> float:
    """Bid/ask volume ratio over the top ``depth`` levels (NeoCortex V3)."""
    if not order_book:
        return 1.0
    bids = sum(float(b[1]) for b in order_book.get("bids", [])[:depth])
    asks = sum(float(a[1]) for a in order_book.get("asks", [])[:depth])
    return bids / (asks + 1e-9)


def regime_from_hurst(h: float) -> str:
    if h > 0.55:
        return "trending"
    if h < 0.45:
        return "mean_reverting"
    return "random"


def build_features(ohlc: dict[str, pd.DataFrame], orderbook: dict | None = None,
                   base_tf: str = "15m") -> dict[str, Any]:
    """Feature dict consumed by alphas and the engine."""
    df = ohlc.get(base_tf)
    if df is None and ohlc:
        df = next(iter(ohlc.values()))
    feats: dict[str, Any] = {"regime": "unknown", "liquidity_score": 0.5}
    if df is None or len(df) == 0:
        return feats
    close = df["close"].astype(float).to_numpy()
    h = hurst_exponent(close)
    feats.update(
        hurst=h,
        regime=regime_from_hurst(h),
        dominant_cycle=dominant_cycle(close),
        fractal_dimension=fractal_dimension(close),
        volatility_ratio=volatility_ratio(close),
        whale_imbalance=whale_imbalance(orderbook),
    )
    return feats
