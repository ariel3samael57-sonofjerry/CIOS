"""Fee-level sensitivity report for paper strategies (jobs #6016/#4878/#5181).

Paper only, read-only on cached Kraken OHLC CSVs. Replays long-only SMA crossover trades gross of
fees, then charges each fee level per side, so the effect of the fee tier (or a maker/taker mix) on
the same trades is explicit. ``effective_fee`` blends a maker and a taker rate by the share of orders
that rest on the book. ``breakeven_fee`` is the per-side fee at which the mean net trade return is 0.

Fee levels are inputs, not a copy of any exchange schedule: check the venue's current table before
using them as real costs. The repo convention is 0.26% per side.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Mapping, Sequence
from pathlib import Path

DEFAULT_LEVELS: Mapping[str, float] = {"0.40pct": 0.0040, "0.26pct": 0.0026, "0.16pct": 0.0016,
                                       "0.10pct": 0.0010, "0.00pct": 0.0}


def effective_fee(maker: float, taker: float, maker_share: float) -> float:
    if not 0 <= maker_share <= 1 or maker < 0 or taker < 0:
        raise ValueError("fees must be >= 0 and maker_share in [0, 1]")
    return maker_share * maker + (1 - maker_share) * taker


def net_return(entry: float, exit_: float, fee: float) -> float:
    return exit_ * (1 - fee) / (entry * (1 + fee)) - 1


def breakeven_fee(gross: Sequence[tuple[float, float]]) -> float | None:
    """Per-side fee where mean net return is 0 (bisection); None if gross mean is <= 0."""
    if not gross:
        return None

    def mean_net(fee: float) -> float:
        return sum(net_return(e, x, fee) for e, x in gross) / len(gross)

    if mean_net(0.0) <= 0:
        return None
    lo, hi = 0.0, 0.5
    for _ in range(60):
        mid = (lo + hi) / 2
        if mean_net(mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo


def load_closes(path: str | Path) -> list[float]:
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


def sma_round_trips(closes: Sequence[float], fast: int = 10, slow: int = 30) -> list[tuple[float, float]]:
    """(entry price, exit price) for each long-only SMA crossover trade; an open trade exits at the last close."""
    if not 1 <= fast < slow:
        raise ValueError("need 1 <= fast < slow")
    cs = [0.0]
    for c in closes:
        cs.append(cs[-1] + c)
    out, prev, entry = [], None, None
    for i in range(slow - 1, len(closes)):
        f = (cs[i + 1] - cs[i + 1 - fast]) / fast
        s = (cs[i + 1] - cs[i + 1 - slow]) / slow
        if prev is not None:
            if entry is None and prev[0] <= prev[1] and f > s:
                entry = closes[i]
            elif entry is not None and prev[0] >= prev[1] and f < s:
                out.append((entry, closes[i]))
                entry = None
        prev = (f, s)
    if entry is not None and entry != closes[-1]:
        out.append((entry, closes[-1]))
    return out


def report(paths: Sequence[str | Path], levels: Mapping[str, float] = DEFAULT_LEVELS) -> dict:
    trades: list[tuple[float, float]] = []
    for p in paths:
        c = load_closes(p)
        if len(c) > 40:
            trades.extend(sma_round_trips(c))
    if not trades:
        return {"trades": 0}
    out = {"trades": len(trades), "gross_mean": sum(x / e - 1 for e, x in trades) / len(trades),
           "breakeven_fee": breakeven_fee(trades), "levels": {}}
    for name, fee in levels.items():
        rets = [net_return(e, x, fee) for e, x in trades]
        out["levels"][name] = {"mean": sum(rets) / len(rets), "win_rate": sum(r > 0 for r in rets) / len(rets)}
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="SMA trades across fee levels (job #6016).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    a = ap.parse_args(argv)
    print(json.dumps(report(a.csv), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
