"""Walk-forward paper backtest harness for mean-reversion variants (job #2578).

Paper only: closes in, statistics out. No orders, no network, no keys.

Variants (long-only, flat otherwise, fills at the bar close):

* ``zscore``  enter when the ``lookback`` z-score of close < -entry; exit
  when z > -exit_z or after ``max_hold`` bars.
* ``bband``   confirmation entry: the previous close was below the lower
  Bollinger band (``lookback``, ``entry`` std) and this close is back inside
  it; exit at the middle band or after ``max_hold`` bars. Unlike ``zscore``
  it waits for the dip to stop instead of buying into it.
* ``rsi``     enter when RSI(``lookback``) < 50 - 10 * entry; exit when RSI > 50
  or after ``max_hold`` bars.

Walk-forward: the series is cut into consecutive folds. For each fold the
parameter grid is scored only on the ``train`` bars before it, the best
parameter set is frozen, and the fold's ``test`` bars are traded with it
(indicators may look back into train bars, never forward). Out-of-sample
results are the concatenation of test folds, so nothing is tuned on the
data it is scored on.
"""

from __future__ import annotations

import itertools
import math
import statistics
from collections.abc import Sequence
from dataclasses import dataclass

__all__ = [
    "DEFAULT_GRID",
    "FoldResult",
    "Params",
    "TradeStats",
    "run_variant",
    "walk_forward",
]

PAPER_FEE = 0.0026


@dataclass(frozen=True)
class Params:
    variant: str
    lookback: int = 20
    entry: float = 2.0
    exit_z: float = 0.0
    max_hold: int = 24

    def __post_init__(self) -> None:
        if self.variant not in ("zscore", "bband", "rsi"):
            raise ValueError("variant must be zscore, bband or rsi")
        if self.lookback < 2 or self.max_hold < 1 or self.entry <= 0:
            raise ValueError("lookback >= 2, max_hold >= 1, entry > 0 required")


@dataclass(frozen=True)
class TradeStats:
    trades: int
    wins: int
    net_return: float  # compounded, after fees
    max_drawdown: float

    @property
    def score(self) -> float:
        return self.net_return - 0.5 * self.max_drawdown


DEFAULT_GRID = {
    "zscore": [Params("zscore", lb, e) for lb, e in itertools.product((20, 50), (1.5, 2.0, 2.5))],
    "bband": [Params("bband", lb, e) for lb, e in itertools.product((20, 50), (1.5, 2.0, 2.5))],
    "rsi": [Params("rsi", lb, e) for lb, e in itertools.product((2, 14), (1.0, 2.0, 3.0))],
}


