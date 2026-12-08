"""Volatility regime clustering for paper krakenbot (job #4659).

Paper only, read-only on cached OHLC. Closes are cut into non-overlapping
blocks of ``block`` bars; each block's volatility is the std of its log
returns divided by that pair's median block volatility (so pairs can be
pooled). A deterministic 1-D k-means groups the normalised volatilities into
``k`` regimes (low .. high). Outputs: regime centres and shares, the
transition matrix between consecutive blocks, persistence (probability of
staying in a regime) against the iid expectation, and the mean volatility of
the *next* block per regime (does today's regime predict tomorrow's?).
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
from collections.abc import Sequence
from pathlib import Path


def log_returns(closes: Sequence[float]) -> list[float]:
    return [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]


def block_vols(closes: Sequence[float], block: int = 16) -> list[float]:
    """Std of log returns in each complete non-overlapping block of bars."""
    if block < 3:
        raise ValueError("block must be >= 3")
    r = log_returns(closes)
    out = []
    for k in range(len(r) // block):
        x = r[k * block:(k + 1) * block]
        m = sum(x) / block
        out.append(math.sqrt(sum((v - m) ** 2 for v in x) / (block - 1)))
    return out


def normalise(vols: Sequence[float]) -> list[float]:
    """Divide by the median block volatility (0 if the median is 0)."""
    s = sorted(vols)
    if not s:
        return []
    mid = len(s) // 2
    med = s[mid] if len(s) % 2 else (s[mid - 1] + s[mid]) / 2
    return [v / med for v in vols] if med > 0 else [0.0] * len(vols)


def kmeans_1d(values: Sequence[float], k: int = 3, iters: int = 100) -> tuple[list[float], list[int]]:
    """Deterministic 1-D k-means (quantile start). Returns sorted centres, labels."""
    if k < 1:
        raise ValueError("k must be >= 1")
    if len(values) < k:
        raise ValueError("need at least k values")
    s = sorted(values)
    centres = [s[int((i + 0.5) * len(s) / k)] for i in range(k)]
    labels = [0] * len(values)
    for _ in range(iters):
        new = [min(range(k), key=lambda c: (abs(v - centres[c]), c)) for v in values]
        moved = new != labels
        labels = new
        for c in range(k):
            members = [v for v, lab in zip(values, labels, strict=True) if lab == c]
            if members:
                centres[c] = sum(members) / len(members)
        if not moved:
            break
    order = sorted(range(k), key=lambda c: centres[c])
    remap = {old: new for new, old in enumerate(order)}
    return [centres[c] for c in order], [remap[lab] for lab in labels]


def transitions(sequences: Sequence[Sequence[int]], k: int) -> list[list[float]]:
    """Row-normalised transition counts between consecutive blocks (per sequence)."""
    counts = [[0] * k for _ in range(k)]
    for seq in sequences:
        for a, b in itertools.pairwise(seq):
            counts[a][b] += 1
    return [[c / sum(row) if sum(row) else 0.0 for c in row] for row in counts]


def analyse(series: dict[str, Sequence[float]], block: int = 16, k: int = 3) -> dict:
    """Pool normalised block volatilities of all series and describe the regimes."""
    per = {name: normalise(block_vols(c, block)) for name, c in series.items()}
    per = {n: v for n, v in per.items() if len(v) >= 3 and any(x > 0 for x in v)}
    pooled = [x for v in per.values() for x in v]
    centres, labels = kmeans_1d(pooled, k)
    seqs, nxt = [], {c: [] for c in range(k)}
    i = 0
    for v in per.values():
        seq = labels[i:i + len(v)]
        i += len(v)
        seqs.append(seq)
        for a, b_val in zip(seq, v[1:], strict=False):
            nxt[a].append(b_val)
    shares = [labels.count(c) / len(labels) for c in range(k)]
    trans = transitions(seqs, k)
    return {
        "pairs": len(per), "blocks": len(pooled), "block_bars": block, "k": k,
        "centres": centres,
        "shares": shares,
        "transition": trans,
        "persistence": [trans[c][c] for c in range(k)],
        "persistence_iid": shares,
        "mean_next_block_vol": [sum(nxt[c]) / len(nxt[c]) if nxt[c] else None for c in range(k)],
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


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--block", type=int, default=16)
    ap.add_argument("--k", type=int, default=3)
    a = ap.parse_args(argv)
    series = {Path(p).name: load_closes(p) for p in a.csv}
    print(json.dumps(analyse(series, a.block, a.k), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
