#!/usr/bin/env python3
"""Paper-only study: BTC perpetual funding-rate skew vs spot returns.

Public data only (no keys, no orders):
  - Kraken Futures historical funding for PF_XBTUSD (hourly)
  - Kraken spot daily OHLC for XBTUSD
Usage:
  python3 research/studies/funding_skew.py --start 2026-04-01 --end 2026-07-01
  python3 research/studies/funding_skew.py --funding f.json --ohlc o.json ...
Prints a JSON summary; the markdown write-ups quote it.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import statistics as st
import urllib.request
from pathlib import Path

FUND_URL = "https://futures.kraken.com/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD"
OHLC_URL = "https://api.kraken.com/0/public/OHLC?pair=XBTUSD&interval=1440"
HOURS_PER_YEAR = 24 * 365


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "cios-paper-study"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def parse_ts(s):
    return dt.datetime.fromisoformat(s)


def skewness(xs):
    n = len(xs)
    if n < 3:
        return float("nan")
    m = st.fmean(xs)
    sd = st.pstdev(xs)
    if sd == 0:
        return 0.0
    return sum((x - m) ** 3 for x in xs) / n / sd ** 3


def pearson(xs, ys):
    if len(xs) < 3:
        return float("nan")
    return st.correlation(xs, ys)


def quantiles(xs, n=5):
    return st.quantiles(xs, n=n, method="inclusive")


def daily_closes(ohlc):
    res = ohlc["result"]
    key = next(k for k in res if k != "last")
    return {dt.datetime.fromtimestamp(int(r[0]), dt.UTC).date(): float(r[4]) for r in res[key]}


def study(funding, ohlc, start: dt.date, end: dt.date, horizons=(1, 3)):
    rates = [(parse_ts(r["timestamp"]), float(r["relativeFundingRate"]))
             for r in funding["rates"]]
    rates = [(t, x) for t, x in rates if start <= t.date() < end]
    if not rates:
        raise SystemExit("no funding rows in range")
    xs = [x for _, x in rates]
    by_day: dict = {}
    for t, x in rates:
        by_day.setdefault(t.date(), []).append(x)
    day_mean = {d: st.fmean(v) for d, v in by_day.items()}
    closes = daily_closes(ohlc)

    # longest streaks of same-sign hourly funding
    longest = {"pos": 0, "neg": 0}
    run, sign = 0, 0
    for x in xs:
        s = 1 if x > 0 else (-1 if x < 0 else 0)
        run = run + 1 if s == sign and s != 0 else (1 if s != 0 else 0)
        sign = s
        if s > 0:
            longest["pos"] = max(longest["pos"], run)
        elif s < 0:
            longest["neg"] = max(longest["neg"], run)

    out = {
        "range": [start.isoformat(), end.isoformat()],
        "hours": len(xs),
        "days": len(day_mean),
        "hourly_rel_funding": {
            "mean": st.fmean(xs), "median": st.median(xs), "stdev": st.pstdev(xs),
            "skewness": skewness(xs), "min": min(xs), "max": max(xs),
            "pct_positive": sum(x > 0 for x in xs) / len(xs),
            "annualized_mean": st.fmean(xs) * HOURS_PER_YEAR,
            "quintile_edges": quantiles(xs),
        },
        "longest_streak_hours": longest,
        "forward_returns": {},
    }

    days = sorted(d for d in day_mean if d in closes)
    for h in horizons:
        pairs = []
        for d in days:
            fwd = d + dt.timedelta(days=h)
            if fwd in closes:
                pairs.append((day_mean[d], math.log(closes[fwd] / closes[d])))
        if len(pairs) < 10:
            out["forward_returns"][f"{h}d"] = {"n": len(pairs)}
            continue
        f = [p[0] for p in pairs]
        r = [p[1] for p in pairs]
        edges = quantiles(f, 3)
        buckets = {"low": [], "mid": [], "high": []}
        for fv, rv in pairs:
            k = "low" if fv <= edges[0] else ("high" if fv > edges[1] else "mid")
            buckets[k].append(rv)
        out["forward_returns"][f"{h}d"] = {
            "n": len(pairs),
            "pearson_funding_vs_fwd_logret": pearson(f, r),
            "tercile_edges": edges,
            "mean_fwd_logret_by_funding_tercile": {k: (st.fmean(v) if v else None)
                                                   for k, v in buckets.items()},
            "hit_rate_up_by_funding_tercile": {k: (sum(x > 0 for x in v) / len(v) if v else None)
                                               for k, v in buckets.items()},
            "n_by_tercile": {k: len(v) for k, v in buckets.items()},
        }
    first, last = days[0], days[-1]
    out["spot"] = {"first_close": closes[first], "last_close": closes[last],
                   "period_logret": math.log(closes[last] / closes[first])}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--funding")
    ap.add_argument("--ohlc")
    a = ap.parse_args(argv)
    funding = json.loads(Path(a.funding).read_text()) if a.funding else fetch(FUND_URL)
    ohlc = json.loads(Path(a.ohlc).read_text()) if a.ohlc else fetch(OHLC_URL)
    res = study(funding, ohlc, dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.end))
    print(json.dumps(res, indent=2, default=float))


if __name__ == "__main__":
    main()
