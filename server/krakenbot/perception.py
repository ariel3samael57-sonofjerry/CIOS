"""Perception learning for the Kraken paper bot (parity with forex #878).

Closed paper trades are the bot's ground truth about its own perception:
which entries paid, which exit reasons dominate losses, and whether high-
volatility entries perceive worse than calm ones. This module rebuilds
those stats durably from the journal (the in-memory PaperPolicy view dies
on restart) and turns them into:

* per-pair + global perception metrics (win rate, expectancy, profit
  factor, exit-reason mix, ATR-regime split), and
* bounded parameter suggestions for the evolve/research candidate
  generators, and
* the all-axes promotion comparison: a candidate must beat the incumbent
  on net AND profit factor AND win rate AND expectancy (the forex #878
  gate), never on a single flattering axis.

Manual-reset exits (operator closes, e.g. the 2026-12-01 clean-slate
reset) are counted separately and excluded from strategy perception: they
say nothing about signal quality.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

MANUAL_REASONS = frozenset({"manual_reset", "portfolio_kill"})
PROMOTE_MIN_PF = 1.0


def perception_metrics(pnls):
    """Win rate (%), expectancy (mean pnl), profit factor from a pnl list."""
    n = len(pnls)
    if not n:
        return {"trades": 0, "win_rate": 0.0, "expectancy": 0.0,
                "profit_factor": 0.0, "net": 0.0}
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    gl = -sum(losses)
    pf = (sum(wins) / gl) if gl > 0 else (float("inf") if wins else 0.0)
    return {
        "trades": n,
        "win_rate": round(100.0 * len(wins) / n, 1),
        "expectancy": round(sum(pnls) / n, 4),
        "profit_factor": round(pf, 3) if pf != float("inf") else pf,
        "net": round(sum(pnls), 2),
    }


def beats_current(cand, cur):
    """All-axes promotion test (forex #878 parity).

    The candidate must beat the incumbent on net AND profit factor AND
    win rate AND expectancy, with profit factor above the floor. Returns
    (ok, reasons) where reasons names every axis that failed.
    """
    reasons = []
    if not (cand.get("net", 0.0) > cur.get("net", 0.0)):
        reasons.append("net_not_better")
    cpf = cand.get("profit_factor", 0.0)
    if not (cpf > PROMOTE_MIN_PF and cpf > cur.get("profit_factor", 0.0)):
        reasons.append("profit_factor_not_better")
    if not (cand.get("win_rate", 0.0) > cur.get("win_rate", 0.0)):
        reasons.append("win_rate_not_better")
    if not (cand.get("expectancy", 0.0) > cur.get("expectancy", 0.0)):
        reasons.append("expectancy_not_better")
    return (not reasons), reasons


def _iter_journal(path):
    p = Path(path)
    if not p.exists():
        return
    with p.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except ValueError:
                continue


def analyze_journal(path, since_ts=None):
    """Rebuild closed-trade perception stats from PAPER_EXIT journal events.

    PAPER_POSITION events carry entry ATR (atr_pct) for the regime split;
    older positions without it fall in the "unknown" bucket. Manual-reset
    and portfolio-kill exits are tallied apart and excluded from the
    strategy stats.
    """
    entries = {}
    trades = []
    manual = []
    for ev in _iter_journal(path):
        ts = float(ev.get("ts") or 0)
        if since_ts is not None and ts < float(since_ts):
            continue
        name = ev.get("event")
        pair = ev.get("pair")
        if name == "PAPER_POSITION" and pair:
            entries[pair] = ev
        elif name == "PAPER_EXIT" and pair:
            entry_ev = entries.pop(pair, {})
            rec = {
                "pair": pair,
                "ts": ts,
                "reason": ev.get("reason") or "unknown",
                "pnl": float(ev.get("pnl") or 0.0),
                "fee": float(ev.get("fee") or 0.0),
                "entry": entry_ev.get("entry"),
                "qty": entry_ev.get("qty"),
                "atr_pct": entry_ev.get("atr_pct"),
                "hold_s": (ts - float(entry_ev.get("ts") or ts)) if entry_ev else None,
            }
            if rec["reason"] in MANUAL_REASONS:
                manual.append(rec)
            else:
                trades.append(rec)

    def _stats(sel):
        pnls = [t["pnl"] for t in sel]
        m = perception_metrics(pnls)
        reasons = {}
        for t in sel:
            reasons[t["reason"]] = reasons.get(t["reason"], 0) + 1
        m["exit_reasons"] = reasons
        holds = [t["hold_s"] for t in sel if t["hold_s"] is not None]
        m["avg_hold_h"] = round(statistics.mean(holds) / 3600.0, 2) if holds else None
        return m

    per_pair = {}
    for pair in sorted({t["pair"] for t in trades}):
        per_pair[pair] = _stats([t for t in trades if t["pair"] == pair])

    atr_vals = [t["atr_pct"] for t in trades if t["atr_pct"] is not None]
    regimes = {}
    if len(atr_vals) >= 6:
        med = statistics.median(atr_vals)
        hi = [t for t in trades if t["atr_pct"] is not None and t["atr_pct"] > med]
        lo = [t for t in trades if t["atr_pct"] is not None and t["atr_pct"] <= med]
        regimes = {"atr_median_pct": med, "high_atr": _stats(hi), "low_atr": _stats(lo)}

    return {
        "global": _stats(trades),
        "per_pair": per_pair,
        "atr_regimes": regimes,
        "manual_exits": {"trades": len(manual), "net": round(sum(t["pnl"] for t in manual), 2)},
        "trades": trades,
    }


def suggestions(stats, params):
    """Bounded policy-parameter suggestions from perception stats.

    Returns {"policy": {key: value}, "notes": [str]}. Suggestions only ever
    move one step and stay inside sane bounds; the validation gate decides.
    """
    params = dict(params or {})
    out = {}
    notes = []
    g = stats.get("global") or {}
    reasons = g.get("exit_reasons") or {}
    n = g.get("trades") or 0
    stop_mult = float(params.get("atr_stop_mult") or 0.0)
    target_mult = float(params.get("atr_target_mult") or 0.0)
    if n >= 10 and stop_mult > 0:
        stop_exits = reasons.get("atr_stop", 0)
        if stop_exits / n > 0.45:
            out["atr_stop_mult"] = round(min(4.0, stop_mult + 0.5), 2)
            notes.append(
                "atr_stop exits are %.0f%% of closes; widen stop %.2f -> %.2f"
                % (100.0 * stop_exits / n, stop_mult, out["atr_stop_mult"]))
        target_exits = reasons.get("atr_target", 0)
        if target_mult > 0 and target_exits / n < 0.10:
            out["atr_target_mult"] = round(max(1.5, target_mult - 0.5), 2)
            notes.append(
                "atr_target hit rate %.0f%%; tighten target %.2f -> %.2f"
                % (100.0 * target_exits / n, target_mult, out["atr_target_mult"]))
    regimes = stats.get("atr_regimes") or {}
    hi, lo = regimes.get("high_atr"), regimes.get("low_atr")
    if hi and lo and hi.get("trades", 0) >= 5 and lo.get("trades", 0) >= 5:
        if hi["win_rate"] + 15.0 < lo["win_rate"]:
            notes.append(
                "high-ATR entries win %.0f%% vs %.0f%% in low-ATR regimes; "
                "a volatility entry filter may improve perception at 1%% risk"
                % (hi["win_rate"], lo["win_rate"]))
    return {"policy": out, "notes": notes}
