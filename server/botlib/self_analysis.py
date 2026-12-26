"""Self-analysis — the analysis half of the evolution loop.

The bots analyse their own trading performance (win/loss by strategy,
pair, regime, hour; where they lose money; failure patterns; live-vs-
backtest divergence) and use that analysis to drive self-improvement:
focus on what works, fix what fails, drop strategies that lose live even
if they passed the backtest gate.

Rule: LIVE OUTRANKS BACKTEST.  A strategy that passed the gate but loses
live gets dropped.  The loop is analyse -> improve -> evolve -> analyse
again, continuously, never stopping.

Input is a list of trade dicts with flexible field names (trades may come
from either arm):

* asset: ``asset`` / ``pair`` / ``symbol``
* strategy: ``strategy`` (name)
* direction: ``direction`` (+1/-1) or ``side`` ('long'/'short')
* pnl: ``pnl`` / ``net`` (price units) and/or ``pnl_pips`` / ``net_pips``
* entry/exit: ``entry_price``/``exit_price``, ``entry_idx``/``exit_idx``,
  ``ts``/``entry_ts``/``exit_ts`` (epoch seconds or ISO strings)
* regime: ``regime`` (label at entry, if supplied)

Missing optional fields just mean that breakdown is skipped, never a
crash.  An optional ``ohlc_by_asset`` / ``regimes_by_asset`` lets the
analyser attribute trades to regimes itself when labels are not on the
trades.
"""

import math
from datetime import datetime, timezone

__all__ = [
    "analyze_trades", "compare_live_vs_backtest",
    "detect_failure_patterns", "improvement_directives",
]

_MIN_EVIDENCE = 5       # trades behind a reported failure pattern
_MIN_LIVE_TRADES = 20   # trades before anything may be dropped


def _get(trade, *names, default=None):
    for name in names:
        if name in trade and trade[name] is not None:
            return trade[name]
    return default


def _norm_trade(trade):
    pnl = _get(trade, "pnl", "net")
    if pnl is None:
        pnl = _get(trade, "pnl_pips", "net_pips", default=0.0)
    direction = _get(trade, "direction", default=None)
    if direction is None:
        side = str(_get(trade, "side", default="")).lower()
        direction = 1 if side.startswith("long") else (
            -1 if side.startswith("short") else 0)
    ts = _get(trade, "entry_ts", "ts", "timestamp")
    hour = None
    if ts is not None:
        try:
            if isinstance(ts, (int, float)):
                dt = datetime.fromtimestamp(ts, tz=timezone.utc)
            else:
                dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
            hour = dt.hour
        except (ValueError, TypeError, OverflowError):
            hour = None
    return {
        "asset": _get(trade, "asset", "pair", "symbol", default="unknown"),
        "strategy": _get(trade, "strategy", default="unknown"),
        "direction": direction,
        "pnl": float(pnl),
        "regime": _get(trade, "regime", default=None),
        "entry_idx": _get(trade, "entry_idx"),
        "exit_idx": _get(trade, "exit_idx"),
        "hour": hour,
        "raw": trade,
    }


def _summarise(trades):
    n = len(trades)
    wins = [t["pnl"] for t in trades if t["pnl"] > 0]
    losses = [t["pnl"] for t in trades if t["pnl"] <= 0]
    net = sum(t["pnl"] for t in trades)
    gw = sum(wins)
    gl = -sum(losses)
    if n == 0:
        pf = 0.0
    elif gl == 0:
        pf = float("inf")
    else:
        pf = gw / gl
    return {
        "trades": n,
        "wins": len(wins),
        "win_rate": (len(wins) / n) if n else 0.0,
        "net": net,
        "profit_factor": pf,
        "avg_win": (sum(wins) / len(wins)) if wins else 0.0,
        "avg_loss": (sum(losses) / len(losses)) if losses else 0.0,
        "expectancy": (net / n) if n else 0.0,
    }


def _group(trades, key_fn):
    groups = {}
    for t in trades:
        groups.setdefault(key_fn(t), []).append(t)
    return {k: _summarise(v) for k, v in groups.items()}


