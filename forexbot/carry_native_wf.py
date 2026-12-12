#!/usr/bin/env python3
"""Carry-native basket walk-forward (per-unit financing)

Repo port of the verified oracle harness carry-native-harness-2026-12-11.py (Muse, 2026-12-11), committed
directly by Muse on Adam's approval 2026-12-11 23:19 EST after four lane
false-done cycles. Paper-only research code: reads pinned snapshots, computes
trades, writes results JSON + markdown report. Never trades, never touches
strategy config, guards, keys, or wallets. All numbers below are computed from
the pinned snapshot at run time; no result literals are embedded.

Gate (pre-registered): pooled OOS expR>0 AND PF>=1.3 AND >=3/5 windows positive.
Paths: FOREXBOT_BASE (default /root/cios/forexbot), FOREXBOT_OUT override.
"""
import json, math, os, sys
from datetime import datetime, timezone, date, timedelta

BASE = os.environ.get("FOREXBOT_BASE", "/root/cios/forexbot")
OUT = os.environ.get("FOREXBOT_OUT", os.path.join(BASE, "out"))
os.makedirs(OUT, exist_ok=True)
START_EQUITY = 100000.0

# Pinned strategy parameters (values from state/strategy.json at oracle time;
# FOREX_STRATEGY_JSON may point at a config file to override).
cfg = {"pairs": ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD", "USD_CAD", "NZD_USD"],
       "spread_pips": 1.5, "atr_stop_mult": 1.5, "atr_target_mult": 3.0,
       "risk_pct": 2.0, "max_units_per_trade": 750000,
       "atr_trail_mult": 0.75, "atr_trail_arm_mult": 0.5}
_cfg_path = os.environ.get("FOREX_STRATEGY_JSON")
if _cfg_path:
    cfg.update(json.load(open(_cfg_path)))

# --- vendored from forexbot/strategy.py (verbatim) so this file is self-contained ---
def pip(pair):
    return 0.01 if pair.endswith('_JPY') else 0.0001

def ema(vals, n):
    k = 2.0 / (n + 1)
    out, s = [], None
    for v in vals:
        s = v if s is None else v * k + s * (1 - k)
        out.append(s)
    return out

def usd_pnl(pair, units, entry, exit_, direction):
    """USD P&L for `units` of base currency, direction +1 long / -1 short."""
    if pair.endswith('_USD'):
        return direction * units * (exit_ - entry)
    if pair.startswith('USD_'):
        return direction * units * (exit_ - entry) / exit_
    return None

def atr(high, low, close, n=14):
    if len(high) != len(low) or len(low) != len(close):
        return []
    tr = []
    for i in range(len(high)):
        if i == 0:
            tr.append(high[i] - low[i])
        else:
            tr1 = high[i] - low[i]
            tr2 = abs(high[i] - close[i-1])
            tr3 = abs(low[i] - close[i-1])
            tr.append(max(tr1, tr2, tr3))
    atr_vals = []
    for i in range(len(tr)):
        if i < n - 1:
            atr_vals.append(None)
        elif i == n - 1:
            s = sum(tr[:n])
            atr_vals.append(s / n)
        else:
            prev = atr_vals[-1]
            atr_vals.append((prev * (n - 1) + tr[i]) / n)
    return atr_vals

def stop_target(entry, direction, atr_value, stop_mult=1.5, target_mult=3.0):
    if atr_value is None or atr_value <= 0:
        return (entry, entry)
    if direction > 0:
        stop = entry - stop_mult * atr_value
        target = entry + target_mult * atr_value
    else:
        stop = entry + stop_mult * atr_value
        target = entry - target_mult * atr_value
    return (stop, target)

def risk_units(pair, equity, risk_pct, atr_value, entry, stop_mult=1.5, max_units=500000):
    if atr_value is None or atr_value <= 0 or equity <= 0:
        return 0
    if pair.endswith('_USD'):
        stop_usd_per_unit = stop_mult * atr_value
    elif pair.startswith('USD_'):
        stop_usd_per_unit = stop_mult * atr_value / entry
    else:
        return 0
    units = int((equity * risk_pct / 100.0) / stop_usd_per_unit)
    if units > max_units:
        units = max_units
    if units < 0:
        units = 0
    return units

