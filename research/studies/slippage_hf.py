#!/usr/bin/env python3
"""Paper-only study: how spread + fees eat high-frequency strategy variants.

Inputs (read-only, nothing is traded):
  --ticks  JSONL of top-of-book snapshots {pair, bid, ask, mid, spread, ts}
           (krakenbot data/tick_mids.jsonl)
  --ohlc   directory of <PAIR>_5.csv bars (ts,open,high,low,close,...)
  --fee    taker fee per side as a fraction (default 0.0026, the median fee/notional in the paper journal)
For each pair it reports the median and p90 relative spread, the mean
absolute close-to-close move over 5/15/60/240 minute holds, and the
break-even ratio: round-trip cost / mean |move|. A ratio near or above
1 means a variant holding that long cannot overcome costs even with
perfect direction calls on average-sized moves.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics as st
from pathlib import Path

HOLDS_MIN = (5, 15, 60, 240)


def spreads(path):
    out: dict = {}
    with open(path) as f:
        for line in f:
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            bid, ask = e.get("bid"), e.get("ask")
            if not bid or not ask or ask <= bid:
                continue
            out.setdefault(e["pair"], []).append((ask - bid) / ((ask + bid) / 2))
    return out


def closes(path):
    with open(path, newline="") as f:
        return [float(r["close"]) for r in csv.DictReader(f)]


def mean_abs_move(cl, step):
    rets = [abs(math.log(cl[i + step] / cl[i])) for i in range(0, len(cl) - step, step)
            if cl[i] > 0 and cl[i + step] > 0]
    return st.fmean(rets) if rets else None


def analyse(ticks, ohlc_dir: Path, fee, bar_min=5, min_ticks=50):
    sp = spreads(ticks)
    res = {}
    for pair, xs in sorted(sp.items()):
        f = ohlc_dir / f"{pair}_{bar_min}.csv"
        if len(xs) < min_ticks or not f.exists():
            continue
        cl = closes(f)
        med = st.median(xs)
        p90 = st.quantiles(xs, n=10)[-1]
        rt_cost = med + 2 * fee          # cross the spread once (half in, half out) + 2 fees
        row = {"ticks": len(xs), "spread_median": med, "spread_p90": p90,
               "round_trip_cost": rt_cost, "holds": {}}
        for h in HOLDS_MIN:
            m = mean_abs_move(cl, h // bar_min)
            if m:  # skip zero/None average moves (no meaningful ratio)
                row["holds"][f"{h}m"] = {"mean_abs_move": m, "cost_over_move": rt_cost / m}
        res[pair] = row
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", required=True)
    ap.add_argument("--ohlc", required=True, type=Path)
    ap.add_argument("--fee", type=float, default=0.0026)
    a = ap.parse_args(argv)
    print(json.dumps(analyse(a.ticks, a.ohlc, a.fee), indent=2))


if __name__ == "__main__":
    main()
