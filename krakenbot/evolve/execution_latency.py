"""Execution latency impact on paper strategy returns (jobs #5479/#4920/#6224).

Paper only, read-only on cached Kraken OHLC CSVs. The SMA crossover signal is known at the close
of bar ``i``. With ``delay = 0`` the paper engine's optimistic assumption is used: fill at that
same close. With ``delay = d >= 1`` the order is filled at the *open* of bar ``i + d`` (``d = 1`` is
"next bar open", the earliest realistic fill; larger values model a slow order path). Entries and
exits are delayed alike; an exit that would land after the last bar fills at the last close.
``fee`` is per side. ``latency_cost`` is the mean-return drop versus ``delay = 0``.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from pathlib import Path

Bar = tuple[float, float]  # open, close


def load_bars(path: str | Path) -> list[Bar]:
    out: list[Bar] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                o, c = float(row["open"]), float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(o) and math.isfinite(c) and o > 0 and c > 0:
                out.append((o, c))
    return out


def _sma(xs: Sequence[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(xs)
    run = 0.0
    for i, x in enumerate(xs):
        run += x
        if i >= n:
            run -= xs[i - n]
        if i >= n - 1:
            out[i] = run / n
    return out


def signals(closes: Sequence[float], fast: int = 10, slow: int = 30) -> list[tuple[int, int]]:
    """(entry signal bar, exit signal bar) pairs; an open trade exits on the last bar."""
    if not 1 <= fast < slow:
        raise ValueError("need 1 <= fast < slow")
    f, s = _sma(closes, fast), _sma(closes, slow)
    pairs, entry = [], None
    for i in range(1, len(closes)):
        if None in (f[i], s[i], f[i - 1], s[i - 1]):
            continue
        if entry is None and f[i - 1] <= s[i - 1] and f[i] > s[i]:
            entry = i
        elif entry is not None and f[i - 1] >= s[i - 1] and f[i] < s[i]:
            pairs.append((entry, i))
            entry = None
    if entry is not None and entry < len(closes) - 1:
        pairs.append((entry, len(closes) - 1))
    return pairs


def fill_price(bars: Sequence[Bar], i: int, delay: int) -> float:
    """Price for a signal on bar ``i``: same close if ``delay == 0`` else the open ``delay`` bars later."""
    if delay < 0:
        raise ValueError("delay must be >= 0")
    if delay == 0:
        return bars[i][1]
    j = i + delay
    return bars[j][0] if j < len(bars) else bars[-1][1]


def trade_returns(bars: Sequence[Bar], delay: int = 0, fast: int = 10, slow: int = 30,
                  fee: float = 0.0026) -> list[float]:
    closes = [b[1] for b in bars]
    out = []
    for i, j in signals(closes, fast, slow):
        if i + delay >= len(bars):
            continue
        buy = fill_price(bars, i, delay)
        sell = fill_price(bars, j, delay)
        out.append(sell * (1 - fee) / (buy * (1 + fee)) - 1)
    return out


def compare(paths: Sequence[str | Path], delays: Sequence[int] = (0, 1, 2, 4)) -> dict:
    data = [b for b in (load_bars(p) for p in paths) if len(b) > 40]
    out, base = {}, None
    for d in delays:
        rets = [r for b in data for r in trade_returns(b, d)]
        mean = sum(rets) / len(rets) if rets else 0.0
        base = mean if base is None else base
        out[f"delay_{d}"] = {"trades": len(rets), "mean": mean, "latency_cost": base - mean,
                             "win_rate": sum(r > 0 for r in rets) / len(rets) if rets else 0.0}
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="SMA trades under execution delay (job #5479).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
