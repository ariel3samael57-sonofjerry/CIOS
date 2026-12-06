#!/usr/bin/env python3
"""Fitness weighting study: drawdown vs return in paper evolve (job #2580).

Paper only. Reads cached public OHLC CSVs (``time,open,high,low,close,...``),
never places orders and needs no keys.

Question: in ``fitness = net_return - lam * max_drawdown``, which ``lam``
picks candidates on a train split that hold up best on the following test
split?

Method, per pair:
1. Build a fixed candidate pool (z-score mean reversion and SMA-cross trend
   rules, long-only, 0.26 % fee per side, fills at close).
2. Split bars 60/40 in time. Score every candidate on train.
3. For each ``lam`` pick the train-best candidate and record its test return,
   test drawdown and test score (test score always uses ``lam_eval``).
4. Aggregate across pairs; also Spearman rank correlation of train vs test
   score over the whole pool for each ``lam`` (stability of the ranking).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import pathlib
import statistics
from collections.abc import Sequence

FEE = 0.0026
LAMS = (0.0, 0.25, 0.5, 1.0, 2.0, 4.0)


def load_closes(path: pathlib.Path) -> list[float]:
    out = []
    with path.open(encoding="utf-8") as fh:
        for row in csv.reader(fh):
            try:
                x = float(row[4])
            except (IndexError, ValueError):
                continue
            if math.isfinite(x) and x > 0:
                out.append(x)
    return out


def _sma(c: Sequence[float], n: int, i: int) -> float:
    return sum(c[i - n + 1 : i + 1]) / n


def signals(c: Sequence[float], cand: tuple) -> list[int]:
    """Desired position (0/1) per bar using bars <= i only."""
    kind = cand[0]
    pos = [0] * len(c)
    if kind == "mr":
        _, lb, entry = cand
        held = 0
        for i in range(lb - 1, len(c)):
            w = c[i - lb + 1 : i + 1]
            m = sum(w) / lb
            sd = math.sqrt(sum((x - m) ** 2 for x in w) / lb)
            z = 0.0 if sd == 0 else (c[i] - m) / sd
            if held == 0 and z < -entry:
                held = 1
            elif held == 1 and z > 0:
                held = 0
            pos[i] = held
    else:
        _, fast, slow = cand
        for i in range(slow - 1, len(c)):
            pos[i] = 1 if _sma(c, fast, i) > _sma(c, slow, i) else 0
    return pos


def evaluate(c: Sequence[float], pos: Sequence[int], start: int, end: int) -> tuple[float, float, int]:
    """Compounded net return, max drawdown and trade count on [start, end)."""
    eq = peak = 1.0
    mdd = 0.0
    trades = 0
    held = 0
    for i in range(start + 1, end):
        if held:
            eq *= c[i] / c[i - 1]
        want = pos[i] if i < end - 1 else 0
        if want != held:
            eq *= 1 - FEE
            trades += want == 1
            held = want
        peak = max(peak, eq)
        mdd = max(mdd, (peak - eq) / peak)
    return eq - 1.0, mdd, trades


def pool() -> list[tuple]:
    cands = [("mr", lb, e) for lb in (10, 20, 50, 100) for e in (1.0, 1.5, 2.0, 2.5, 3.0)]
    cands += [("ma", f, s) for f, s in ((5, 20), (10, 30), (10, 50), (20, 50), (20, 100), (50, 200))]
    return cands


def spearman(a: Sequence[float], b: Sequence[float]) -> float:
    def ranks(xs):
        order = sorted(range(len(xs)), key=lambda i: xs[i])
        r = [0.0] * len(xs)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2.0
            i = j + 1
        return r

    ra, rb = ranks(a), ranks(b)
    if statistics.pstdev(ra) == 0 or statistics.pstdev(rb) == 0:
        return 0.0
    return statistics.correlation(ra, rb)


def study_pair(c: Sequence[float], lam_eval: float = 0.5, split: float = 0.6) -> dict:
    cut = int(len(c) * split)
    rows = []
    for cand in pool():
        pos = signals(c, cand)
        tr = evaluate(c, pos, 0, cut)
        te = evaluate(c, pos, cut, len(c))
        rows.append((cand, tr, te))
    res = {}
    for lam in LAMS:
        best = max(rows, key=lambda r: r[1][0] - lam * r[1][1])
        te_ret, te_dd, te_n = best[2]
        res[lam] = {
            "pick": list(best[0]),
            "train_return": best[1][0],
            "train_dd": best[1][1],
            "train_trades": best[1][2],
            "test_return": te_ret,
            "test_dd": te_dd,
            "test_trades": te_n,
            "test_score": te_ret - lam_eval * te_dd,
            "rank_stability": spearman(
                [r[1][0] - lam * r[1][1] for r in rows], [r[2][0] - lam * r[2][1] for r in rows]
            ),
        }
    return res


def _mean_or_none(xs: list[float]) -> float | None:
    return statistics.fmean(xs) if xs else None


def run(ohlc_dir: pathlib.Path, interval: str = "15", min_bars: int = 500, lam_eval: float = 0.5) -> dict:
    per_pair = {}
    for path in sorted(ohlc_dir.glob(f"*_{interval}.csv")):
        c = load_closes(path)
        if len(c) >= min_bars:
            per_pair[path.name.rsplit("_", 1)[0]] = study_pair(c, lam_eval)
    if not per_pair:
        raise SystemExit(f"no *_{interval}.csv with >= {min_bars} bars in {ohlc_dir}")
    agg = {}
    for lam in LAMS:
        xs = [p[lam] for p in per_pair.values()]
        agg[str(lam)] = {
            "pairs": len(xs),
            "mean_test_return": statistics.fmean(x["test_return"] for x in xs),
            "median_test_return": statistics.median(x["test_return"] for x in xs),
            "mean_test_dd": statistics.fmean(x["test_dd"] for x in xs),
            "mean_test_score": statistics.fmean(x["test_score"] for x in xs),
            "share_positive": sum(x["test_return"] > 0 for x in xs) / len(xs),
            "mean_rank_stability": statistics.fmean(x["rank_stability"] for x in xs),
            "share_trend_picks": sum(x["pick"][0] == "ma" for x in xs) / len(xs),
            "share_idle_picks": sum(x["train_trades"] == 0 for x in xs) / len(xs),
            "mean_test_return_active": _mean_or_none(
                [x["test_return"] for x in xs if x["train_trades"] > 0]
            ),
        }
    return {"lam_eval": lam_eval, "aggregate": agg, "per_pair": per_pair}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ohlc_dir", type=pathlib.Path)
    ap.add_argument("--interval", default="15")
    ap.add_argument("--min-bars", type=int, default=500)
    ap.add_argument("--lam-eval", type=float, default=0.5)
    ap.add_argument("--full", action="store_true", help="include per-pair detail")
    a = ap.parse_args()
    out = run(a.ohlc_dir, a.interval, a.min_bars, a.lam_eval)
    if not a.full:
        out.pop("per_pair")
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
