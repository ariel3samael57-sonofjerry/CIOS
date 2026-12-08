"""Ichimoku cloud components and trade simulation for paper krakenbot (job #5842).

Paper only, read-only on cached OHLC. ``ichimoku`` returns Tenkan (9), Kijun (26),
Senkou A and B (52) and Chikou. Senkou lines are plotted ``shift`` (26) bars ahead, so
the cloud *at bar i* is built from data up to bar ``i - shift``: there is no look-ahead.
``ichimoku_trade_returns`` goes long when the close is above the cloud and Tenkan is above
Kijun, and exits when the close falls below the cloud or Tenkan crosses below Kijun
(fee per side, same accounting as ``wf_stability.sma_trade_returns``).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence


def _mid(highs: Sequence[float], lows: Sequence[float], i: int, n: int) -> float | None:
    if i < n - 1:
        return None
    return (max(highs[i - n + 1:i + 1]) + min(lows[i - n + 1:i + 1])) / 2


def ichimoku(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float],
             tenkan: int = 9, kijun: int = 26, senkou_b: int = 52, shift: int = 26) -> dict[str, list]:
    """Components aligned to the bar they are *visible* on (cloud already shifted)."""
    if not len(highs) == len(lows) == len(closes):
        raise ValueError("highs, lows and closes must have the same length")
    if not 1 <= tenkan < kijun < senkou_b:
        raise ValueError("need 1 <= tenkan < kijun < senkou_b")
    n = len(closes)
    t = [_mid(highs, lows, i, tenkan) for i in range(n)]
    k = [_mid(highs, lows, i, kijun) for i in range(n)]
    sb_raw = [_mid(highs, lows, i, senkou_b) for i in range(n)]
    sa_raw = [(a + b) / 2 if a is not None and b is not None else None for a, b in zip(t, k)]
    span_a = [None] * shift + sa_raw[:n - shift] if n > shift else [None] * n
    span_b = [None] * shift + sb_raw[:n - shift] if n > shift else [None] * n
    chikou = [closes[i + shift] if i + shift < n else None for i in range(n)]
    return {"tenkan": t, "kijun": k, "span_a": span_a, "span_b": span_b, "chikou": chikou}


def cloud_state(price: float, span_a: float | None, span_b: float | None) -> int:
    """+1 above the cloud, -1 below, 0 inside or not yet defined."""
    if span_a is None or span_b is None:
        return 0
    if price > max(span_a, span_b):
        return 1
    if price < min(span_a, span_b):
        return -1
    return 0


def ichimoku_trade_returns(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float],
                           fee: float = 0.0026) -> list[float]:
    ich = ichimoku(highs, lows, closes)
    rets: list[float] = []
    entry = None
    for i in range(len(closes)):
        t, k = ich["tenkan"][i], ich["kijun"][i]
        state = cloud_state(closes[i], ich["span_a"][i], ich["span_b"][i])
        if t is None or k is None:
            continue
        if entry is None and state == 1 and t > k:
            entry = closes[i]
        elif entry is not None and (state == -1 or t < k):
            rets.append(closes[i] * (1 - fee) / (entry * (1 + fee)) - 1)
            entry = None
    if entry is not None:
        rets.append(closes[-1] * (1 - fee) / (entry * (1 + fee)) - 1)
    return rets


def load_hlc(path: str) -> tuple[list[float], list[float], list[float]]:
    h, l, c = [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                hi, lo, cl = float(row["high"]), float(row["low"]), float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if all(math.isfinite(x) and x > 0 for x in (hi, lo, cl)) and hi >= lo:
                h.append(hi)
                l.append(lo)
                c.append(cl)
    return h, l, c


def compare(paths: Sequence[str], fee: float = 0.0026) -> dict:
    """Pooled per-trade stats: Ichimoku rule vs SMA 10/30 crossover on the same files."""
    from krakenbot.evolve.wf_stability import sma_trade_returns

    pooled = {"ichimoku": [], "sma_10_30": []}
    for p in paths:
        h, l, c = load_hlc(p)
        if len(c) < 120:
            continue
        pooled["ichimoku"] += ichimoku_trade_returns(h, l, c, fee)
        pooled["sma_10_30"] += sma_trade_returns(c, 10, 30, fee)
    out = {"files": len(paths), "fee": fee}
    for key, r in pooled.items():
        n = len(r)
        out[key] = {"trades": n, "mean_net": sum(r) / n if n else 0.0,
                    "win_rate": sum(1 for x in r if x > 0) / n if n else 0.0}
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ichimoku rule vs SMA crossover on Kraken OHLC (job #5842).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
