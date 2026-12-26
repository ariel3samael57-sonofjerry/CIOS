#!/usr/bin/env python3
"""3% shadow sleeve (job #1932, Adam-approved 2026-12-03).

Mirrors the main forex paper book's entries/exits at risk_pct=3.0 in a
separate paper ledger. Never places orders; observation only. Kill criteria:
first margin closeout, -25% drawdown, or 2 consecutive margin-call days
(util > 100% at entry check) -> sleeve halts and flags for Adam.
Margin-util cap at entry: 40%. Unit cap 1.5M. Spread charged per-unit.
"""
import json
import os
import sys
from datetime import datetime, timezone

FB = "/root/cios/forexbot"
sys.path.insert(0, FB)
import strategy as strat  # noqa: E402
import maintenance_guard  # noqa: E402

STATE = os.path.join(FB, "state", "shadow-sleeve-state.json")
MAIN_STATE = os.path.join(FB, "state", "paper-state.json")
CANDLES = os.path.join(FB, "state", "candles-cache.json")
STRATEGY = os.path.join(FB, "state", "strategy.json")
LOG = os.path.join(FB, "state", "shadow-sleeve-trades.jsonl")

RISK_PCT = 3.0
MAX_UNITS = 1_500_000
MARGIN_CAP = 0.40
LEVERAGE = 50.0
START_CASH = 100_000.0


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            return json.load(f)
    return {"cash": START_CASH, "realized": 0.0, "fees": 0.0, "trades": 0,
            "wins": 0, "positions": {}, "peak_equity": START_CASH,
            "margin_call_days": 0, "last_margin_call_date": None,
            "halted": None, "started": now_iso(),
            "last_run": None}


def save_state(st):
    with open(STATE, "w") as f:
        json.dump(st, f, indent=1)


def equity_of(st, prices):
    eq = st["cash"]
    for pair, pos in st["positions"].items():
        px = prices.get(pair)
        if px is not None:
            u = strat.usd_pnl(pair, pos["units"], pos["entry"], px, pos["direction"])
            if u is not None:
                eq += u
    return eq


def margin_used(st, prices):
    m = 0.0
    for pair, pos in st["positions"].items():
        px = prices.get(pair, pos["entry"])
        notional = pos["units"] * (px if not pair.startswith("USD_") else 1.0)
        m += notional / LEVERAGE
    return m


def close_position(st, pair, px, reason, cfg):
    pos = st["positions"].pop(pair)
    pnl = strat.usd_pnl(pair, pos["units"], pos["entry"], px, pos["direction"]) or 0.0
    spread = pos["units"] * cfg.get("spread_pips", 1.5) * strat.pip(pair)
    if pair.startswith("USD_"):
        spread /= px
    net = pnl - spread
    st["cash"] += net
    st["realized"] += net
    st["fees"] += spread
    st["trades"] += 1
    if net > 0:
        st["wins"] += 1
    rec = {"pair": pair, "direction": pos["direction"], "entry": pos["entry"],
           "exit": px, "exit_time": now_iso(), "units": pos["units"],
           "usd_net": round(net, 2), "spread": round(spread, 2),
           "exit_reason": reason}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def record_rejection(pair, reason, detail=""):
    rec = {"type": "rejection", "pair": pair, "reason": reason,
           "detail": detail, "time": now_iso()}
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def main():
    st = load_state()
    if st.get("halted"):
        print("shadow-sleeve: halted (%s)" % st["halted"])
        return
    with open(STRATEGY) as f:
        cfg = json.load(f)
    with open(CANDLES) as f:
        cache = json.load(f)
    with open(MAIN_STATE) as f:
        main_st = json.load(f)
    prices = {}
    for pair, data in cache.items():
        closes = data.get("closes") or []
        if closes:
            prices[pair] = closes[-1]

    actions = []
    # Mirror main-book exits: shadow positions whose pair left the main book.
    for pair in list(st["positions"].keys()):
        if pair not in main_st.get("positions", {}):
            px = prices.get(pair)
            if px is not None:
                rec = close_position(st, pair, px, "mirror_exit", cfg)
                actions.append("CLOSE %s net=%.2f" % (pair, rec["usd_net"]))
    # Mirror main-book entries at 3% sizing.
    maint_held, maint_reason = maintenance_guard.entries_held()
    for pair, mpos in main_st.get("positions", {}).items():
        if pair in st["positions"]:
            continue
        if maint_held:
            record_rejection(pair, "maintenance_hold", maint_reason)
            actions.append("REJECT %s maintenance_hold" % pair)
            continue
        px = prices.get(pair)
        if px is None:
            record_rejection(pair, "no_price")
            actions.append("REJECT %s no_price" % pair)
            continue
        data = cache.get(pair) or {}
        closes = data.get("closes") or []
        ohlc = data.get("ohlc") or {}
        atr_vals = strat.atr(ohlc.get("high") or [], ohlc.get("low") or [], closes,
                             cfg.get("atr_period", 14))
        atr_value = atr_vals[-1] if atr_vals else None
        eq = equity_of(st, prices)
        units = strat.risk_units(pair, eq, RISK_PCT, atr_value, px,
                                 cfg.get("atr_stop_mult", 1.5), MAX_UNITS)
        if units <= 0:
            record_rejection(pair, "zero_units", "atr=%s" % atr_value)
            actions.append("REJECT %s zero_units" % pair)
            continue
        notional = units * (px if not pair.startswith("USD_") else 1.0)
        util = (margin_used(st, prices) + notional / LEVERAGE) / eq if eq > 0 else 1.0
        if util > MARGIN_CAP:
            record_rejection(pair, "margin_cap", "util=%.3f cap=%.2f" % (util, MARGIN_CAP))
            actions.append("MARGIN_SKIP %s util=%.3f" % (pair, util))
            continue
        st["positions"][pair] = {"direction": mpos["direction"], "entry": px,
                                 "entry_time": now_iso(), "units": units}
        actions.append("OPEN %s %s units=%d" % (pair, "LONG" if mpos["direction"] > 0 else "SHORT", units))

    eq = equity_of(st, prices)
    st["peak_equity"] = max(st["peak_equity"], eq)
    util_now = margin_used(st, prices) / eq if eq > 0 else 0.0
    today = datetime.now(timezone.utc).date().isoformat()
    if util_now > 1.0:
        if st.get("last_margin_call_date") != today:
            st["margin_call_days"] += 1
            st["last_margin_call_date"] = today
    else:
        st["margin_call_days"] = 0
        st["last_margin_call_date"] = None
    dd = (st["peak_equity"] - eq) / st["peak_equity"] if st["peak_equity"] > 0 else 0.0
    if eq <= 0:
        st["halted"] = "margin closeout (equity %.2f <= 0) at %s" % (eq, now_iso())
    elif dd >= 0.25:
        st["halted"] = "drawdown %.1f%% >= 25%% at %s" % (dd * 100, now_iso())
    elif st["margin_call_days"] >= 2:
        st["halted"] = "2 consecutive margin-call days at %s" % now_iso()
    st["last_run"] = now_iso()
    st["equity"] = round(eq, 2)
    st["margin_util"] = round(util_now, 4)
    save_state(st)
    print("shadow-sleeve: equity=%.2f cash=%.2f trades=%d wins=%d open=%d util=%.3f actions=%s" % (
        eq, st["cash"], st["trades"], st["wins"], len(st["positions"]), util_now,
        "; ".join(actions) if actions else "none"))


if __name__ == "__main__":
    main()
