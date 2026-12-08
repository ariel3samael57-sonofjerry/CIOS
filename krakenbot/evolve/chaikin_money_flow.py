"""Chaikin money flow for paper krakenbot (jobs #5421/#5237/#4922).

Paper only, read-only. Main has no Chaikin code. ``CMF(n) = sum(MFV, n) / sum(volume, n)`` where
the money-flow multiplier is ``((close - low) - (high - close)) / (high - low)`` (0 on a zero-range
bar) and ``MFV = multiplier * volume``. Range is [-1, 1]; positive means closes near the high on
volume (accumulation).

``money_flow_multiplier``, ``cmf(highs, lows, closes, volumes, period)`` (None until ``period``
bars exist, None where the window has zero volume), ``evaluate`` (forward return after CMF above /
below a threshold).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from pathlib import Path


def money_flow_multiplier(high: float, low: float, close: float) -> float:
    if high < low:
        raise ValueError("high must be >= low")
    if high == low:
        return 0.0
    return ((close - low) - (high - close)) / (high - low)


def cmf(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float],
        volumes: Sequence[float], period: int = 20) -> list[float | None]:
    if period < 1:
        raise ValueError("period must be >= 1")
    n = len(closes)
    if not len(highs) == len(lows) == len(volumes) == n:
        raise ValueError("inputs must have equal length")
    if any(v < 0 for v in volumes):
        raise ValueError("volumes must be >= 0")
    mfv = [money_flow_multiplier(h, lo, c) * v for h, lo, c, v in zip(highs, lows, closes, volumes)]
    out: list[float | None] = [None] * n
    for i in range(period - 1, n):
        vol = sum(volumes[i - period + 1:i + 1])
        out[i] = sum(mfv[i - period + 1:i + 1]) / vol if vol > 0 else None
    return out


def load_hlcv(path: str | Path):
    h, lo, c, v = [], [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                a, b, d, e = (float(row[k]) for k in ("high", "low", "close", "volume"))
            except (KeyError, TypeError, ValueError):
                continue
            if all(math.isfinite(x) for x in (a, b, d, e)) and d > 0 and a >= b > 0 and e >= 0:
                h.append(a)
                lo.append(b)
                c.append(d)
                v.append(e)
    return h, lo, c, v


def evaluate(paths: Sequence[str | Path], period: int = 20, threshold: float = 0.1,
             horizon: int = 8) -> dict:
    """Mean raw ``horizon``-bar forward return when CMF > +threshold, < -threshold, and on all bars."""
    if horizon < 1 or threshold < 0:
        raise ValueError("horizon must be >= 1 and threshold >= 0")
    buckets = {"high": [0, 0.0], "low": [0, 0.0], "all": [0, 0.0]}
    for p in paths:
        h, lo, c, v = load_hlcv(p)
        if len(c) <= period + horizon:
            continue
        m = cmf(h, lo, c, v, period)
        for i in range(period - 1, len(c) - horizon):
            if m[i] is None:
                continue
            r = c[i + horizon] / c[i] - 1
            buckets["all"][0] += 1
            buckets["all"][1] += r
            if m[i] > threshold:
                buckets["high"][0] += 1
                buckets["high"][1] += r
            elif m[i] < -threshold:
                buckets["low"][0] += 1
                buckets["low"][1] += r
    return {"period": period, "threshold": threshold, "horizon": horizon,
            **{f"{k}_n": n for k, (n, _) in buckets.items()},
            **{f"{k}_mean": (s / n if n else None) for k, (n, s) in buckets.items()}}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chaikin money flow vs forward returns (job #5421).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--period", type=int, default=20)
    ap.add_argument("--threshold", type=float, default=0.1)
    ap.add_argument("--horizon", type=int, default=8)
    a = ap.parse_args(argv)
    print(json.dumps(evaluate(a.csv, a.period, a.threshold, a.horizon), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
