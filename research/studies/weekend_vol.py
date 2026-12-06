#!/usr/bin/env python3
"""Paper-only study: weekend moves and volatility clustering in crypto.

Daily OHLC (Kraken public format or CSV ts,open,high,low,close) per pair.
Days are UTC calendar days. For every Fri->Sun weekend:
  weekend move  = log(close Sun / close Fri)
  prior vol     = stdev of daily log returns Mon..Fri before the weekend
  next vol      = stdev of daily log returns Mon..Fri after the weekend
  monday ret    = log(close Mon / close Sun)
Reports weekday vs weekend daily |return| and Parkinson range, the
correlation of |weekend move| with next-week vol, the partial correlation
controlling for prior-week vol, and Monday continuation vs reversal.

Usage:
  python3 research/studies/weekend_vol.py BTC=btc_daily.json ETH=eth.csv ...
"""

from __future__ import annotations

import csv
import datetime as dt
import itertools
import json
import math
import statistics as st
import sys
from pathlib import Path


def load_daily(path):
    p = Path(path)
    if p.suffix == ".json":
        res = json.loads(p.read_text())["result"]
        key = next(k for k in res if k != "last")
        rows = [(int(r[0]), float(r[2]), float(r[3]), float(r[4])) for r in res[key]]
    else:
        with open(p, newline="") as f:
            rows = [(int(float(r["ts"])), float(r["high"]), float(r["low"]), float(r["close"]))
                    for r in csv.DictReader(f)]
    return {dt.datetime.fromtimestamp(t, dt.UTC).date(): (h, lo, c) for t, h, lo, c in rows}


def partial_corr(x, y, z):
    rxy, rxz, ryz = st.correlation(x, y), st.correlation(x, z), st.correlation(y, z)
    den = math.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))
    return (rxy - rxz * ryz) / den if den else float("nan")


def analyse(days):
    ds = sorted(days)
    ret = {}
    for a, b in itertools.pairwise(ds):
        if (b - a).days == 1:
            ret[b] = math.log(days[b][2] / days[a][2])
    park = {d: math.log(h / lo) / (2 * math.sqrt(math.log(2))) for d, (h, lo, _c) in days.items()
            if h > 0 and lo > 0}
    wkday = [d for d in ret if d.weekday() < 5]
    wkend = [d for d in ret if d.weekday() >= 5]
    rows = []
    for sun in (d for d in ds if d.weekday() == 6):
        fri = sun - dt.timedelta(days=2)
        mon_next = sun + dt.timedelta(days=1)
        prev = [sun - dt.timedelta(days=k) for k in range(6, 1, -1)]   # Mon..Fri before
        nxt = [sun + dt.timedelta(days=k) for k in range(1, 6)]        # Mon..Fri after
        if fri not in days or not all(d in ret for d in prev + nxt):
            continue
        rows.append({
            "sunday": sun.isoformat(),
            "weekend_move": math.log(days[sun][2] / days[fri][2]),
            "prior_vol": st.stdev([ret[d] for d in prev]),
            "next_vol": st.stdev([ret[d] for d in nxt]),
            "monday_ret": ret[mon_next],
        })
    if len(rows) < 10:
        return {"weeks": len(rows)}
    wm = [abs(r["weekend_move"]) for r in rows]
    nv = [r["next_vol"] for r in rows]
    pv = [r["prior_vol"] for r in rows]
    big = sorted(rows, key=lambda r: -abs(r["weekend_move"]))[: max(1, len(rows) // 5)]
    small = sorted(rows, key=lambda r: abs(r["weekend_move"]))[: max(1, len(rows) // 5)]
    cont = sum(1 for r in big if r["weekend_move"] * r["monday_ret"] > 0)
    return {
        "days": len(ret), "weeks": len(rows),
        "mean_abs_ret": {"weekday": st.fmean(abs(ret[d]) for d in wkday),
                         "weekend": st.fmean(abs(ret[d]) for d in wkend)},
        "mean_parkinson": {"weekday": st.fmean(park[d] for d in wkday if d in park),
                           "weekend": st.fmean(park[d] for d in wkend if d in park)},
        "corr_absweekend_nextvol": st.correlation(wm, nv),
        "corr_priorvol_nextvol": st.correlation(pv, nv),
        "partial_corr_absweekend_nextvol_given_prior": partial_corr(wm, nv, pv),
        "next_vol_after_big_weekends": st.fmean(r["next_vol"] for r in big),
        "next_vol_after_small_weekends": st.fmean(r["next_vol"] for r in small),
        "prior_vol_before_big_weekends": st.fmean(r["prior_vol"] for r in big),
        "monday_continuation_rate_big_weekends": cont / len(big),
        "big_weekend_threshold_abs_move": min(abs(r["weekend_move"]) for r in big),
    }


def main(argv):
    out = {}
    for arg in argv[1:]:
        name, _, path = arg.partition("=")
        out[name] = analyse(load_daily(path))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv)
