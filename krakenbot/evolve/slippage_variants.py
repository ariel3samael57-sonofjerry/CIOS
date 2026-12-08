"""Slippage model variants for the paper backtest (jobs #5036/#4652/#4848).

Paper only, read-only on cached Kraken OHLC CSVs. The existing slippage code on main is C only
and untested; this module is a small Python harness that replays the same SMA fast/slow
crossover trades under different fill-cost models so the cost of a model choice is visible.

Models (``Model.kind``), each returns a per-side fractional slippage for one bar:
  ``none``    zero
  ``fixed``   ``param`` basis points of price
  ``range``   ``param`` x the bar's (high - low) / close  (wild bars cost more)
  ``impact``  ``param`` x sqrt(order notional / bar quote volume)  (square-root market impact,
              capped at ``cap``; thin bars cost more)

Fills: a buy pays ``close * (1 + fee + slip)``, a sell receives ``close * (1 - fee - slip)``.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

Bar = tuple[float, float, float, float]  # high, low, close, volume (base units)
KINDS = ("none", "fixed", "range", "impact")


@dataclass(frozen=True)
class Model:
    name: str
    kind: str = "none"
    param: float = 0.0
    cap: float = 0.05

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"unknown kind {self.kind!r}")
        if self.param < 0 or not 0 < self.cap <= 1:
            raise ValueError("param must be >= 0 and cap in (0, 1]")


def slip(model: Model, bar: Bar, notional: float = 1000.0) -> float:
    """Per-side fractional slippage for an order of ``notional`` quote currency in ``bar``."""
    high, low, close, volume = bar
    if model.kind == "none":
        return 0.0
    if model.kind == "fixed":
        return model.param / 10_000.0
    if model.kind == "range":
        return min(model.cap, model.param * (high - low) / close)
    quote_vol = volume * close
    if quote_vol <= 0:
        return model.cap
    return min(model.cap, model.param * math.sqrt(notional / quote_vol))


def load_bars(path: str | Path) -> list[Bar]:
    out: list[Bar] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                h, lo, c, v = (float(row[k]) for k in ("high", "low", "close", "volume"))
            except (KeyError, TypeError, ValueError):
                continue
            if all(math.isfinite(x) for x in (h, lo, c, v)) and c > 0 and h >= lo > 0 and v >= 0:
                out.append((h, lo, c, v))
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


def crossover_pairs(closes: Sequence[float], fast: int = 10, slow: int = 30) -> list[tuple[int, int]]:
    """(entry bar, exit bar) for long-only SMA crossovers; an open trade exits on the last bar."""
    if not 1 <= fast < slow:
        raise ValueError("need 1 <= fast < slow")
    f, s = _sma(closes, fast), _sma(closes, slow)
    pairs: list[tuple[int, int]] = []
    entry = None
    for i in range(1, len(closes)):
        if None in (f[i], s[i], f[i - 1], s[i - 1]):
            continue
        up = f[i - 1] <= s[i - 1] and f[i] > s[i]
        down = f[i - 1] >= s[i - 1] and f[i] < s[i]
        if entry is None and up:
            entry = i
        elif entry is not None and down:
            pairs.append((entry, i))
            entry = None
    if entry is not None and entry < len(closes) - 1:
        pairs.append((entry, len(closes) - 1))
    return pairs


def trade_returns(bars: Sequence[Bar], model: Model, fast: int = 10, slow: int = 30,
                  fee: float = 0.0026, notional: float = 1000.0) -> list[float]:
    closes = [b[2] for b in bars]
    out = []
    for i, j in crossover_pairs(closes, fast, slow):
        buy = closes[i] * (1 + fee + slip(model, bars[i], notional))
        sell = closes[j] * (1 - fee - slip(model, bars[j], notional))
        out.append(sell / buy - 1)
    return out


DEFAULT_MODELS = (
    Model("none"),
    Model("fixed_5bps", "fixed", 5.0),
    Model("fixed_10bps", "fixed", 10.0),
    Model("range_0.1", "range", 0.1),
    Model("impact_0.01", "impact", 0.01),
    Model("impact_0.1", "impact", 0.1),
)


def compare(paths: Sequence[str | Path], models: Sequence[Model] = DEFAULT_MODELS,
            notional: float = 1000.0) -> dict:
    all_bars = [b for b in (load_bars(p) for p in paths) if len(b) > 40]
    out = {}
    base = None
    for m in models:
        rets = [r for b in all_bars for r in trade_returns(b, m, notional=notional)]
        mean = sum(rets) / len(rets) if rets else 0.0
        base = mean if base is None else base
        out[m.name] = {"trades": len(rets), "mean": mean, "extra_cost_vs_first": base - mean,
                       "win_rate": sum(r > 0 for r in rets) / len(rets) if rets else 0.0}
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="SMA trades under slippage model variants (job #5036).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--notional", type=float, default=1000.0, help="order size in quote currency")
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv, notional=a.notional), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