def analyze_trades(trades, ohlc_by_asset=None, regimes_by_asset=None):
    """Analyse a list of trade dicts.  Returns a report dict with
    ``overall``, ``by_strategy``, ``by_pair``, ``by_regime``,
    ``by_hour``, ``loss_patterns`` and ``drawdown``.  Breakdowns that
    cannot be computed (no data) are empty dicts / empty lists, with a
    ``notes`` list explaining what was skipped."""
    norm = [_norm_trade(t) for t in (trades or [])]
    notes = []

    # Regime attribution: prefer the label on the trade; else derive it
    # from regimes_by_asset at the entry index.
    if regimes_by_asset:
        for t in norm:
            if t["regime"] is None and t["entry_idx"] is not None:
                labels = regimes_by_asset.get(t["asset"])
                if labels and 0 <= t["entry_idx"] < len(labels):
                    t["regime"] = labels[t["entry_idx"]]
    elif any(t["regime"] is None for t in norm):
        notes.append("by_regime: some trades lack a regime label and no "
                     "regimes_by_asset was supplied; they are grouped "
                     "under 'unknown'")

    by_strategy = _group(norm, lambda t: t["strategy"])
    by_pair = _group(norm, lambda t: t["asset"])
    by_regime = _group(norm, lambda t: t["regime"] or "unknown")
    hourly = [t for t in norm if t["hour"] is not None]
    by_hour = _group(hourly, lambda t: t["hour"]) if hourly else {}
    if not hourly:
        notes.append("by_hour: no timestamps on trades, skipped")

    # Equity curve (trades in given order) and drawdown episodes.
    equity = [0.0]
    for t in norm:
        equity.append(equity[-1] + t["pnl"])
    peak = 0.0
    peak_i = 0
    max_dd = 0.0
    worst = {"start_idx": 0, "end_idx": 0, "depth": 0.0}
    dd_start = 0
    longest = {"trades": 0, "start_idx": 0, "end_idx": 0}
    cur_start = 0
    for i, eq in enumerate(equity):
        if eq > peak:
            peak, peak_i = eq, i
            if i - cur_start > longest["trades"]:
                longest = {"trades": i - cur_start,
                           "start_idx": cur_start, "end_idx": i}
            cur_start = i
        dd = peak - eq
        if dd > max_dd:
            max_dd = dd
            worst = {"start_idx": peak_i, "end_idx": i, "depth": dd}
    if len(equity) - 1 - cur_start > longest["trades"]:
        longest = {"trades": len(equity) - 1 - cur_start,
                   "start_idx": cur_start, "end_idx": len(equity) - 1}
    drawdown = {
        "max_drawdown": max_dd,
        "longest_drawdown_trades": longest["trades"],
        "worst_drawdown": worst,
        "longest_drawdown": longest,
    }

    # Largest losing trades with their conditions.
    losers = sorted((t for t in norm if t["pnl"] < 0),
                    key=lambda t: t["pnl"])[:5]
    loss_patterns = {
        "worst_trades": [
            {"pnl": t["pnl"], "strategy": t["strategy"],
             "asset": t["asset"], "regime": t["regime"],
             "hour": t["hour"], "direction": t["direction"]}
            for t in losers],
        "worst_drawdown": worst,
    }

    return {
        "overall": _summarise(norm),
        "by_strategy": by_strategy,
        "by_pair": by_pair,
        "by_regime": by_regime,
        "by_hour": by_hour,
        "loss_patterns": loss_patterns,
        "drawdown": drawdown,
        "notes": notes,
    }


