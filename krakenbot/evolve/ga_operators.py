"""Genetic-algorithm operators and a small search loop for paper evolve (jobs #6063/#6065/#6168/#4785).

Paper only. ``genome.py`` has gene bounds and clipping but no recombination. This adds crossover
(uniform, blend/BLX-alpha, one-point), Gaussian mutation with a decaying rate schedule, tournament
selection, and ``evolve`` (elitist GA with a fitness cache). Genes are numeric; ``bounds`` maps
name -> (lo, hi, is_int). Everything takes an explicit ``random.Random`` so runs are reproducible.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

Bounds = Mapping[str, tuple[float, float, bool]]
Genome = dict


def _clip(name: str, v: float, bounds: Bounds):
    lo, hi, is_int = bounds[name]
    v = min(hi, max(lo, v))
    return round(v) if is_int else v


def random_genome(bounds: Bounds, rng: random.Random) -> Genome:
    return {k: _clip(k, rng.uniform(lo, hi), bounds) for k, (lo, hi, _) in bounds.items()}


def uniform_crossover(a: Genome, b: Genome, rng: random.Random, p: float = 0.5) -> Genome:
    if a.keys() != b.keys():
        raise ValueError("parents must share genes")
    return {k: (a[k] if rng.random() < p else b[k]) for k in a}


def one_point_crossover(a: Genome, b: Genome, rng: random.Random) -> Genome:
    if a.keys() != b.keys():
        raise ValueError("parents must share genes")
    keys = list(a)
    cut = rng.randint(1, len(keys) - 1) if len(keys) > 1 else 1
    return {k: (a[k] if i < cut else b[k]) for i, k in enumerate(keys)}


def blend_crossover(a: Genome, b: Genome, bounds: Bounds, rng: random.Random, alpha: float = 0.3) -> Genome:
    """BLX-alpha: each gene drawn uniformly from the parents' interval widened by ``alpha`` each side."""
    if a.keys() != b.keys():
        raise ValueError("parents must share genes")
    out = {}
    for k in a:
        lo, hi = sorted((a[k], b[k]))
        span = hi - lo
        out[k] = _clip(k, rng.uniform(lo - alpha * span, hi + alpha * span), bounds)
    return out


def mutation_rate(gen: int, gens: int, start: float = 0.3, end: float = 0.05) -> float:
    """Linearly decaying per-gene mutation probability from ``start`` (gen 0) to ``end`` (last gen)."""
    if gens < 1 or not 0 <= end <= start <= 1:
        raise ValueError("need gens >= 1 and 0 <= end <= start <= 1")
    return start if gens == 1 else start + (end - start) * min(gen, gens - 1) / (gens - 1)


def mutate(g: Genome, bounds: Bounds, rng: random.Random, rate: float, sigma: float = 0.1) -> Genome:
    """Gaussian mutation: each gene changes with probability ``rate`` by N(0, sigma * range)."""
    out = dict(g)
    for k, (lo, hi, _) in bounds.items():
        if rng.random() < rate:
            out[k] = _clip(k, g[k] + rng.gauss(0.0, sigma * (hi - lo)), bounds)
    return out


def tournament(pop: Sequence[Genome], fits: Sequence[float], rng: random.Random, k: int = 3) -> Genome:
    if not pop or len(pop) != len(fits) or k < 1:
        raise ValueError("need a population, matching fitnesses and k >= 1")
    best = max((rng.randrange(len(pop)) for _ in range(k)), key=lambda i: fits[i])
    return pop[best]


def evolve(fitness: Callable[[Genome], float], bounds: Bounds, pop_size: int = 12, gens: int = 10,
           seed: int = 6063, elite: int = 2) -> dict:
    """Elitist GA. Returns best genome/fitness, history of best-per-generation, and evaluation count."""
    if pop_size < 2 or gens < 1 or not 0 <= elite < pop_size:
        raise ValueError("need pop_size >= 2, gens >= 1, 0 <= elite < pop_size")
    rng = random.Random(seed)
    cache: dict[tuple, float] = {}

    def fit(g: Genome) -> float:
        key = tuple(g[k] for k in sorted(g))
        if key not in cache:
            cache[key] = fitness(g)
        return cache[key]

    pop = [random_genome(bounds, rng) for _ in range(pop_size)]
    history = []
    for gen in range(gens):
        fits = [fit(g) for g in pop]
        order = sorted(range(pop_size), key=lambda i: fits[i], reverse=True)
        history.append(fits[order[0]])
        nxt = [pop[i] for i in order[:elite]]
        rate = mutation_rate(gen, gens)
        while len(nxt) < pop_size:
            pa, pb = tournament(pop, fits, rng), tournament(pop, fits, rng)
            child = blend_crossover(pa, pb, bounds, rng) if rng.random() < 0.5 else uniform_crossover(pa, pb, rng)
            nxt.append(mutate(child, bounds, rng, rate))
        pop = nxt
    fits = [fit(g) for g in pop]
    i = max(range(pop_size), key=lambda j: fits[j])
    history.append(fits[i])
    return {"best": pop[i], "fitness": fits[i], "history": history, "evaluations": len(cache)}


# ---- real-data demo: GA vs grid over SMA fast/slow on cached Kraken bars ----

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


def sma_mean_trade(closes: Sequence[float], fast: int, slow: int, fee: float = 0.0026) -> tuple[float, int]:
    """(sum of trade net returns, trade count) for the long-only SMA crossover."""
    if fast >= slow:
        return 0.0, 0
    cs = [0.0]
    for c in closes:
        cs.append(cs[-1] + c)
    prev, entry, tot, n = None, None, 0.0, 0
    for i in range(slow - 1, len(closes)):
        f = (cs[i + 1] - cs[i + 1 - fast]) / fast
        s = (cs[i + 1] - cs[i + 1 - slow]) / slow
        if prev is not None:
            if entry is None and prev[0] <= prev[1] and f > s:
                entry = closes[i]
            elif entry is not None and prev[0] >= prev[1] and f < s:
                tot += closes[i] * (1 - fee) / (entry * (1 + fee)) - 1
                n += 1
                entry = None
        prev = (f, s)
    return tot, n


def pooled_fitness(series: Sequence[Sequence[float]]) -> Callable[[Genome], float]:
    def f(g: Genome) -> float:
        tot = n = 0
        for c in series:
            t, k = sma_mean_trade(c, g["fast"], g["slow"])
            tot += t
            n += k
        return tot / n if n else -1.0
    return f


SMA_BOUNDS: Bounds = {"fast": (3, 20, True), "slow": (21, 100, True)}


def demo(paths: Sequence[str | Path], seed: int = 6063) -> dict:
    series = [c for c in (load_closes(p) for p in paths) if len(c) > 120]
    fit = pooled_fitness(series)
    grid = {(f, s): fit({"fast": f, "slow": s}) for f in (3, 5, 8, 10, 13, 16, 20) for s in (25, 30, 40, 50, 60, 80, 100)}
    gb = max(grid, key=grid.get)
    ga = evolve(fit, SMA_BOUNDS, pop_size=12, gens=10, seed=seed)
    return {"files": len(series), "grid_evals": len(grid), "grid_best": {"fast": gb[0], "slow": gb[1]},
            "grid_fitness": grid[gb], "ga_evals": ga["evaluations"], "ga_best": ga["best"],
            "ga_fitness": ga["fitness"], "ga_history": [round(h, 6) for h in ga["history"]]}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="GA vs grid over SMA fast/slow on Kraken bars (job #6063).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--seed", type=int, default=6063)
    a = ap.parse_args(argv)
    print(json.dumps(demo(a.csv, a.seed), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
