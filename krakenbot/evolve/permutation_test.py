"""Monte-Carlo permutation tests for strategy significance (jobs #5671/#5387/#5848/#6172/#6296).

Paper only, read-only on cached OHLC CSVs. ``mc_robustness`` resamples trades; this asks a
different question: could the result have come from a strategy with no edge?

* ``sign_flip_pvalue(returns)``: null = every trade return is symmetric around zero. Randomly flip
  signs and count how often the mean is at least as large as observed (one-sided).
* ``bar_permutation_pvalue(closes, fast, slow)``: null = the order of bar returns carries no
  information. Shuffle the bar log-returns, rebuild a price path, run the same SMA crossover
  strategy, and count how often the shuffled total return beats the real one.

p-values use the +1 correction, ``(1 + hits) / (1 + n)``, so they are never 0. Seeded, so reruns match.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections.abc import Sequence
from pathlib import Path


def sign_flip_pvalue(returns: Sequence[float], n: int = 2000, seed: int = 5671) -> float:
    if not returns:
        raise ValueError("returns must not be empty")
    if n < 1:
        raise ValueError("n must be >= 1")
    rng = random.Random(seed)
    obs = sum(returns)
    hits = 0
    for _ in range(n):
        if sum(r if rng.random() < 0.5 else -r for r in returns) >= obs:
            hits += 1
    return (1 + hits) / (1 + n)


def strategy_total(closes: Sequence[float], fast: int = 10, slow: int = 30, fee: float = 0.0026) -> float:
    """Compounded net return of long-only SMA crossover trades (enter/exit at the cross bar's close)."""
    if not 1 <= fast < slow:
        raise ValueError("need 1 <= fast < slow")
    n = len(closes)
    cs = [0.0]
    for c in closes:
        cs.append(cs[-1] + c)

    def sma(i: int, w: int) -> float | None:
        return (cs[i + 1] - cs[i + 1 - w]) / w if i + 1 >= w else None

    total, entry = 1.0, None
    prev = None
    for i in range(n):
        f, s = sma(i, fast), sma(i, slow)
        if f is None or s is None:
            continue
        if prev is not None:
            pf, ps = prev
            if entry is None and pf <= ps and f > s:
                entry = closes[i]
            elif entry is not None and pf >= ps and f < s:
                total *= closes[i] * (1 - fee) / (entry * (1 + fee))
                entry = None
        prev = (f, s)
    if entry is not None:
        total *= closes[-1] * (1 - fee) / (entry * (1 + fee))
    return total - 1


def bar_permutation_pvalue(closes: Sequence[float], fast: int = 10, slow: int = 30, n: int = 200,
                           seed: int = 5671, fee: float = 0.0026) -> tuple[float, float]:
    """(observed total return, one-sided p-value vs shuffled bar-return order)."""
    if len(closes) < slow + 2:
        raise ValueError("not enough bars")
    if n < 1:
        raise ValueError("n must be >= 1")
    obs = strategy_total(closes, fast, slow, fee)
    logs = [math.log(closes[i + 1] / closes[i]) for i in range(len(closes) - 1)]
    rng = random.Random(seed)
    hits = 0
    for _ in range(n):
        rng.shuffle(logs)
        path, p = [closes[0]], closes[0]
        for r in logs:
            p *= math.exp(r)
            path.append(p)
        if strategy_total(path, fast, slow, fee) >= obs:
            hits += 1
    return obs, (1 + hits) / (1 + n)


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


def survey(paths: Sequence[str | Path], fast: int = 10, slow: int = 30, n: int = 200, alpha: float = 0.05) -> dict:
    ps, positive = [], 0
    for p in paths:
        c = load_closes(p)
        if len(c) < slow + 2:
            continue
        obs, pv = bar_permutation_pvalue(c, fast, slow, n)
        ps.append(pv)
        positive += obs > 0
    sig = sum(p <= alpha for p in ps)
    return {"files": len(ps), "positive_total": positive, "p_le_alpha": sig, "alpha": alpha,
            "expected_by_chance": round(alpha * len(ps), 1), "min_p": min(ps) if ps else None,
            "median_p": sorted(ps)[len(ps) // 2] if ps else None}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Permutation test of SMA crossover significance (job #5671).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--fast", type=int, default=10)
    ap.add_argument("--slow", type=int, default=30)
    ap.add_argument("--n", type=int, default=200)
    a = ap.parse_args(argv)
    print(json.dumps(survey(a.csv, a.fast, a.slow, a.n), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
