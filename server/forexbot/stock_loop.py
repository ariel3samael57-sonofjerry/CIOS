"""Forex-arm stock paper loop (hourly, PAPER ONLY).

Paper-trades Kraken xStocks (tokenized equities) on the forex arm's own
ledger, consuming the shared universe/data service in /root/cios/stocks.
Long-only spot (xStocks are spot tokens; no shorting in v1). Forex risk
conventions: 1% risk/trade to the ATR stop, ATR stop/target exits,
correlation guard counted across FX + stock positions (a stock long is
a short-USD risk-on position for the USD-direction cap).

Never sends an order anywhere. PaperGuard.check() runs first, exactly
like the FX paper loop. Costs mirror the FX loop's spread-on-close
model with xStock venue fees: round-trip cost = taker 0.08% + live
spread, charged on close and recorded as fees.

State:
  state/stock-paper-state.json   — cash, positions, expectancy history
  state/stock-paper-trades.jsonl — one JSON line per closed trade
  state/stock-strategy.json      — strategy cfg (evolve-promoted)
  /root/cios/state/forexbot-stocks-stats.json — stats (Kraken format)
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/root/cios/stocks")
sys.path.insert(0, "/root/cios")
from paper_guard import PaperGuard
import strategy as strat
import maintenance_guard
import xstocks as xs

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, "state")
STOCK_STATE = os.path.join(STATE, "stock-paper-state.json")
FX_STATE = os.path.join(STATE, "paper-state.json")
TRADES_LOG = os.path.join(STATE, "stock-paper-trades.jsonl")
STOCK_CFG_PATH = os.path.join(STATE, "stock-strategy.json")
STATS_PATH = "/root/cios/state/forexbot-stocks-stats.json"
START_CASH = 100000.0

TAKER_FEE = 0.0008
MAKER_FEE = 0.0

DEFAULT_CFG = {
    "name": "EMA20/50 crossover, H4 (stocks)",
    "strategy_family": "ema_cross",
    "strategy_params": {"fast": 20, "slow": 50},
    "strategy_components": [],
    "fast_ema": 20,
    "slow_ema": 50,
    "risk_pct": 1.0,
    "atr_period": 14,
    "atr_stop_mult": 1.5,
    "atr_target_mult": 3.0,
    "max_same_direction_usd": 4,
    "max_stock_positions": 5,
    "max_notional_frac": 0.20,
    "daily_loss_frac": 0.03,
    "max_hold_s": 240 * 3600,
    "expectancy_min_exits": 3,
    "expectancy_cooldown_s": 7 * 86400,
    "paper_start_cash_usd": START_CASH,
}


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load_cfg():
    cfg = dict(DEFAULT_CFG)
    try:
        with open(STOCK_CFG_PATH) as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg


def load_state():
    if os.path.exists(STOCK_STATE):
        with open(STOCK_STATE) as f:
            return json.load(f)
    return {"cash": START_CASH, "start_cash": START_CASH, "positions": {},
            "last_exit": {}, "pair_rets": {}, "pair_last_exit": {},
            "last_signal": {}, "day_key": None, "day_equity": None,
            "trades": 0, "wins": 0, "realized": 0.0, "fees": 0.0,
            "created": now_iso()}


def save_state(st):
    tmp = STOCK_STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, STOCK_STATE)


def load_fx_positions():
    try:
        with open(FX_STATE) as f:
            return json.load(f).get("positions") or {}
    except Exception:
        return {}


def equity_of(st, prices):
    return st["cash"] + sum(
        pos["shares"] * (prices.get(pair) or pos.get("mark") or pos["entry"])
        for pair, pos in st["positions"].items())


def expectancy_ok(st, pair, cfg, now=None):
    """Same rule as the Kraken fee gate: >=N exits and mean net < 0 blocks."""
    now = time.time() if now is None else float(now)
    rets = st.get("pair_rets", {}).get(pair) or []
    if len(rets) < int(cfg.get("expectancy_min_exits", 3)):
        return True
    if sum(rets) / len(rets) >= 0.0:
        return True
    cooldown = float(cfg.get("expectancy_cooldown_s") or 0)
    last = st.get("pair_last_exit", {}).get(pair)
    if cooldown > 0 and last is not None and now - float(last) >= cooldown:
        st["pair_rets"][pair] = []
        return True
    return False


def correlation_guard_ok(st, fx_positions, cfg):
    """Stock longs count as short-USD (risk-on) toward the USD cap.

    Blocks when FX short-USD positions + open stock longs reach
    max_same_direction_usd, or stock positions reach max_stock_positions.
    """
    if len(st["positions"]) >= int(cfg.get("max_stock_positions", 5)):
        return False, "max_stock_positions"
    cap = int(cfg.get("max_same_direction_usd", 4))
    count = len(st["positions"])
    for pair, po in (fx_positions or {}).items():
        if strat.usd_direction(pair, po.get("direction", 0)) == -1:
            count += 1
    if count >= cap:
        return False, "corr_usd_cap"
    return True, "ok"


def check_exit(pos, px):
    stop, target = pos.get("stop"), pos.get("target")
    if stop is None or target is None:
        return None
    if px <= stop:
        return "stop"
    if px >= target:
        return "target"
    return None


def close_position(st, pair, px, reason, spread_frac):
    pos = st["positions"].pop(pair)
    gross = pos["shares"] * px
    cost_usd = gross * (TAKER_FEE + float(spread_frac or 0.0))
    proceeds = gross - cost_usd
    pnl = proceeds - pos["cost"]
    st["cash"] += proceeds
    st["realized"] += pnl
    st["fees"] += cost_usd
    st["trades"] += 1
    win = pnl > 0
    if win:
        st["wins"] += 1
    net_ret = pnl / pos["cost"] if pos["cost"] > 0 else 0.0
    st.setdefault("pair_rets", {}).setdefault(pair, []).append(net_ret)
    st["pair_rets"][pair] = st["pair_rets"][pair][-5:]
    st.setdefault("pair_last_exit", {})[pair] = time.time()
    st.setdefault("last_exit", {})[pair] = {
        "direction": 1, "reason": reason, "time": now_iso()}
    rec = {"pair": pair, "direction": 1, "entry": pos["entry"], "exit": px,
           "exit_time": now_iso(), "shares": pos["shares"],
           "usd_net": round(pnl, 2), "net_ret": round(net_ret, 6),
           "win": win, "exit_reason": reason,
           "stop": pos.get("stop"), "target": pos.get("target")}
    with open(TRADES_LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def open_position(st, pair, px, highs, lows, closes, cfg, prices, fx_positions):
    held, reason = maintenance_guard.entries_held()
    if held:
        return False, "maintenance_hold"
    atr_vals = strat.atr(highs, lows, closes, int(cfg.get("atr_period", 14)))
    atr_value = atr_vals[-1] if atr_vals else None
    if atr_value is None or atr_value <= 0:
        return False, "no_atr"
    stop_mult = float(cfg.get("atr_stop_mult", 1.5))
    target_mult = float(cfg.get("atr_target_mult", 3.0))
    stop, target = strat.stop_target(px, 1, atr_value, stop_mult, target_mult)
    equity = equity_of(st, prices)
    risk_usd = equity * float(cfg.get("risk_pct", 1.0)) / 100.0
    shares = risk_usd / (stop_mult * atr_value)
    notional = shares * px
    cap = equity * float(cfg.get("max_notional_frac", 0.20))
    if notional > cap:
        shares = cap / px
        notional = cap
    cost = notional * (1 + MAKER_FEE)
    if cost > st["cash"] or notional < 50.0:
        return False, "no_cash_or_too_small"
    shares = round(shares, 6)
    st["cash"] -= cost
    st["positions"][pair] = {
        "direction": 1, "entry": px, "entry_time": now_iso(),
        "shares": shares, "cost": cost, "mark": px,
        "stop": stop, "target": target, "atr": atr_value,
    }
    return True, "ok"


def write_stats(st, prices):
    unreal = 0.0
    open_pos = []
    for pair, pos in sorted(st["positions"].items()):
        px = prices.get(pair) or pos.get("mark") or pos["entry"]
        u = pos["shares"] * px - pos["cost"]
        unreal += u
        open_pos.append({"pair": pair, "qty": pos["shares"],
                         "entry": pos["entry"], "mark": px,
                         "cost": round(pos["cost"], 2),
                         "unrealized": round(u, 2)})
    equity = st["cash"] + sum(
        pos["shares"] * (prices.get(pair) or pos.get("mark") or pos["entry"])
        for pair, pos in st["positions"].items())
    stats = {
        "source": "forexbot-stock-loop",
        "source_path": STOCK_STATE,
        "taken": now_iso(), "copied": now_iso(),
        "paper_only": True, "live_trading": False,
        "cash": round(st["cash"], 2), "start_cash": st["start_cash"],
        "fees": round(st.get("fees", 0.0), 2),
        "realized": round(st["realized"], 2),
        "unrealized": round(unreal, 2),
        "equity": round(equity, 2),
        "pnl_vs_start": round(equity - st["start_cash"], 2),
        "trades": st["trades"], "wins": st["wins"],
        "win_rate": round(100.0 * st["wins"] / st["trades"], 1) if st["trades"] else 0.0,
        "open_positions": open_pos,
        "updated": now_iso(),
        "bot": "forexbot-stocks",
    }
    with open(STATS_PATH, "w") as f:
        json.dump(stats, f, indent=1)
    return stats


def main():
    PaperGuard().check()
    cfg = load_cfg()
    st = load_state()
    universe = xs.load_universe()
    wl = xs.load_watchlist()
    client = xs.PublicClient()
    now = time.time()
    actions = []

    try:
        tick = xs.fetch_tickers(client, sorted(universe))
    except Exception as e:
        print("stock-loop: ticker unavailable (%s); state unchanged" % type(e).__name__)
        return 0
    prices = {p: xs.last_price(r) for p, r in tick.items() if xs.last_price(r)}
    spreads = {p: xs.spread_frac(r) for p, r in tick.items()}

    # day-loss guard bookkeeping
    eq_now = equity_of(st, prices)
    day_key = int(now // 86400)
    if st.get("day_key") != day_key:
        st["day_key"], st["day_equity"] = day_key, eq_now
    day_pnl = (eq_now - st["day_equity"]) / st["day_equity"] if st.get("day_equity") else 0.0
    daily_blocked = day_pnl <= -abs(float(cfg.get("daily_loss_frac", 0.03)))

    # ---- exits ----
    for pair in list(st["positions"]):
        pos = st["positions"][pair]
        px = prices.get(pair)
        if px is None:
            continue
        pos["mark"] = px
        rec = universe.get(pair)
        reason = None
        if rec is None or rec.get("status") != "online":
            reason = "delisted"
        else:
            if pos.get("stop") is None or pos.get("target") is None:
                try:
                    rows = xs.fetch_bars(client, pair, 240)
                    d = xs.bars_to_ohlc_dict(rows)
                    atr_vals = strat.atr(d["high"], d["low"], d["close"],
                                         int(cfg.get("atr_period", 14)))
                    if atr_vals and atr_vals[-1]:
                        pos["stop"], pos["target"] = strat.stop_target(
                            pos["entry"], 1, atr_vals[-1],
                            float(cfg.get("atr_stop_mult", 1.5)),
                            float(cfg.get("atr_target_mult", 3.0)))
                        pos["atr"] = atr_vals[-1]
                except Exception:
                    pass
            reason = check_exit(pos, px)
            if reason is None:
                held = now - _entry_ts(pos)
                if held >= float(cfg.get("max_hold_s", 240 * 3600)):
                    reason = "time_stop"
        if reason:
            rec_out = close_position(st, pair, px, reason, spreads.get(pair))
            actions.append("CLOSE %s LONG @ %.2f %s usd_net=%.2f win=%s"
                           % (pair, px, reason, rec_out["usd_net"], rec_out["win"]))

    # ---- entries ----
    fx_positions = load_fx_positions()
    if xs.entry_window_open(now, wl) and not daily_blocked:
        ranked = sorted(universe, key=lambda p: -xs.notional_24h(tick.get(p)))
        for pair in ranked:
            if pair in st["positions"]:
                continue
            ok, _why = xs.liquidity_ok(pair, tick.get(pair), wl, universe)
            if not ok:
                continue
            px = prices.get(pair)
            if not px:
                continue
            try:
                rows = xs.fetch_bars(client, pair, 240)
            except Exception:
                continue
            if len(rows) < 60 or not xs.bars_fresh(rows, 240, now=now):
                continue
            d = xs.bars_to_ohlc_dict(rows)
            sig = strat.signal_ohlc(d, cfg)
            if sig <= 0:
                st.setdefault("signal_reset_ts", {})[pair] = now
                continue
            if _reentry_blocked(st, pair):
                continue
            if not expectancy_ok(st, pair, cfg, now=now):
                actions.append("EXPECTANCY_BLOCK %s" % pair)
                continue
            ok, why = correlation_guard_ok(st, fx_positions, cfg)
            if not ok:
                actions.append("CORR_BLOCK %s %s" % (pair, why))
                continue
            opened, why = open_position(st, pair, px, d["high"], d["low"],
                                        d["close"], cfg, prices, fx_positions)
            if opened:
                actions.append("OPEN %s LONG @ %.2f shares=%.4f"
                               % (pair, px, st["positions"][pair]["shares"]))
            else:
                actions.append("OPEN_FAIL %s %s" % (pair, why))

    # signal exits for held pairs whose H4 signal flipped negative
    for pair in list(st["positions"]):
        px = prices.get(pair)
        if px is None:
            continue
        try:
            rows = xs.load_bars(pair, 240)
            if len(rows) < 60:
                continue
            d = xs.bars_to_ohlc_dict(rows)
            if strat.signal_ohlc(d, cfg) < 0:
                rec_out = close_position(st, pair, px, "signal_exit",
                                         spreads.get(pair))
                actions.append("CLOSE %s LONG @ %.2f signal_exit usd_net=%.2f win=%s"
                               % (pair, px, rec_out["usd_net"], rec_out["win"]))
        except Exception:
            continue

    save_state(st)
    stats = write_stats(st, prices)
    print("stock-loop: actions=%d equity=%.2f cash=%.2f trades=%d wins=%d open=%d"
          % (len(actions), stats["equity"], stats["cash"], stats["trades"],
             stats["wins"], len(stats["open_positions"])))
    for a in actions:
        print("  ", a)
    return 0


def _entry_ts(pos):
    try:
        return time.mktime(time.strptime(pos["entry_time"], "%Y-%m-%dT%H:%M:%SZ")) \
            - time.timezone
    except Exception:
        return time.time()


def _reentry_blocked(st, pair):
    """Mirror of the FX can_open rule: after a stop/target exit, no
    same-direction re-entry until a non-positive signal bar intervenes
    (recorded in signal_reset_ts)."""
    last = st.get("last_exit", {}).get(pair) or {}
    if last.get("reason") not in ("stop", "target"):
        return False
    reset_ts = st.get("signal_reset_ts", {}).get(pair)
    if reset_ts is None:
        return True
    try:
        exit_ts = time.mktime(time.strptime(last["time"], "%Y-%m-%dT%H:%M:%SZ")) \
            - time.timezone
    except Exception:
        return True
    return float(reset_ts) <= exit_ts


if __name__ == "__main__":
    sys.exit(main())