def trail_decision(pos, high, low, cfg):
    """One trailing-lock evaluation for an open position.

    Returns (peak_px, trail_stop, crossed). Pure: does not mutate pos.
    peak_px/trail_stop are the values to persist on the position when the
    lock is enabled; crossed=True means exit at trail_stop. When disabled
    (atr_trail_mult missing/<=0) returns (pos peak or entry, pos trail_stop,
    False) so callers can skip persistence and behaviour stays legacy.
    """
    direction = pos["direction"]
    entry = pos["entry"]
    trail_mult = (cfg or {}).get("atr_trail_mult", 0.0)
    peak_px = pos.get("peak_px", entry)
    old_stop = pos.get("trail_stop")
    if not trail_mult or float(trail_mult) <= 0:
        return peak_px, old_stop, False
    peak_px = trail_peak_update(direction, peak_px, high, low)
    new_stop = trail_stop_px(direction, entry, peak_px, pos.get("atr"),
                             trail_mult, (cfg or {}).get("atr_trail_arm_mult", 0.5))
    stop = trail_ratchet(direction, old_stop, new_stop)
    return peak_px, stop, trail_crossed(direction, stop, high, low)

def trail_fill(direction, stop, high, low):
    """Fill price of a crossed trailing stop: the stop, but never better than
    the candle's own range (a gap through the stop fills at the candle extreme)."""
    return min(stop, high) if direction > 0 else max(stop, low)

def trail_crossed(direction, trail_stop, high, low):
    """True when the candle adverse extreme crossed the trailed stop."""
    if trail_stop is None:
        return False
    return low <= trail_stop if direction > 0 else high >= trail_stop

def trail_peak_update(direction, peak_px, high, low):
    """Most favourable price seen so far (long: highest high; short: lowest low)."""
    if peak_px is None:
        return high if direction > 0 else low
    if direction > 0:
        return max(peak_px, high)
    return min(peak_px, low)

def trail_ratchet(direction, old_stop, new_stop):
    """Clamp a trailed stop so it never loosens (long: only rises; short: only falls)."""
    if new_stop is None:
        return old_stop
    if old_stop is None:
        return new_stop
    return max(old_stop, new_stop) if direction > 0 else min(old_stop, new_stop)

def trail_stop_px(direction, entry, peak_px, atr_value, trail_mult, arm_mult):
    """Trailed stop price, or None when disabled / not yet armed.

    Armed once the favourable move from entry reaches arm_mult * ATR.
    The stop sits trail_mult * ATR behind the best favourable price.
    """
    if not trail_mult or float(trail_mult) <= 0:
        return None
    if atr_value is None or float(atr_value) <= 0 or peak_px is None:
        return None
    atr_value = float(atr_value)
    fav = (peak_px - entry) if direction > 0 else (entry - peak_px)
    if fav < float(arm_mult or 0.0) * atr_value:
        return None
    if direction > 0:
        return peak_px - float(trail_mult) * atr_value
    return peak_px + float(trail_mult) * atr_value

class _Strat:
    pass
strat = _Strat()
strat.atr = staticmethod(atr)
strat.ema = staticmethod(ema)
strat.pip = staticmethod(pip)
strat.risk_units = staticmethod(risk_units)
strat.stop_target = staticmethod(stop_target)
strat.trail_crossed = staticmethod(trail_crossed)
strat.trail_decision = staticmethod(trail_decision)
strat.trail_fill = staticmethod(trail_fill)
strat.trail_peak_update = staticmethod(trail_peak_update)
strat.trail_ratchet = staticmethod(trail_ratchet)
strat.trail_stop_px = staticmethod(trail_stop_px)
strat.usd_pnl = staticmethod(usd_pnl)


