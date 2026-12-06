#!/usr/bin/env python3
"""Paper-only archival study: flash-crash depth and recovery times.

Input: OHLC CSV files with header ts,open,high,low,close[,...] (unix seconds),
e.g. the krakenbot offload cache (data/ohlc/<PAIR>_15.csv) or Kraken public
OHLC dumps. Nothing is fetched or traded.

A flash crash is a fall of at least --drop (fraction) from the highest high
of the previous --lookback bars to a bar's low, reached within --window bars
of that high. Recovery is measured from the crash low: time until a close
gets back half of the drop (half_bars) and all of it (full_bars). Events
still unrecovered at the end of the data are reported as censored. A new
event for the same pair is only taken once the previous one fully recovered
or --cooldown bars passed.

Usage:
  python3 research/studies/flash_crash_recovery.py --drop 0.06 data/ohlc/*_15.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics as st
from pathlib import Path


def load_bars(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    return [(int(float(r["ts"])), float(r["high"]), float(r["low"]), float(r["close"]))
            for r in rows]


def find_events(bars, drop, window, lookback, cooldown):
    events = []
    i = lookback
    n = len(bars)
    while i < n:
        hi_i = max(range(i - lookback, i), key=lambda k: bars[k][1])
        peak = bars[hi_i][1]
        low = bars[i][2]
        if i - hi_i <= window and peak > 0 and (peak - low) / peak >= drop:
            # extend to the lowest low while still falling inside the window
            j = i
            while j + 1 < n and bars[j + 1][2] < bars[j][2] and j + 1 - hi_i <= window:
                j += 1
            low = bars[j][2]
            half_lvl = low + (peak - low) / 2
            half = full = None
            for k in range(j + 1, n):
                c = bars[k][3]
                if half is None and c >= half_lvl:
                    half = k - j
                if c >= peak:
                    full = k - j
                    break
            events.append({"peak_ts": bars[hi_i][0], "low_ts": bars[j][0],
                           "depth": (peak - low) / peak, "fall_bars": j - hi_i,
                           "half_bars": half, "full_bars": full,
                           "censored": full is None, "bars_after": n - 1 - j})
            i = j + (full if full is not None else cooldown) + 1
            continue
        i += 1
    return events


def summarize(events, bar_minutes):
    def hours(xs):
        return [x * bar_minutes / 60 for x in xs]
    half = hours([e["half_bars"] for e in events if e["half_bars"] is not None])
    full = hours([e["full_bars"] for e in events if e["full_bars"] is not None])
    out = {"events": len(events),
           "median_depth": st.median([e["depth"] for e in events]) if events else None,
           "half_recovered": len(half), "full_recovered": len(full),
           "censored_full": sum(e["censored"] for e in events)}
    if half:
        out["half_recovery_hours"] = {"median": st.median(half), "max": max(half)}
    if full:
        out["full_recovery_hours"] = {"median": st.median(full), "max": max(full)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--drop", type=float, default=0.06)
    ap.add_argument("--window", type=int, default=16, help="bars from high to low")
    ap.add_argument("--lookback", type=int, default=16)
    ap.add_argument("--cooldown", type=int, default=96)
    ap.add_argument("--bar-minutes", type=float, default=15)
    a = ap.parse_args(argv)
    per_pair, all_events = {}, []
    for f in a.files:
        bars = load_bars(f)
        if len(bars) <= a.lookback:
            continue
        ev = find_events(bars, a.drop, a.window, a.lookback, a.cooldown)
        for e in ev:
            e["pair"] = f.stem
        per_pair[f.stem] = {"bars": len(bars), "events": len(ev)}
        all_events += ev
    res = {"params": vars(a) | {"files": len(a.files)},
           "summary": summarize(all_events, a.bar_minutes),
           "per_pair": per_pair,
           "events": sorted(all_events, key=lambda e: -e["depth"])}
    print(json.dumps(res, indent=2, default=str))


if __name__ == "__main__":
    main()
