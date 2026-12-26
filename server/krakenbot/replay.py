"""Offline replay of the paper strategy on cached 5m/15m OHLC (PAPER RESEARCH ONLY).

Used by the 1.1.0 signal audit and by tests to compare the 1.0.0 builtin
entry logic against 1.1.0 signal filters. Pure stdlib, no network, no keys,
never places orders. Bars are closed bars; a signal on bar i fills at the
close of bar i (no look-ahead). Exits are checked on later 5m closes with the
same risk.should_exit rules the paper bot uses (or a paper exit policy).
"""

from __future__ import annotations

import csv
import math
from pathlib import Path
from types import SimpleNamespace

from . import indicators as ind
from .market import feat
from .risk import entry as risk_entry, should_exit
from .strategies import ensemble

COMPONENTS = ("multi_timeframe_trend", "breakout_volatility", "volume_confirmation",
              "mean_reversion", "momentum", "volatility_regime")
SHADOW_FLAGS = ("rsi", "macd", "ema_cross", "atr", "bbands", "rvol", "fng")


def load_rows(path):
    out = []
    with open(path) as fh:
        rd = csv.reader(fh)
        head = next(rd, None)
        for r in rd:
            try:
                # Kraken OHLC row layout: ts, o, h, l, c, vwap, volume, count
                out.append([int(float(r[0])), r[1], r[2], r[3], r[4], r[5], r[6], r[7] if len(r) > 7 else 0])
            except (ValueError, IndexError):
                continue
    return out


def load_dir(root, pairs=None):
    root = Path(root)
    data = {}
    for p5 in sorted(root.glob("*_5.csv")):
        pair = p5.name[:-6]
        if pairs and pair not in pairs:
            continue
        p15 = root / (pair + "_15.csv")
        if not p15.exists():
            continue
        data[pair] = (load_rows(p5), load_rows(p15))
    return data


def bar_features(rows5, rows15, t0=None, t1=None, fng=50.0):
    """Per closed 5m bar: price, 1.0.0 features, ensemble score, indicator snapshot."""
    out = []
    j = -1
    n15 = len(rows15)
    for i in range(len(rows5)):
        ts = rows5[i][0]
        close5 = ts + 300
        while j + 1 < n15 and rows15[j + 1][0] + 900 <= close5:
            j += 1
        if (t0 is not None and ts < t0) or (t1 is not None and ts > t1):
            continue
        if i < 30 or j < 30:
            continue
        w5 = rows5[max(0, i - 99):i + 1]
        w15 = rows15[max(0, j - 99):j + 1]
        a, b = feat(w5), feat(w15)
        if not a or not b:
            continue
        sc, why = ensemble(a, b)
        snap = ind.compute(w5)
        atr15 = ind.atr(w15)
        out.append({"i": i, "ts": ts, "price": a["price"], "a": a, "b": b, "score": sc,
                    "why": why, "snap": snap, "flags": ind.flags(snap, fng),
                    "atr15": atr15,
                    "atr_pct15": (atr15 / a["price"]) if atr15 else None})
    return out


def paper_exit_100(entry, price, peak, c, held_bars=0):
    return should_exit(entry, price, peak, c)


def simulate_exit(closes, i, c, exit_fn=paper_exit_100, max_bars=48):
    """Walk forward from a fill at closes[i]. Returns (net_return, reason, bars)."""
    fee = float(getattr(c, "taker_fee", 0.0026))
    e = closes[i]
    peak = e
    for k in range(i + 1, min(len(closes), i + 1 + max_bars)):
        px = closes[k]
        peak = max(peak, px)
        why = exit_fn(e, px, peak, c, held_bars=k - i)
        if why:
            return px * (1 - fee) / (e * (1 + fee)) - 1, why, k - i
    k = min(len(closes) - 1, i + max_bars)
    if k <= i:
        return None, "no_data", 0
    return closes[k] * (1 - fee) / (e * (1 + fee)) - 1, "horizon", k - i


def default_config(**kw):
    base = dict(min_conf=0.62, max_pos=0.20, risk=0.01, daily_loss=0.03, max_positions=3,
                sl=0.012, tp=0.024, trail=0.010, max_spread=0.003, taker_fee=0.0026,
                cooldown=300, live=False, execute_orders=False)
    base.update(kw)
    return SimpleNamespace(**base)


