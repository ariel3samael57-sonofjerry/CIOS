"""Trailing-stop variants and a comparison harness for paper krakenbot (job #4660).

Paper only: replays cached OHLC bars, never places orders, read-only on the
CSVs. Long-only spot model; every variant is run from the *same* entries so
differences come from the exit rule alone.

Variants (``Variant.kind``):
  ``fixed``     stop = highest_high * (1 - pct)
  ``atr``       chandelier: stop = highest_high - mult * ATR(period)
  ``breakeven`` fixed initial stop; once the high reaches +arm_pct the stop
                moves to entry (plus fees) and then trails by ``pct``
  ``hold``      no stop, exit after ``max_bars`` (baseline)

Bar semantics (conservative, no look-ahead): the stop in force during a bar
was set from earlier bars only. If the bar opens below it the fill is at the
open (gap); else if the low touches it the fill is at the stop. The bar's own
high only moves the stop for the *next* bar. Every variant also exits at the
close of bar ``entry + max_bars``. ``fee`` is charged per side as a fraction.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

KINDS = ("fixed", "atr", "breakeven", "hold")


@dataclass(frozen=True)
class Variant:
    name: str
    kind: str
    pct: float = 0.02        # trail / initial stop distance (fraction of price)
    atr_mult: float = 3.0
    atr_period: int = 14
    arm_pct: float = 0.01    # breakeven: profit that arms the move to entry
    max_bars: int = 96

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"unknown kind {self.kind!r}")
        if not (0 < self.pct < 1):
            raise ValueError("pct must be in (0, 1)")
        if self.atr_mult <= 0 or self.atr_period < 1 or self.max_bars < 1:
            raise ValueError("atr_mult, atr_period and max_bars must be positive")
        if self.arm_pct <= 0:
            raise ValueError("arm_pct must be positive")


@dataclass(frozen=True)
class Exit:
    index: int
    price: float
    reason: str   # stop | time | end


def atr_series(h: Sequence[float], lo: Sequence[float], c: Sequence[float],
               period: int) -> list[float | None]:
    """Wilder ATR; ``None`` until ``period`` true ranges exist."""
    out: list[float | None] = [None] * len(c)
    tr = []
    atr = None
    for i in range(len(c)):
        t = h[i] - lo[i] if i == 0 else max(h[i] - lo[i], abs(h[i] - c[i - 1]), abs(lo[i] - c[i - 1]))
        tr.append(t)
        if i + 1 == period:
            atr = sum(tr) / period
        elif i + 1 > period:
            atr = (atr * (period - 1) + t) / period
        out[i] = atr
    return out


def run_trade(o: Sequence[float], h: Sequence[float], lo: Sequence[float],
              c: Sequence[float], atr: Sequence[float | None], entry: int,
              v: Variant, fee: float = 0.0) -> Exit:
    """Enter long at the close of bar ``entry``; return how and when it ends."""
    n = len(c)
    px = c[entry]
    last = min(entry + v.max_bars, n - 1)
    peak = px
    stop = None
    if v.kind in ("fixed", "breakeven"):
        stop = px * (1 - v.pct)
    elif v.kind == "atr" and atr[entry] is not None:
        stop = px - v.atr_mult * atr[entry]
    armed = False
    for i in range(entry + 1, last + 1):
        if stop is not None:
            if o[i] <= stop:
                return Exit(i, o[i], "stop")
            if lo[i] <= stop:
                return Exit(i, stop, "stop")
        peak = max(peak, h[i])
        if v.kind == "fixed":
            stop = peak * (1 - v.pct)
        elif v.kind == "atr" and atr[i] is not None:
            stop = peak - v.atr_mult * atr[i]
        elif v.kind == "breakeven":
            if not armed and peak >= px * (1 + v.arm_pct):
                armed = True
            if armed:
                be = px * (1 + 2 * fee)
                stop = max(be, peak * (1 - v.pct), stop)
    return Exit(last, c[last], "time" if last == entry + v.max_bars else "end")


def net_return(entry_px: float, exit_px: float, fee: float) -> float:
    """Round-trip net return fraction with ``fee`` charged on each side."""
    return (exit_px * (1 - fee)) / (entry_px * (1 + fee)) - 1.0


def compare(o, h, lo, c, variants: Sequence[Variant], every: int = 96,
            warmup: int = 50, fee: float = 0.0026) -> dict:
    """Run every variant from the same entries (one every ``every`` bars)."""
    n = len(c)
    if not (len(o) == len(h) == len(lo) == n):
        raise ValueError("open/high/low/close must have equal length")
    if every < 1 or warmup < 0:
        raise ValueError("every must be >= 1 and warmup >= 0")
    cache = {}
    res = {}
    entries = list(range(warmup, n - 1, every))
    for v in variants:
        if v.atr_period not in cache:
            cache[v.atr_period] = atr_series(h, lo, c, v.atr_period)
        rets, holds, reasons = [], [], {}
        for e in entries:
            ex = run_trade(o, h, lo, c, cache[v.atr_period], e, v, fee)
            rets.append(net_return(c[e], ex.price, fee))
            holds.append(ex.index - e)
            reasons[ex.reason] = reasons.get(ex.reason, 0) + 1
        k = len(rets)
        res[v.name] = {
            "trades": k,
            "mean_net_return": sum(rets) / k if k else 0.0,
            "win_rate": sum(1 for r in rets if r > 0) / k if k else 0.0,
            "worst": min(rets) if rets else 0.0,
            "avg_hold_bars": sum(holds) / k if k else 0.0,
            "exits": reasons,
        }
    return res


DEFAULT_VARIANTS = (
    Variant("hold-96", "hold"),
    Variant("fixed-1%", "fixed", pct=0.01),
    Variant("fixed-2%", "fixed", pct=0.02),
    Variant("fixed-4%", "fixed", pct=0.04),
    Variant("atr-2x", "atr", atr_mult=2.0),
    Variant("atr-3x", "atr", atr_mult=3.0),
    Variant("breakeven-2%", "breakeven", pct=0.02, arm_pct=0.01),
)


def load_csv(path: str | Path):
    """Kraken OHLC cache CSV -> (o, h, lo, c); skips malformed rows."""
    o, h, lo, c = [], [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                vals = [float(row[k]) for k in ("open", "high", "low", "close")]
            except (KeyError, TypeError, ValueError):
                continue
            if not all(math.isfinite(x) and x > 0 for x in vals) or vals[1] < vals[2]:
                continue
            for lst, x in zip((o, h, lo, c), vals):
                lst.append(x)
    return o, h, lo, c


def pooled(paths: Sequence[str | Path], variants=DEFAULT_VARIANTS, **kw) -> dict:
    """Trade-weighted pool of per-file comparisons."""
    tot: dict[str, dict] = {}
    files = 0
    for p in paths:
        o, h, lo, c = load_csv(p)
        if len(c) < 200:
            continue
        files += 1
        for name, r in compare(o, h, lo, c, variants, **kw).items():
            t = tot.setdefault(name, {"trades": 0, "sum": 0.0, "wins": 0.0, "hold": 0.0,
                                      "worst": 0.0, "exits": {}})
            k = r["trades"]
            t["trades"] += k
            t["sum"] += r["mean_net_return"] * k
            t["wins"] += r["win_rate"] * k
            t["hold"] += r["avg_hold_bars"] * k
            t["worst"] = min(t["worst"], r["worst"])
            for key, val in r["exits"].items():
                t["exits"][key] = t["exits"].get(key, 0) + val
    out = {}
    for name, t in tot.items():
        k = t["trades"]
        out[name] = {"trades": k,
                     "mean_net_return": t["sum"] / k if k else 0.0,
                     "win_rate": t["wins"] / k if k else 0.0,
                     "avg_hold_bars": t["hold"] / k if k else 0.0,
                     "worst": t["worst"], "exits": t["exits"]}
    return {"files": files, "variants": out}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--every", type=int, default=96)
    ap.add_argument("--fee", type=float, default=0.0026)
    a = ap.parse_args(argv)
    print(json.dumps(pooled(a.csv, every=a.every, fee=a.fee), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
