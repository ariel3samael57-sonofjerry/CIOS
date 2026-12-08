"""Volatility-adjusted position sizing simulator for paper krakenbot (jobs #6037/#5490).

Paper only, read-only on cached OHLC CSVs. ``vol_target.py`` only returns a size for one
volatility reading; this replays real trades through an equity curve to see what sizing does.

Trades are long-only SMA fast/slow crossovers (entry/exit at the bar close, ``fee`` per side).
Each trade records the ATR% (mean true range of the last ``atr_period`` bars / close) known at
entry. Trades from all files are replayed in exit-time order, each sized as a fraction of the
equity at that moment (trades are treated as sequential, so overlapping positions are not
modelled). Two rules are compared at equal *average* exposure so the difference is the sizing
shape, not leverage:

* ``fixed``  - the same fraction every trade
* ``invvol`` - ``min(max_f, risk / atr_pct)``: smaller when the market is wild
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Trade:
    exit_ts: float
    ret: float       # net return of one unit of notional
    atr_pct: float   # ATR / close at entry


def load_bars(path: str | Path) -> list[tuple[float, float, float, float]]:
    """(ts, high, low, close) rows; malformed or non-positive rows are skipped."""
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                ts, h, lo, c = (float(row[k]) for k in ("ts", "high", "low", "close"))
            except (KeyError, TypeError, ValueError):
                continue
            if all(math.isfinite(x) for x in (ts, h, lo, c)) and c > 0 and h >= lo > 0:
                out.append((ts, h, lo, c))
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


def sma_trades(bars: Sequence[tuple[float, float, float, float]], fast: int = 10, slow: int = 30,
               atr_period: int = 14, fee: float = 0.0026) -> list[Trade]:
    if not 1 <= fast < slow or atr_period < 1:
        raise ValueError("need 1 <= fast < slow and atr_period >= 1")
    closes = [b[3] for b in bars]
    tr = [bars[0][1] - bars[0][2]] + [
        max(bars[i][1] - bars[i][2], abs(bars[i][1] - closes[i - 1]), abs(bars[i][2] - closes[i - 1]))
        for i in range(1, len(bars))
    ]
    atr = _sma(tr, atr_period)
    f, s = _sma(closes, fast), _sma(closes, slow)
    trades: list[Trade] = []
    entry = None
    for i in range(1, len(bars)):
        if None in (f[i], s[i], f[i - 1], s[i - 1]):
            continue
        up = f[i - 1] <= s[i - 1] and f[i] > s[i]
        down = f[i - 1] >= s[i - 1] and f[i] < s[i]
        if entry is None and up and atr[i] is not None:
            entry = (closes[i], atr[i] / closes[i])
        elif entry is not None and down:
            trades.append(Trade(bars[i][0], closes[i] * (1 - fee) / (entry[0] * (1 + fee)) - 1, entry[1]))
            entry = None
    return trades


def invvol_fraction(atr_pct: float, risk: float = 0.005, max_f: float = 1.0) -> float:
    if risk <= 0 or max_f <= 0:
        raise ValueError("risk and max_f must be positive")
    return max_f if atr_pct <= 0 else min(max_f, risk / atr_pct)


def replay(trades: Sequence[Trade], fractions: Sequence[float]) -> dict:
    """Equity curve from sequential trades sized by ``fractions`` (same order as ``trades``)."""
    if len(trades) != len(fractions):
        raise ValueError("one fraction per trade")
    eq, peak, max_dd, worst = 1.0, 1.0, 0.0, 0.0
    for t, fr in zip(trades, fractions):
        if not 0 <= fr <= 1:
            raise ValueError("fractions must be in [0, 1]")
        step = fr * t.ret
        worst = min(worst, step)
        eq *= 1 + step
        peak = max(peak, eq)
        max_dd = max(max_dd, 1 - eq / peak)
    return {"final_equity": eq, "max_drawdown": max_dd, "worst_trade": worst, "trades": len(trades)}


def compare(trades: Sequence[Trade], risk: float = 0.005, max_f: float = 1.0) -> dict:
    """Fixed vs inverse-vol at equal average exposure, trades replayed in exit order."""
    if not trades:
        raise ValueError("no trades")
    ordered = sorted(trades, key=lambda t: t.exit_ts)
    inv = [invvol_fraction(t.atr_pct, risk, max_f) for t in ordered]
    mean_f = sum(inv) / len(inv)
    return {"mean_exposure": mean_f,
            "fixed": replay(ordered, [mean_f] * len(ordered)),
            "invvol": replay(ordered, inv)}


def run(paths: Sequence[str | Path], fast: int = 10, slow: int = 30, risk: float = 0.005) -> dict:
    trades: list[Trade] = []
    for p in paths:
        trades.extend(sma_trades(load_bars(p), fast, slow))
    return {"trades": len(trades), **compare(trades, risk)} if trades else {"trades": 0}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fixed vs inverse-vol sizing on real SMA trades (job #6037).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--fast", type=int, default=10)
    ap.add_argument("--slow", type=int, default=30)
    ap.add_argument("--risk", type=float, default=0.005, help="ATR%% scale: size = risk / atr_pct")
    a = ap.parse_args(argv)
    print(json.dumps(run(a.csv, a.fast, a.slow, a.risk), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
