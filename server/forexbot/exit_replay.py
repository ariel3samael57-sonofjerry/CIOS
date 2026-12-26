"""Exit-policy replay for the forex evolve gate (2026-12-02).

Replays H4 candles through the SAME exit semantics as paper_loop.py
(ATR stop/target checked on closes on the HOLD path, signal-flip closes
at the close, can_open block after stop/target/trail_lock exits) plus the
optional ATR trailing profit lock, so exit-policy candidates
(atr_trail_mult / atr_trail_arm_mult) can be validated by the evolve
gate before they ever touch the live paper config.

Signals come from the incumbent strategy (desired-position series per
bar). Costs: spread charged once per completed trade (price units),
matching botlib.backtest FX mode. Fill assumptions mirror the loop:
stop/target/flip exits fill at the bar close; a trail_lock exit fills
at the trailed stop price when the bar adverse extreme crosses it
(intra-bar ordering of extremes is unknowable from H4 data; the
favourable extreme is applied before the adverse check within a bar,
which is the optimistic ordering -- recorded here so the gate result
is read with that caveat).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat


def _close_trade(trades, pair, pos, exit_px, reason, spread_px):
    gross = pos["direction"] * (exit_px - pos["entry"])
    net = gross - spread_px
    pip = strat.pip(pair)
    trades.append({
        "pair": pair, "direction": pos["direction"],
        "entry": pos["entry"], "exit": exit_px, "reason": reason,
        "gross_pips": gross / pip, "net_pips": net / pip,
        "entry_idx": pos["entry_idx"],
    })


def replay_pair(pair, ohlc, signals, cfg):
    """Replay one pair. cfg carries atr_period/atr_stop_mult/
    atr_target_mult/atr_trail_mult/atr_trail_arm_mult/spread_pips."""
    closes = [float(c) for c in ohlc["close"]]
    highs = [float(h) for h in ohlc["high"]]
    lows = [float(l) for l in ohlc["low"]]
    n = len(closes)
    atr_vals = strat.atr(highs, lows, closes, int(cfg.get("atr_period", 14)))
    spread_px = float(cfg.get("spread_pips", 1.5)) * strat.pip(pair)
    trades = []
    pos = None
    last_exit = None  # (direction, reason)
    for i in range(n):
        sig = int(signals[i])
        px = closes[i]
        if pos is not None and sig != 0 and sig != pos["direction"]:
            _close_trade(trades, pair, pos, px, "flip", spread_px)
            last_exit = (pos["direction"], "flip")
            pos = None
        if pos is not None:
            # HOLD path (signal unchanged or flat): trail first (intra-bar
            # extremes), then fixed stop/target on the close -- the same
            # precedence paper_loop uses.
            peak_px, tstop, crossed = strat.trail_decision(
                pos, highs[i], lows[i], cfg)
            if cfg.get("atr_trail_mult"):
                pos["peak_px"] = peak_px
                if tstop is not None:
                    pos["trail_stop"] = tstop
            if crossed:
                _close_trade(trades, pair, pos, tstop, "trail_lock", spread_px)
                last_exit = (pos["direction"], "trail_lock")
                pos = None
            else:
                d = pos["direction"]
                reason = None
                if d > 0:
                    if px <= pos["stop"]:
                        reason = "stop"
                    elif px >= pos["target"]:
                        reason = "target"
                else:
                    if px >= pos["stop"]:
                        reason = "stop"
                    elif px <= pos["target"]:
                        reason = "target"
                if reason:
                    _close_trade(trades, pair, pos, px, reason, spread_px)
                    last_exit = (pos["direction"], reason)
                    pos = None
        if pos is None and sig != 0:
            blocked = (last_exit is not None and last_exit[0] == sig
                       and last_exit[1] in ("stop", "target", "trail_lock"))
            atr_value = atr_vals[i] if i < len(atr_vals) else None
            if not blocked and atr_value:
                stop, target = strat.stop_target(
                    px, sig, atr_value,
                    float(cfg.get("atr_stop_mult", 1.5)),
                    float(cfg.get("atr_target_mult", 3.0)))
                pos = {"direction": sig, "entry": px, "entry_idx": i,
                       "stop": stop, "target": target, "atr": atr_value,
                       "peak_px": px}
    if pos is not None:
        _close_trade(trades, pair, pos, closes[-1], "end", spread_px)
    return trades


def replay_metrics(ohlc_by_pair, signals_by_pair, cfg):
    """Aggregate replay across pairs -> gate metrics (pips space)."""
    trades = []
    for pair, ohlc in ohlc_by_pair.items():
        trades.extend(replay_pair(pair, ohlc, signals_by_pair[pair], cfg))
    pips = [t["net_pips"] for t in trades]
    n = len(pips)
    wins = [p for p in pips if p > 0]
    losses = [p for p in pips if p <= 0]
    gw, gl = sum(wins), -sum(losses)
    pf = gw / gl if gl > 0 else (float("inf") if gw > 0 else 0.0)
    reasons = {}
    for t in trades:
        reasons[t["reason"]] = reasons.get(t["reason"], 0) + 1
    return {
        "pips_net": round(sum(pips), 1),
        "profit_factor": round(pf, 2) if pf != float("inf") else pf,
        "trades": n,
        "win_rate": round(100.0 * len(wins) / n, 1) if n else 0.0,
        "expectancy_pips": round(sum(pips) / n, 2) if n else 0.0,
        "exit_reasons": reasons,
    }