def compare_live_vs_backtest(live_metrics, backtest_metrics,
                             thresholds=None):
    """Flag strategies whose live performance diverges from backtest.

    ``live_metrics`` / ``backtest_metrics`` map strategy name ->
    ``{net_per_trade / expectancy, win_rate, profit_factor}`` (live
    metrics come from ``analyze_trades()['by_strategy']``; backtest
    metrics are the ones recorded when the strategy was promoted).
    Flags (each ``{strategy, metric, live, backtest, severity}``):

    * live net per trade < 50% of backtest net per trade;
    * live win rate > 10pp below backtest win rate;
    * live profit factor < 1.0 while backtest was > 1.2.

    ``thresholds`` overrides ``net_per_trade_ratio`` (0.5),
    ``win_rate_pp`` (0.10) and ``live_pf`` (1.0) / ``backtest_pf`` (1.2).
    """
    th = dict(net_per_trade_ratio=0.5, win_rate_pp=0.10,
              live_pf=1.0, backtest_pf=1.2)
    if thresholds:
        th.update(thresholds)
    flags = []
    for name, live in (live_metrics or {}).items():
        bt = (backtest_metrics or {}).get(name)
        if not bt:
            continue
        live_ept = live.get("expectancy", live.get("net_per_trade"))
        bt_ept = bt.get("expectancy", bt.get("net_per_trade"))
        if live_ept is not None and bt_ept:
            ratio = live_ept / bt_ept
            if ratio < th["net_per_trade_ratio"]:
                flags.append({
                    "strategy": name, "metric": "net_per_trade",
                    "live": live_ept, "backtest": bt_ept,
                    "severity": "high" if ratio <= 0 else "medium"})
        live_wr = live.get("win_rate")
        bt_wr = bt.get("win_rate")
        if live_wr is not None and bt_wr is not None:
            if bt_wr - live_wr > th["win_rate_pp"]:
                flags.append({
                    "strategy": name, "metric": "win_rate",
                    "live": live_wr, "backtest": bt_wr,
                    "severity": "high"
                    if bt_wr - live_wr > 2 * th["win_rate_pp"]
                    else "medium"})
        live_pf = live.get("profit_factor")
        bt_pf = bt.get("profit_factor")
        if live_pf is not None and bt_pf is not None:
            if live_pf < th["live_pf"] and bt_pf > th["backtest_pf"]:
                flags.append({
                    "strategy": name, "metric": "profit_factor",
                    "live": live_pf, "backtest": bt_pf,
                    "severity": "high"})
    return flags


def detect_failure_patterns(report):
    """Find recurring losing conditions from the report breakdowns.
    Each pattern is ``{description, evidence}``; only patterns with at
    least 5 trades of evidence are reported."""
    patterns = []
    by_regime = report.get("by_regime", {}) or {}
    by_strategy = report.get("by_strategy", {}) or {}
    by_pair = report.get("by_pair", {}) or {}
    by_hour = report.get("by_hour", {}) or {}
    overall = report.get("overall", {}) or {}

    # Strategy x regime: a strategy that wins in one regime and loses in
    # another.  (Needs regime-tagged trades; computed from the breakdowns
    # we have — strategy-level win rates by regime are derived when the
    # report was built from regime-tagged trades, so here we use the
    # overall per-regime win rates plus per-strategy win rates.)
    for regime, stats in by_regime.items():
        if stats["trades"] >= _MIN_EVIDENCE and stats["net"] < 0:
            patterns.append({
                "description":
                    f"losing regime: {regime} markets net "
                    f"{stats['net']:.4g} over {stats['trades']} trades "
                    f"(win rate {stats['win_rate']:.0%})",
                "evidence": {"regime": regime, **stats},
            })
    # Pair concentration of losses.
    total_loss = -min(0.0, sum(s["net"] for s in by_pair.values()
                               if s["net"] < 0))
    net_total = overall.get("net", 0.0)
    for pair, stats in by_pair.items():
        if stats["trades"] >= _MIN_EVIDENCE and stats["net"] < 0:
            share = (-stats["net"] / total_loss) if total_loss > 0 else 0.0
            if share >= 0.5:
                patterns.append({
                    "description":
                        f"pair {pair} accounts for {share:.0%} of net "
                        f"losses ({stats['net']:.4g} over "
                        f"{stats['trades']} trades)",
                    "evidence": {"pair": pair, "loss_share": share,
                                 **stats},
                })
    # Losing hours.
    for hour, stats in sorted(by_hour.items()):
        if stats["trades"] >= _MIN_EVIDENCE and stats["net"] < 0:
            patterns.append({
                "description":
                    f"hour {int(hour):02d}:00 has negative expectancy "
                    f"({stats['net']:.4g} over {stats['trades']} trades, "
                    f"win rate {stats['win_rate']:.0%})",
                "evidence": {"hour": hour, **stats},
            })
    # Losing strategies.
    for name, stats in by_strategy.items():
        if stats["trades"] >= _MIN_EVIDENCE and stats["net"] < 0:
            patterns.append({
                "description":
                    f"strategy {name} is net-negative live "
                    f"({stats['net']:.4g} over {stats['trades']} trades, "
                    f"win rate {stats['win_rate']:.0%})",
                "evidence": {"strategy": name, **stats},
            })
    return patterns


