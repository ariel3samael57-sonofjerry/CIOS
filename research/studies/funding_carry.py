#!/usr/bin/env python3
"""Paper-only: what perp funding would have cost/paid paper positions.

The krakenbot paper bot trades spot, so it pays no funding. This study asks
what the same positions would have carried if expressed as PF_XBTUSD-style
perpetual longs, using Kraken Futures public hourly relative funding.

  python3 research/studies/funding_carry.py FUNDING.json --start 2026-07-01 \\
      --end 2026-10-01 [--journal data/journal.jsonl] [--fee-rt 0.0052]

Long positions pay funding when the rate is positive (cost reported as a
positive fraction of notional). Hold times come from the paper journal
(PAPER_POSITION -> PAPER_EXIT) when given, else 1/4/24/72 h.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics as st
from pathlib import Path


def load_rates(path, start, end):
    rows = json.loads(Path(path).read_text())["rates"]
    out = []
    for r in rows:
        t = dt.datetime.fromisoformat(r["timestamp"])
        if start <= t.date() < end:
            out.append((t, float(r["relativeFundingRate"])))
    return sorted(out)


def hold_hours_from_journal(path):
    opened, holds = {}, []
    with open(path) as f:
        for line in f:
            if '"PAPER_' not in line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("event") == "PAPER_POSITION":
                opened[e["pair"]] = e["ts"]
            elif e.get("event") == "PAPER_EXIT" and e["pair"] in opened:
                holds.append((e["ts"] - opened.pop(e["pair"])) / 3600)
    return holds


def rolling_sums(xs, n):
    if len(xs) < n:
        return []
    s = sum(xs[:n])
    out = [s]
    for i in range(n, len(xs)):
        s += xs[i] - xs[i - n]
        out.append(s)
    return out


def analyse(rates, holds, fee_rt):
    xs = [x for _, x in rates]
    res = {"hours": len(xs), "quarter_carry_long": sum(xs),
           "mean_hourly": st.fmean(xs), "pct_hours_long_pays": sum(x > 0 for x in xs) / len(xs)}
    by_month: dict = {}
    for t, x in rates:
        by_month.setdefault(t.strftime("%Y-%m"), []).append(x)
    res["carry_by_month"] = {m: sum(v) for m, v in sorted(by_month.items())}
    for h in (24, 72):
        rs = rolling_sums(xs, h)
        if rs:
            res[f"worst_{h}h_carry_long"] = max(rs)
            res[f"best_{h}h_carry_long"] = min(rs)
    if holds:
        med = st.median(holds)
        p90 = st.quantiles(holds, n=10)[-1]
        res["paper_hold_hours"] = {"n": len(holds), "median": med, "p90": p90}
        scen = {"median_hold": med, "p90_hold": p90}
    else:
        scen = {f"{h}h": h for h in (1, 4, 24, 72)}
    mean = res["mean_hourly"]
    res["expected_carry_per_trade"] = {
        k: {"hours": h, "carry": mean * h, "carry_over_fees": (mean * h) / fee_rt}
        for k, h in scen.items()}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("funding")
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--journal")
    ap.add_argument("--fee-rt", type=float, default=0.0052)
    a = ap.parse_args(argv)
    rates = load_rates(a.funding, dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.end))
    if not rates:
        raise SystemExit("no funding rows in range")
    holds = hold_hours_from_journal(a.journal) if a.journal else []
    print(json.dumps(analyse(rates, holds, a.fee_rt), indent=2))


if __name__ == "__main__":
    main()
