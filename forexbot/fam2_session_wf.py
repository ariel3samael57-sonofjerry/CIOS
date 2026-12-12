#!/usr/bin/env python3
"""FAM-B Asia-range to NY session walk-forward (second family)

Repo port of the verified oracle harness fam2-harness-2026-12-11.py (Muse, 2026-12-11), committed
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
PAIRS = cfg["pairs"]
STOP_M = cfg.get("atr_stop_mult", 1.5); TGT_M = cfg.get("atr_target_mult", 3.0)
TRAIL = (cfg.get("atr_trail_mult", 0.75), cfg.get("atr_trail_arm_mult", 0.5))
SPREAD_PIPS = cfg.get("spread_pips", 1.5)
RISK_PCT = cfg.get("risk_pct", 2.0); MAXU = cfg.get("max_units_per_trade", 750000)
TCFG = {"atr_trail_mult": TRAIL[0], "atr_trail_arm_mult": TRAIL[1]}

def median(xs):
    s = sorted(xs); n = len(s)
    return s[n//2] if n % 2 else 0.5*(s[n//2-1]+s[n//2])

# ---- per-pair data + signals ----
IND = {}
for p in PAIRS:
    d = hist["pairs"][p]; c, h, l = d["close"], d["high"], d["low"]
    Np = len(c)
    atr = strat.atr(h, l, c, 14)
    ef = strat.ema(c, 20); es = strat.ema(c, 50)
    ema_sig = [0 if i < 51 else (1 if ef[i] > es[i] else -1) for i in range(Np)]
    hours = [int(t[11:13]) for t in d["times"]]
    dates = [t[:10] for t in d["times"]]
    # Family A: Donchian 20 entry / 10 exit, persistent state signal (+1/-1/0)
    sigA = [0]*Np; state = 0
    for i in range(Np):
        if i >= 20:
            hi20 = max(h[i-20:i]); lo20 = min(l[i-20:i])
            hi10 = max(h[i-10:i]); lo10 = min(l[i-10:i])
            if state == 0:
                vol_ok = False
                if atr[i] is not None and i >= 100:
                    med = median([a for a in atr[i-100:i] if a is not None])
                    vol_ok = atr[i] >= 0.8*med
                if vol_ok and c[i] > hi20: state = 1
                elif vol_ok and c[i] < lo20: state = -1
            elif state == 1 and c[i] < lo10: state = 0
            elif state == -1 and c[i] > hi10: state = 0
        sigA[i] = state
    # Family B: Asia range -> NY continuation. H4 bars start at UTC hours
    # {22,2,6,10,14,18} (winter) / {21,1,5,9,13,17} (summer, DST). Asia window
    # 00:00-08:00 UTC = bars starting 1,2,5,6. NY window 14:00-22:00 UTC =
    # bars starting 14,17,18,21. Decision at first NY bar of the UTC date;
    # session-end exit at close of last NY bar of the entry date.
    asia = {}
    for i in range(Np):
        if hours[i] in (1, 2, 5, 6):
            r = asia.setdefault(dates[i], [h[i], l[i]])
            r[0] = max(r[0], h[i]); r[1] = min(r[1], l[i])
    ny_first = {}; ny_last = {}
    for i in range(Np):
        if 14 <= hours[i] < 22:
            ny_first.setdefault(dates[i], i); ny_last[dates[i]] = i
    sigB = [0]*Np
    for dt, i in ny_first.items():
        if dt in asia and atr[i] is not None:
            ah, al = asia[dt]
            if c[i] > ah + 0.25*atr[i]: sigB[i] = 1
            elif c[i] < al - 0.25*atr[i]: sigB[i] = -1
    IND[p] = {"ema_sig": ema_sig, "atr": atr, "hours": hours, "dates": dates,
              "sigA": sigA, "sigB": sigB, "ny_last": ny_last}

N = len(hist["pairs"][PAIRS[0]]["close"])
WARM = 60; SEG = (N-WARM)//6
BOUNDS = [(WARM+k*SEG, WARM+(k+1)*SEG if k < 5 else N) for k in range(6)]
def seg_of(i):
    for k, (a, b) in enumerate(BOUNDS):
        if a <= i < b: return k
    return -1

def sim(pair, sigs, exit_on_zero=False, session_end=False, entry_transition=False):
    """EXP-harness execution core. exit_on_zero: close at close when signal
    returns to 0 (channel exit). session_end: close at close of last NY bar
    of the entry date. entry_transition: open only on a 0->nonzero signal
    transition (breakout event), so a stop/trail exit inside a persisting
    signal state does not churn re-entries."""
    d = hist["pairs"][pair]; close, high, low = d["close"], d["high"], d["low"]
    atrs = IND[pair]["atr"]; hours = IND[pair]["hours"]; dates = IND[pair]["dates"]
    ny_last = IND[pair].get("ny_last", {})
    n = len(close); pos = None; last_exit = None; trades = []
    def risk_usd(units, a, entry):
        dist = STOP_M*a
        return units*dist if pair.endswith("_USD") else units*dist/entry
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
        if entry_transition and i > 0 and sigs[i-1] != 0:
            return
        if last_exit and last_exit[0] == sig and last_exit[1] in ("stop", "target", "trail_lock") \
           and not exit_on_zero and not session_end:
            return
        a = atrs[i]
        if a is None: return
        stop, target = strat.stop_target(close[i], sig, a, STOP_M, TGT_M)
        units = strat.risk_units(pair, START_EQUITY, RISK_PCT, a, close[i], STOP_M, MAXU)
        if units <= 0: return
        pos = {"direction": sig, "entry": close[i], "units": units, "stop": stop,
               "target": target, "atr": a, "peak_px": close[i], "i0": i,
               "risk": risk_usd(units, a, close[i])}
    for i in range(WARM, n):
        sig = sigs[i]
        if pos is not None and sig != 0 and sig != pos["direction"]:
            close_pos(i, "flip", close[i]); open_pos(i, sig)
        elif pos is None:
            if sig != 0: open_pos(i, sig)
        else:
            if exit_on_zero and sig == 0:
                close_pos(i, "channel_exit", close[i]); continue
            if session_end and ny_last.get(dates[pos["i0"]]) == i:
                close_pos(i, "session_end", close[i]); continue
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

def oos(tr): return [t for t in tr if seg_of(t["i0"]) >= 1]
def windows(tr): return {k: stats([t for t in tr if seg_of(t["i0"]) == k]) for k in range(1, 6)}
def gate(s, w):
    posw = sum(1 for k in w if w[k]["expR"] > 0)
    return (s["expR"] > 0 and s["PF"] >= 1.3 and posw >= 3), posw
def fmt(s): return f"n={s['n']} net=${s['net']} PF={s['PF']} expR={s['expR']} win={s['win']}% maxDD=${s['maxDD']}"

results = {}
print("H4 bar hours present:", sorted(set(IND[PAIRS[0]]["hours"])))
print("Bars:", N, "bounds:", BOUNDS)

# ---- calibration: EMA baseline must reproduce proof-gap exactly ----
base = []
for p in PAIRS: base += sim(p, IND[p]["ema_sig"])
bs = stats(oos(base))
print("CALIBRATION EMA baseline OOS:", fmt(bs))
print("note: live candle cache rolled since the EXP run (now 2023-09-25..2026-12-11);")
print("calibration = identical methodology on pinned snapshot, tolerance for data roll")
cal_ok = (abs(bs["n"]-551) <= 5 and abs(bs["PF"]-1.184) < 0.02 and abs(bs["expR"]-0.0564) < 0.01)
print("CALIBRATION:", "PASS" if cal_ok else "FAIL — family numbers NOT trusted")
results["calibration"] = {"oos": bs, "pass": cal_ok}

# ---- Family A: Donchian ----
trA = []
for p in PAIRS: trA += sim(p, IND[p]["sigA"], exit_on_zero=True, entry_transition=True)
sA = stats(oos(trA)); wA = windows(trA); gA, pwA = gate(sA, wA)
print("FAM-A Donchian OOS:", fmt(sA), "windows+:", pwA, "GATE:", "PASS" if gA else "FAIL")
print("FAM-A windows:", {k: (v["PF"], v["expR"], v["n"]) for k, v in wA.items()})
print("FAM-A per-pair:", {p: fmt(stats([t for t in oos(trA) if t["pair"] == p])) for p in PAIRS})
print("FAM-A exit reasons:", {r: sum(1 for t in oos(trA) if t["reason"] == r)
      for r in sorted(set(t["reason"] for t in oos(trA)))})
results["famA"] = {"oos": sA, "windows": wA, "pass": gA, "pos_windows": pwA,
                   "per_pair": {p: stats([t for t in oos(trA) if t["pair"] == p]) for p in PAIRS}}

# ---- Family B: session-structure ----
trB = []
for p in PAIRS: trB += sim(p, IND[p]["sigB"], session_end=True)
sB = stats(oos(trB)); wB = windows(trB); gB, pwB = gate(sB, wB)
print("FAM-B Session OOS:", fmt(sB), "windows+:", pwB, "GATE:", "PASS" if gB else "FAIL")
print("FAM-B windows:", {k: (v["PF"], v["expR"], v["n"]) for k, v in wB.items()})
print("FAM-B per-pair:", {p: fmt(stats([t for t in oos(trB) if t["pair"] == p])) for p in PAIRS})
print("FAM-B exit reasons:", {r: sum(1 for t in oos(trB) if t["reason"] == r)
      for r in sorted(set(t["reason"] for t in oos(trB)))})
results["famB"] = {"oos": sB, "windows": wB, "pass": gB, "pos_windows": pwB,
                   "per_pair": {p: stats([t for t in oos(trB) if t["pair"] == p]) for p in PAIRS}}

# frequency: OOS span in weeks (segs1-5 entry-bar span)
t_start = hist["pairs"][PAIRS[0]]["times"][BOUNDS[1][0]]
t_end = hist["pairs"][PAIRS[0]]["times"][-1]
weeks_span = (datetime.strptime(t_end[:19], "%Y-%m-%dT%H:%M:%S")
              - datetime.strptime(t_start[:19], "%Y-%m-%dT%H:%M:%S")).days/7.0
for name, s in (("famA", sA), ("famB", sB)):
    results[name]["oos_weeks"] = round(weeks_span, 1)
    results[name]["trades_per_week"] = round(s["n"]/weeks_span, 2) if weeks_span else 0
    print(name, "OOS weeks:", round(weeks_span, 1), "trades/week:", results[name]["trades_per_week"],
          "weeks to 100 trades:", round(100/results[name]["trades_per_week"], 1) if s["n"] else "n/a")

json.dump(results, open(os.path.join(OUT, "fam2-results-2026-12-11.json"), "w"), indent=1, default=str)
print("WROTE", os.path.join(OUT, "fam2-results-2026-12-11.json"))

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

_write_report('fam2-session-2026-12-11.md', 'FAM-B Asia-range to NY session walk-forward (second family)', 'famB')
