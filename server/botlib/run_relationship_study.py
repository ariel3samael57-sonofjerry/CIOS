"""6-hourly relationship-study runner.

PAPER ONLY -- reads public data, writes JSON reports. No orders, no
keys, no credentials.

What it does, in order:
  1. Fetches one free multi-asset snapshot (datasources) and appends
     it to the persisted JSONL history
     (/root/cios/botlib/out/relationship_history.jsonl) -- the study
     only ever correlates accumulated history, never a single snapshot.
  2. Runs the study on Kraken 5m OHLC history (/root/cios/data/ohlc,
     2026-11-14..28 for the majors) -- the crypto-crypto core.
  3. Runs the study on daily closes: Kraken public daily OHLC for the
     majors (720 bars, no key) + Yahoo daily closes for S&P 500, gold
     and EUR/USD -- the cross-asset core (crypto vs equities vs gold
     vs FX).  No forex candles are used: the OANDA cache is still
     empty and OANDA was in maintenance (HTTP 520) as of 2026-11-28
     ~14:10 ET, so EUR/USD comes from the free Yahoo proxy instead.
  4. Compares each report with the previous stored report and logs
     strengthened / weakened / broken / flipped relationships.
  5. Writes reports to /root/cios/out/relationship-study-<date>.json
     (+ relationship-study-latest.json per granularity) and a human
     summary on stdout.

Usage:  python3 run_relationship_study.py [--out DIR] [--no-snapshot]
Schedule: same cadence as the evolve loops (every 6h).
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import relationships as rel

try:
    import datasources
except ImportError:  # pragma: no cover
    datasources = None

HISTORY_PATH = "/root/cios/botlib/out/relationship_history.jsonl"
DEFAULT_OUT = "/root/cios/out"
KRAKEN_DIR = "/root/cios/data/ohlc"

DAILY_CRYPTO = ["XXBTZUSD", "XETHZUSD", "SOLUSD", "XXRPZUSD",
                "XLTCZUSD", "PAXGUSD"]
DAILY_YAHOO = {"SP500": "^GSPC", "GOLD": "GC=F", "EURUSD": "EURUSD=X"}
CRYPTO_NAMES = {"XXBTZUSD": "BTC", "XETHZUSD": "ETH", "SOLUSD": "SOL",
                "XXRPZUSD": "XRP", "XLTCZUSD": "LTC", "PAXGUSD": "PAXG"}


def _http_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def fetch_kraken_daily(pair, interval=1440):
    """Daily Kraken OHLC from the public API (no key). Returns
    {date: close} or {} on failure."""
    url = ("https://api.kraken.com/0/public/OHLC?pair=%s&interval=%d"
           % (urllib.parse.quote(pair, safe=""), interval))
    try:
        js = _http_json(url)
        if js.get("error"):
            return {}
        rows = next(iter(js["result"].values()))
        out = {}
        for r in rows:
            day = datetime.datetime.fromtimestamp(
                int(r[0]), datetime.timezone.utc).strftime("%Y-%m-%d")
            out[day] = float(r[4])
        return out
    except Exception:
        return {}


def fetch_yahoo_daily(symbol):
    """Daily closes from Yahoo chart JSON (no key). Returns
    {date: close} or {} on failure."""
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/%s"
           "?range=3mo&interval=1d"
           % urllib.parse.quote(symbol, safe=""))
    try:
        js = _http_json(url)
        res = js["chart"]["result"][0]
        closes = res["indicators"]["quote"][0]["close"]
        out = {}
        for ts, c in zip(res["timestamp"], closes):
            if c is None:
                continue
            day = datetime.datetime.fromtimestamp(
                ts, datetime.timezone.utc).strftime("%Y-%m-%d")
            out[day] = float(c)
        return out
    except Exception:
        return {}


def _align_daily(series_by_date):
    """{asset: {date: close}} -> {asset: [closes]} on the shared dates."""
    common = None
    for s in series_by_date.values():
        dates = set(s)
        common = dates if common is None else common & dates
    if not common:
        return {}, []
    grid = sorted(common)
    return {a: [s[d] for d in grid] for a, s in series_by_date.items()}, grid


def _write_report(out_dir, name, report, prev):
    path = os.path.join(out_dir, name)
    with open(path, "w") as fh:
        json.dump(report, fh, indent=2, default=str)
    latest = os.path.join(out_dir, name.replace(
        datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        "latest"))
    with open(latest, "w") as fh:
        json.dump(report, fh, indent=2, default=str)
    return path, latest


def _load_prev(out_dir, name):
    path = os.path.join(out_dir, name)
    if not os.path.exists(path):
        return None
    try:
        with open(path) as fh:
            return json.load(fh)
    except (ValueError, OSError):
        return None


def _summarise(tag, report, diff):
    lines = ["== %s: n_bars=%s assets=%d" % (
        tag, report["n_bars"], len(report["assets"]))]
    for row in report["correlations"]["strongest"][:5]:
        lines.append("  corr %s/%s = %.3f (n=%d)" % (
            row["a"], row["b"], row["correlation"], row["n"]))
    for row in report["lead_lag"]["strongest"][:5]:
        if row["leader"]:
            lines.append("  lead-lag %s -> %s lag=%d bars r=%.3f" % (
                row["leader"],
                row["b"] if row["leader"] == row["a"] else row["a"],
                abs(row["best_lag"]), row["best_corr"]))
    coint = [p for p in report["cointegrated"]["pairs"]
             if p["cointegrated"]]
    lines.append("  cointegrated pairs: %d" % len(coint))
    for p in coint[:5]:
        lines.append("    %s/%s hr=%.3f adf=%.2f half-life=%s bars" % (
            p["a"], p["b"], p["hedge_ratio"], p["adf_statistic"],
            ("%.1f" % p["half_life_bars"])
            if p["half_life_bars"] is not None else "n/a"))
    for row in report["breakdowns"][:5]:
        lines.append("  BREAKDOWN %s/%s baseline=%.2f recent=%.2f" % (
            row["a"], row["b"], row["baseline_correlation"],
            row["recent_rolling_correlation"]))
    if diff:
        lines.append("  vs previous: strengthened=%d weakened=%d "
                     "broken=%d flipped=%d new_coint=%s lost_coint=%s" % (
                         len(diff["strengthened"]), len(diff["weakened"]),
                         len(diff["broken"]), len(diff["flipped"]),
                         diff["new_cointegrated"],
                         diff["lost_cointegrated"]))
    insuff = report["correlations"]["insufficient"]
    if insuff:
        lines.append("  insufficient-data pairs: %d (e.g. %s/%s n=%d)" % (
            len(insuff), insuff[0]["a"], insuff[0]["b"],
            insuff[0]["n"]))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--no-snapshot", action="store_true",
                    help="skip the live snapshot fetch/persist step")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    # 1. persist a fresh snapshot -------------------------------------
    if not args.no_snapshot and datasources is not None:
        try:
            snap = datasources.fetch_all_free_snapshot()
            row = rel.append_snapshot(HISTORY_PATH, snap)
            print("snapshot persisted: ts=%d assets=%d (%s)"
                  % (row["ts"], len(row["prices"]),
                     ",".join(sorted(row["prices"]))))
        except Exception as exc:  # never fail the study on a fetch error
            print("snapshot FAILED (study continues on disk history): %s"
                  % exc)
    hist = rel.load_history(HISTORY_PATH)
    print("snapshot history: %d rows, %d assets"
          % (len(hist["ts"]), len(hist["prices"])))

    # 2. Kraken 5m study ----------------------------------------------
    loaded = rel.load_kraken_history(KRAKEN_DIR, interval=5, min_bars=500)
    aligned = rel.align_series(loaded["closes"], loaded["ts"])
    report_5m = None
    if len(aligned) >= 2:
        ohlc_btc = loaded["ohlc"].get("BTC")
        report_5m = rel.run_relationship_study(
            aligned, market="BTC", max_lag=12, bar_minutes=5,
            shock_threshold=0.005, regimes_ohlc=ohlc_btc)
        prev = _load_prev(args.out, "relationship-study-5m-latest.json")
        diff = rel.compare_studies(prev, report_5m) if prev else None
        path, _ = _write_report(
            args.out, "relationship-study-5m-%s.json" % today, report_5m,
            prev)
        print("5m report: %s" % path)
        print(_summarise("Kraken 5m", report_5m, diff))
    else:
        print("5m study skipped: only %d aligned assets" % len(aligned))
    if loaded["skipped"]:
        print("5m skipped pairs: %d (%s...)"
              % (len(loaded["skipped"]),
                 list(loaded["skipped"])[:5]))

    # 3. daily cross-asset study --------------------------------------
    daily = {}
    for pair in DAILY_CRYPTO:
        s = fetch_kraken_daily(pair)
        if s:
            daily[CRYPTO_NAMES[pair]] = s
    for asset, symbol in DAILY_YAHOO.items():
        s = fetch_yahoo_daily(symbol)
        if s:
            daily[asset] = s
    aligned_daily, grid = _align_daily(daily)
    report_daily = None
    if len(aligned_daily) >= 2 and grid:
        report_daily = rel.run_relationship_study(
            aligned_daily, market="BTC", max_lag=5, bar_minutes=1440,
            min_obs=30)
        prev = _load_prev(args.out, "relationship-study-daily-latest.json")
        diff = rel.compare_studies(prev, report_daily) if prev else None
        path, _ = _write_report(
            args.out, "relationship-study-daily-%s.json" % today,
            report_daily, prev)
        print("daily report: %s (dates %s..%s, %d days)"
              % (path, grid[0], grid[-1], len(grid)))
        print(_summarise("daily cross-asset", report_daily, diff))
    else:
        print("daily study skipped: %d aligned assets" % len(aligned_daily))

    print("DONE paper-only; reports in %s" % args.out)


if __name__ == "__main__":
    main()