def portfolio_replay(feats, closes, c, entry_filter=None, exit_fn=paper_exit_100,
                     start_cash=100000.0, loss_hook=None, policy=None, slippage=None):
    """Time-ordered multi-pair paper replay.

    feats: {pair: [bar dicts]} from bar_features.
    entry_filter(ctx) -> reason string to block, or None to allow.
    policy: a paper_policy.PaperPolicy (1.1.0 exits + sizing). Without it the
    1.0.0 behaviour is replayed (risk.entry sizing, risk.should_exit exits).
    Slippage (per leg, per pair) is charged in both modes.
    Open positions at the end are marked to market and reported, never hidden.
    """
    fee = float(c.taker_fee)
    slippage = dict(slippage or {})
    events = []
    for pair, rows in feats.items():
        for f in rows:
            events.append((f["ts"], pair, f))
    events.sort(key=lambda x: (x[0], x[1]))
    cash = start_cash
    pos = {}
    cooldown = {}
    trades = []
    blocked = {}
    day_key, day_eq = None, None
    state = {"last_loss_ts": {}, "streak": 0, "recent": []}
    last_px = {}
    peak_eq = start_cash
    kill_until = 0
    mdd = 0.0
    kills = 0

    def equity():
        return cash + sum(p["qty"] * last_px.get(k, p["entry"]) for k, p in pos.items())

    def close(pair, px, ts, why):
        nonlocal cash
        p = pos.pop(pair)
        s = slippage.get(pair, 0.0005)
        fill = px * (1 - s)
        gross = p["qty"] * fill
        fx = gross * fee
        pnl = gross - fx - p["cost"]
        cash += gross - fx
        t = dict(p, exit=px, exit_ts=ts, reason=why, pnl=pnl, ret=pnl / p["cost"],
                 fees=p["entry_fee"] + fx, hold_s=ts - p["ts"])
        trades.append(t)
        cooldown[pair] = ts + c.cooldown
        if pnl <= 0:
            state["last_loss_ts"][pair] = ts
            state["streak"] += 1
        else:
            state["streak"] = 0
        state["recent"].append((ts, pnl))
        if policy is not None:
            policy.record_exit(pair, t["ret"], ts=t.get("exit_ts", ts))
        if loss_hook:
            loss_hook(t, state)

    for ts, pair, f in events:
        last_px[pair] = f["price"]
        eq = equity()
        peak_eq = max(peak_eq, eq)
        dd = (peak_eq - eq) / peak_eq if peak_eq else 0.0
        mdd = max(mdd, dd)
        if policy is not None and policy.p["portfolio_kill"] and dd >= policy.p["portfolio_kill"] and pos:
            for k in list(pos):
                close(k, last_px.get(k, pos[k]["entry"]), ts, "portfolio_kill")
            kills += 1
            kill_until = ts + policy.p["kill_pause_s"]
            peak_eq = equity()
            continue
        if pair in pos:
            p = pos[pair]
            p["peak"] = max(p["peak"], f["price"])
            if policy is not None:
                why = policy.exit_reason(pair, p["entry"], f["price"], p["peak"], ts - p["ts"], pos=p)
            else:
                why = exit_fn(p["entry"], f["price"], p["peak"], c, held_bars=(ts - p["ts"]) // 300)
            if why:
                close(pair, f["price"], ts, why)
            continue
        if ts < cooldown.get(pair, 0) or ts < kill_until:
            continue
        if f["score"] < c.min_conf:
            continue
        key = ts // 86400
        if key != day_key:
            day_key, day_eq = key, eq
        daily = (eq - day_eq) / day_eq if day_eq else 0.0
        if entry_filter is not None:
            reason = entry_filter(dict(pair=pair, ts=ts, f=f, state=state, cfg=c))
            if reason:
                blocked[reason] = blocked.get(reason, 0) + 1
                continue
        gate = risk_entry(cash, f["price"], f["score"], c, open_positions=len(pos), daily_pnl=daily)
        if not gate.ok:
            continue
        if policy is not None and not policy.expectancy_ok(pair, now=ts):
            blocked["net_expectancy_negative"] = blocked.get("net_expectancy_negative", 0) + 1
            continue
        qty = gate.qty
        atr_value = None
        if policy is not None:
            atr_value = f.get("atr15") if int(policy.p.get("atr_interval", 15)) == 15 else (f.get("snap") or {}).get("atr")
            total_notional = sum(pp["qty"] * last_px.get(k, pp["entry"]) for k, pp in pos.items())
            qty, why = policy.size(pair, f["price"], cash, eq, score=f["score"],
                                   atr_value=atr_value, total_exposure=total_notional)
            if qty <= 0:
                blocked[why] = blocked.get(why, 0) + 1
                continue
            corr_ok, corr_why = policy.corr_guard_ok(len(pos), total_notional, qty * f["price"], eq)
            if not corr_ok:
                blocked[corr_why] = blocked.get(corr_why, 0) + 1
                continue
        s = slippage.get(pair, 0.0005)
        fill = f["price"] * (1 + s)
        notional = qty * fill
        efee = notional * fee
        if notional + efee > cash:
            continue
        cash -= notional + efee
        rec = {"pair": pair, "qty": qty, "entry": f["price"], "fill": fill, "peak": f["price"],
               "ts": ts, "cost": notional + efee, "entry_fee": efee, "entry_fee_rate": fee,
               "score": f["score"], "why": list(f["why"]), "snap": f["snap"], "a": f["a"], "b": f["b"]}
        if policy is not None:
            from .paper_policy import atr_snapshot
            rec["policy"] = atr_snapshot(policy.p, f["price"], atr_value)
            rec["atr_pct"] = (atr_value / f["price"]) if atr_value else None
        pos[pair] = rec
    end_ts = events[-1][0] if events else 0
    open_list = []
    for k, p in pos.items():
        px = last_px.get(k, p["entry"])
        s = slippage.get(k, 0.0005)
        val = p["qty"] * px * (1 - s) * (1 - fee)
        open_list.append({"pair": k, "cost": p["cost"], "value": val, "unrealized": val - p["cost"],
                          "held_s": end_ts - p["ts"]})
    out = summarize(trades, start_cash, blocked, open_n=len(pos))
    out["open_positions"] = open_list
    out["unrealized"] = round(sum(o["unrealized"] for o in open_list), 2)
    out["open_losing_capital"] = round(sum(o["cost"] for o in open_list if o["unrealized"] < 0), 2)
    out["open_losing_unrealized"] = round(sum(o["unrealized"] for o in open_list if o["unrealized"] < 0), 2)
    out["total_incl_unrealized"] = round(out["pnl"] + out["unrealized"], 2)
    out["max_drawdown_marked"] = round(mdd, 5)
    out["portfolio_kills"] = kills
    out["start_cash"] = start_cash
    return out


def summarize(trades, start_cash=100000.0, blocked=None, open_n=0):
    pnl = [t["pnl"] for t in trades]
    wins = [x for x in pnl if x > 0]
    losses = [x for x in pnl if x <= 0]
    eq, peak, mdd = start_cash, start_cash, 0.0
    for x in pnl:
        eq += x
        peak = max(peak, eq)
        mdd = max(mdd, (peak - eq) / peak if peak else 0.0)
    fees = sum(t.get("fees", 0.0) for t in trades)
    gross = sum(pnl) + fees
    holds = [t.get("hold_s", 0) for t in trades]
    reasons = {}
    for t in trades:
        reasons[t.get("reason")] = reasons.get(t.get("reason"), 0) + 1
    return {
        "trades": len(trades),
        "pnl": round(sum(pnl), 2),
        "pnl_pct": round(sum(pnl) / start_cash * 100, 3),
        "win_rate": round(len(wins) / len(trades), 4) if trades else 0.0,
        "expectancy": round(sum(pnl) / len(trades), 2) if trades else 0.0,
        "expectancy_pct": round(sum(t.get("ret", 0) for t in trades) / len(trades) * 100, 3) if trades else 0.0,
        "profit_factor": round(sum(wins) / -sum(losses), 3) if losses and sum(losses) < 0 else (float("inf") if wins else 0.0),
        "gross_win": round(sum(wins), 2),
        "gross_loss": round(-sum(losses), 2),
        "avg_win": round(sum(wins) / len(wins), 2) if wins else 0.0,
        "avg_loss": round(sum(losses) / len(losses), 2) if losses else 0.0,
        "fees": round(fees, 2),
        "gross_before_fees": round(gross, 2),
        "max_drawdown_closed": round(mdd, 5),
        "fp_rate": round(len(losses) / len(trades), 4) if trades else 0.0,
        "avg_hold_h": round(sum(holds) / len(holds) / 3600, 2) if holds else 0.0,
        "exit_reasons": reasons,
        "blocked": dict(blocked or {}),
        "open_at_end": open_n,
        "list": trades,
    }


def signal_filter_adapter(sf):
    """Wrap a SignalFilter for portfolio_replay (shared code with the paper worker)."""
    def entry_filter(ctx):
        f = ctx["f"]
        return sf.check(ctx["pair"], f["a"], f["b"], f["snap"], now=ctx["ts"])

    def loss_hook(trade, state):
        sf.record_exit(trade["pair"], trade["pnl"], now=trade["exit_ts"])
    return entry_filter, loss_hook


def compare(feats, closes, c=None, params=None, policy_params=None, mins=None,
            slippage=None, start_cash=100000.0):
    """Before (1.0.0 builtin) vs after (1.1.0 filters + paper policy) on the same bars."""
    from .signal_filter import SignalFilter
    from .paper_policy import PaperPolicy
    c = c or default_config()
    before = portfolio_replay(feats, closes, c, start_cash=start_cash, slippage=slippage)
    ef, hook = signal_filter_adapter(SignalFilter(params=params))
    pol = PaperPolicy(c, params=policy_params, mins=mins, slippage=slippage)
    after = portfolio_replay(feats, closes, c, entry_filter=ef, loss_hook=hook,
                             policy=pol, start_cash=start_cash, slippage=slippage)
    return before, after
