"""Turnover penalty for the paper evolve fitness (jobs #1994/#4707).

Paper only. Turnover here is round trips per day (``num_trades / days``): how
hard a candidate churns the account. ``fitness_with_turnover`` subtracts
``weight * turnover`` from the live ``fitness_ablation`` terms (so the base is
the same formula ``backtest.fitness`` uses). The live formula only punishes
trades above 100, which a 17-day run never reaches, so today turnover is
free; this term closes that gap. ``compare_weights`` shows how much each
weight reorders a real candidate population.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence

DEFAULT_WEIGHT = 0.15
BARS_PER_DAY_15M = 96


def turnover(m: Mapping, days: float) -> float:
    """Round trips per day."""
    if days <= 0:
        raise ValueError("days must be > 0")
    return m.get("num_trades", 0) / days


def fitness_with_turnover(m: Mapping, days: float, weight: float = DEFAULT_WEIGHT) -> float:
    """Live fitness (no trade-count term) minus ``weight * turnover``; -100 if degenerate."""
    from krakenbot.evolve.fitness_ablation import ablate

    if weight < 0:
        raise ValueError("weight must be >= 0")
    base = ablate(m)
    if base == -100.0:
        return -100.0
    return base - weight * turnover(m, days)


def compare_weights(population: Sequence[Mapping], days: Sequence[float],
                    weights: Sequence[float] = (0.0, 0.05, 0.15, 0.5, 1.5), top_k: int = 5) -> dict:
    """Rank shift of each weight against weight 0, over a population."""
    from krakenbot.evolve.fitness_ablation import rank_shift

    index = {id(m): d for m, d in zip(population, days)}
    base = lambda m: fitness_with_turnover(m, index[id(m)], 0.0)
    out = {}
    for w in weights:
        scorer = lambda m, w=w: fitness_with_turnover(m, index[id(m)], w)
        out[str(w)] = rank_shift(population, base, scorer, top_k)
    return out


def population(paths: Sequence, fast: int = 10, slow: int = 30, fee: float = 0.0026):
    """One candidate per OHLC file (SMA crossover); returns (candidates, days per candidate)."""
    from krakenbot.evolve.fitness_ablation import population_from_csv
    from krakenbot.evolve.wf_stability import load_closes

    pop, days = [], []
    for p in paths:
        cand = population_from_csv([p], fast, slow, fee)
        if cand:
            pop.append(cand[0])
            days.append(len(load_closes(p)) / BARS_PER_DAY_15M)
    return pop, days


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Turnover-penalised fitness vs live ranking (jobs #1994/#4707).")
    ap.add_argument("csv", nargs="+", help="Kraken 15m OHLC CSVs (read-only)")
    ap.add_argument("--top-k", type=int, default=5)
    a = ap.parse_args(argv)
    pop, days = population(a.csv)
    t = sorted(turnover(m, d) for m, d in zip(pop, days))
    out = {"candidates": len(pop),
           "turnover_per_day": {"median": t[len(t) // 2], "p90": t[int(len(t) * 0.9)], "max": t[-1]} if t else {},
           "weights": compare_weights(pop, days, top_k=a.top_k) if pop else {}}
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
