"""Multi-timeframe alignment filter for paper evolve (job #3590/#3653).

Paper only, pure functions over bars. Higher timeframes are built by grouping
``factor`` consecutive base bars from the start of the series. A higher bar is
only usable from the base bar AFTER it completes, so no value ever depends on
a bar that has not closed (``test_no_lookahead`` checks truncation invariance).

Trend state per timeframe: +1 if close > EMA(period) and the EMA is rising,
-1 if close < EMA and the EMA is falling, else 0. ``alignment`` is the mean of
the base state and the latest completed higher-timeframe states, in [-1, 1];
``allow_long`` / ``allow_short`` gate entries on a minimum agreement.
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Sequence
from pathlib import Path

DEFAULT_FACTORS = (4, 16)       # 15m base -> 1h, 4h


def ema(values: Sequence[float], period: int) -> list[float]:
    if period < 1:
        raise ValueError("period must be >= 1")
    k = 2.0 / (period + 1)
    out: list[float] = []
    for i, v in enumerate(values):
        out.append(v if i == 0 else out[-1] + k * (v - out[-1]))
    return out


def trend_states(closes: Sequence[float], period: int = 20) -> list[int]:
    e = ema(closes, period)
    out = [0] * len(closes)
    for i in range(1, len(closes)):
        if closes[i] > e[i] and e[i] > e[i - 1]:
            out[i] = 1
        elif closes[i] < e[i] and e[i] < e[i - 1]:
            out[i] = -1
    return out


def resample_closes(closes: Sequence[float], factor: int) -> list[float]:
    """Close of each *complete* group of ``factor`` base bars."""
    if factor < 1:
        raise ValueError("factor must be >= 1")
    return [closes[k * factor + factor - 1] for k in range(len(closes) // factor)]


def alignment(closes: Sequence[float], factors: Sequence[int] = DEFAULT_FACTORS,
              period: int = 20) -> list[float]:
    """Per-base-bar agreement score in [-1, 1] (0.0 while history is short)."""
    n = len(closes)
    base = trend_states(closes, period)
    htf = [(f, trend_states(resample_closes(closes, f), period)) for f in factors]
    out = [0.0] * n
    for i in range(n):
        parts = [base[i]]
        for f, states in htf:
            done = (i + 1) // f          # higher bars fully completed by bar i
            parts.append(states[done - 1] if done >= 1 else 0)
        out[i] = sum(parts) / len(parts)
    return out


def allow_long(score: float, min_score: float = 1.0) -> bool:
    return score >= min_score


def allow_short(score: float, min_score: float = 1.0) -> bool:
    return score <= -min_score


def forward_returns(closes: Sequence[float], horizon: int) -> list[float | None]:
    n = len(closes)
    return [closes[i + horizon] / closes[i] - 1 if i + horizon < n else None for i in range(n)]


def evaluate(closes: Sequence[float], factors: Sequence[int] = DEFAULT_FACTORS,
             period: int = 20, horizon: int = 16, min_score: float = 1.0) -> dict:
    """Mean forward return of all bars vs bars passing the long / short gates."""
    sc = alignment(closes, factors, period)
    fr = forward_returns(closes, horizon)
    warm = max(factors) * period
    buckets = {"all": [], "long_aligned": [], "short_aligned": [], "not_aligned": []}
    for i in range(warm, len(closes)):
        if fr[i] is None:
            continue
        buckets["all"].append(fr[i])
        if allow_long(sc[i], min_score):
            buckets["long_aligned"].append(fr[i])
        elif allow_short(sc[i], min_score):
            buckets["short_aligned"].append(fr[i])
        else:
            buckets["not_aligned"].append(fr[i])
    return {k: {"n": len(v), "mean": sum(v) / len(v) if v else None,
                "hit_up": sum(1 for x in v if x > 0) / len(v) if v else None}
            for k, v in buckets.items()}


def load_closes(path: str | Path) -> list[float]:
    import csv
    out: list[float] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                x = float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(x) and x > 0:
                out.append(x)
    return out


def pooled(paths: Sequence[str | Path], **kw) -> dict:
    tot: dict[str, list] = {}
    files = 0
    for p in paths:
        closes = load_closes(p)
        if len(closes) < max(kw.get("factors", DEFAULT_FACTORS)) * kw.get("period", 20) + 200:
            continue
        files += 1
        for k, v in evaluate(closes, **kw).items():
            t = tot.setdefault(k, [0, 0.0, 0.0])
            if v["n"]:
                t[0] += v["n"]
                t[1] += v["mean"] * v["n"]
                t[2] += v["hit_up"] * v["n"]
    return {"files": files, **{k: {"n": t[0],
            "mean": t[1] / t[0] if t[0] else None,
            "hit_up": t[2] / t[0] if t[0] else None} for k, t in tot.items()}}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--horizon", type=int, default=16)
    ap.add_argument("--period", type=int, default=20)
    ap.add_argument("--min-score", type=float, default=1.0)
    a = ap.parse_args(argv)
    print(json.dumps(pooled(a.csv, horizon=a.horizon, period=a.period,
                            min_score=a.min_score), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
