"""Pairs trading with an Engle-Granger style cointegration screen (jobs #4773/#5239/#5880).

Paper only, read-only on cached Kraken OHLC CSVs. Pipeline on aligned log prices:
1. ``ols``: regress log(y) on log(x) over the *formation* window for the hedge ratio ``beta``.
2. ``adf_tstat`` of the residual spread (Dickey-Fuller with a constant, no lag terms). More negative =
   more mean-reverting. ``EG_CRIT_5PCT`` is the approximate 5% Engle-Granger critical value for two
   series with a constant (about -3.34); a screen, not an exact test.
3. ``half_life`` from the AR(1) coefficient of the spread.
4. ``trade_spread``: on the *trading* window, using the formation mean/std only (no look-ahead), go
   long the spread (long y, short ``beta`` x) at z < -entry_z, short it at z > +entry_z, exit at |z| <=
   exit_z, stop at |z| >= stop_z (then no new trade until |z| < entry_z again), flat at the end. ``trade_spread`` returns spread change minus
   ``2 * fee * (1 + |beta|)`` for the four fills; ``study`` divides it by the gross notional ``1 + |beta|``. Shorting is simulated (paper only); spot cannot short.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Mapping, Sequence
from itertools import combinations
from pathlib import Path

EG_CRIT_5PCT = -3.34


def ols(x: Sequence[float], y: Sequence[float]) -> tuple[float, float]:
    """(alpha, beta) of y = alpha + beta * x."""
    n = len(x)
    if n != len(y) or n < 3:
        raise ValueError("need equal-length series with at least 3 points")
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0:
        raise ValueError("x is constant")
    beta = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    return my - beta * mx, beta


def adf_tstat(s: Sequence[float]) -> float:
    """t-statistic of gamma in ``ds_t = a + gamma * s_{t-1} + e``."""
    if len(s) < 10:
        raise ValueError("need at least 10 points")
    lag, d = list(s[:-1]), [s[i + 1] - s[i] for i in range(len(s) - 1)]
    n = len(d)
    ml, md = sum(lag) / n, sum(d) / n
    sxx = sum((a - ml) ** 2 for a in lag)
    if sxx == 0:
        raise ValueError("series is constant")
    gamma = sum((a - ml) * (b - md) for a, b in zip(lag, d)) / sxx
    a0 = md - gamma * ml
    sse = sum((b - a0 - gamma * a) ** 2 for a, b in zip(lag, d))
    se = math.sqrt(sse / (n - 2) / sxx)
    return gamma / se if se > 0 else float("-inf")


def half_life(s: Sequence[float]) -> float | None:
    """Mean-reversion half-life in bars from AR(1): s_t = c + phi * s_{t-1}; None unless 0 < phi < 1."""
    if len(s) < 10:
        raise ValueError("need at least 10 points")
    _, phi = ols(s[:-1], s[1:])
    return -math.log(2) / math.log(phi) if 0 < phi < 1 else None


def trade_spread(spread: Sequence[float], mu: float, sd: float, beta: float, entry_z: float = 2.0,
                 exit_z: float = 0.5, stop_z: float = 4.0, fee: float = 0.0026) -> list[float]:
    if sd <= 0 or not 0 <= exit_z < entry_z < stop_z or fee < 0:
        raise ValueError("need sd > 0, 0 <= exit_z < entry_z < stop_z, fee >= 0")
    cost = 2 * fee * (1 + abs(beta))
    out, side, entry = [], 0, 0.0
    armed = True   # after a stop-out, wait until |z| falls back inside entry_z before taking a new trade
    for s in spread:
        z = (s - mu) / sd
        if side == 0:
            if not armed:
                armed = abs(z) < entry_z
            elif entry_z <= abs(z) < stop_z:
                side, entry = (1 if z < 0 else -1), s
        elif abs(z) <= exit_z:
            out.append(side * (s - entry) - cost)
            side = 0
        elif abs(z) >= stop_z:
            out.append(side * (s - entry) - cost)
            side, armed = 0, False
    if side:
        out.append(side * (spread[-1] - entry) - cost)
    return out


def load_log_panel(paths: Sequence[str | Path], min_coverage: float = 0.9, min_share: float = 0.4):
    """Aligned log-close panel on timestamps present in >= ``min_share`` of files (forward-filled)."""
    raw: dict[str, dict[int, float]] = {}
    for p in paths:
        d: dict[int, float] = {}
        with open(p, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                try:
                    ts, c = int(float(row["ts"])), float(row["close"])
                except (KeyError, TypeError, ValueError):
                    continue
                if math.isfinite(c) and c > 0:
                    d[ts] = c
        if d:
            raw[Path(p).stem] = d
    counts: dict[int, int] = {}
    for d in raw.values():
        for t in d:
            counts[t] = counts.get(t, 0) + 1
    grid = sorted(t for t, k in counts.items() if k >= min_share * max(len(raw), 1))
    panel: dict[str, list[float]] = {}
    for name, d in raw.items():
        if grid and grid[0] in d and sum(t in d for t in grid) >= min_coverage * len(grid):
            last, col = d[grid[0]], []
            for t in grid:
                last = d.get(t, last)
                col.append(math.log(last))
            panel[name] = col
    return grid, panel


def study(panel: Mapping[str, Sequence[float]], split: float = 0.5, crit: float = EG_CRIT_5PCT,
          fee: float = 0.0026) -> dict:
    names = sorted(panel)
    n = len(panel[names[0]]) if names else 0
    cut = int(n * split)
    if cut < 50 or n - cut < 50:
        raise ValueError("not enough bars for formation and trading windows")
    tested = coint = coint_oos = 0
    rets: list[float] = []
    hls: list[float] = []
    for a, b in combinations(names, 2):
        xa, yb = panel[a][:cut], panel[b][:cut]
        try:
            alpha, beta = ols(xa, yb)
            sp = [y - alpha - beta * x for x, y in zip(xa, yb)]
            t = adf_tstat(sp)
        except ValueError:
            continue
        tested += 1
        if t >= crit:
            continue
        coint += 1
        sd = math.sqrt(sum((v - sum(sp) / cut) ** 2 for v in sp) / cut)
        mu = sum(sp) / cut
        out_sp = [y - alpha - beta * x for x, y in zip(panel[a][cut:], panel[b][cut:])]
        try:
            coint_oos += adf_tstat(out_sp) < crit
        except ValueError:
            pass
        h = half_life(sp)
        if h is not None:
            hls.append(h)
        rets.extend(r / (1 + abs(beta)) for r in trade_spread(out_sp, mu, sd, beta, fee=fee))
    return {"pairs_tested": tested, "cointegrated_in_sample": coint,
            "expected_by_chance": round(0.05 * tested, 1), "still_cointegrated_out_of_sample": coint_oos,
            "median_half_life_bars": sorted(hls)[len(hls) // 2] if hls else None, "trades": len(rets),
            "mean_net_per_trade": sum(rets) / len(rets) if rets else None,
            "median_net_per_trade": sorted(rets)[len(rets) // 2] if rets else None,
            "win_rate": sum(r > 0 for r in rets) / len(rets) if rets else None}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cointegration screen + pairs backtest on Kraken pairs (job #4773).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--split", type=float, default=0.5)
    a = ap.parse_args(argv)
    _, panel = load_log_panel(a.csv)
    print(json.dumps({"series": len(panel), **study(panel, a.split)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
