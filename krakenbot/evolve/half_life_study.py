"""Paper study of mean-reversion half-life across Kraken pairs (job #6128).

Paper only, read-only on cached OHLC CSVs. For each pair, ``half_life`` fits an AR(1) on the log price level
(``x[t] = a + phi * x[t-1]``) over a formation window; ``phi`` in (0, 1) gives a half-life of
``-ln 2 / ln phi`` bars. ``study`` then asks whether pairs with a short formation half-life really did mean
revert later, by comparing the next-window lag-1 return autocorrelation (negative = mean reverting).
Crypto log prices are close to a random walk, so most half-lives are long or undefined.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections.abc import Sequence
from pathlib import Path


def ar1_phi(x: Sequence[float]) -> float | None:
    """OLS slope of x[t] on x[t-1]; None for fewer than 10 points or a constant series."""
    if len(x) < 10:
        return None
    a, b = x[:-1], x[1:]
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    var = sum((v - ma) ** 2 for v in a)
    if var <= 0:
        return None
    return sum((p - ma) * (q - mb) for p, q in zip(a, b, strict=True)) / var


def half_life(x: Sequence[float]) -> float | None:
    """Half-life in bars, or None when phi is outside (0, 1) (trending, oscillating or unstable)."""
    phi = ar1_phi(x)
    if phi is None or not 0.0 < phi < 1.0:
        return None
    return -math.log(2) / math.log(phi)


def lag1_autocorr(r: Sequence[float]) -> float | None:
    if len(r) < 10:
        return None
    m = sum(r) / len(r)
    var = sum((v - m) ** 2 for v in r)
    if var <= 0:
        return None
    return sum((r[i] - m) * (r[i - 1] - m) for i in range(1, len(r))) / var


def load_log_close(path: str | Path) -> list[float]:
    out: list[float] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                c = float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(c) and c > 0:
                out.append(math.log(c))
    return out


def study(paths: Sequence[str | Path], split: float = 0.5, short_bars: float = 100.0) -> dict:
    """Per pair: formation half-life, next-window lag-1 autocorrelation; summary by short/long half-life."""
    if not 0.2 <= split <= 0.8:
        raise ValueError("split must be in [0.2, 0.8]")
    rows = []
    for p in paths:
        x = load_log_close(p)
        if len(x) < 100:
            continue
        k = int(len(x) * split)
        hl = half_life(x[:k])
        later = [x[i] - x[i - 1] for i in range(k + 1, len(x))]
        ac = lag1_autocorr(later)
        if ac is not None:
            rows.append((hl, ac))
    short = [ac for hl, ac in rows if hl is not None and hl <= short_bars]
    longer = [ac for hl, ac in rows if hl is None or hl > short_bars]
    defined = sorted(hl for hl, _ in rows if hl is not None)

    def mean(v):
        return statistics.fmean(v) if v else None

    return {"pairs": len(rows), "half_life_defined": len(defined),
            "median_half_life_bars": defined[len(defined) // 2] if defined else None,
            "short_half_life_pairs": len(short), "short_mean_next_autocorr": mean(short),
            "other_pairs": len(longer), "other_mean_next_autocorr": mean(longer),
            "all_mean_next_autocorr": mean([ac for _, ac in rows])}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mean-reversion half-life study (job #6128).")
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--split", type=float, default=0.5)
    ap.add_argument("--short-bars", type=float, default=100.0)
    a = ap.parse_args(argv)
    print(json.dumps(study(a.csv, a.split, a.short_bars), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
