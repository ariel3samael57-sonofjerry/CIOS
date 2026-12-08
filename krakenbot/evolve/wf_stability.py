"""Walk-forward parameter stability for paper SMA-crossover candidates (job #3501/#3648).

Paper only, read-only on cached OHLC. For a grid of (fast, slow) SMA windows
the series is cut into contiguous folds; each fold scores every parameter
pair by net compounded return of a long-only crossover strategy. Stability is
how much the fold rankings agree:

  modal_share       share of folds whose best pair is the most common best pair
  mean_rank_corr    mean pairwise Spearman correlation of fold score vectors
  best_in_top_half  share of (fold, other fold) pairs where fold A's best pair
                    ranks in the top half of fold B

Values near 1 mean the parameter choice is stable across time; values near 0
(or modal_share near 1/folds) mean it is noise.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
from collections.abc import Sequence
from pathlib import Path

DEFAULT_GRID = tuple((f, s) for f in (5, 10, 20) for s in (30, 50, 100) if f < s)


def sma(values: Sequence[float], period: int) -> list[float | None]:
    if period < 1:
        raise ValueError("period must be >= 1")
    out: list[float | None] = [None] * len(values)
    run = 0.0
    for i, v in enumerate(values):
        run += v
        if i >= period:
            run -= values[i - period]
        if i >= period - 1:
            out[i] = run / period
    return out


def sma_trade_returns(closes: Sequence[float], fast: int, slow: int,
                      fee: float = 0.0026) -> list[float]:
    """Net returns of long-only SMA crossover trades.

    Enter at the close of the bar where fast crosses above slow, exit at the
    close of the bar where it crosses back below (open trades at the end are
    closed on the last bar). ``fee`` is charged per side.
    """
    if fast >= slow:
        raise ValueError("fast must be < slow")
    f, s = sma(closes, fast), sma(closes, slow)
    rets: list[float] = []
    entry = None
    for i in range(1, len(closes)):
        if f[i] is None or s[i] is None or f[i - 1] is None or s[i - 1] is None:
            continue
        up = f[i - 1] <= s[i - 1] and f[i] > s[i]
        down = f[i - 1] >= s[i - 1] and f[i] < s[i]
        if entry is None and up:
            entry = closes[i]
        elif entry is not None and down:
            rets.append(closes[i] * (1 - fee) / (entry * (1 + fee)) - 1)
            entry = None
    if entry is not None and len(closes) > 1:
        rets.append(closes[-1] * (1 - fee) / (entry * (1 + fee)) - 1)
    return rets


def _compound(rets: Sequence[float]) -> float:
    eq = 1.0
    for r in rets:
        eq *= 1 + r
    return eq - 1


def _ranks(xs: Sequence[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(a: Sequence[float], b: Sequence[float]) -> float | None:
    """Spearman rank correlation; ``None`` if either side is constant."""
    if len(a) != len(b) or len(a) < 2:
        raise ValueError("need two equal-length sequences of length >= 2")
    ra, rb = _ranks(a), _ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra)
    vb = sum((y - mb) ** 2 for y in rb)
    if va == 0 or vb == 0:
        return None
    return cov / math.sqrt(va * vb)


def fold_scores(closes: Sequence[float], grid=DEFAULT_GRID, n_folds: int = 4,
                fee: float = 0.0026) -> list[list[float]]:
    """``scores[fold][param_index]``: compounded net return in each fold."""
    if n_folds < 2:
        raise ValueError("n_folds must be >= 2")
    n = len(closes)
    size = n // n_folds
    if size < 2 * max(s for _, s in grid):
        raise ValueError("series too short for this grid and fold count")
    return [[_compound(sma_trade_returns(closes[k * size:(k + 1) * size], f, s, fee))
             for f, s in grid] for k in range(n_folds)]


def stability(scores: Sequence[Sequence[float]]) -> dict:
    """Agreement of parameter rankings across folds."""
    folds = len(scores)
    if folds < 2:
        raise ValueError("need at least two folds")
    m = len(scores[0])
    best = [max(range(m), key=lambda i: row[i]) for row in scores]
    modal = max(set(best), key=best.count)
    corrs = [c for a, b in itertools.combinations(range(folds), 2)
             if (c := spearman(scores[a], scores[b])) is not None]
    top_half = total = 0
    for a in range(folds):
        for b in range(folds):
            if a == b:
                continue
            ranks = _ranks(scores[b])
            total += 1
            if ranks[best[a]] > m / 2:
                top_half += 1
    return {
        "folds": folds,
        "best_per_fold": best,
        "modal_best": modal,
        "modal_share": best.count(modal) / folds,
        "mean_rank_corr": sum(corrs) / len(corrs) if corrs else None,
        "best_in_top_half": top_half / total,
    }


def load_closes(path: str | Path) -> list[float]:
    out: list[float] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                x = float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(x) and x > 0:
                out.append(x)
    return out


def report(paths: Sequence[str | Path], grid=DEFAULT_GRID, n_folds: int = 4,
           fee: float = 0.0026) -> dict:
    """Per-file stability plus the mean over files long enough to score."""
    per, skipped = {}, 0
    for p in paths:
        closes = load_closes(p)
        try:
            per[Path(p).name] = stability(fold_scores(closes, grid, n_folds, fee))
        except ValueError:
            skipped += 1
    def avg(key):
        v = [x[key] for x in per.values() if x[key] is not None]
        return sum(v) / len(v) if v else None
    return {
        "grid": [list(g) for g in grid],
        "folds": n_folds,
        "files_scored": len(per),
        "files_skipped": skipped,
        "mean_modal_share": avg("modal_share"),
        "mean_rank_corr": avg("mean_rank_corr"),
        "mean_best_in_top_half": avg("best_in_top_half"),
        "per_file": per,
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--folds", type=int, default=4)
    ap.add_argument("--fee", type=float, default=0.0026)
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args(argv)
    rep = report(a.csv, n_folds=a.folds, fee=a.fee)
    if a.summary_only:
        rep.pop("per_file")
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
