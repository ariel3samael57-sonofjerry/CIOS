"""Consecutive-loss streak study for paper krakenbot (job #5090).

Paper only, read-only on the paper journal (``PAPER_EXIT`` events). Reports the
distribution of losing streaks in the closed paper trades, the longest streak,
and how unusual that longest streak is against an iid null: if each trade lost
independently with the observed loss rate, how often would a run at least this
long appear in ``n`` trades? A large gap means losses cluster; a small one
means the streaks are what chance alone produces.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from collections.abc import Sequence


def load_pnls(path: str) -> list[float]:
    """Realised pnl of each PAPER_EXIT in time order (journal pnl, unmodified)."""
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("event") == "PAPER_EXIT" and isinstance(ev.get("pnl"), (int, float)):
                rows.append((float(ev.get("ts", 0.0)), float(ev["pnl"])))
    rows.sort(key=lambda r: r[0])
    return [p for _, p in rows]


def loss_streaks(pnls: Sequence[float]) -> list[int]:
    """Lengths of maximal runs of losing trades (pnl < 0), in order."""
    out, run = [], 0
    for p in pnls:
        if p < 0:
            run += 1
        elif run:
            out.append(run)
            run = 0
    if run:
        out.append(run)
    return out


def streak_histogram(streaks: Sequence[int]) -> dict[int, int]:
    return dict(sorted(Counter(streaks).items()))


def longest_run_p(n: int, p_loss: float, at_least: int, sims: int = 20000, seed: int = 5090) -> float:
    """P(longest loss run >= ``at_least``) in ``n`` iid trades with loss rate ``p_loss``."""
    if n <= 0 or at_least <= 0:
        return 1.0 if at_least <= 0 else 0.0
    rng = random.Random(seed)
    hits = 0
    for _ in range(sims):
        run = best = 0
        for _ in range(n):
            if rng.random() < p_loss:
                run += 1
                best = max(best, run)
            else:
                run = 0
        if best >= at_least:
            hits += 1
    return hits / sims


def analyse(pnls: Sequence[float], sims: int = 20000, seed: int = 5090) -> dict:
    n = len(pnls)
    losses = sum(1 for p in pnls if p < 0)
    streaks = loss_streaks(pnls)
    longest = max(streaks) if streaks else 0
    p_loss = losses / n if n else 0.0
    return {
        "trades": n,
        "losses": losses,
        "loss_rate": p_loss,
        "streak_count": len(streaks),
        "longest": longest,
        "mean_streak": sum(streaks) / len(streaks) if streaks else 0.0,
        "histogram": streak_histogram(streaks),
        "p_longest_iid": longest_run_p(n, p_loss, longest, sims, seed) if longest else 1.0,
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Losing-streak study on the paper journal (job #5090).")
    ap.add_argument("journal", help="paper journal.jsonl (read-only)")
    ap.add_argument("--sims", type=int, default=20000)
    args = ap.parse_args(argv)
    print(json.dumps(analyse(load_pnls(args.journal), args.sims), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
