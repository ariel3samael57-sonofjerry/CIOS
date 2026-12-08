"""Donchian channel breakout detector for paper krakenbot (jobs #5363/#5413/#4940).

Paper only, read-only. Main only has C stubs for Donchian; this is a tested Python version plus a
real-data evaluation. The channel for bar ``i`` uses the previous ``period`` bars only (bars
``i-period .. i-1``), so a breakout is a bar that closes beyond a level it did not help set.

``donchian(highs, lows, period)``      -> (upper, lower, mid) lists, ``None`` until ``period`` bars exist
``breakouts(highs, lows, closes, p)``  -> +1 close above the prior upper band, -1 below the prior lower, else 0
``width_pct(upper, lower, mid)``       -> channel width as a fraction of the midline
``forward_returns(...)``               -> mean close-to-close return ``horizon`` bars after each signal, net of
                                          nothing (a raw edge), so it can be compared with a round-trip fee
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from pathlib import Path


def donchian(highs: Sequence[float], lows: Sequence[float], period: int = 20):
    if period < 1:
        raise ValueError("period must be >= 1")
    if len(highs) != len(lows):
        raise ValueError("highs and lows must have equal length")
    n = len(highs)
    up: list[float | None] = [None] * n
    lo: list[float | None] = [None] * n
    mid: list[float | None] = [None] * n
    for i in range(period, n):
        u = max(highs[i - period:i])
        d = min(lows[i - period:i])
        up[i], lo[i], mid[i] = u, d, (u + d) / 2
    return up, lo, mid


def breakouts(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float],
              period: int = 20) -> list[int]:
    if not len(highs) == len(lows) == len(closes):
        raise ValueError("highs, lows and closes must have equal length")
    up, lo, _ = donchian(highs, lows, period)
    out = []
    for i, c in enumerate(closes):
        if up[i] is not None and c > up[i]:
            out.append(1)
        elif lo[i] is not None and c < lo[i]:
            out.append(-1)
        else:
            out.append(0)
    return out


def width_pct(upper: Sequence[float | None], lower: Sequence[float | None],
              mid: Sequence[float | None]) -> list[float | None]:
    return [None if u is None or d is None or m is None or m <= 0 else (u - d) / m
            for u, d, m in zip(upper, lower, mid)]


def forward_returns(closes: Sequence[float], signals: Sequence[int], horizon: int = 8) -> dict:
    """Mean ``horizon``-bar forward return after long (+1) and short (-1) breakouts."""
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    longs, shorts = [], []
    for i, s in enumerate(signals):
        if s == 0 or i + horizon >= len(closes):
            continue
        r = closes[i + horizon] / closes[i] - 1
        (longs if s > 0 else shorts).append(r)

    def mean(xs):
        return sum(xs) / len(xs) if xs else None

    return {"long_n": len(longs), "long_mean": mean(longs), "short_n": len(shorts), "short_mean": mean(shorts)}


def load_hlc(path: str | Path):
    h, lo, c = [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                a, b, d = float(row["high"]), float(row["low"]), float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if all(math.isfinite(x) for x in (a, b, d)) and d > 0 and a >= b > 0:
                h.append(a)
                lo.append(b)
                c.append(d)
    return h, lo, c


def evaluate(paths: Sequence[str | Path], period: int = 20, horizon: int = 8) -> dict:
    ln = sn = 0
    ls = ss = 0.0
    base_n = 0
    base_sum = 0.0
    for p in paths:
        h, lo, c = load_hlc(p)
        if len(c) <= period + horizon:
            continue
        sig = breakouts(h, lo, c, period)
        fr = forward_returns(c, sig, horizon)
        ln += fr["long_n"]
        ls += (fr["long_mean"] or 0.0) * fr["long_n"]
        sn += fr["short_n"]
        ss += (fr["short_mean"] or 0.0) * fr["short_n"]
        for i in range(period, len(c) - horizon):
            base_sum += c[i + horizon] / c[i] - 1
            base_n += 1
    return {"period": period, "horizon": horizon, "all_bars_mean": base_sum / base_n if base_n else None,
            "long_n": ln, "long_mean": ls / ln if ln else None,
            "short_n": sn, "short_mean": ss / sn if sn else None}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Donchian breakout forward returns on Kraken bars (job #5363).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--period", type=int, default=20)
    ap.add_argument("--horizon", type=int, default=8)
    a = ap.parse_args(argv)
    print(json.dumps(evaluate(a.csv, a.period, a.horizon), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
