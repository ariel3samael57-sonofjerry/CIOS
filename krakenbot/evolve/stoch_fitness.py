"""Stochastic oscillator for paper evolve fitness (job #2564).

Paper only: offline OHLC in, a fitness number out. No orders, no network.

* ``stochastic``: slow stochastic %K / %D (``k_period`` high-low window,
  ``smooth`` SMA on raw %K, ``d_period`` SMA on %K).
* ``backtest``: long-only paper rule. Enter when %K crosses above %D while
  %K < ``oversold``; exit when %K crosses below %D while %K > ``overbought``
  or after ``max_hold`` bars. Fills at the bar close, ``fee`` per side.
* ``fitness``: net return minus ``dd_penalty`` x max drawdown, with a
  penalty when there are fewer than ``min_trades`` trades (an idle genome
  must not look good just because it never lost).
* ``make_evaluator``: adapter for ``EvolveRunner._evaluate_candidate``:
  takes a candidate dict of genome fields and returns its fitness.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, fields

__all__ = [
    "BacktestResult",
    "StochGenome",
    "backtest",
    "fitness",
    "make_evaluator",
    "stochastic",
]

PAPER_FEE = 0.0026  # Kraken taker fee per side, as used by the paper journal


@dataclass(frozen=True)
class StochGenome:
    k_period: int = 14
    smooth: int = 3
    d_period: int = 3
    oversold: float = 20.0
    overbought: float = 80.0
    max_hold: int = 48

    def __post_init__(self) -> None:
        if self.k_period < 2 or self.smooth < 1 or self.d_period < 1 or self.max_hold < 1:
            raise ValueError("k_period >= 2, smooth >= 1, d_period >= 1, max_hold >= 1")
        if not 0.0 <= self.oversold < self.overbought <= 100.0:
            raise ValueError("need 0 <= oversold < overbought <= 100")

    @classmethod
    def from_dict(cls, d: dict) -> StochGenome:
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in names})


def _sma(xs: list[float | None], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(xs)
    for i in range(len(xs)):
        w = xs[i - n + 1 : i + 1] if i >= n - 1 else []
        if len(w) == n and all(x is not None for x in w):
            out[i] = sum(w) / n
    return out


def stochastic(highs, lows, closes, k_period=14, smooth=3, d_period=3):
    """Return (%K, %D) lists aligned with input (None during warm-up).

    A window with zero range (high == low) gives raw %K = 50.
    """
    h = [float(x) for x in highs]
    lo = [float(x) for x in lows]
    c = [float(x) for x in closes]
    if not len(h) == len(lo) == len(c):
        raise ValueError("highs, lows and closes must have equal length")
    if any(not math.isfinite(x) for x in h + lo + c):
        raise ValueError("OHLC must be finite")
    raw: list[float | None] = [None] * len(c)
    for i in range(k_period - 1, len(c)):
        hh = max(h[i - k_period + 1 : i + 1])
        ll = min(lo[i - k_period + 1 : i + 1])
        raw[i] = 50.0 if hh == ll else 100.0 * (c[i] - ll) / (hh - ll)
    k = _sma(raw, smooth)
    d = _sma(k, d_period)
    return k, d


@dataclass(frozen=True)
class BacktestResult:
    trades: int
    wins: int
    net_return: float
    max_drawdown: float
    exposure: float

    def as_dict(self) -> dict:
        return asdict(self)


def backtest(highs, lows, closes, g: StochGenome | None = None, fee: float = PAPER_FEE) -> BacktestResult:
    g = g or StochGenome()
    c = [float(x) for x in closes]
    k, d = stochastic(highs, lows, c, g.k_period, g.smooth, g.d_period)
    equity = 1.0
    peak = 1.0
    mdd = 0.0
    trades = wins = in_bars = 0
    entry_px = None
    entry_i = 0
    for i in range(1, len(c)):
        if None in (k[i], d[i], k[i - 1], d[i - 1]):
            continue
        up = k[i - 1] <= d[i - 1] and k[i] > d[i]
        dn = k[i - 1] >= d[i - 1] and k[i] < d[i]
        if entry_px is None:
            if up and k[i] < g.oversold:
                entry_px, entry_i = c[i], i
        else:
            in_bars += 1
            mark = equity * (c[i] / entry_px) * (1 - fee) ** 2
            peak = max(peak, mark)
            mdd = max(mdd, (peak - mark) / peak)
            if (dn and k[i] > g.overbought) or i - entry_i >= g.max_hold:
                r = (c[i] / entry_px) * (1 - fee) ** 2
                equity *= r
                trades += 1
                wins += r > 1
                peak = max(peak, equity)
                entry_px = None
    if entry_px is not None:  # close any open paper position at the last bar
        r = (c[-1] / entry_px) * (1 - fee) ** 2
        equity *= r
        trades += 1
        wins += r > 1
        mdd = max(mdd, (peak - equity) / peak)
    return BacktestResult(trades, wins, equity - 1.0, mdd, in_bars / max(1, len(c) - 1))


def fitness(res: BacktestResult, dd_penalty: float = 0.5, min_trades: int = 5) -> float:
    score = res.net_return - dd_penalty * res.max_drawdown
    if res.trades < min_trades:
        score -= 0.01 * (min_trades - res.trades)
    return score


def make_evaluator(
    ohlc: Sequence[Sequence[float]], fee: float = PAPER_FEE, **fit_kw
) -> Callable[[dict], float]:
    """Evaluator over rows ``[time, open, high, low, close, ...]``.

    Invalid genomes score ``-inf`` so the runner never selects them.
    """
    highs = [r[2] for r in ohlc]
    lows = [r[3] for r in ohlc]
    closes = [r[4] for r in ohlc]

    def evaluate(candidate: dict) -> float:
        try:
            g = StochGenome.from_dict(candidate)
        except (TypeError, ValueError):
            return float("-inf")
        return fitness(backtest(highs, lows, closes, g, fee), **fit_kw)

    return evaluate
