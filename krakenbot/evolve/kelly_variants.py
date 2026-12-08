"""Kelly-criterion variants for paper position sizing (jobs #5120/#5585/#6027).

Paper only, read-only. ``kelly_sizer.py`` has the textbook win-rate / payoff formula. This
module adds what a small noisy sample needs: ``optimal_fraction`` maximises the *realised*
mean log growth ``mean(log(1 + f*r))`` over a trade-return sample (no normality or
two-outcome assumption), ``fractional`` scales it down, and ``shrunk_fraction`` takes a low
quantile of the optimal fraction over bootstrap resamples, so a candidate whose edge is not
distinguishable from zero gets a size near zero instead of a confident one.
"""

from __future__ import annotations

import argparse
import json
import math
import random
from collections.abc import Sequence


def growth(f: float, returns: Sequence[float]) -> float:
    """Mean log growth per trade at fraction ``f``; ``-inf`` if any trade would wipe out the account."""
    total = 0.0
    for r in returns:
        x = 1 + f * r
        if x <= 0:
            return float("-inf")
        total += math.log(x)
    return total / len(returns)


def optimal_fraction(returns: Sequence[float], f_max: float = 1.0, steps: int = 200) -> tuple[float, float]:
    """(f*, growth at f*) maximising ``growth`` on a grid over [0, f_max]; f* = 0 if no edge."""
    if not returns:
        raise ValueError("returns must not be empty")
    if f_max <= 0 or steps < 1:
        raise ValueError("f_max and steps must be positive")
    best_f, best_g = 0.0, 0.0
    for k in range(1, steps + 1):
        f = f_max * k / steps
        g = growth(f, returns)
        if g > best_g:
            best_f, best_g = f, g
    return best_f, best_g


def fractional(f: float, k: float = 0.5) -> float:
    if not 0 <= k <= 1:
        raise ValueError("k must be in [0, 1]")
    return f * k


def shrunk_fraction(returns: Sequence[float], n_boot: int = 200, q: float = 0.25, seed: int = 6027,
                    f_max: float = 1.0, steps: int = 100) -> float:
    """``q``-quantile of the optimal fraction over bootstrap resamples (conservative size)."""
    if not returns:
        raise ValueError("returns must not be empty")
    if not 0 <= q <= 1 or n_boot < 1:
        raise ValueError("need 0 <= q <= 1 and n_boot >= 1")
    rng = random.Random(seed)
    n = len(returns)
    fs = sorted(optimal_fraction([returns[rng.randrange(n)] for _ in range(n)], f_max, steps)[0]
                for _ in range(n_boot))
    return fs[min(len(fs) - 1, int(q * len(fs)))]


def classic_kelly(returns: Sequence[float]) -> float:
    """Textbook ``p - (1 - p) / b`` from win rate and average win / average loss, clamped to [0, 1]."""
    wins = [r for r in returns if r > 0]
    losses = [-r for r in returns if r < 0]
    if not returns or not wins:
        return 0.0
    if not losses:
        return 1.0
    p = len(wins) / len(returns)
    b = (sum(wins) / len(wins)) / (sum(losses) / len(losses))
    return min(1.0, max(0.0, p - (1 - p) / b))


def analyse(returns: Sequence[float], seed: int = 6027) -> dict:
    f, g = optimal_fraction(returns)
    return {"trades": len(returns), "mean": sum(returns) / len(returns),
            "classic_kelly": classic_kelly(returns), "optimal_f": f, "growth_at_optimal": g,
            "half_optimal_f": fractional(f), "shrunk_f": shrunk_fraction(returns, seed=seed)}


def load_paper_returns(path: str) -> list[float]:
    """Per-trade return = journal pnl / (entry * qty), each exit matched to its earlier entry."""
    opens: dict[str, list[dict]] = {}
    events = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("event") in ("PAPER_POSITION", "PAPER_EXIT"):
                events.append(ev)
    events.sort(key=lambda e: float(e.get("ts", 0.0)))
    out = []
    for ev in events:
        pair = ev.get("pair")
        if ev["event"] == "PAPER_POSITION":
            opens.setdefault(pair, []).append(ev)
        elif opens.get(pair) and isinstance(ev.get("pnl"), (int, float)):
            pos = opens[pair].pop(0)
            notional = (pos.get("entry") or 0.0) * (pos.get("qty") or 0.0)
            if notional > 0:
                out.append(float(ev["pnl"]) / notional)
    return out


def sweep(paths: Sequence[str]) -> dict:
    """Per Kraken file: SMA 10/30 trade returns -> Kelly variants; counts of candidates with an edge."""
    from krakenbot.evolve.wf_stability import load_closes, sma_trade_returns

    scored = pos_opt = pos_shrunk = 0
    for p in paths:
        r = sma_trade_returns(load_closes(p), 10, 30)
        if len(r) < 10:
            continue
        scored += 1
        a = analyse(r)
        pos_opt += a["optimal_f"] > 0
        pos_shrunk += a["shrunk_f"] > 0
    return {"candidates": scored, "optimal_f_positive": pos_opt, "shrunk_f_positive": pos_shrunk}


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kelly variants on paper trades and SMA candidates (job #6027).")
    ap.add_argument("--journal", help="paper journal.jsonl (read-only)")
    ap.add_argument("csv", nargs="*", help="Kraken OHLC CSVs for the candidate sweep (read-only)")
    a = ap.parse_args(argv)
    out = {}
    if a.journal:
        r = load_paper_returns(a.journal)
        out["paper_journal"] = analyse(r) if r else {"trades": 0}
    if a.csv:
        out["sma_10_30_sweep"] = sweep(a.csv)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
