"""Rolling linear-regression slope indicator for paper krakenbot (jobs #4661/#5130).

Paper only, read-only on cached OHLC. ``linreg`` fits ``y = a + b * x`` over a window
by least squares and returns the slope, intercept and R^2. ``slope_series`` gives the
slope in *relative* terms (fraction of the window's mean price per bar) so pairs with
different price levels compare. ``slope_filter`` is true when the trend is both steep
enough and well-fitted. ``forward_check`` measures whether the filter said anything
about the next ``horizon`` bars on real candles.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence


def linreg(y: Sequence[float]) -> tuple[float, float, float]:
    """Least-squares slope, intercept and R^2 of ``y`` against 0..n-1."""
    n = len(y)
    if n < 2:
        raise ValueError("need at least 2 points")
    mx = (n - 1) / 2
    my = sum(y) / n
    sxx = sum((i - mx) ** 2 for i in range(n))
    sxy = sum((i - mx) * (v - my) for i, v in enumerate(y))
    slope = sxy / sxx
    intercept = my - slope * mx
    ss_tot = sum((v - my) ** 2 for v in y)
    if ss_tot == 0:
        return slope, intercept, 0.0
    ss_res = sum((v - (intercept + slope * i)) ** 2 for i, v in enumerate(y))
    return slope, intercept, 1 - ss_res / ss_tot


def slope_series(closes: Sequence[float], window: int = 20) -> list[tuple[float, float] | None]:
    """Per bar: (relative slope per bar, R^2) over the trailing ``window``; None in warm-up."""
    if window < 3:
        raise ValueError("window must be >= 3")
    out: list[tuple[float, float] | None] = [None] * len(closes)
    for i in range(window - 1, len(closes)):
        seg = closes[i - window + 1:i + 1]
        slope, _, r2 = linreg(seg)
        mean = sum(seg) / window
        out[i] = (slope / mean if mean else 0.0, r2)
    return out


def slope_filter(closes: Sequence[float], window: int = 20, min_slope: float = 0.001,
                 min_r2: float = 0.5) -> list[bool]:
    """True where the trailing trend is up by at least ``min_slope`` per bar with R^2 >= ``min_r2``."""
    return [s is not None and s[0] >= min_slope and s[1] >= min_r2 for s in slope_series(closes, window)]


def forward_check(paths: Sequence, window: int = 20, min_slope: float = 0.001, min_r2: float = 0.5,
                  horizon: int = 8) -> dict:
    """Mean forward return over ``horizon`` bars after a pass vs after every other bar."""
    from krakenbot.evolve.wf_stability import load_closes

    on, off = [], []
    for p in paths:
        c = load_closes(p)
        flags = slope_filter(c, window, min_slope, min_r2)
        for i in range(window - 1, len(c) - horizon):
            (on if flags[i] else off).append(c[i + horizon] / c[i] - 1)

    def stats(xs):
        n = len(xs)
        return {"bars": n, "mean_fwd": sum(xs) / n if n else 0.0,
                "up_share": sum(1 for x in xs if x > 0) / n if n else 0.0}

    return {"files": len(paths), "window": window, "horizon": horizon, "min_slope": min_slope,
            "min_r2": min_r2, "filter_on": stats(on), "filter_off": stats(off)}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Linear-regression slope filter check (jobs #4661/#5130).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--window", type=int, default=20)
    ap.add_argument("--min-slope", type=float, default=0.001)
    ap.add_argument("--min-r2", type=float, default=0.5)
    ap.add_argument("--horizon", type=int, default=8)
    a = ap.parse_args(argv)
    print(json.dumps(forward_check(a.csv, a.window, a.min_slope, a.min_r2, a.horizon), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