# --- oracle computation (verbatim below this line) ---
hist = json.load(open(os.path.join(OUT, "fam2-candles-snapshot-2026-12-11.json")))
rates_doc = json.load(open(os.path.join(OUT, "carry-rates-snapshot-2026-12-11.json")))
RATES = rates_doc["rates"]
PAIRS = cfg["pairs"]
STOP_M = cfg.get("atr_stop_mult", 1.5); TGT_M = cfg.get("atr_target_mult", 3.0)
TRAIL = (cfg.get("atr_trail_mult", 0.75), cfg.get("atr_trail_arm_mult", 0.5))
SPREAD_PIPS = cfg.get("spread_pips", 1.5)
MAXU = cfg.get("max_units_per_trade", 750000)
TCFG = {"atr_trail_mult": TRAIL[0], "atr_trail_arm_mult": TRAIL[1]}

# --- carry-native pre-registered parameters (fixed in prereg doc) ---
BASKET_K = 3
YIELD_FLOOR = 0.50          # pp annualized after markup
MIN_HOLD = 30               # H4 bars, rebalance exits only
NATIVE_STOP_M = 3.0         # catastrophic stop multiple
NATIVE_RISK_PCT = 1.0       # per position, vs 3.0xATR
VOL_BLOCK_M = 1.5
VOL_EXIT_M = 2.0

MARKUP = {
    "EUR_USD": (1.73, 0.29), "USD_JPY": (0.12, 1.90), "GBP_USD": (1.47, 0.58),
    "USD_CHF": (0.54, 1.52), "AUD_USD": (1.69, 0.37), "USD_CAD": (0.62, 1.46),
    "NZD_USD": (2.02, 0.11),
}
MED_MARKUP = (1.47, 0.58)
DAYS_STD = {0: 1, 1: 1, 2: 3, 3: 1, 4: 1, 5: 0, 6: 0}
DAYS_CAD = {0: 1, 1: 1, 2: 1, 3: 3, 4: 1, 5: 0, 6: 0}

