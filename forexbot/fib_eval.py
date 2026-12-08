"""Honest evaluation of the Fibonacci retracement signal (job #3958). PAPER ONLY.

Reads a cached candle file (the paper loop's ``candles-long.json`` layout:
``{"pairs": {PAIR: {"times", "open", "high", "low", "close"}}}``), never the
network. For every pair it replays ``fib_signals.generate_signals`` bar by
bar, simulates each trade forward, and charges the spread on every trade.

Trade rules: enter at the signal bar close; exit at the stop or target, or at
the close after ``max_bars``. A bar that touches both stop and target counts
as a stop (pessimistic). One open trade per pair at a time.

Chance baseline: the same number of trades per pair, at random bars, with the
same side and the same stop/target distances (so the payoff geometry is
identical and only the Fibonacci timing differs). Repeated ``n_random`` times
with a fixed seed. ``p_value`` is the share of random runs whose expectancy is
at least the signal's. Results are also split by time (first half / second
half) as a walk-forward check; no parameter is fitted, so both halves are
out-of-sample for the fixed rule.

Usage: python3 forexbot/fib_eval.py CANDLES.json [--spread-pips 1.5] [--json OUT]
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fib_signals import generate_signals


def pip_of(pair: str) -> float:
    return 0.01 if pair.endswith("_JPY") else 0.0001


def simulate(o, h, lo, c, i, side, entry, stop, target, max_bars):
    """Return (exit_bar, exit_price, reason)."""
    n = len(c)
    for j in range(i + 1, min(n, i + 1 + max_bars)):
        if side == 1:
            if lo[j] <= stop:
                return j, min(o[j], stop), "stop"
            if h[j] >= target:
                return j, max(o[j], target), "target"
        else:
            if h[j] >= stop:
                return j, max(o[j], stop), "stop"
            if lo[j] <= target:
                return j, min(o[j], target), "target"
    j = min(n - 1, i + max_bars)
    return j, c[j], "time"


def _trade_r(side, entry, stop, exit_price, spread_px):
    risk = abs(entry - stop)
    pnl = side * (exit_price - entry) - spread_px
    return pnl / risk if risk > 0 else 0.0, pnl


def evaluate_pair(series, pair, spread_pips, max_bars, min_score):
    o, h, lo, c = series["open"], series["high"], series["low"], series["close"]
    pip = pip_of(pair)
    spread_px = spread_pips * pip
    trades = []
    busy_until = -1
    for s in generate_signals(o, h, lo, c, pip, min_score=min_score):
        if s.index <= busy_until or s.index >= len(c) - 1:
            continue
        j, px, why = simulate(o, h, lo, c, s.index, s.side, s.entry, s.stop, s.target, max_bars)
        r, pnl = _trade_r(s.side, s.entry, s.stop, px, spread_px)
        trades.append({"pair": pair, "bar": s.index, "time": series["times"][s.index],
                       "side": s.side, "score": s.score, "r": r, "pips": pnl / pip,
                       "reason": why, "stop_dist": abs(s.entry - s.stop),
                       "target_dist": abs(s.target - s.entry)})
        busy_until = j
    return trades


def random_baseline(series, pair, trades, spread_pips, max_bars, rng):
    o, h, lo, c = series["open"], series["high"], series["low"], series["close"]
    pip = pip_of(pair)
    spread_px = spread_pips * pip
    out = []
    n = len(c)
    for t in trades:
        i = rng.randrange(20, n - 2)
        entry = c[i]
        stop = entry - t["side"] * t["stop_dist"]
        target = entry + t["side"] * t["target_dist"]
        _, px, _ = simulate(o, h, lo, c, i, t["side"], entry, stop, target, max_bars)
        out.append(_trade_r(t["side"], entry, stop, px, spread_px)[0])
    return out


def summarize(rs):
    if not rs:
        return {"trades": 0}
    wins = sum(1 for r in rs if r > 0)
    return {"trades": len(rs), "win_rate": wins / len(rs), "expectancy_r": sum(rs) / len(rs),
            "total_r": sum(rs)}


def run(candles, spread_pips=1.5, max_bars=60, min_score=3, n_random=200, seed=3958):
    rng = random.Random(seed)
    all_trades, per_pair = [], {}
    for pair, series in sorted(candles["pairs"].items()):
        tr = evaluate_pair(series, pair, spread_pips, max_bars, min_score)
        all_trades += tr
        times = series["times"]
        mid = times[len(times) // 2]
        per_pair[pair] = {"bars": len(times), "first": times[0], "last": times[-1],
                          "split_at": mid, **summarize([t["r"] for t in tr])}
    sig = summarize([t["r"] for t in all_trades])
    rand_exp = []
    for _ in range(n_random):
        rs = []
        for pair, series in sorted(candles["pairs"].items()):
            tr = [t for t in all_trades if t["pair"] == pair]
            rs += random_baseline(series, pair, tr, spread_pips, max_bars, rng)
        if rs:
            rand_exp.append(sum(rs) / len(rs))
    p_value = None
    if rand_exp and all_trades:
        p_value = sum(1 for e in rand_exp if e >= sig["expectancy_r"]) / len(rand_exp)
    halves = {"first_half": [], "second_half": []}
    for t in all_trades:
        key = "first_half" if t["time"] < per_pair[t["pair"]]["split_at"] else "second_half"
        halves[key].append(t["r"])
    return {
        "params": {"spread_pips": spread_pips, "max_bars": max_bars, "min_score": min_score,
                   "n_random": n_random, "seed": seed},
        "signal": sig,
        "walk_forward": {k: summarize(v) for k, v in halves.items()},
        "by_score": {str(s): summarize([t["r"] for t in all_trades if t["score"] == s])
                     for s in sorted({t["score"] for t in all_trades})},
        "exit_reasons": {r: sum(1 for t in all_trades if t["reason"] == r)
                         for r in ("stop", "target", "time")},
        "chance_baseline": {"mean_expectancy_r": (sum(rand_exp) / len(rand_exp)) if rand_exp else None,
                            "p_value": p_value},
        "per_pair": per_pair,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("candles")
    ap.add_argument("--spread-pips", type=float, default=1.5)
    ap.add_argument("--max-bars", type=int, default=60)
    ap.add_argument("--min-score", type=int, default=3)
    ap.add_argument("--n-random", type=int, default=200)
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    with open(a.candles) as fh:
        candles = json.load(fh)
    res = run(candles, a.spread_pips, a.max_bars, a.min_score, a.n_random)
    text = json.dumps(res, indent=2)
    if a.json:
        Path(a.json).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
