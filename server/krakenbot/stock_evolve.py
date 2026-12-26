"""Stock-arm evolution (PAPER ONLY): candidate search + OOS-gated promotion.

Mirrors the crypto evolve contract at stock scale: candidates are
parameter sets for the stock worker (min_conf + PaperPolicy ATR/trail
params); each is backtested on cached 60m bars with daily-ATR sizing;
promotion requires out-of-sample confirmation (last 30% of the timeline:
OOS fitness beats the incumbent's OOS fitness, OOS net > 0, >= 20 OOS
trades, full-period net > 0). No pass -> incumbent stays (keep-trying).
Promotion writes data/stock_params.json (hot-reloaded by the worker) and
a sealed record in data/evolve/stock_champion.json.

Cadence: invoked at the 7 daily evolve slots; internally no-ops unless
a new completed daily bar exists since the last evaluation, so the
real evaluation happens once a day after the US close.

Known backtest limitation (documented, gate-compensated): eligibility
uses today's liquidity snapshot applied historically. The OOS gate and
minimum-trade requirements are the guard against overfitting to it.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

from . import indicators as ind
from .market import feat
from .paper_policy import PaperPolicy, atr_snapshot
from .signal_filter import SignalFilter
from .stock_worker import (
    STOCK_FILTER_DEFAULTS,
    STOCK_MAKER_FEE,
    STOCK_POLICY_DEFAULTS,
    STOCK_TAKER_FEE,
    NEUTRAL_FNG,
    stock_config,
    stock_fee,
)
from .strategies import ensemble

sys.path.insert(0, os.environ.get("CIOS_STOCKS_ROOT", "/root/cios/stocks"))
import xstocks as xs  # noqa: E402

ROOT = Path(os.environ.get("KRAKEN_DIR", "/root/cios/krakenbot")) / "data"
EVOLVE_DIR = ROOT / "evolve"
PARAMS_PATH = ROOT / "stock_params.json"
CHAMPION_PATH = EVOLVE_DIR / "stock_champion.json"
STATE_PATH = EVOLVE_DIR / "stock_evolve_state.json"
RUNS_DIR = EVOLVE_DIR / "stock_runs"

START_CASH = 100000.0
MIN_OOS_TRADES = 20


# ------------------------------------------------------------------ sim book

class SimBook:
    """In-memory mirror of PaperBook accounting (parity-tested)."""

    def __init__(self, start_cash=START_CASH):
        self.cash = float(start_cash)
        self.start_cash = float(start_cash)
        self.positions = {}
        self.realized = 0.0
        self.fees = 0.0
        self.trades = 0
        self.wins = 0
        self.exits_by_reason = {}

    def buy(self, pair, qty, price, fee, policy=None, ts=None):
        if qty <= 0 or price <= 0 or pair in self.positions:
            return False
        cost = qty * price * (1 + fee)
        if cost > self.cash + 1e-9:
            return False
        self.cash -= cost
        self.fees += qty * price * fee
        rec = {"qty": qty, "entry": price, "peak": price, "mark": price,
               "cost": cost, "ts": float(ts or 0), "entry_fee_rate": float(fee)}
        if policy:
            rec["policy"] = dict(policy)
        self.positions[pair] = rec
        return True

    def mark(self, pair, price):
        p = self.positions.get(pair)
        if p is not None and price > 0:
            p["mark"] = price
            p["peak"] = max(p.get("peak", p["entry"]), price)

    def sell(self, pair, price, fee, reason=""):
        p = self.positions.pop(pair, None)
        if p is None:
            return None
        gross = p["qty"] * price
        f = gross * fee
        pnl = gross - f - p["cost"]
        self.cash += gross - f
        self.fees += f
        self.realized += pnl
        self.trades += 1
        if pnl > 0:
            self.wins += 1
        self.exits_by_reason[reason] = self.exits_by_reason.get(reason, 0) + 1
        return {"pair": pair, "pnl": pnl, "fee": f, "cost": p["cost"]}

    def equity(self):
        return self.cash + sum(p["qty"] * p.get("mark", p["entry"])
                               for p in self.positions.values())


# ------------------------------------------------------------- feature build

def _resample_240(rows60):
    """60m rows -> 240m row-equivalents (close = last 60m close in bucket)."""
    out = []
    bucket = None
    vol = 0.0
    for r in rows60:
        ts = int(r[0])
        b = ts // 14400
        if bucket is not None and b != bucket:
            out.append(cur)
            vol = 0.0
        if bucket is None or b != bucket:
            cur = [b * 14400, r[1], r[2], r[3], r[4], r[5], "0", r[7]]
            bucket = b
        cur[2] = str(max(float(cur[2]), float(r[2])))
        cur[3] = str(min(float(cur[3]), float(r[3])))
        cur[4] = r[4]
        cur[5] = r[5]
        vol += float(r[6])
        cur[6] = str(vol)
    if bucket is not None:
        out.append(cur)
    return out


def _rolling_atr_pct(rows, period=14):
    """Wilder ATR% per bar (matches indicators.atr semantics)."""
    out = [None] * len(rows)
    if len(rows) < period + 1:
        return out
    trs = []
    prev = float(rows[0][4])
    for row in rows[1:]:
        high, low, close = ind._hloc(row, prev)
        trs.append(max(high - low, abs(high - prev), abs(low - prev)))
        prev = close
    val = sum(trs[:period]) / period
    out[period] = val / float(rows[period][4]) if float(rows[period][4]) else None
    for i in range(period, len(trs)):
        val = (val * (period - 1) + trs[i]) / period
        c = float(rows[i + 1][4])
        out[i + 1] = val / c if c else None
    return out


def build_series(pair, rows60, rows_d, wl):
    """Precompute per-60m-bar signal inputs for one pair.

    Returns list of dicts aligned to rows60: {ts, price, score, why,
    atr_pct60, atr_daily, in_window}. Score is None when features are
    not yet computable.
    """
    rows240 = _resample_240(rows60)
    atr_pct60 = _rolling_atr_pct(rows60)
    # daily ATR aligned by ET date of the bar
    daily_atr = {}
    if rows_d:
        # Wilder ATR series over daily bars
        closes_d = [float(r[4]) for r in rows_d]
        trs = []
        prev = closes_d[0]
        for row in rows_d[1:]:
            high, low, close = ind._hloc(row, prev)
            trs.append(max(high - low, abs(high - prev), abs(low - prev)))
            prev = close
        period = 14
        if len(trs) >= period:
            val = sum(trs[:period]) / period
            daily_atr[int(rows_d[period][0])] = val
            for i in range(period, len(trs)):
                val = (val * (period - 1) + trs[i]) / period
                daily_atr[int(rows_d[i + 1][0])] = val
    dts = sorted(daily_atr)

    def atr_daily_at(ts):
        # last completed daily bar strictly before ts's day start (UTC day
        # buckets from Kraken daily bars start 00:00 UTC)
        day_start = ts - (ts % 86400)
        cand = None
        for d in dts:
            if d < day_start:
                cand = daily_atr[d]
            else:
                break
        return cand

    # 240m feature index by bucket
    feat240 = {}
    for i in range(len(rows240)):
        f = feat(rows240[max(0, i - 99):i + 1])
        if f:
            feat240[int(rows240[i][0]) // 14400] = f

    series = []
    for i, r in enumerate(rows60):
        ts = int(r[0])
        price = float(r[4])
        a = feat(rows60[max(0, i - 99):i + 1])
        b = feat240.get(ts // 14400)
        score, why = (None, [])
        if a and b:
            score, why = ensemble(a, b)
        series.append({
            "ts": ts, "price": price, "score": score, "why": why,
            "a": a, "b": b, "atr_pct60": atr_pct60[i],
            "atr_daily": atr_daily_at(ts),
            "in_window": xs.entry_window_open(ts, wl),
        })
    return series


# -------------------------------------------------------------------- sim

def simulate(series_by_pair, spreads, params, t0=None, t1=None):
    """Portfolio sim over precomputed series. Returns metrics dict."""
    from .config import load

    scfg = stock_config(load())
    policy = PaperPolicy(scfg, params={**STOCK_POLICY_DEFAULTS, **params["policy"]},
                         mins={})
    for pair, sp in (spreads or {}).items():
        if sp is not None:
            policy.slip_map[pair] = xs.median_spread_slippage(sp)
    sfilter = SignalFilter(params=dict(STOCK_FILTER_DEFAULTS))
    book = SimBook()
    min_conf = float(params.get("min_conf", 0.62))

    # chronological event stream: (ts, pair, bar)
    events = []
    for pair, series in series_by_pair.items():
        for bar in series:
            if t0 is not None and bar["ts"] < t0:
                continue
            if t1 is not None and bar["ts"] >= t1:
                continue
            events.append((bar["ts"], pair, bar))
    events.sort(key=lambda e: e[0])

    equity_curve = []
    peak = START_CASH
    max_dd = 0.0
    cooldown_until = {}
    kill_until = 0
    for ts, pair, bar in events:
        price = bar["price"]
        # exits first for this pair
        pos = book.positions.get(pair)
        if pos is not None:
            book.mark(pair, price)
            reason = policy.exit_reason(pair, pos["entry"], price, pos["peak"],
                                        ts - pos["ts"], pos=pos,
                                        exit_fee=STOCK_TAKER_FEE)
            if reason and reason not in ("catastrophic_stop", "atr_stop",
                                          "unarmed_stop", "time_stop",
                                          "unarmed_time_stop"):
                reason = policy.exit_reason(pair, pos["entry"], price, pos["peak"],
                                            ts - pos["ts"], pos=pos,
                                            exit_fee=STOCK_MAKER_FEE) or reason
            if reason:
                urgent = reason in ("catastrophic_stop", "atr_stop", "unarmed_stop",
                                    "time_stop", "unarmed_time_stop")
                res = book.sell(pair, price, stock_fee("taker" if urgent else "maker"),
                                reason=reason)
                cooldown_until[pair] = ts + scfg.cooldown
                if res:
                    sfilter.record_exit(pair, res["pnl"], ts)
                    if res["cost"] > 0:
                        policy.record_exit(pair, res["pnl"] / res["cost"], ts=ts)
                pos = None
        # portfolio kill
        eq = book.equity()
        peak = max(peak, eq)
        if eq > 0:
            max_dd = max(max_dd, (peak - eq) / peak)
        if book.positions and peak > 0 and (peak - eq) / peak >= policy.p["portfolio_kill"]:
            for kp in list(book.positions):
                kres = book.sell(kp, book.positions[kp].get("mark", price),
                                 STOCK_TAKER_FEE, reason="portfolio_kill")
                if kres:
                    sfilter.record_exit(kp, kres["pnl"], ts)
            kill_until = ts + policy.p["kill_pause_s"]
            peak = book.equity()
            pos = None
        # entry
        if pos is None and bar["in_window"] and ts >= kill_until \
                and ts >= cooldown_until.get(pair, 0) \
                and bar["score"] is not None and bar["score"] >= min_conf:
            snap = {"atr_pct": bar["atr_pct60"], "rsi": None, "percent_b": None}
            blocked = sfilter.check(pair, bar["a"], bar["b"], snap, now=ts,
                                    score=bar["score"], reasons=bar["why"],
                                    fng=NEUTRAL_FNG)
            if not blocked and policy.expectancy_ok(pair, now=ts):
                total_notional = sum(v["qty"] * v.get("mark", v["entry"])
                                     for v in book.positions.values())
                qty, _why = policy.size(pair, price, book.cash, book.equity(),
                                        exposure=0.0, score=bar["score"],
                                        atr_value=bar["atr_daily"],
                                        total_exposure=total_notional)
                if qty > 0:
                    ok, _ = policy.corr_guard_ok(len(book.positions),
                                                 total_notional, qty * price,
                                                 book.equity())
                    if ok and len(book.positions) < scfg.max_positions:
                        snap_p = atr_snapshot(policy.p, price, bar["atr_daily"])
                        book.buy(pair, qty, price, STOCK_MAKER_FEE,
                                 policy=snap_p, ts=ts)
        equity_curve.append(book.equity())
    final_eq = book.equity()
    net = final_eq / START_CASH - 1.0
    fitness = net - 0.5 * max_dd
    return {"net": net, "fitness": fitness, "max_dd": max_dd,
            "trades": book.trades, "wins": book.wins,
            "win_rate": (book.wins / book.trades) if book.trades else 0.0,
            "exits_by_reason": dict(book.exits_by_reason),
            "final_equity": final_eq, "open": len(book.positions)}


def candidate_grid(incumbent):
    base_policy = dict(incumbent["policy"])
    cands = []
    for mc in (0.58, 0.62, 0.66):
        for sm in (1.25, 1.5, 2.0):
            for tm in (2.5, 3.0, 4.0):
                for tr in (0.008, 0.01, 0.015):
                    p = dict(base_policy)
                    p.update({"atr_stop_mult": sm, "atr_target_mult": tm, "trail": tr})
                    cands.append({"min_conf": mc, "policy": p})
    return cands


def incumbent_params():
    try:
        blob = json.loads(PARAMS_PATH.read_text())
        pol = {**STOCK_POLICY_DEFAULTS, **(blob.get("policy") or {})}
        return {"min_conf": float(blob.get("min_conf", 0.62)), "policy": pol,
                "id": blob.get("id") or "default"}
    except Exception:
        return {"min_conf": 0.62, "policy": dict(STOCK_POLICY_DEFAULTS),
                "id": "default"}


def _seal(params, fitness):
    blob = json.dumps({"params": params, "fitness": round(fitness, 8)},
                      sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def latest_daily_ts(series_by_pair):
    mx = 0
    for series in series_by_pair.values():
        for bar in series:
            mx = max(mx, bar["ts"] - (bar["ts"] % 86400))
    return mx


def run(force=False, log=print):
    EVOLVE_DIR.mkdir(parents=True, exist_ok=True)
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    universe = xs.load_universe()
    wl = xs.load_watchlist()
    snap = xs.load_liquidity()
    eligible = xs.eligible_pairs(universe, wl, snap)
    if not eligible:
        log("stock-evolve: no eligible pairs; nothing to evaluate")
        return {"promoted": False, "reason": "no_eligible"}
    client = xs.PublicClient()
    series_by_pair = {}
    spreads = {}
    for pair in eligible:
        try:
            rows60 = xs.fetch_bars(client, pair, 60)
            rows_d = xs.fetch_bars(client, pair, 1440)
        except Exception as e:
            log("stock-evolve: skip %s (%s)" % (pair, type(e).__name__))
            continue
        if len(rows60) < 200 or len(rows_d) < 30:
            continue
        series_by_pair[pair] = build_series(pair, rows60, rows_d, wl)
        spreads[pair] = (snap.get(pair) or {}).get("spread")
    if not series_by_pair:
        log("stock-evolve: insufficient bar history")
        return {"promoted": False, "reason": "insufficient_history"}

    daily_ts = latest_daily_ts(series_by_pair)
    state = {}
    try:
        state = json.loads(STATE_PATH.read_text())
    except Exception:
        pass
    if not force and state.get("last_daily_ts") == daily_ts:
        log("stock-evolve: no new completed daily bar; no-op")
        return {"promoted": False, "reason": "no_new_daily_bar"}

    all_ts = [b["ts"] for s in series_by_pair.values() for b in s]
    t_min, t_max = min(all_ts), max(all_ts)
    t_split = t_min + int((t_max - t_min) * 0.7)

    inc = incumbent_params()
    inc_full = simulate(series_by_pair, spreads, inc)
    inc_oos = simulate(series_by_pair, spreads, inc, t0=t_split)
    log("stock-evolve: incumbent %s full net=%.4f fit=%.4f trades=%d | "
        "OOS net=%.4f fit=%.4f trades=%d"
        % (inc["id"], inc_full["net"], inc_full["fitness"], inc_full["trades"],
           inc_oos["net"], inc_oos["fitness"], inc_oos["trades"]))

    best, best_full, best_oos = None, None, None
    for cand in candidate_grid(inc):
        full = simulate(series_by_pair, spreads, cand)
        if full["net"] <= 0 or full["trades"] < MIN_OOS_TRADES:
            continue
        oos = simulate(series_by_pair, spreads, cand, t0=t_split)
        if best is None or oos["fitness"] > best_oos["fitness"]:
            best, best_full, best_oos = cand, full, oos

    promoted = False
    reason = "no_candidate_passed"
    if best is not None:
        if best_oos["trades"] >= MIN_OOS_TRADES and best_oos["net"] > 0 \
                and best_oos["fitness"] > inc_oos["fitness"] \
                and best_full["net"] > 0:
            promoted = True
            reason = "oos_confirmed"
        else:
            reason = ("oos_gate: trades=%d net=%.4f fit=%.4f vs inc fit=%.4f"
                      % (best_oos["trades"], best_oos["net"],
                         best_oos["fitness"], inc_oos["fitness"]))

    ts = time.time()
    run_rec = {"ts": ts, "pairs": sorted(series_by_pair), "daily_ts": daily_ts,
               "incumbent": {"id": inc["id"], "full": inc_full, "oos": inc_oos},
               "best": ({"params": best, "full": best_full, "oos": best_oos}
                        if best else None),
               "promoted": promoted, "reason": reason,
               "limitation": "eligibility from current liquidity snapshot"}
    (RUNS_DIR / ("run-%d.json" % int(ts))).write_text(
        json.dumps(run_rec, indent=1, sort_keys=True))
    STATE_PATH.write_text(json.dumps({"last_daily_ts": daily_ts, "ts": ts}, indent=1))

    if promoted:
        cid = "stock-%d" % int(ts)
        params_out = {"id": cid, "min_conf": best["min_conf"],
                      "signal_filter": {}, "policy": best["policy"]}
        tmp = PARAMS_PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(params_out, indent=1, sort_keys=True))
        os.replace(tmp, PARAMS_PATH)
        champ = {"id": cid, "parent": inc["id"], "params": best,
                 "fitness_oos": best_oos["fitness"], "fitness_full": best_full["fitness"],
                 "net_oos": best_oos["net"], "trades_oos": best_oos["trades"],
                 "seal": _seal(best, best_oos["fitness"]), "ts": ts}
        CHAMPION_PATH.write_text(json.dumps(champ, indent=1, sort_keys=True))
        log("stock-evolve: PROMOTED %s (OOS fit %.4f > incumbent %.4f)"
            % (cid, best_oos["fitness"], inc_oos["fitness"]))
    else:
        log("stock-evolve: no promotion (%s); incumbent %s retained"
            % (reason, inc["id"]))
    return {"promoted": promoted, "reason": reason,
            "incumbent_oos": inc_oos, "best_oos": best_oos}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    force = "--force" in argv
    out = run(force=force)
    print(json.dumps({"promoted": out["promoted"], "reason": out["reason"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