def _zscores(c: Sequence[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(c)
    for i in range(n - 1, len(c)):
        w = c[i - n + 1 : i + 1]
        m = sum(w) / n
        sd = math.sqrt(sum((x - m) ** 2 for x in w) / n)
        out[i] = 0.0 if sd == 0 else (c[i] - m) / sd
    return out


def _rsi(c: Sequence[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(c)
    if len(c) <= n:
        return out
    gains = [max(0.0, c[i] - c[i - 1]) for i in range(1, len(c))]
    losses = [max(0.0, c[i - 1] - c[i]) for i in range(1, len(c))]
    ag = sum(gains[:n]) / n
    al = sum(losses[:n]) / n
    for i in range(n, len(c)):
        if i > n:
            ag = (ag * (n - 1) + gains[i - 1]) / n
            al = (al * (n - 1) + losses[i - 1]) / n
        out[i] = 100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al)
    return out


def _signals(c: Sequence[float], p: Params):
    """Per-bar (enter, exit) booleans computed from bars <= i only."""
    if p.variant == "rsi":
        r = _rsi(c, p.lookback)
        lo = 50.0 - 10.0 * p.entry
        return [(x is not None and x < lo, x is not None and x > 50.0) for x in r]
    z = _zscores(c, p.lookback)
    if p.variant == "zscore":
        return [(x is not None and x < -p.entry, x is not None and x > -p.exit_z) for x in z]
    # bband: below lower band == z < -entry; middle band == z >= 0
    out = []
    for i, x in enumerate(z):
        prev = z[i - 1] if i else None
        enter = x is not None and prev is not None and prev < -p.entry <= x
        out.append((enter, x is not None and x >= 0.0))
    return out


def run_variant(
    closes: Sequence[float], p: Params, start: int = 0, end: int | None = None, fee: float = PAPER_FEE
) -> TradeStats:
    """Trade bars [start, end) with params p; indicators may use bars < start."""
    c = [float(x) for x in closes]
    if any(not math.isfinite(x) or x <= 0 for x in c):
        raise ValueError("closes must be finite and > 0")
    end = len(c) if end is None else min(end, len(c))
    sig = _signals(c[:end], p)
    eq = peak = 1.0
    mdd = 0.0
    trades = wins = 0
    entry_px = None
    entry_i = 0
    for i in range(start, end):
        enter, leave = sig[i]
        if entry_px is None:
            if enter and i < end - 1:
                entry_px, entry_i = c[i], i
            continue
        mark = eq * (c[i] / entry_px) * (1 - fee) ** 2
        peak = max(peak, mark)
        mdd = max(mdd, (peak - mark) / peak)
        if leave or i - entry_i >= p.max_hold or i == end - 1:
            r = (c[i] / entry_px) * (1 - fee) ** 2
            eq *= r
            trades += 1
            wins += r > 1
            peak = max(peak, eq)
            entry_px = None
    return TradeStats(trades, wins, eq - 1.0, mdd)


@dataclass(frozen=True)
class FoldResult:
    train: tuple[int, int]
    test: tuple[int, int]
    params: Params
    in_sample: TradeStats
    out_of_sample: TradeStats


def walk_forward(
    closes: Sequence[float],
    variant: str,
    train: int,
    test: int,
    grid: Sequence[Params] | None = None,
    fee: float = PAPER_FEE,
) -> tuple[list[FoldResult], TradeStats]:
    """Rolling walk-forward. Returns per-fold results and the OOS aggregate."""
    if train < 10 or test < 2:
        raise ValueError("train >= 10 and test >= 2 required")
    grid = list(grid or DEFAULT_GRID[variant])
    if any(g.variant != variant for g in grid):
        raise ValueError("grid params must all use the requested variant")
    folds: list[FoldResult] = []
    start = train
    while start + test <= len(closes):
        tr = (start - train, start)
        scored = [(run_variant(closes, g, tr[0], tr[1], fee), g) for g in grid]
        best_stats, best = max(scored, key=lambda x: (x[0].score, -grid.index(x[1])))
        oos = run_variant(closes, best, start, start + test, fee)
        folds.append(FoldResult(tr, (start, start + test), best, best_stats, oos))
        start += test
    if not folds:
        raise ValueError("series too short for one train + test fold")
    eq = 1.0
    worst = 0.0
    for f in folds:
        eq *= 1.0 + f.out_of_sample.net_return
        worst = max(worst, f.out_of_sample.max_drawdown)
    agg = TradeStats(
        sum(f.out_of_sample.trades for f in folds),
        sum(f.out_of_sample.wins for f in folds),
        eq - 1.0,
        worst,
    )
    return folds, agg


def summary(closes: Sequence[float], train: int, test: int, fee: float = PAPER_FEE) -> dict:
    """OOS summary per variant (for reports; paper only)."""
    out = {}
    for v in ("zscore", "bband", "rsi"):
        folds, agg = walk_forward(closes, v, train, test, fee=fee)
        out[v] = {
            "folds": len(folds),
            "trades": agg.trades,
            "win_rate": agg.wins / agg.trades if agg.trades else 0.0,
            "oos_return": agg.net_return,
            "worst_fold_dd": agg.max_drawdown,
            "median_fold_return": statistics.median(f.out_of_sample.net_return for f in folds),
        }
    return out
