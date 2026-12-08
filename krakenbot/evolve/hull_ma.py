"""Hull moving average and crossover trades for paper krakenbot (jobs #4666/#4972).

Paper only, read-only on cached OHLC. ``hma`` is the Hull moving average:
``WMA(2 * WMA(x, n/2) - WMA(x, n), sqrt(n))``. It tracks price with much less
lag than an SMA of the same period. ``hma_trade_returns`` mirrors
``wf_stability.sma_trade_returns`` (long-only, enter when fast crosses above
slow, exit when it crosses back, fee per side) so the two are directly
comparable on the same candles.
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Sequence


def wma(values: Sequence[float], period: int) -> list[float | None]:
    """Linearly weighted moving average (newest bar has weight ``period``)."""
    if period < 1:
        raise ValueError("period must be >= 1")
    out: list[float | None] = [None] * len(values)
    denom = period * (period + 1) / 2
    for i in range(period - 1, len(values)):
        out[i] = sum(values[i - period + 1 + k] * (k + 1) for k in range(period)) / denom
    return out


def hma(values: Sequence[float], period: int) -> list[float | None]:
    """Hull moving average; ``None`` until ``period + isqrt(period) - 2`` bars exist."""
    if period < 2:
        raise ValueError("period must be >= 2")
    half = max(1, period // 2)
    root = max(1, round(math.sqrt(period)))
    w_half, w_full = wma(values, half), wma(values, period)
    diff = [2 * a - b if a is not None and b is not None else None for a, b in zip(w_half, w_full)]
    first = next((i for i, d in enumerate(diff) if d is not None), len(diff))
    tail = wma([d for d in diff[first:] if d is not None], root)
    return [None] * first + tail


def hma_trade_returns(closes: Sequence[float], fast: int, slow: int, fee: float = 0.0026) -> list[float]:
    """Net returns of long-only HMA(fast)/HMA(slow) crossover trades."""
    if fast >= slow:
        raise ValueError("fast must be < slow")
    f, s = hma(closes, fast), hma(closes, slow)
    rets: list[float] = []
    entry = None
    for i in range(1, len(closes)):
        if f[i] is None or s[i] is None or f[i - 1] is None or s[i - 1] is None:
            continue
        up = f[i - 1] <= s[i - 1] and f[i] > s[i]
        down = f[i - 1] >= s[i - 1] and f[i] < s[i]
        if entry is None and up:
            entry = closes[i]
        elif entry is not None and down:
            rets.append(closes[i] * (1 - fee) / (entry * (1 + fee)) - 1)
            entry = None
    if entry is not None and len(closes) > 1:
        rets.append(closes[-1] * (1 - fee) / (entry * (1 + fee)) - 1)
    return rets


def compare(paths: Sequence, fast: int = 10, slow: int = 30, fee: float = 0.0026) -> dict:
    """Pooled per-trade stats for SMA and HMA crossovers on the same candles."""
    from krakenbot.evolve.wf_stability import load_closes, sma_trade_returns

    pooled = {"sma": [], "hma": []}
    for p in paths:
        closes = load_closes(p)
        pooled["sma"] += sma_trade_returns(closes, fast, slow, fee)
        pooled["hma"] += hma_trade_returns(closes, fast, slow, fee)
    out = {"files": len(paths), "fast": fast, "slow": slow, "fee": fee}
    for k, rets in pooled.items():
        n = len(rets)
        out[k] = {
            "trades": n,
            "mean_net": sum(rets) / n if n else 0.0,
            "win_rate": sum(1 for r in rets if r > 0) / n if n else 0.0,
        }
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Hull MA vs SMA crossover on Kraken OHLC (jobs #4666/#4972).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--fast", type=int, default=10)
    ap.add_argument("--slow", type=int, default=30)
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv, a.fast, a.slow), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
