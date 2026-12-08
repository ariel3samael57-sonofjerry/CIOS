"""Cross-sectional (multi-asset) momentum ranking for paper testing (jobs #6091/#5894).

Paper only, read-only on cached Kraken OHLC CSVs. Every ``hold`` bars the pairs are ranked by their
trailing ``lookback``-bar return and the account holds the ``top_n`` equally weighted (long only,
spot style). ``reversal`` mode holds the ``top_n`` *worst* instead. Costs: ``fee`` per side on the
traded weight at each rebalance, with the old weights first drifted by the period's returns. The
benchmark is the equal-weighted whole universe on the same schedule and cost model, so the
difference isolates the ranking, not the market direction.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Mapping, Sequence
from pathlib import Path


def load_panel(paths: Sequence[str | Path], min_coverage: float = 0.9,
               min_share: float = 0.4) -> tuple[list[int], dict[str, list[float]]]:
    """Align pairs on a common timestamp grid, forward-filling gaps.

    The grid is every timestamp present in at least ``min_share`` of the files. Pairs missing the first
    grid timestamp, or covering less than ``min_coverage`` of the grid, are dropped.
    """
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
    if not raw:
        return [], {}
    counts: dict[int, int] = {}
    for d in raw.values():
        for t in d:
            counts[t] = counts.get(t, 0) + 1
    grid = sorted(t for t, k in counts.items() if k >= min_share * len(raw))
    if not grid:
        return [], {}
    panel: dict[str, list[float]] = {}
    for name, d in raw.items():
        if grid[0] not in d or sum(t in d for t in grid) < min_coverage * len(grid):
            continue
        last, col = d[grid[0]], []
        for t in grid:
            last = d.get(t, last)
            col.append(last)
        panel[name] = col
    return grid, panel


def _weights(panel: Mapping[str, Sequence[float]], t: int, lookback: int, top_n: int, reverse: bool) -> dict[str, float]:
    scores = sorted(((c[t] / c[t - lookback] - 1, n) for n, c in panel.items()), reverse=not reverse)
    chosen = [n for _, n in scores[:top_n]]
    return {n: 1.0 / len(chosen) for n in chosen}


def _period(panel: Mapping[str, Sequence[float]], w_new: dict[str, float], w_old: dict[str, float],
            t: int, hold: int, fee: float) -> float:
    """Net return over bars t..t+hold: cost of moving from drifted old weights to new, then hold new."""
    turnover = sum(abs(w_new.get(n, 0.0) - w_old.get(n, 0.0)) for n in set(w_new) | set(w_old))
    gross = sum(w * (panel[n][t + hold] / panel[n][t] - 1) for n, w in w_new.items())
    return gross - fee * turnover


def _drift(panel: Mapping[str, Sequence[float]], w: dict[str, float], t: int, hold: int) -> dict[str, float]:
    grown = {n: x * panel[n][t + hold] / panel[n][t] for n, x in w.items()}
    s = sum(grown.values())
    return {n: x / s for n, x in grown.items()} if s > 0 else {}


def simulate(panel: Mapping[str, Sequence[float]], lookback: int = 288, hold: int = 96, top_n: int = 5,
             fee: float = 0.0026, reverse: bool = False) -> dict:
    if not panel:
        raise ValueError("empty panel")
    if lookback < 1 or hold < 1 or top_n < 1 or fee < 0:
        raise ValueError("lookback, hold, top_n must be >= 1 and fee >= 0")
    n_bars = len(next(iter(panel.values())))
    top_n = min(top_n, len(panel))
    names = list(panel)
    bench_w = {n: 1.0 / len(names) for n in names}
    strat, bench = [], []
    w_old: dict[str, float] = {}
    b_old: dict[str, float] = {}
    t = lookback
    while t + hold < n_bars:
        w_new = _weights(panel, t, lookback, top_n, reverse)
        strat.append(_period(panel, w_new, w_old, t, hold, fee))
        bench.append(_period(panel, bench_w, b_old, t, hold, fee))
        w_old, b_old = _drift(panel, w_new, t, hold), _drift(panel, bench_w, t, hold)
        t += hold
    if not strat:
        raise ValueError("not enough bars for one rebalance")

    def comp(rs: Sequence[float]) -> float:
        total = 1.0
        for r in rs:
            total *= 1 + r
        return total - 1

    ex = [s - b for s, b in zip(strat, bench)]
    return {"pairs": len(names), "periods": len(strat), "mean_period": sum(strat) / len(strat),
            "total": comp(strat), "bench_mean_period": sum(bench) / len(bench), "bench_total": comp(bench),
            "mean_excess": sum(ex) / len(ex), "periods_beating_bench": sum(e > 0 for e in ex)}


def compare(paths: Sequence[str | Path], lookback: int = 288, hold: int = 96, top_n: int = 5) -> dict:
    _, panel = load_panel(paths)
    return {"momentum": simulate(panel, lookback, hold, top_n),
            "reversal": simulate(panel, lookback, hold, top_n, reverse=True)}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cross-sectional momentum vs reversal on Kraken pairs (job #6091).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--lookback", type=int, default=288)
    ap.add_argument("--hold", type=int, default=96)
    ap.add_argument("--top-n", type=int, default=5)
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv, a.lookback, a.hold, a.top_n), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
