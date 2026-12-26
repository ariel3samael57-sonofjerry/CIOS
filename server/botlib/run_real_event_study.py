"""Real-data event study runner (paper only, read-only).

Reads the intel pipeline's real outputs and the Kraken public OHLC cache
and runs the botlib event study on them. No network, no keys, no trades.

    python3 run_real_event_study.py [--history PATH] [--ohlc-dir DIR]

Sources:
  * news events: /root/cios/state/kraken-intel/webintel-history.jsonl
    (one aggregate per intel run: per-pair score + event kinds). NOTE the
    caveat this prints: the run timestamp is when the intel job ran, and
    the score aggregates the ~6h of headlines before it, so event times
    are approximate to within a few hours.
  * prices: /root/cios/data/ohlc/{PAIR}_5.csv (Kraken public OHLC cache).
  * daily sentiment control: /root/cios/data/fng_history.json (Fear & Greed
    daily values) vs next-day BTC close — a second, independent check.

Prints the study summary and exits 0 whether or not the data was enough;
when it was not enough it says exactly what is missing instead of
inventing a result.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sentiment import aggregate_events, load_intel_items  # noqa: E402
from event_study import event_study, summarize  # noqa: E402


def load_ohlc_csv(path):
    """(ts, close) pairs from a Kraken OHLC cache CSV (header ts,open,...)."""
    prices = []
    with open(path, newline="") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            try:
                prices.append((float(row["ts"]), float(row["close"])))
            except (KeyError, TypeError, ValueError):
                continue
    prices.sort()
    return prices


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--history",
                    default="/root/cios/state/kraken-intel/webintel-history.jsonl")
    ap.add_argument("--ohlc-dir", default="/root/cios/data/ohlc")
    ap.add_argument("--fng-history", default="/root/cios/data/fng_history.json")
    args = ap.parse_args(argv)

    items = load_intel_items(args.history)
    print("intel items loaded: %d from %s" % (len(items), args.history))
    if not items:
        print("GAP: no intel items found — the intel pipeline has no output "
              "to study. No event-study result is possible.")
        return 0
    ts0, ts1 = items[0]["ts"], items[-1]["ts"]
    import datetime
    fmt = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print("intel window: %s .. %s" % (fmt(ts0), fmt(ts1)))

    pairs = sorted({a for i in items for a in (i.get("assets") or [])})
    print("pairs with intel: %s" % (", ".join(pairs) or "none"))
    any_study = False
    for pair in pairs:
        events = aggregate_events(items, pair)
        csv_path = Path(args.ohlc_dir) / ("%s_5.csv" % pair)
        if not csv_path.exists():
            print("%s: GAP — no OHLC cache file %s" % (pair, csv_path))
            continue
        prices = load_ohlc_csv(csv_path)
        if len(prices) < 100:
            print("%s: GAP — only %d price bars, not enough" % (pair, len(prices)))
            continue
        print("\n=== %s: %d events, %d price bars (%s .. %s) ==="
              % (pair, len(events), len(prices), fmt(prices[0][0]), fmt(prices[-1][0])))
        print("CAVEAT: event ts = intel run time; the score aggregates the "
              "~6h of headlines before that run, so timing is approximate.")
        res = event_study(prices, events)
        print(summarize(res))
        any_study = True

    # --- Fear & Greed daily control: daily value vs next-day BTC move ---
    try:
        fng = json.loads(Path(args.fng_history).read_text())
        values = fng.get("values") or {}
        btc_path = Path(args.ohlc_dir) / "XXBTZUSD_5.csv"
        if values and btc_path.exists():
            prices = load_ohlc_csv(btc_path)
            closes = {int(ts // 86400) * 86400: c for ts, c in prices}
            days = sorted(int(d) for d in values)
            events = []
            for d in days:
                day_ts = d * 86400
                if day_ts in closes:
                    events.append((float(day_ts), (float(values[str(d)]) - 50.0) / 50.0,
                                   "fear_greed"))
            if len(events) >= 5:
                print("\n=== Fear & Greed daily vs BTC (control): %d daily events ==="
                      % len(events))
                print(summarize(event_study(prices, events, windows=(86400,)) ))
                any_study = True
    except (OSError, ValueError) as e:
        print("Fear & Greed control skipped: %s" % e)

    if not any_study:
        print("\nGAP: no paired news+price study was possible.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