def improvement_directives(report, live_vs_backtest_flags=None):
    """Turn analysis into directives: ``{drop, focus, fix, note?}``.

    * DROP any strategy with live net < 0 over 20+ trades (live outranks
      backtest — a strategy that passed the gate but loses live goes).
    * FOCUS on the strategy families / regimes with the best live
      expectancy (positive, 5+ trades).
    * FIX entries point at failure patterns with a concrete suggestion.
    * With < 20 live trades total, return empty directives plus a note
      and drop nothing.
    """
    overall = report.get("overall", {}) or {}
    if overall.get("trades", 0) < _MIN_LIVE_TRADES:
        return {"drop": [], "focus": [], "fix": [],
                "note": "insufficient live data "
                        f"({overall.get('trades', 0)} trades < "
                        f"{_MIN_LIVE_TRADES}); no strategy dropped"}

    drop = [name for name, s in (report.get("by_strategy", {}) or {}).items()
            if s["trades"] >= _MIN_LIVE_TRADES and s["net"] < 0]
    # Also drop strategies flagged as high-severity live-vs-backtest
    # divergences with a negative live expectancy.
    for flag in (live_vs_backtest_flags or []):
        if flag.get("severity") == "high":
            name = flag["strategy"]
            live = (report.get("by_strategy", {}) or {}).get(name, {})
            if live.get("expectancy", 0) < 0 and name not in drop:
                drop.append(name)

    focus = []
    ranked = sorted(
        ((s["expectancy"], name)
         for name, s in (report.get("by_strategy", {}) or {}).items()
         if s["trades"] >= _MIN_EVIDENCE and s["expectancy"] > 0),
        reverse=True)
    focus.extend(name for _, name in ranked[:3])
    ranked_reg = sorted(
        ((s["expectancy"], name)
         for name, s in (report.get("by_regime", {}) or {}).items()
         if name != "unknown" and s["trades"] >= _MIN_EVIDENCE
         and s["expectancy"] > 0),
        reverse=True)
    focus.extend(f"regime:{name}" for _, name in ranked_reg[:2])

    fix = []
    for pat in detect_failure_patterns(report):
        desc = pat["description"]
        ev = pat["evidence"]
        if "losing regime" in desc:
            suggestion = (f"avoid {ev['regime']} markets for this "
                          f"strategy (add an ADX/ATR regime filter) or "
                          f"retest with different parameters")
        elif desc.startswith("pair "):
            suggestion = (f"reduce exposure to {ev['pair']} or retest "
                          f"it with pair-specific parameters")
        elif desc.startswith("hour "):
            suggestion = (f"avoid trading hour {int(ev['hour']):02d}:00 "
                          f"or retest with a time filter")
        elif desc.startswith("strategy "):
            suggestion = (f"retest {ev['strategy']} with different "
                          f"parameters; tighten the ATR stop; if it "
                          f"still loses live, drop it")
        else:
            suggestion = "retest with different parameters"
        fix.append({"strategy": ev.get("strategy", ev.get("pair",
                        ev.get("regime", "unknown"))),
                    "pattern": desc, "suggestion": suggestion})
    return {"drop": drop, "focus": focus, "fix": fix}
