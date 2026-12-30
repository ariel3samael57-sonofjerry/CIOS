#!/usr/bin/env python3
"""Forex swing sleeve (job #17078) -- paper-only, executed=false always.

Wired 2026-12-26 after audit found #17078 ready-for-pr on a non-compiling
C stub (undefined functions, no data/grading/schedule) and no swing code
path live. This module is the real wiring; it does NOT claim the gate is
passed. Walk-forward on cached H4 (2023-10..2026-12, fixed params, no
fitting): breakout variant expR=-0.051 PF=0.924 overall -- gate
(OOS expectancy>0 AND PF>=1.3, corrected spread) NOT passed. The sleeve
collects paper evidence under the frozen stop rule (50 graded trades or
2027-01-15, else FLAG_FOR_PARKING, approval first) exactly like scalp
collects under its override. No tuning toward rescue after freeze.

Frozen entry definition (strict confluence, quality over quantity):
  H4 bars, 7 majors; ADX(14) >= 25 (high-ADX regime only, sit out chop);
  EMA20/EMA50 aligned with direction; close breaks prior-20-bar
  Donchian high (long) / low (short). One position per pair.
Exit: ATR(14) stop 1.5x, target 3.0x (2R), time exit after 30 H4 bars
(~5 trading days). Stop checked before target within a bar (conservative).
Sizing: risk 0.2% of $10k sleeve per trade ($20 = 1R), spread cost =
scalp-config spread caps (corrected/conservative, charged once).
Guards (untouched, mirrored from scalp/paper loops): PaperGuard check,
read-only OANDA GETs only, max 3 positions, max 2 same-direction USD,
margin util cap 80% at 50x. Trailing-profit-lock override in the main
paper loop is not touched by this module. No live order path exists.

State:
  state/swing-paper-state.json    cash/positions/last bar per pair
  state/swing-signals.jsonl       every signal, taken or skipped+reason
  state/swing-paper-trades.jsonl  closed paper trades
  state/sleeve-17078-graded.jsonl {"pnl","r"} per closed trade, read by
                                  sleeve_stop_rule_check.py
  state/swing-grading-state.json  cumulative summary, rewritten each run

Holiday guard: 2026-12-25 and 2027-01-01 ET are closed sessions --
entries/grading suppressed, logged, exit 0. 2026-12-31 grades/runs
normally (early close). Idempotent per H4 bar: re-running on the same
complete bar never duplicates a signal or trade.

Usage:
  swing_sleeve.py                 live paper run (read-only GETs)
  swing_sleeve.py --dry-run       signals from cached candles, no writes
  swing_sleeve.py --backtest      walk-forward yearly table from cache
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat
import event_guard

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, "state")
PAPER_STATE = os.path.join(STATE, "swing-paper-state.json")
SIGNALS_LOG = os.path.join(STATE, "swing-signals.jsonl")
TRADES_LOG = os.path.join(STATE, "swing-paper-trades.jsonl")
GRADED_LOG = os.path.join(STATE, "sleeve-17078-graded.jsonl")
GRADING_STATE = os.path.join(STATE, "swing-grading-state.json")
CACHE = os.path.join(STATE, "candles-long.json")
SCALP_CONFIG = os.path.join(STATE, "scalp-config.json")

PAIRS = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF",
         "AUD_USD", "USD_CAD", "NZD_USD"]
ADX_MIN = 25.0
EMA_FAST, EMA_SLOW, DONCHIAN = 20, 50, 20
ATR_N, STOP_MULT, TARGET_MULT, MAX_HOLD_BARS = 14, 1.5, 3.0, 30
START_CASH, RISK_PCT = 10000.0, 0.2
MAX_POSITIONS, MAX_SAME_DIR_USD = 3, 2
LEVERAGE, MARGIN_CAP = 50.0, 0.80
CLOSED_ET = {"2026-12-25", "2027-01-01"}
JOB = 17078


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def et_today():
    return datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")


def spread_caps():
    try:
        with open(SCALP_CONFIG) as f:
            return json.load(f).get("spread_caps_pips", {})
    except Exception:
        return {}


def adx_series(high, low, close, n=14):
    """Wilder ADX; None until enough bars."""
    tr, pdm, mdm = [], [], []
    for i in range(len(close)):
        if i == 0:
            tr.append(high[i] - low[i]); pdm.append(0.0); mdm.append(0.0)
        else:
            tr.append(max(high[i] - low[i], abs(high[i] - close[i - 1]),
                          abs(low[i] - close[i - 1])))
            up, dn = high[i] - high[i - 1], low[i - 1] - low[i]
            pdm.append(up if up > dn and up > 0 else 0.0)
            mdm.append(dn if dn > up and dn > 0 else 0.0)
    adx = [None] * len(close)
    if len(close) <= 2 * n:
        return adx
    s_tr = sum(tr[1:n + 1]); s_p = sum(pdm[1:n + 1]); s_m = sum(mdm[1:n + 1])
    dxs = []
    for i in range(n, len(close)):
        if i > n:
            s_tr = s_tr - s_tr / n + tr[i]
            s_p = s_p - s_p / n + pdm[i]
            s_m = s_m - s_m / n + mdm[i]
        pdi = 100 * s_p / s_tr if s_tr else 0.0
        mdi = 100 * s_m / s_tr if s_tr else 0.0
        dx = 100 * abs(pdi - mdi) / (pdi + mdi) if (pdi + mdi) else 0.0
        dxs.append(dx)
        if len(dxs) == n:
            adx[i] = sum(dxs) / n
        elif len(dxs) > n:
            adx[i] = (adx[i - 1] * (n - 1) + dx) / n
    return adx


def signal_at(ohlc, i):
    """+1/-1/0 frozen swing signal on bar i (complete bars only upstream).
    Returns (direction, adx, atr)."""
    o, h, l, c = ohlc["open"], ohlc["high"], ohlc["low"], ohlc["close"]
    if i < max(EMA_SLOW, DONCHIAN, 2 * ATR_N) + 1:
        return 0, None, None
    ef = strat.ema(c[:i + 1], EMA_FAST)[-1]
    es = strat.ema(c[:i + 1], EMA_SLOW)[-1]
    adx = adx_series(h[:i + 1], l[:i + 1], c[:i + 1], ATR_N)[-1]
    atr = strat.atr(h[:i + 1], l[:i + 1], c[:i + 1], ATR_N)[-1]
    if adx is None or atr is None or adx < ADX_MIN:
        return 0, adx, atr
    if ef > es and c[i] > max(h[i - DONCHIAN:i]):
        return 1, adx, atr
    if ef < es and c[i] < min(l[i - DONCHIAN:i]):
        return -1, adx, atr
    return 0, adx, atr


def exit_check(pos, bar):
    """(exit_px, reason) or None. Stop before target within the bar."""
    d = pos["direction"]
    if d > 0:
        if bar["low"] <= pos["stop"]:
            return pos["stop"], "stop"
        if bar["high"] >= pos["target"]:
            return pos["target"], "target"
    else:
        if bar["high"] >= pos["stop"]:
            return pos["stop"], "stop"
        if bar["low"] <= pos["target"]:
            return pos["target"], "target"
    if pos["bars_held"] >= MAX_HOLD_BARS:
        return bar["close"], "time"
    return None


def pnl_r(pair, pos, exit_px, caps):
    """Net R and USD: gross move minus one corrected spread, / stop dist."""
    stop_dist = STOP_MULT * pos["atr"]
    spread = caps.get(pair, 2.0) * strat.pip(pair)
    r = pos["direction"] * (exit_px - pos["entry"]) / stop_dist \
        - spread / stop_dist
    return r, r * (START_CASH * RISK_PCT / 100.0)


FINANCING_RATES = os.path.join(STATE, "financing-rates-frozen-20261221.json")

def financing_usd(pair, pos, exit_time_iso):
    """Paper financing accrual at 17:00 ET rollovers in (entry, exit].
    Rates: OANDA Dec 21 2026 values, frozen thru Jan 4 2027 per OANDA
    hours page (fetched 2026-12-28, state snapshot). After Jan 4 the
    snapshot is stale -- refresh before trusting grades past then.
    Returns USD (credit positive). 0.0 if snapshot missing (logged)."""
    try:
        rates = json.load(open(FINANCING_RATES))["rates"][pair]
    except Exception as e:
        print("swing-loop: financing snapshot missing %s: %s" % (pair, e))
        return 0.0
    rate = float(rates["longRate"] if pos["direction"] > 0
                 else rates["shortRate"])
    days = {d["dayOfWeek"]: d["daysCharged"]
            for d in rates["financingDaysOfWeek"]}
    notional = pos["units"] * (pos["entry"]
                               if not pair.startswith("USD_") else 1.0)
    et = ZoneInfo("America/New_York")
    entry = datetime.strptime(pos["entry_bar"], "%Y-%m-%dT%H:%M:%SZ")\
        .replace(tzinfo=timezone.utc)
    exit_ = datetime.strptime(exit_time_iso, "%Y-%m-%dT%H:%M:%SZ")\
        .replace(tzinfo=timezone.utc)
    total, d = 0.0, entry.astimezone(et).date()
    while d <= exit_.astimezone(et).date():
        roll = datetime(d.year, d.month, d.day, 17, 0, tzinfo=et)
        if entry < roll <= exit_:
            total += notional * rate * days.get(
                d.strftime("%A").upper(), 0) / 365.0
        d += timedelta(days=1)
    return total


def load_state():
    if os.path.exists(PAPER_STATE):
        with open(PAPER_STATE) as f:
            return json.load(f)
    return {"cash": START_CASH, "start_cash": START_CASH, "positions": {},
            "last_bar": {}, "trades": 0, "wins": 0, "realized": 0.0,
            "signals": 0, "created": now_iso(), "mode": "paper",
            "executed": False, "job": JOB}


def append_jsonl(path, rec):
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")


def write_grading_state(st):
    graded = []
    if os.path.exists(GRADED_LOG):
        with open(GRADED_LOG) as f:
            graded = [json.loads(x) for x in f if x.strip()]
    n = len(graded)
    wins = sum(g["pnl"] for g in graded if g["pnl"] > 0)
    losses = -sum(g["pnl"] for g in graded if g["pnl"] < 0)
    summary = {
        "updated": now_iso(), "job": JOB, "mode": "paper",
        "executed": False, "signals": st.get("signals", 0),
        "graded": n, "needed": 50, "decision_date": "2027-01-15",
        "open_positions": len(st["positions"]),
        "wins": sum(1 for g in graded if g["pnl"] > 0),
        "losses": sum(1 for g in graded if g["pnl"] < 0),
        "net_usd": round(sum(g["pnl"] for g in graded), 2),
        "expectancy_usd": round(sum(g["pnl"] for g in graded) / n, 4)
        if n else None,
        "profit_factor": round(wins / losses, 4) if losses > 0 else None,
        "gate": "OOS expectancy>0 AND PF>=1.3 corrected spread; "
                "walk-forward NOT passed at wiring (see module docstring)",
    }
    with open(GRADING_STATE, "w") as f:
        json.dump(summary, f, indent=1)
    return summary


def fetch_ohlc(client, pair, count=300):
    d = client.candles(pair, granularity="H4", count=count, price="M")
    bars = [c for c in d.get("candles", []) if c.get("complete")]
    return {"times": [c["time"][:19] + "Z" for c in bars],
            "open": [float(c["mid"]["o"]) for c in bars],
            "high": [float(c["mid"]["h"]) for c in bars],
            "low": [float(c["mid"]["l"]) for c in bars],
            "close": [float(c["mid"]["c"]) for c in bars]}


def run_live():
    from paper_guard import PaperGuard
    PaperGuard().check()
    if et_today() in CLOSED_ET:
        print("swing-loop: closed session %s ET, grading/entries "
              "suppressed" % et_today())
        return 0
    from oanda_client import OandaReadOnlyClient
    client = OandaReadOnlyClient()
    caps = spread_caps()
    st = load_state()
    actions = 0
    for pair in PAIRS:
        try:
            ohlc = fetch_ohlc(client, pair)
        except Exception as e:
            print("swing-loop: %s fetch failed %s" % (pair, str(e)[:100]))
            continue
        if len(ohlc["close"]) < 80:
            continue
        bar_time = ohlc["times"][-1]
        if st["last_bar"].get(pair) == bar_time:
            continue  # idempotent: this H4 bar already processed
        st["last_bar"][pair] = bar_time
        bar = {k: ohlc[k][-1] for k in ("open", "high", "low", "close")}
        pos = st["positions"].get(pair)
        if pos and bar_time > pos["entry_bar"]:
            pos["bars_held"] = pos.get("bars_held", 0) + 1
            ex = exit_check(pos, bar)
            if ex:
                exit_px, reason = ex
                r, usd = pnl_r(pair, pos, exit_px, caps)
                fin = financing_usd(pair, pos, bar_time)
                usd += fin
                r = usd / (START_CASH * RISK_PCT / 100.0)
                rec = {"pair": pair, "direction": pos["direction"],
                       "entry_time": pos["entry_bar"], "exit_time": bar_time,
                       "entry": pos["entry"], "exit": exit_px,
                       "reason": reason, "pnl_usd": round(usd, 2),
                       "financing_usd": round(fin, 4),
                       "r_multiple": round(r, 4), "adx": pos.get("adx"),
                       "mode": "paper", "executed": False, "job": JOB}
                append_jsonl(TRADES_LOG, rec)
                append_jsonl(GRADED_LOG,
                             {"pnl": round(usd, 2), "r": round(r, 4),
                              "pair": pair, "exit_time": bar_time})
                st["cash"] += usd
                st["realized"] = round(st["realized"] + usd, 2)
                st["trades"] += 1
                st["wins"] += 1 if usd > 0 else 0
                del st["positions"][pair]
                actions += 1
                print("swing-loop: closed %s %s pnl=$%.2f (%.2fR)"
                      % (pair, reason, usd, r))
                pos = None
        sig, adx, atr = signal_at(ohlc, len(ohlc["close"]) - 1)
        if sig:
            st["signals"] = st.get("signals", 0) + 1
            decision, reason = "taken", "opened"
            paused, ev = event_guard.entry_paused(
                pair, datetime.now(timezone.utc))
            if paused and not pos:
                decision, reason = "skipped", "event_guard_" + ev["slug"]
            elif pos:
                decision, reason = "skipped", "position_open"
            elif len(st["positions"]) >= MAX_POSITIONS:
                decision, reason = "skipped", "max_positions"
            elif sum(1 for p, po in st["positions"].items()
                     if strat.usd_direction(p, po["direction"])
                     == strat.usd_direction(pair, sig)) >= MAX_SAME_DIR_USD:
                decision, reason = "skipped", "same_direction_cap"
            else:
                equity = st["cash"]
                notional = sum(po["units"] * (po["entry"]
                               if not p.startswith("USD_") else 1.0)
                               for p, po in st["positions"].items())
                units = strat.risk_units(pair, START_CASH, RISK_PCT, atr,
                                         bar["close"], STOP_MULT, 250000)
                new_notional = units * (bar["close"]
                                        if not pair.startswith("USD_")
                                        else 1.0)
                if equity > 0 and (notional + new_notional) / LEVERAGE \
                        / equity > MARGIN_CAP:
                    decision, reason = "skipped", "margin_cap"
                else:
                    stop, target = strat.stop_target(
                        bar["close"], sig, atr, STOP_MULT, TARGET_MULT)
                    st["positions"][pair] = {
                        "direction": sig, "entry": bar["close"],
                        "entry_bar": bar_time, "stop": stop,
                        "target": target, "atr": atr, "units": units,
                        "bars_held": 0,
                        "adx": round(adx, 1) if adx else None}
                    actions += 1
                    print("swing-loop: opened %s dir=%+d adx=%.1f @%.5f"
                          % (pair, sig, adx, bar["close"]))
            append_jsonl(SIGNALS_LOG, {
                "at": now_iso(), "pair": pair, "signal_time": bar_time,
                "direction": sig, "setup": "swing_h4_adx_breakout",
                "adx": round(adx, 1) if adx else None,
                "atr": atr, "ref_price": bar["close"],
                "decision": decision, "reason": reason,
                "mode": "paper", "executed": False, "job": JOB})
    st["updated"] = now_iso()
    with open(PAPER_STATE, "w") as f:
        json.dump(st, f, indent=1)
    summary = write_grading_state(st)
    print("swing-loop: actions=%d open=%d signals=%d graded=%d/%d "
          "net=$%.2f executed=false"
          % (actions, len(st["positions"]), summary["signals"],
             summary["graded"], summary["needed"], summary["net_usd"]))
    return 0


def backtest():
    """Fixed-param walk-forward by calendar year from cached H4 candles.
    Entry next bar open (no lookahead); same exits/spread as live."""
    with open(CACHE) as f:
        data = json.load(f)
    caps = spread_caps()
    trades = []
    for pair in PAIRS:
        v = data["pairs"][pair]
        ohlc = {k: v[k] for k in ("open", "high", "low", "close")}
        times = v["times"]
        ef = strat.ema(ohlc["close"], EMA_FAST)
        es = strat.ema(ohlc["close"], EMA_SLOW)
        adxs = adx_series(ohlc["high"], ohlc["low"], ohlc["close"], ATR_N)
        atrs = strat.atr(ohlc["high"], ohlc["low"], ohlc["close"], ATR_N)
        i = 80
        while i < len(ohlc["close"]) - 1:
            sig, adx, atr = 0, adxs[i], atrs[i]
            if adx is not None and atr and adx >= ADX_MIN:
                if ef[i] > es[i] and ohlc["close"][i] > max(ohlc["high"][i - DONCHIAN:i]):
                    sig = 1
                elif ef[i] < es[i] and ohlc["close"][i] < min(ohlc["low"][i - DONCHIAN:i]):
                    sig = -1
            if not sig:
                i += 1
                continue
            entry = ohlc["open"][i + 1]
            stop, target = strat.stop_target(entry, sig, atr,
                                             STOP_MULT, TARGET_MULT)
            pos = {"direction": sig, "entry": entry, "stop": stop,
                   "target": target, "atr": atr, "bars_held": 0}
            exit_px, reason, j = None, "time", i + 1
            while j < min(len(ohlc["close"]), i + 1 + MAX_HOLD_BARS):
                pos["bars_held"] = j - i
                bar = {k: ohlc[k][j] for k in ohlc}
                ex = exit_check(pos, bar)
                if ex:
                    exit_px, reason = ex
                    break
                j += 1
            if exit_px is None:
                j = min(len(ohlc["close"]) - 1, i + MAX_HOLD_BARS)
                exit_px = ohlc["close"][j]
            r, usd = pnl_r(pair, pos, exit_px, caps)
            trades.append({"pair": pair, "t": times[i][:10], "r": r,
                           "usd": usd, "reason": reason})
            i = j + 1
    trades.sort(key=lambda x: x["t"])

    def summ(ts, label):
        if not ts:
            print("%s n=0" % label)
            return
        wins = sum(x["usd"] for x in ts if x["usd"] > 0)
        losses = -sum(x["usd"] for x in ts if x["usd"] < 0)
        print("%s n=%d expR=%.4f PF=%.3f win%%=%.1f net=$%.2f" % (
            label, len(ts), sum(x["r"] for x in ts) / len(ts),
            wins / losses if losses else float("inf"),
            100.0 * sum(1 for x in ts if x["usd"] > 0) / len(ts),
            sum(x["usd"] for x in ts)))

    print("swing backtest (cache fetched %s) ADX>=%.0f EMA%d/%d "
          "Donchian%d stop%.1fATR target%.1fATR spread=caps"
          % (data.get("fetched"), ADX_MIN, EMA_FAST, EMA_SLOW,
             DONCHIAN, STOP_MULT, TARGET_MULT))
    summ(trades, "all")
    for y in sorted({x["t"][:4] for x in trades}):
        summ([x for x in trades if x["t"].startswith(y)], y)
    summ([x for x in trades if x["t"] >= "2026-09-26"], "last90d")
    gate = "PASS" if trades and sum(x["r"] for x in trades) > 0 else "FAIL"
    print("gate verdict on this evidence: %s (PF>=1.3 also required; "
          "see yearly rows)" % gate)
    return trades


def dry_run():
    with open(CACHE) as f:
        data = json.load(f)
    print("swing dry-run from cache fetched %s (no writes, executed=false)"
          % data.get("fetched"))
    for pair in PAIRS:
        v = data["pairs"][pair]
        ohlc = {k: v[k] for k in ("open", "high", "low", "close")}
        i = len(ohlc["close"]) - 1
        sig, adx, atr = signal_at(ohlc, i)
        print("%s last_bar=%s close=%.5f adx=%s signal=%+d"
              % (pair, v["times"][i][:19], ohlc["close"][i],
                 ("%.1f" % adx) if adx else "n/a", sig))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--backtest", action="store_true")
    args = ap.parse_args()
    if args.backtest:
        backtest()
    elif args.dry_run:
        sys.exit(dry_run())
    else:
        sys.exit(run_live())
