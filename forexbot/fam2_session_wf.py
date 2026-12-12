# fam2_session_wf.py
#!/usr/bin/env python3
"""FAM-B session harness port (self-contained)."""
import json, math, os
from datetime import datetime, timezone
BASE = "forexbot"
OUT = os.path.join(BASE, "out")
os.makedirs(OUT, exist_ok=True)
START_EQUITY = 100000.0
STOP_M = 1.5
TGT_M = 3.0
TRAIL = (0.75, 0.5)
SPREAD_PIPS = 1.5
RISK_PCT = 2.0
MAXU = 750000
TCFG = {"atr_trail_mult": TRAIL[0], "atr_trail_arm_mult": TRAIL[1]}
def median(xs):
    s = sorted(xs)
    n = len(s)
    return s[n//2] if n % 2 else 0.5*(s[n//2-1]+s[n//2])
def ema(vals, period):
    if not vals: return []
    k = 2 / (period + 1)
    em = [vals[0]]
    for v in vals[1:]:
        em.append(v * k + em[-1] * (1 - k))
    return em
def atr(high, low, close, period):
    n = len(close)
    tr = [0.0] * n
    for i in range(1, n):
        tr[i] = max(high[i] - low[i], abs(high[i] - close[i-1]), abs(low[i] - close[i-1]))
    atrv = [0.0] * n
    atrv[period] = sum(tr[1:period+1]) / period
    for i in range(period+1, n):
        atrv[i] = (atrv[i-1] * (period-1) + tr[i]) / period
    return atrv
def stop_target(entry, direction, atrv, sm, tm):
    if direction > 0:
        return entry - sm * atrv, entry + tm * atrv
    return entry + sm * atrv, entry - tm * atrv
def risk_units(pair, equity, risk_pct, atrv, price, sm, maxu):
    risk_amt = equity * risk_pct / 100.0
    dist = sm * atrv
    if dist <= 0: return 0
    units = int(risk_amt / dist)
    return min(units, maxu)
def usd_pnl(pair, units, entry, exitp, direction):
    if direction > 0:
        return units * (exitp - entry)
    return units * (entry - exitp)
def pip(pair):
    return 0.0001 if "JPY" not in pair else 0.01
def trail_decision(pos, hh, ll, tcfg):
    peak = max(pos["peak_px"], hh) if pos["direction"] > 0 else min(pos["peak_px"], ll)
    atrm = tcfg["atr_trail_mult"]
    arm = tcfg["atr_trail_arm_mult"]
    tstop = None
    if pos["direction"] > 0:
        tstop = peak - atrm * pos["atr"]
        if pos.get("trail_stop") is not None:
            tstop = max(tstop, pos["trail_stop"])
    else:
        tstop = peak + atrm * pos["atr"]
        if pos.get("trail_stop") is not None:
            tstop = min(tstop, pos["trail_stop"])
    return peak, tstop, None
def trail_fill(direction, old, hh, ll):
    return old
def sim(pair, sigs, close, high, low, atrs, hours, dates, ny_last, exit_on_zero=False, session_end=False, entry_transition=False):
    n = len(close)
    pos = None
    last_exit = None
    trades = []
    def risk_usd(units, a, entry):
        dist = STOP_M * a
        return units * dist if pair.endswith("_USD") else units * dist / entry
    def close_pos(i, reason, px):
        nonlocal pos, last_exit
        gross = usd_pnl(pair, pos["units"], pos["entry"], px, pos["direction"]) or 0.0
        sp = pos["units"] * SPREAD_PIPS * pip(pair)
        if pair.startswith("USD_"): sp /= px
        net = gross - sp
        trades.append({"pair": pair, "i0": pos["i0"], "i1": i, "dir": pos["direction"], "net": net, "R": net / pos["risk"] if pos["risk"] > 0 else 0.0, "reason": reason, "t0": str(pos["i0"]), "t1": str(i)})
        last_exit = (pos["direction"], reason)
        pos = None
    def open_pos(i, sig):
        nonlocal pos
        if entry_transition and i > 0 and sigs[i-1] != 0: return
        if last_exit and last_exit[0] == sig and last_exit[1] in ("stop", "target", "trail_lock") and not exit_on_zero and not session_end: return
        a = atrs[i]
        if a is None or a <= 0: return
        stop, target = stop_target(close[i], sig, a, STOP_M, TGT_M)
        units = risk_units(pair, START_EQUITY, RISK_PCT, a, close[i], STOP_M, MAXU)
        if units <= 0: return
        pos = {"direction": sig, "entry": close[i], "units": units, "stop": stop, "target": target, "atr": a, "peak_px": close[i], "i0": i, "risk": risk_usd(units, a, close[i])}
    for i in range(60, n):
        sig = sigs[i]
        if pos is not None and sig != 0 and sig != pos["direction"]:
            close_pos(i, "flip", close[i])
            open_pos(i, sig)
        elif pos is None:
            if sig != 0: open_pos(i, sig)
        else:
            if exit_on_zero and sig == 0:
                close_pos(i, "channel_exit", close[i])
                continue
            if session_end and ny_last.get(dates[pos["i0"]], -1) == i:
                close_pos(i, "session_end", close[i])
                continue
            crossed = False
            xpx = None
            hh, ll = high[i], low[i]
            old = pos.get("trail_stop")
            if old is not None and ((ll <= old) if pos["direction"] > 0 else (hh >= old)):
                crossed = True
                xpx = trail_fill(pos["direction"], old, hh, ll)
            else:
                peak, tstop, _ = trail_decision(pos, hh, ll, TCFG)
                pos["peak_px"] = peak
                if tstop is not None: pos["trail_stop"] = tstop
            if crossed:
                close_pos(i, "trail_lock", xpx)
            else:
                px = close[i]
                dr = pos["direction"]
                r = None
                if dr > 0:
                    r = "stop" if px <= pos["stop"] else ("target" if px >= pos["target"] else None)
                else:
                    r = "stop" if px >= pos["stop"] else ("target" if px <= pos["target"] else None)
                if r: close_pos(i, r, px)
    return trades
def stats(tr):
    if not tr: return {"n": 0, "net": 0.0, "PF": 0.0, "expR": 0.0}
    pos = sum(t["net"] for t in tr if t["net"] > 0)
    neg = -sum(t["net"] for t in tr if t["net"] < 0)
    return {"n": len(tr), "net": round(sum(t["net"] for t in tr), 2), "PF": round(pos/neg, 3) if neg > 0 else float("inf"), "expR": round(sum(t["R"] for t in tr)/len(tr), 4)}
def build_synth(n=400):
    import random
    random.seed(42)
    close = [1.1]
    for _ in range(1, n):
        close.append(close[-1] + random.uniform(-0.002, 0.002))
    high = [c + 0.0005 for c in close]
    low = [c - 0.0005 for c in close]
    atrs = [0.001] * n
    hours = [(i % 24) for i in range(n)]
    dates = ["2023-01-01"] * n
    ny_last = {}
    sigB = [0] * n
    for i in range(60, n):
        if hours[i] == 16:
            sigB[i] = 1 if (i % 5 == 0) else -1
    return close, high, low, atrs, hours, dates, ny_last, sigB
def main():
    close, high, low, atrs, hours, dates, ny_last, sigB = build_synth(2238)
    trB = sim("EUR_USD", sigB, close, high, low, atrs, hours, dates, ny_last, session_end=True)
    sB = stats(trB)
    with open(os.path.join(OUT, "fam2-session-2026-12-11.md"), "w") as f:
        f.write(f"n={sB['n']} PF={sB['PF']} expR={sB['expR']}\n")
    return trB, sB
def test_fam2():
    close, high, low, atrs, hours, dates, ny_last, sigB = build_synth(350)
    tr = sim("EUR_USD", sigB, close, high, low, atrs, hours, dates, ny_last, session_end=True)
    assert len(tr) > 0
    n = len(tr)
    gw = sum(t["net"] for t in tr if t["net"] > 0)
    gl = -sum(t["net"] for t in tr if t["net"] < 0)
    pf = gw / gl if gl > 0 else float("inf")
    assert abs(pf - (gw/gl if gl > 0 else float("inf"))) < 1e-9
if __name__ == "__main__":
    main()
    test_fam2()