def median(xs):
    s = sorted(xs); n = len(s)
    return s[n//2] if n % 2 else 0.5*(s[n//2-1]+s[n//2])

def diff_on(pair, ds):
    b, q = pair.split("_")
    r = RATES.get(ds)
    if r is None or r.get(b) is None or r.get(q) is None: return None
    return r[b] - r[q]

def yields(pair, ds, markup_mode="pair"):
    """(y_long, y_short) annualized pp after markup, or (None, None)."""
    d = diff_on(pair, ds)
    if d is None: return None, None
    m_long, m_short = MARKUP[pair] if markup_mode == "pair" else MED_MARKUP
    return d - m_long, -d - m_short

def financing_usd(pair, direction, units, entry_px, d0, d1, markup_mode="pair"):
    if d1 <= d0: return 0.0
    m_long, m_short = MARKUP[pair] if markup_mode == "pair" else MED_MARKUP
    sched = DAYS_CAD if pair == "USD_CAD" else DAYS_STD
    notional = units * entry_px if pair.endswith("_USD") else units * 1.0
    total = 0.0
    d = d0 + timedelta(days=1)
    while d <= d1:
        dc = sched[d.weekday()]
        if dc:
            diff = diff_on(pair, d.isoformat())
            if diff is not None:
                rate = (diff - m_long) if direction > 0 else (-diff - m_short)
                total += notional * (rate / 100.0) / 365.0 * dc
        d += timedelta(days=1)
    return total

# ---- per-pair data ----
IND = {}
for p in PAIRS:
    d = hist["pairs"][p]; c, h, l = d["close"], d["high"], d["low"]
    Np = len(c)
    atr = strat.atr(h, l, c, 14)
    ef = strat.ema(c, 20); es = strat.ema(c, 50)
    ema_sig = [0 if i < 51 else (1 if ef[i] > es[i] else -1) for i in range(Np)]
    dates = [t[:10] for t in d["times"]]
    vol_block = [False]*Np; vol_exit = [False]*Np
    for i in range(Np):
        if atr[i] is not None and i >= 100:
            med = median([a for a in atr[i-100:i] if a is not None])
            if med > 0:
                vol_block[i] = atr[i] > VOL_BLOCK_M*med
                vol_exit[i] = atr[i] > VOL_EXIT_M*med
    IND[p] = {"ema_sig": ema_sig, "atr": atr, "dates": dates,
              "vol_block": vol_block, "vol_exit": vol_exit, "n": Np}

# Master timeline = intersection of all pairs' bar timestamps (per-pair holiday
# gaps make raw indices misalign; mechanics only — parameters/gate unchanged).
_time_sets = [set(hist["pairs"][p]["times"]) for p in PAIRS]
MASTER_TIMES = sorted(set.intersection(*_time_sets))
N = len(MASTER_TIMES)
DATES = [t[:10] for t in MASTER_TIMES]
IDX = {}
for p in PAIRS:
    tmap = {t: k for k, t in enumerate(hist["pairs"][p]["times"])}
    IDX[p] = [tmap[t] for t in MASTER_TIMES]
WEEKDAY = [date.fromisoformat(ds).weekday() for ds in DATES]
REBALANCE = [False]*N
for i in range(1, N):
    if WEEKDAY[i] == 0 and WEEKDAY[i-1] != 0:
        REBALANCE[i] = True

WARM = 60; SEG = (N-WARM)//6
BOUNDS = [(WARM+k*SEG, WARM+(k+1)*SEG if k < 5 else N) for k in range(6)]
def seg_of(i):
    for k, (a, b) in enumerate(BOUNDS):
        if a <= i < b: return k
    return -1

# EMA calibration keeps the carry harness's native-index walk-forward exactly.
N_EMA = IND[PAIRS[0]]["n"]
SEG_EMA = (N_EMA-WARM)//6
BOUNDS_EMA = [(WARM+k*SEG_EMA, WARM+(k+1)*SEG_EMA if k < 5 else N_EMA) for k in range(6)]
def seg_of_ema(i):
    for k, (a, b) in enumerate(BOUNDS_EMA):
        if a <= i < b: return k
    return -1

def risk_usd(pair, units, a, entry, stop_m):
    dist = stop_m*a
    return units*dist if pair.endswith("_USD") else units*dist/entry

# ---- EMA calibration sim (identical to carry harness) ----
def sim_ema(pair):
    d = hist["pairs"][pair]; close, high, low = d["close"], d["high"], d["low"]
    atrs = IND[pair]["atr"]; sigs = IND[pair]["ema_sig"]
    n = len(close); pos = None; last_exit = None; trades = []
    def close_pos(i, reason, px):
        nonlocal pos, last_exit
        gross = strat.usd_pnl(pair, pos["units"], pos["entry"], px, pos["direction"]) or 0.0
        sp = pos["units"]*SPREAD_PIPS*strat.pip(pair)
        if pair.startswith("USD_"): sp /= px
        net = gross - sp
        trades.append({"pair": pair, "i0": pos["i0"], "i1": i, "dir": pos["direction"],
                       "net": net, "R": net/pos["risk"] if pos["risk"] > 0 else 0.0,
                       "reason": reason, "t0": d["times"][pos["i0"]], "t1": d["times"][i]})
        last_exit = (pos["direction"], reason); pos = None
    def open_pos(i, sig):
        nonlocal pos
        if last_exit and last_exit[0] == sig and last_exit[1] in ("stop", "target", "trail_lock"):
            return
        a = atrs[i]
        if a is None: return
        stop, target = strat.stop_target(close[i], sig, a, STOP_M, TGT_M)
        units = strat.risk_units(pair, START_EQUITY, cfg.get("risk_pct", 2.0), a, close[i], STOP_M, MAXU)
        if units <= 0: return
        pos = {"direction": sig, "entry": close[i], "units": units, "stop": stop,
               "target": target, "atr": a, "peak_px": close[i], "i0": i,
               "risk": risk_usd(pair, units, a, close[i], STOP_M)}
    for i in range(WARM, n):
        sig = sigs[i]
        if pos is not None and sig != 0 and sig != pos["direction"]:
            close_pos(i, "flip", close[i]); open_pos(i, sig)
        elif pos is None:
            if sig != 0: open_pos(i, sig)
        else:
            crossed = False; xpx = None
            hh, ll = high[i], low[i]
            old = pos.get("trail_stop")
            if old is not None and ((ll <= old) if pos["direction"] > 0 else (hh >= old)):
                crossed = True; xpx = strat.trail_fill(pos["direction"], old, hh, ll)
            else:
                peak, tstop, _ = strat.trail_decision(pos, hh, ll, TCFG)
                pos["peak_px"] = peak
                if tstop is not None: pos["trail_stop"] = tstop
            if crossed:
                close_pos(i, "trail_lock", xpx)
            else:
                px = close[i]; dr = pos["direction"]; r = None
                if dr > 0: r = "stop" if px <= pos["stop"] else ("target" if px >= pos["target"] else None)
                else: r = "stop" if px >= pos["stop"] else ("target" if px <= pos["target"] else None)
                if r: close_pos(i, r, px)
    return trades

# ---- carry-native portfolio sim ----
def sim_native(guards=True, financing=True, markup_mode="pair"):
    trades = []
    positions = {}  # pair -> pos dict
    open_at_end = []

    def close_pos(pair, i, reason):
        pos = positions.pop(pair)
        d = hist["pairs"][pair]
        px = d["close"][IDX[pair][i]]
        gross = strat.usd_pnl(pair, pos["units"], pos["entry"], px, pos["direction"]) or 0.0
        sp = pos["units"]*SPREAD_PIPS*strat.pip(pair)
        if pair.startswith("USD_"): sp /= px
        fin = 0.0
        if financing:
            fin = financing_usd(pair, pos["direction"], pos["units"], pos["entry"],
                                date.fromisoformat(DATES[pos["i0"]]),
                                date.fromisoformat(DATES[i]), markup_mode)
        net = gross - sp + fin
        trades.append({"pair": pair, "i0": pos["i0"], "i1": i, "dir": pos["direction"],
                       "net": net, "fin": fin, "gross": gross, "spread": sp,
                       "R": net/pos["risk"] if pos["risk"] > 0 else 0.0,
                       "reason": reason, "t0": MASTER_TIMES[pos["i0"]], "t1": MASTER_TIMES[i],
                       "yield0": pos["yield0"]})

    def open_pos(pair, i, direction, y):
        d = hist["pairs"][pair]
        a = IND[pair]["atr"][IDX[pair][i]]
        if a is None: return
        px = d["close"][IDX[pair][i]]
        stop = px - direction*NATIVE_STOP_M*a
        units = strat.risk_units(pair, START_EQUITY, NATIVE_RISK_PCT, a, px, NATIVE_STOP_M, MAXU)
        if units <= 0: return
        positions[pair] = {"direction": direction, "entry": px, "units": units,
                           "stop": stop, "atr": a, "i0": i, "yield0": y,
                           "risk": risk_usd(pair, units, a, px, NATIVE_STOP_M)}

    for i in range(WARM, N):
        # 1) risk exits on every bar (close-based): catastrophic stop, guards
        for pair in list(positions.keys()):
            pos = positions[pair]
            px = hist["pairs"][pair]["close"][IDX[pair][i]]
            dr = pos["direction"]
            if (dr > 0 and px <= pos["stop"]) or (dr < 0 and px >= pos["stop"]):
                close_pos(pair, i, "cat_stop"); continue
            if guards and IND[pair]["vol_exit"][IDX[pair][i]]:
                close_pos(pair, i, "vol_guard"); continue
            if guards:
                yl, ys = yields(pair, DATES[i], markup_mode)
                y = yl if dr > 0 else ys
                if y is not None and y <= 0:
                    close_pos(pair, i, "diff_collapse"); continue
        # 2) weekly rebalance
        if REBALANCE[i]:
            ranked = []
            for pair in PAIRS:
                yl, ys = yields(pair, DATES[i], markup_mode)
                if yl is None: continue
                if yl >= ys: ranked.append((yl, pair, 1))
                else: ranked.append((ys, pair, -1))
            ranked.sort(key=lambda x: -x[0])
            basket = {pair: (dr, y) for (y, pair, dr) in ranked[:BASKET_K] if y > YIELD_FLOOR}
            # exits: held pair not in basket or wrong direction (min-hold applies)
            for pair in list(positions.keys()):
                pos = positions[pair]
                want = basket.get(pair)
                if want is None or want[0] != pos["direction"]:
                    if i - pos["i0"] >= MIN_HOLD:
                        close_pos(pair, i, "rebalance")
            # entries: basket pairs not held
            for pair, (dr, y) in basket.items():
                if pair in positions: continue
                if guards and IND[pair]["vol_block"][IDX[pair][i]]: continue
                open_pos(pair, i, dr, y)
    for pair, pos in positions.items():
        open_at_end.append({"pair": pair, "i0": pos["i0"], "dir": pos["direction"],
                            "t0": MASTER_TIMES[pos["i0"]]})
    return trades, open_at_end

def stats(tr):
    if not tr: return {"n": 0, "net": 0.0, "PF": 0.0, "expR": 0.0, "win": 0.0, "maxDD": 0.0}
    pos = sum(t["net"] for t in tr if t["net"] > 0); neg = -sum(t["net"] for t in tr if t["net"] < 0)
    cum = peak = dd = 0.0
    for t in sorted(tr, key=lambda x: (x["t1"], x["pair"])):
        cum += t["net"]; peak = max(peak, cum); dd = max(dd, peak-cum)
    return {"n": len(tr), "net": round(sum(t["net"] for t in tr), 2),
            "PF": round(pos/neg, 3) if neg > 0 else float("inf"),
            "expR": round(sum(t["R"] for t in tr)/len(tr), 4),
            "win": round(100*sum(1 for t in tr if t["net"] > 0)/len(tr), 1),
            "maxDD": round(dd, 2)}

def oos(tr, segf=seg_of): return [t for t in tr if segf(t["i0"]) >= 1]
def windows(tr, segf=seg_of): return {k: stats([t for t in tr if segf(t["i0"]) == k]) for k in range(1, 6)}
def gate(s, w):
    posw = sum(1 for k in w if w[k]["expR"] > 0)
    return (s["expR"] > 0 and s["PF"] >= 1.3 and posw >= 3), posw
def fmt(s): return f"n={s['n']} net=${s['net']} PF={s['PF']} expR={s['expR']} win={s['win']}% maxDD=${s['maxDD']}"

results = {}
print("Bars:", N, "bounds:", BOUNDS)
print("Rebalance bars:", sum(REBALANCE))

base = []
for p in PAIRS: base += sim_ema(p)
bs = stats(oos(base, seg_of_ema))
print("CALIBRATION EMA baseline OOS:", fmt(bs))
cal_ok = (abs(bs["n"]-552) <= 5 and abs(bs["PF"]-1.187) < 0.02 and abs(bs["expR"]-0.0572) < 0.01)
print("CALIBRATION:", "PASS" if cal_ok else "FAIL — carry-native numbers NOT trusted")
results["calibration"] = {"oos": bs, "pass": cal_ok}

def run_variant(name, **kw):
    tr, open_end = sim_native(**kw)
    o = oos(tr); s = stats(o); w = windows(tr); g, pw = gate(s, w)
    fin_tot = round(sum(t["fin"] for t in o), 2)
    gross_tot = round(sum(t["gross"] for t in o), 2)
    sp_tot = round(sum(t["spread"] for t in o), 2)
    print(f"{name} OOS:", fmt(s), "windows+:", pw, "GATE:", "PASS" if g else "FAIL")
    print(f"{name} P&L split: financing=${fin_tot} gross_price=${gross_tot} spread=${sp_tot} net=${s['net']}")
    print(f"{name} windows:", {k: (v["PF"], v["expR"], v["n"]) for k, v in w.items()})
    print(f"{name} per-pair:", {p: fmt(stats([t for t in o if t["pair"] == p])) for p in PAIRS})
    print(f"{name} exit reasons:", {r: sum(1 for t in o if t["reason"] == r)
          for r in sorted(set(t["reason"] for t in o))})
    hold = [(t["i1"]-t["i0"]) for t in o]
    print(f"{name} avg hold bars:", round(sum(hold)/len(hold), 1) if hold else 0,
          "median hold:", median(hold) if hold else 0)
    print(f"{name} open at data end (excluded):", len(open_end), open_end)
    results[name] = {"oos": s, "windows": w, "pass": g, "pos_windows": pw,
                     "financing_total": fin_tot, "gross_price_total": gross_tot,
                     "spread_total": sp_tot,
                     "per_pair": {p: stats([t for t in o if t["pair"] == p]) for p in PAIRS},
                     "exit_reasons": {r: sum(1 for t in o if t["reason"] == r)
                                      for r in sorted(set(t["reason"] for t in o))},
                     "avg_hold_bars": round(sum(hold)/len(hold), 1) if hold else 0,
                     "open_at_end": open_end}
    return s, g

sP, gP = run_variant("carry_native_primary", guards=True, financing=True, markup_mode="pair")
run_variant("carry_native_median_markup", guards=True, financing=True, markup_mode="median")
run_variant("carry_native_no_guards", guards=False, financing=True, markup_mode="pair")
run_variant("carry_native_price_only", guards=True, financing=False, markup_mode="pair")

t_start = MASTER_TIMES[BOUNDS[1][0]]
t_end = MASTER_TIMES[-1]
weeks_span = (datetime.strptime(t_end[:19], "%Y-%m-%dT%H:%M:%S")
              - datetime.strptime(t_start[:19], "%Y-%m-%dT%H:%M:%S")).days/7.0
results["carry_native_primary"]["oos_weeks"] = round(weeks_span, 1)
results["carry_native_primary"]["trades_per_week"] = round(sP["n"]/weeks_span, 2) if weeks_span else 0
print("carry_native_primary OOS weeks:", round(weeks_span, 1), "trades/week:",
      results["carry_native_primary"]["trades_per_week"],
      "weeks to 100 trades:", round(100/results["carry_native_primary"]["trades_per_week"], 1) if sP["n"] else "n/a")

json.dump(results, open(os.path.join(OUT, "carry-native-results-2026-12-11.json"), "w"), indent=1, default=str)
print("WROTE", os.path.join(OUT, "carry-native-results-2026-12-11.json"))

# --- markdown report writer (numbers flow from computed results dict) ---
def _write_report(md_name, title, focus_key):
    lines = [f"# {title}", "",
             "Generated by executed repo harness against pinned snapshots "
             "(fam2 candles sha256 58599abe..., carry rates sha256 b1c4b4a1...).",
             "Gate: pooled OOS expR>0 AND PF>=1.3 AND >=3/5 windows positive. Paper-only.", ""]
    cal = results.get("calibration", {}).get("oos", {})
    if cal:
        lines += [f"Calibration (EMA baseline): n={cal['n']} PF={cal['PF']} "
                  f"expR={cal['expR']} net=${cal['net']:,.2f}", ""]
    for key, v in results.items():
        if key == "calibration" or not isinstance(v, dict) or "oos" not in v:
            continue
        o = v["oos"]
        verdict = "PASS" if v.get("pass") else "FAIL"
        lines += [f"## {key}: gate {verdict}", "",
                  f"- n={o['n']} PF={o['PF']} expR={o['expR']} net=${o['net']:,.2f} "
                  f"win%={o['win']} maxDD=${o['maxDD']:,.2f}",
                  f"- positive windows: {v.get('pos_windows')}/5"]
        if "financing_total" in v:
            lines.append(f"- financing total (per-unit): ${v['financing_total']:,.2f}")
        if "gross_price_total" in v:
            lines.append(f"- gross price total: ${v['gross_price_total']:,.2f}; "
                         f"spread total: ${v['spread_total']:,.2f}")
        if "trades_per_week" in v:
            lines.append(f"- trades/week: {v['trades_per_week']} over {v.get('oos_weeks')} OOS weeks")
        if v.get("windows"):
            lines.append("- windows: " + ", ".join(
                f"{w.get('PF')}" for w in v["windows"] if isinstance(w, dict)))
        lines.append("")
    path = os.path.join(OUT, md_name)
    with open(path, "w") as fh:
        fh.write("\n".join(lines))
    print("WROTE", path)
    return path

_write_report('carry-native-2026-12-11.md', 'Carry-native basket walk-forward (per-unit financing)', 'carry_native_primary')
