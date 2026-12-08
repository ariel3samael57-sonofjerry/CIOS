"""Monte Carlo robustness tester for paper evolve candidates (job #3522/#3645).

Paper only: pure functions over a candidate's closed-trade returns. Two
resampling modes answer different questions:

  ``bootstrap``  draw trades with replacement (iid, or in blocks to keep
                 streaks): how much could the *outcome* differ with a
                 different draw of trades?
  ``shuffle``    permute the same trades: the final equity is fixed, so only
                 the path (max drawdown) changes: how much of the drawdown is
                 order luck?

A candidate is ``robust`` only if the bootstrap says it is profitable in at
least ``min_p_profit`` of paths AND the 5th-percentile final return is
positive AND the drawdown ruin probability is at most ``max_p_ruin``.
Deterministic for a given seed.
"""

from __future__ import annotations

import argparse
import json
import math
import random
from collections.abc import Mapping, Sequence


def _quantile(sorted_vals: Sequence[float], q: float) -> float:
    if not sorted_vals:
        raise ValueError("no values")
    pos = q * (len(sorted_vals) - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def _path(rets: Sequence[float]) -> tuple[float, float]:
    """(final return, max drawdown as a positive fraction) of a compounded path."""
    eq = peak = 1.0
    max_dd = 0.0
    for r in rets:
        eq *= 1 + r
        if eq <= 0:
            return -1.0, 1.0
        peak = max(peak, eq)
        max_dd = max(max_dd, 1 - eq / peak)
    return eq - 1, max_dd


def _draw(rets: Sequence[float], n: int, block: int, rng: random.Random) -> list[float]:
    out: list[float] = []
    m = len(rets)
    while len(out) < n:
        start = rng.randrange(m)
        out.extend(rets[(start + k) % m] for k in range(block))
    return out[:n]


def robustness(returns: Sequence[float], n_paths: int = 1000, mode: str = "bootstrap",
               block: int = 1, ruin_dd: float = 0.5, min_trades: int = 20,
               min_p_profit: float = 0.8, max_p_ruin: float = 0.05,
               seed: int = 3522) -> dict:
    """Resample ``returns`` (fractional trade returns) and summarise the paths."""
    if mode not in ("bootstrap", "shuffle"):
        raise ValueError("mode must be 'bootstrap' or 'shuffle'")
    if n_paths < 1 or block < 1 or not (0 < ruin_dd <= 1):
        raise ValueError("n_paths and block must be >= 1 and 0 < ruin_dd <= 1")
    rets = [float(r) for r in returns]
    if any(not math.isfinite(r) or r <= -1 for r in rets):
        raise ValueError("returns must be finite and greater than -1")
    n = len(rets)
    out = {"mode": mode, "trades": n, "n_paths": n_paths, "seed": seed}
    if n < min_trades:
        out.update(robust=False, reason=f"fewer than {min_trades} trades")
        return out
    rng = random.Random(seed)
    finals, dds = [], []
    for _ in range(n_paths):
        if mode == "bootstrap":
            sample = _draw(rets, n, block, rng)
        else:
            sample = rets[:]
            rng.shuffle(sample)
        f, d = _path(sample)
        finals.append(f)
        dds.append(d)
    finals.sort()
    dds.sort()
    p_profit = sum(1 for f in finals if f > 0) / n_paths
    p_ruin = sum(1 for d in dds if d >= ruin_dd) / n_paths
    p5 = _quantile(finals, 0.05)
    out.update(
        observed_final=_path(rets)[0],
        observed_max_dd=_path(rets)[1],
        p_profit=p_profit,
        final_p5=p5, final_p50=_quantile(finals, 0.5), final_p95=_quantile(finals, 0.95),
        max_dd_p50=_quantile(dds, 0.5), max_dd_p95=_quantile(dds, 0.95),
        p_ruin=p_ruin, ruin_dd=ruin_dd,
    )
    if mode == "bootstrap":
        out["robust"] = p_profit >= min_p_profit and p5 > 0 and p_ruin <= max_p_ruin
    else:
        out["robust"] = p_ruin <= max_p_ruin
    return out


def rank_candidates(candidates: Mapping[str, Sequence[float]], **kw) -> list[dict]:
    """Bootstrap every candidate; robust first, then by p5 final return."""
    rows = [{"name": k, **robustness(v, **kw)} for k, v in candidates.items()]
    rows.sort(key=lambda r: (not r["robust"], -r.get("final_p5", -1e9), r["name"]))
    return rows


def sweep(paths: Sequence, paths_n: int = 1000, block: int = 1, fee: float = 0.0026,
          seed: int = 3522) -> dict:
    """Per SMA pair: how many OHLC files give a *robust* candidate.

    One candidate = one file (pair) x one SMA parameter pair, so every path is
    a realistic single-market trade sequence, not a pool of unrelated markets.
    """
    from statistics import median

    from krakenbot.evolve.wf_stability import (
        DEFAULT_GRID,
        load_closes,
        sma_trade_returns,
    )

    closes_by_file = {str(p): load_closes(p) for p in paths}
    out = {}
    for f, s_ in DEFAULT_GRID:
        rows = []
        for closes in closes_by_file.values():
            r = robustness(sma_trade_returns(closes, f, s_, fee), n_paths=paths_n,
                           block=block, seed=seed)
            if "p_profit" in r:
                rows.append(r)
        out[f"sma{f}/{s_}"] = {
            "candidates_evaluated": len(rows),
            "robust": sum(1 for r in rows if r["robust"]),
            "median_p_profit": median(r["p_profit"] for r in rows) if rows else None,
            "median_final_p50": median(r["final_p50"] for r in rows) if rows else None,
            "median_max_dd_p95": median(r["max_dd_p95"] for r in rows) if rows else None,
        }
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--paths", type=int, default=1000)
    ap.add_argument("--block", type=int, default=1)
    ap.add_argument("--fee", type=float, default=0.0026)
    a = ap.parse_args(argv)
    print(json.dumps(sweep(a.csv, a.paths, a.block, a.fee), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
