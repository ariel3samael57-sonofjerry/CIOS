"""Partial profit-target scaling rules for paper krakenbot (jobs #5114/#4767/#5798).

Paper only, read-only on cached OHLC CSVs. ``trailing_stop_variants`` compares full-exit stop
rules; this adds scale-out: sell ``frac`` of the position when the high reaches
``entry * (1 + target)`` and let the rest ride a trailing stop, optionally moved to break-even
once the first leg is sold.

Bar semantics (conservative, no look-ahead): the stop in force during a bar comes from earlier
bars. If the bar opens at or below it, the fill is at the open; else if the low touches it the
fill is at the stop, and the stop wins over a target hit in the same bar. The target is a limit:
filled at ``max(target, open)``. The bar's own high only raises the stop for the next bar.
Every trade also exits at the close of bar ``entry + max_bars``. ``fee`` is per side.
Entries are SMA fast/slow cross-ups (close of the cross bar), one trade at a time.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

Bar = tuple[float, float, float, float]  # open, high, low, close


@dataclass(frozen=True)
class Rule:
    name: str
    target: float = 0.02      # first-leg profit target as a fraction of entry
    frac: float = 0.5         # fraction of the position sold at the target (0 = no scale-out)
    trail: float = 0.02       # trailing stop distance from the highest high
    breakeven: bool = True    # after the first leg, stop never below entry
    max_bars: int = 96

    def __post_init__(self):
        if not 0 <= self.frac < 1:
            raise ValueError("frac must be in [0, 1)")
        if self.target <= 0 or not 0 < self.trail < 1 or self.max_bars < 1:
            raise ValueError("target, trail and max_bars must be positive; trail < 1")


def load_bars(path: str | Path) -> list[Bar]:
    """(open, high, low, close) rows from a Kraken OHLC CSV; malformed rows are skipped."""
    out: list[Bar] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                o, h, lo, c = (float(row[k]) for k in ("open", "high", "low", "close"))
            except (KeyError, TypeError, ValueError):
                continue
            if all(math.isfinite(x) for x in (o, h, lo, c)) and lo > 0 and h >= max(o, c) and lo <= min(o, c):
                out.append((o, h, lo, c))
    return out


def _net(entry: float, exit_: float, fee: float) -> float:
    return exit_ * (1 - fee) / (entry * (1 + fee)) - 1


def run_trade(bars: Sequence[Bar], i: int, rule: Rule, fee: float = 0.0026) -> tuple[int, float]:
    """Trade entered at the close of bar ``i``. Returns (exit bar index, net return of the whole position)."""
    entry = bars[i][3]
    hh = bars[i][1]
    stop = hh * (1 - rule.trail)
    tgt = entry * (1 + rule.target)
    first = None  # (price) of the first leg
    last = min(len(bars) - 1, i + rule.max_bars)
    for j in range(i + 1, last + 1):
        op, high, low, close = bars[j]
        if op <= stop or low <= stop:
            px = min(op, stop)
            return j, _combine(entry, first, px, rule.frac, fee)
        if first is None and rule.frac > 0 and high >= tgt:
            first = max(tgt, op)
            if rule.breakeven:
                stop = max(stop, entry)
        if j == last:
            return j, _combine(entry, first, close, rule.frac, fee)
        hh = max(hh, high)
        stop = max(stop, hh * (1 - rule.trail))
        if first is not None and rule.breakeven:
            stop = max(stop, entry)
    return i, 0.0


def _combine(entry: float, first: float | None, final: float, frac: float, fee: float) -> float:
    if first is None:
        return _net(entry, final, fee)
    return frac * _net(entry, first, fee) + (1 - frac) * _net(entry, final, fee)


def _sma(xs: Sequence[float], n: int) -> list[float | None]:
    out: list[float | None] = [None] * len(xs)
    run = 0.0
    for k, x in enumerate(xs):
        run += x
        if k >= n:
            run -= xs[k - n]
        if k >= n - 1:
            out[k] = run / n
    return out


def entries(bars: Sequence[Bar], fast: int = 10, slow: int = 30) -> list[int]:
    if not 1 <= fast < slow:
        raise ValueError("need 1 <= fast < slow")
    c = [b[3] for b in bars]
    f, s = _sma(c, fast), _sma(c, slow)
    return [k for k in range(1, len(c))
            if None not in (f[k], s[k], f[k - 1], s[k - 1]) and f[k - 1] <= s[k - 1] and f[k] > s[k]]


def trades(bars: Sequence[Bar], rule: Rule, fast: int = 10, slow: int = 30, fee: float = 0.0026) -> list[float]:
    out, free_at = [], 0
    for i in entries(bars, fast, slow):
        if i < free_at or i >= len(bars) - 1:
            continue
        j, r = run_trade(bars, i, rule, fee)
        out.append(r)
        free_at = j + 1
    return out


def summarise(rets: Sequence[float]) -> dict:
    if not rets:
        return {"trades": 0}
    return {"trades": len(rets), "mean": sum(rets) / len(rets),
            "win_rate": sum(r > 0 for r in rets) / len(rets), "worst": min(rets), "best": max(rets)}


DEFAULT_RULES = (
    Rule("no_scale", frac=0.0),
    Rule("half_at_1pct", target=0.01),
    Rule("half_at_2pct", target=0.02),
    Rule("half_at_3pct", target=0.03),
    Rule("half_at_2pct_no_be", target=0.02, breakeven=False),
)


def compare(paths: Sequence[str | Path], rules: Sequence[Rule] = DEFAULT_RULES) -> dict:
    all_bars = [load_bars(p) for p in paths]
    return {r.name: summarise([x for b in all_bars if len(b) > 40 for x in trades(b, r)]) for r in rules}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Partial profit scale-out vs full trailing exit (job #5114).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
