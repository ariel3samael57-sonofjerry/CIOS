"""Monte Carlo stress test of position sizing under fat-tail returns (job #4753).

Paper only, read-only on cached OHLC. Per-bar simple returns of real Kraken
bars form the *empirical* pool. A *gaussian* pool with the same mean and
standard deviation is the control, so any difference between the two comes
from the tails alone. For each size fraction (equity risked per bar-return)
bootstrap paths of ``horizon`` bars are compounded; reported per fraction:

  p5_final   5th percentile of final equity (start 1.0)
  p_dd30     probability that max drawdown reaches 30 %
  p_ruin     probability that final equity is below 0.5 (matches mc_sizing)

``tail_scale`` multiplies returns below the pool's 1st percentile, to stress
a worse tail than history.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections.abc import Sequence
from pathlib import Path

DEFAULT_FRACTIONS = (0.1, 0.25, 0.5, 1.0, 2.0)


def bar_returns(closes: Sequence[float]) -> list[float]:
    return [closes[i] / closes[i - 1] - 1 for i in range(1, len(closes))]


def moments(rets: Sequence[float]) -> dict:
    n = len(rets)
    if n < 4:
        raise ValueError("need at least 4 returns")
    mean = sum(rets) / n
    var = sum((r - mean) ** 2 for r in rets) / (n - 1)
    sd = math.sqrt(var)
    s = sorted(rets)
    kurt = (sum((r - mean) ** 4 for r in rets) / n) / (var ** 2) - 3 if var > 0 else 0.0
    return {"n": n, "mean": mean, "sd": sd, "excess_kurtosis": kurt,
            "p01": s[int(0.01 * (n - 1))], "p99": s[int(0.99 * (n - 1))],
            "min": s[0], "max": s[-1]}


def gaussian_pool(rets: Sequence[float], n: int, seed: int) -> list[float]:
    """Normal returns with the pool's mean and sd, clipped above -100 %."""
    m = moments(rets)
    rng = random.Random(seed)
    return [max(-0.99, rng.gauss(m["mean"], m["sd"])) for _ in range(n)]


def stress_tail(rets: Sequence[float], scale: float) -> list[float]:
    """Multiply returns at or below the 1st percentile by ``scale`` (>= 1)."""
    if scale < 1:
        raise ValueError("scale must be >= 1")
    cut = sorted(rets)[int(0.01 * (len(rets) - 1))]
    return [max(-0.99, r * scale) if r <= cut else r for r in rets]


def simulate(pool: Sequence[float], fractions: Sequence[float] = DEFAULT_FRACTIONS,
             horizon: int = 96, n_paths: int = 1000, seed: int = 4753,
             dd_level: float = 0.30) -> dict:
    if not pool:
        raise ValueError("pool must not be empty")
    if horizon < 1 or n_paths < 1:
        raise ValueError("horizon and n_paths must be >= 1")
    if any(not (0 <= f <= 2) for f in fractions):
        raise ValueError("fractions must be within [0, 2]")
    rng = random.Random(seed)
    draws = [[rng.choice(pool) for _ in range(horizon)] for _ in range(n_paths)]
    out = {}
    for f in fractions:
        finals, dd_hits, ruined = [], 0, 0
        for path in draws:
            eq = peak = 1.0
            worst = 0.0
            for r in path:
                eq = max(0.0, eq * (1 + f * r))
                peak = max(peak, eq)
                worst = max(worst, 1 - eq / peak)
            finals.append(eq)
            dd_hits += worst >= dd_level
            ruined += eq < 0.5
        finals.sort()
        out[str(f)] = {"p5_final": finals[int(0.05 * (n_paths - 1))],
                       "median_final": finals[n_paths // 2],
                       "p_dd30": dd_hits / n_paths, "p_ruin": ruined / n_paths}
    return out


def compare(rets: Sequence[float], fractions: Sequence[float] = DEFAULT_FRACTIONS,
            horizon: int = 96, n_paths: int = 1000, seed: int = 4753,
            tail_scale: float = 2.0) -> dict:
    return {
        "moments": moments(rets),
        "empirical": simulate(rets, fractions, horizon, n_paths, seed),
        "gaussian_control": simulate(gaussian_pool(rets, len(rets), seed), fractions, horizon, n_paths, seed),
        f"tail_x{tail_scale:g}": simulate(stress_tail(rets, tail_scale), fractions, horizon, n_paths, seed),
    }


def load_returns(paths: Sequence[str | Path], clip: float = 0.5) -> list[float]:
    """Pooled per-bar returns; bars moving more than ``clip`` are treated as bad ticks."""
    out: list[float] = []
    for p in paths:
        closes: list[float] = []
        with open(p, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                try:
                    x = float(row["close"])
                except (KeyError, TypeError, ValueError):
                    continue
                if math.isfinite(x) and x > 0:
                    closes.append(x)
        out.extend(r for r in bar_returns(closes) if abs(r) <= clip)
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--horizon", type=int, default=96)
    ap.add_argument("--paths", type=int, default=1000)
    ap.add_argument("--tail-scale", type=float, default=2.0)
    a = ap.parse_args(argv)
    print(json.dumps(compare(load_returns(a.csv), horizon=a.horizon, n_paths=a.paths,
                             tail_scale=a.tail_scale), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
