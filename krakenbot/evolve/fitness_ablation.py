"""Fitness ablation and weighting variants for paper evolve (job #3505/#3647).

Paper only, pure functions. ``components`` splits ``backtest.fitness`` into
its four terms (Sharpe, Sortino, drawdown penalty, trade-count penalty) and is
tested to reproduce it exactly, so ablations always refer to the live formula.
``ablate`` removes terms; ``variant`` re-weights them; ``rank_shift`` measures
how much a change reorders a candidate population (Kendall tau, top-k overlap).
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from collections.abc import Mapping, Sequence

DD_WEIGHT = 20.0
TRADE_FREE = 100
TRADE_PENALTY = 0.01
TERMS = ("sharpe", "sortino", "drawdown", "trades")


def components(m: Mapping) -> dict[str, float] | None:
    """Signed terms of ``backtest.fitness``; ``None`` when it would return -100."""
    returns = m.get("returns", [])
    if not returns or len(returns) < 2:
        return None
    n = len(returns)
    mean = sum(returns) / n
    var = sum((r - mean) ** 2 for r in returns) / (n - 1)
    std = math.sqrt(var) if var > 0 else 0.0
    sharpe = mean / std * math.sqrt(252) if std else 0.0
    down = [r for r in returns if r < 0]
    if down:
        dstd = math.sqrt(sum(r * r for r in down) / len(down))
        sortino = mean / dstd * math.sqrt(252) if dstd > 0 else 0.0
    else:
        sortino = sharpe
    return {
        "sharpe": sharpe / 2.0,
        "sortino": sortino / 2.0,
        "drawdown": -DD_WEIGHT * m.get("max_drawdown", 0.0),
        "trades": -TRADE_PENALTY * max(0, m.get("num_trades", 0) - TRADE_FREE),
    }


def ablate(m: Mapping, drop: Sequence[str] = ()) -> float:
    """Fitness with the named terms removed (``-100`` for degenerate input)."""
    bad = set(drop) - set(TERMS)
    if bad:
        raise ValueError(f"unknown terms: {sorted(bad)}")
    c = components(m)
    if c is None:
        return -100.0
    return sum(v for k, v in c.items() if k not in drop)


def variant(m: Mapping, w_sharpe: float = 1.0, w_sortino: float = 1.0,
            w_drawdown: float = 1.0, w_trades: float = 1.0) -> float:
    """Fitness with each term scaled by a weight (all 1.0 = live formula)."""
    if min(w_sharpe, w_sortino, w_drawdown, w_trades) < 0:
        raise ValueError("weights must be non-negative")
    c = components(m)
    if c is None:
        return -100.0
    return (w_sharpe * c["sharpe"] + w_sortino * c["sortino"]
            + w_drawdown * c["drawdown"] + w_trades * c["trades"])


def kendall_tau(a: Sequence[float], b: Sequence[float]) -> float | None:
    """Kendall tau-a between two score lists (``None`` if fewer than 2 items)."""
    if len(a) != len(b):
        raise ValueError("length mismatch")
    n = len(a)
    if n < 2:
        return None
    s = 0
    for i, j in itertools.combinations(range(n), 2):
        d = (a[i] - a[j]) * (b[i] - b[j])
        s += (d > 0) - (d < 0)
    return s / (n * (n - 1) / 2)


def rank_shift(population: Sequence[Mapping], scorer_a, scorer_b, top_k: int = 3) -> dict:
    """How much does moving from scorer A to scorer B reorder ``population``?"""
    a = [scorer_a(m) for m in population]
    b = [scorer_b(m) for m in population]
    k = min(top_k, len(population))
    top = lambda s: set(sorted(range(len(s)), key=lambda i: (-s[i], i))[:k])
    return {
        "kendall_tau": kendall_tau(a, b),
        "top_k_overlap": len(top(a) & top(b)) / k if k else None,
        "winner_changed": (max(range(len(a)), key=lambda i: (a[i], -i))
                           != max(range(len(b)), key=lambda i: (b[i], -i))) if a else None,
    }


def population_from_csv(paths: Sequence, fast: int = 10, slow: int = 30,
                        fee: float = 0.0026) -> list[dict]:
    """One candidate per OHLC file: SMA crossover trade returns plus drawdown."""
    from krakenbot.evolve.wf_stability import load_closes, sma_trade_returns
    pop = []
    for p in paths:
        rets = sma_trade_returns(load_closes(p), fast, slow, fee)
        if len(rets) < 2:
            continue
        eq = peak = 1.0
        dd = 0.0
        for r in rets:
            eq *= 1 + r
            peak = max(peak, eq)
            dd = max(dd, 1 - eq / peak)
        pop.append({"returns": rets, "max_drawdown": dd, "num_trades": len(rets)})
    return pop


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--top-k", type=int, default=5)
    a = ap.parse_args(argv)
    pop = population_from_csv(a.csv)
    from krakenbot.evolve.backtest import fitness
    out = {"candidates": len(pop), "ablations": {}}
    for t in TERMS:
        out["ablations"][f"drop_{t}"] = rank_shift(
            pop, fitness, lambda m, t=t: ablate(m, [t]), a.top_k)
    for name, kw in (("dd_weight_x0.5", {"w_drawdown": 0.5}), ("dd_weight_x5", {"w_drawdown": 5.0}),
                     ("sortino_only", {"w_sharpe": 0.0, "w_sortino": 2.0})):
        out["ablations"][name] = rank_shift(pop, fitness, lambda m, kw=kw: variant(m, **kw), a.top_k)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
