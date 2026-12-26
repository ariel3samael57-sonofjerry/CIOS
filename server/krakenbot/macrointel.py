"""Mainstream markets / macro / forex intel for the research engine (PAPER ONLY).

Free public data only, no keys: FRED CSV (indices, VIX, yields, dollar, oil,
M2, CPI, fed funds), Yahoo chart JSON or Stooq CSV fallbacks (gold, DXY),
Frankfurter (ECB) forex, DefiLlama stablecoin supply, Kraken public daily OHLC
for crypto, and finance RSS headlines (text data only). Computes rolling
correlations, lead/lag cross-correlation and risk-on/off + dollar regimes, and
publishes them to the research bus with validated=False (zero weight until
replay/shadow validation). Fetched text is never obeyed or executed.

  python -m krakenbot.macrointel [--no-publish]
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone

from .netfetch import Fetcher, parse_feed

FRED = {  # symbol -> FRED series id (daily unless noted)
    "SPX": "SP500", "NDX": "NASDAQCOM", "DJI": "DJIA", "VIX": "VIXCLS", "US10Y": "DGS10", "US2Y": "DGS2",
    "USD_BROAD": "DTWEXBGS", "WTI": "DCOILWTICO", "FEDFUNDS": "DFF", "M2": "M2SL", "CPI": "CPIAUCSL",
}
LEVEL_SERIES = {"VIX", "US10Y", "US2Y", "FEDFUNDS"}  # use differences, not log returns
YAHOO = {"GOLD": "GC=F", "DXY": "DX-Y.NYB"}
STOOQ = {"GOLD": "xauusd", "DXY": "dx.f"}
FX = ["EUR", "JPY", "GBP", "CNY"]  # vs USD (Frankfurter/ECB has no CNH; CNY used as proxy)
CRYPTO = {"BTC": "XXBTZUSD", "ETH": "XETHZUSD"}
FIN_RSS = {"cnbc": "https://www.cnbc.com/id/100003114/device/rss/rss.html",
           "marketwatch": "https://feeds.content.dowjones.io/public/rss/mw_topstories"}
HEADLINE_RE = {
    "etf_flow": re.compile(r"\betfs?\b.*\b(inflows?|outflows?|flows?)\b|\b(inflows?|outflows?)\b.*\betfs?\b", re.I),
    "fed": re.compile(r"\b(fed|fomc|powell|rate (cut|hike)s?)\b", re.I),
    "inflation": re.compile(r"\b(cpi|inflation|pce)\b", re.I),
    "risk_off": re.compile(r"\b(sell-?off|recession|plunge|crash|tariff|war|default)\b", re.I),
    "risk_on": re.compile(r"\b(rally|record high|soft landing|rate cut)\b", re.I),
}
LAGS = range(-3, 4)


# ---------------------------------------------------------------- parsing
def parse_fred_csv(body):
    out = {}
    if not body:
        return out
    rd = csv.reader(io.StringIO(body[:2_000_000].decode("utf-8", "replace")))
    next(rd, None)
    for row in rd:
        if len(row) >= 2:
            try:
                out[row[0][:10]] = float(row[1])
            except ValueError:
                pass  # "." = missing
    return out


def parse_yahoo(js):
    try:
        r = js["chart"]["result"][0]
        ts, cl = r["timestamp"], r["indicators"]["quote"][0]["close"]
        return {datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d"): float(c)
                for t, c in zip(ts, cl) if c is not None}
    except Exception:
        return {}


def parse_stooq(body):
    out = {}
    if not body:
        return out
    rd = csv.DictReader(io.StringIO(body.decode("utf-8", "replace")))
    for row in rd:
        try:
            out[row["Date"][:10]] = float(row["Close"])
        except (KeyError, ValueError, TypeError):
            pass
    return out


def parse_kraken_ohlc(js, pair):
    try:
        rows = next(v for k, v in js["result"].items() if k != "last")
        return {datetime.fromtimestamp(int(r[0]), timezone.utc).strftime("%Y-%m-%d"): float(r[4]) for r in rows}
    except Exception:
        return {}


# ---------------------------------------------------------------- math
def returns(series, level=False):
    ds = sorted(series)
    out = {}
    for a, b in zip(ds, ds[1:]):
        x0, x1 = series[a], series[b]
        if level:
            out[b] = x1 - x0
        elif x0 > 0 and x1 > 0:
            out[b] = math.log(x1 / x0)
    return out


def pearson(xs, ys):
    n = len(xs)
    if n < 5:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return None
    return max(-1.0, min(1.0, sxy / math.sqrt(sxx * syy)))


def confidence(r, n):
    if r is None or n < 8:
        return 0.0
    t = abs(r) * math.sqrt(max(1, n - 2) / max(1e-9, 1 - r * r))
    return round(min(1.0, t / 4.0), 3)


def aligned(a, b, window=None, lag=0):
    """Pairs (a[d], b[d+lag]) on common trading days; lag>0 = a leads b."""
    da = sorted(a)
    db = sorted(b)
    idx = {d: i for i, d in enumerate(db)}
    xs, ys = [], []
    for d in da:
        i = idx.get(d)
        if i is None:
            continue
        j = i + lag
        if 0 <= j < len(db):
            xs.append(a[d]); ys.append(b[db[j]])
    if window:
        xs, ys = xs[-window:], ys[-window:]
    return xs, ys


def relate(macro_ret, crypto_ret, window=30):
    xs, ys = aligned(macro_ret, crypto_ret, window=window)
    r30 = pearson(xs, ys)
    x90, y90 = aligned(macro_ret, crypto_ret, window=90)
    r90 = pearson(x90, y90)
    best, best_r = 0, r90 or 0.0
    for k in LAGS:
        lx, ly = aligned(macro_ret, crypto_ret, window=90, lag=k)
        r = pearson(lx, ly)
        if r is not None and abs(r) > abs(best_r) + 0.02:
            best, best_r = k, r
    n = len(x90)
    return {"corr30": round(r30, 4) if r30 is not None else None,
            "corr90": round(r90, 4) if r90 is not None else None,
            "best_lag": best, "lag_corr": round(best_r, 4), "n": n,
            # lag search tests 7 offsets: confidence of the best one is discounted
            "confidence": round(confidence(best_r, n) * (1.0 if best == 0 else 0.85), 3)}


def pct_change(series, days):
    ds = sorted(series)
    if len(ds) <= days:
        return None
    a, b = series[ds[-days - 1]], series[ds[-1]]
    return (b / a - 1) * 100 if a else None


def regime(series):
    spx, vix = series.get("SPX") or {}, series.get("VIX") or {}
    usd = series.get("DXY") or series.get("USD_BROAD") or {}
    spx20 = pct_change(spx, 20)
    vix_last = vix[max(vix)] if vix else None
    risk = "neutral"
    if (vix_last is not None and vix_last > 25) or (spx20 is not None and spx20 < -3):
        risk = "off"
    elif spx20 is not None and spx20 > 0 and (vix_last is None or vix_last < 20):
        risk = "on"
    usd20 = pct_change(usd, 20)
    dollar = "neutral" if usd20 is None else ("strong" if usd20 > 1 else "weak" if usd20 < -1 else "neutral")
    curve = None
    if series.get("US10Y") and series.get("US2Y"):
        curve = round(series["US10Y"][max(series["US10Y"])] - series["US2Y"][max(series["US2Y"])], 3)
    return {"risk": risk, "dollar": dollar, "spx_20d_pct": _r(spx20), "vix": _r(vix_last),
            "usd_20d_pct": _r(usd20), "curve_10y_2y": curve}


def _r(x, n=3):
    return None if x is None else round(x, n)


# ---------------------------------------------------------------- fetch
def fetch_all(f: Fetcher, days=200):
    series, sources = {}, {}
    start = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    long_start = (datetime.now(timezone.utc) - timedelta(days=430)).strftime("%Y-%m-%d")
    for sym, sid in FRED.items():
        st0 = long_start if sym in ("M2", "CPI") else start  # monthly series need >12 months for YoY
        s = parse_fred_csv(f.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={st0}", ttl=12 * 3600))
        s = {d: v for d, v in s.items() if d >= st0}
        if s:
            series[sym] = s
        sources["fred_" + sym] = {"ok": bool(s), "items": len(s), "ts": time.time()}
    for sym, ysym in YAHOO.items():
        s = parse_yahoo(f.json(f"https://query1.finance.yahoo.com/v8/finance/chart/{ysym}?range=6mo&interval=1d",
                               ttl=12 * 3600))
        src = "yahoo"
        if not s:
            s = parse_stooq(f.get(f"https://stooq.com/q/d/l/?s={STOOQ[sym]}&i=d", ttl=12 * 3600))
            s = {d: v for d, v in s.items() if d >= start}
            src = "stooq"
        if s:
            series[sym] = s
        sources[f"{src}_{sym}"] = {"ok": bool(s), "items": len(s), "ts": time.time()}
    fx = None
    for base in ("https://api.frankfurter.dev/v1", "https://api.frankfurter.app"):
        fx = f.json(f"{base}/{start}..?from=USD&to={','.join(FX)}", ttl=12 * 3600)
        if isinstance(fx, dict) and fx.get("rates"):
            break
    try:
        for d, rates in fx["rates"].items():
            for cur in FX:
                if cur in rates:
                    series.setdefault("USD" + cur, {})[d[:10]] = float(rates[cur])
    except Exception:
        pass
    sources["frankfurter"] = {"ok": any(k.startswith("USD") and k != "USD_BROAD" for k in series),
                              "items": len(FX), "ts": time.time()}
    crypto = {}
    for sym, pair in CRYPTO.items():
        s = parse_kraken_ohlc(f.json(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=1440",
                                     ttl=6 * 3600), pair)
        if s:
            crypto[sym] = {d: v for d, v in s.items() if d >= start}
        sources["kraken_ohlc_" + sym] = {"ok": bool(s), "items": len(s), "ts": time.time()}
    flows = {"stablecoin_supply_usd": None, "stablecoin_supply_chg_7d_pct": None,
             "stablecoin_supply_chg_30d_pct": None}
    st = f.json("https://stablecoins.llama.fi/stablecoins?includePrices=false", ttl=12 * 3600, max_bytes=1_500_000)
    try:
        cur = wk = mo = 0.0
        for a in st["peggedAssets"]:
            if a.get("pegType") != "peggedUSD":
                continue
            cur += float((a.get("circulating") or {}).get("peggedUSD") or 0)
            wk += float((a.get("circulatingPrevWeek") or {}).get("peggedUSD") or 0)
            mo += float((a.get("circulatingPrevMonth") or {}).get("peggedUSD") or 0)
        if cur > 0:
            flows["stablecoin_supply_usd"] = round(cur)
            flows["stablecoin_supply_chg_7d_pct"] = _r((cur / wk - 1) * 100) if wk else None
            flows["stablecoin_supply_chg_30d_pct"] = _r((cur / mo - 1) * 100) if mo else None
    except Exception:
        pass
    sources["defillama_stablecoins"] = {"ok": flows["stablecoin_supply_usd"] is not None, "items": 1, "ts": time.time()}
    heads = []
    for name, url in FIN_RSS.items():
        got = parse_feed(f.get(url, ttl=3 * 3600), limit=40)
        heads += [i["title"] for i in got]
        sources["rss_" + name] = {"ok": bool(got), "items": len(got), "ts": time.time()}
    return series, crypto, flows, heads, sources


def headline_counts(heads):
    return {k: sum(1 for h in heads if rx.search(h)) for k, rx in HEADLINE_RE.items()}


def analyze(series, crypto, flows, heads):
    assets = {}
    for csym, cser in crypto.items():
        cret = returns(cser)
        for msym, mser in series.items():
            if msym in ("M2", "CPI"):
                continue  # monthly; reported as levels in regime, not daily correlations
            rel = relate(returns(mser, level=msym in LEVEL_SERIES), cret)
            if rel["n"] >= 8:
                assets[f"{msym}~{csym}"] = rel
    reg = regime(series)
    for m in ("M2", "CPI"):
        s = series.get(m) or {}
        reg[m.lower() + "_yoy_pct"] = None
        ds = sorted(s)
        if len(ds) >= 13 and s[ds[-13]]:
            reg[m.lower() + "_yoy_pct"] = _r((s[ds[-1]] / s[ds[-13]] - 1) * 100)
    hc = headline_counts(heads)
    fl = dict(flows)
    fl["etf_headlines"] = hc.pop("etf_flow")
    reg["headlines"] = hc
    return assets, reg, fl


def run(publish=True, fetcher=None):
    f = fetcher or Fetcher(max_requests=int(os.environ.get("KRAKEN_MACRO_MAX_REQ", "40")))
    series, crypto, flows, heads, sources = fetch_all(f)
    assets, reg, fl = analyze(series, crypto, flows, heads)
    top = sorted(assets.items(), key=lambda kv: -kv[1]["confidence"])[:60]
    payload = {"assets": dict(top), "regime": reg, "flows": fl, "validated": False,
               "sources": {k: v["ok"] for k, v in sources.items()}, "requests": f.count}
    mid = None
    if publish:
        from . import bus
        mid = bus.publish("research.macro", "research", payload)
    return {"bus_id": mid, "pairs": len(assets), "regime": {k: reg[k] for k in ("risk", "dollar")},
            "top": [(k, v["corr90"], v["best_lag"], v["confidence"]) for k, v in top[:5]],
            "requests": f.count, "sources_failed": sorted(k for k, v in sources.items() if not v["ok"])}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    os.environ["LIVE_TRADING"] = "false"
    os.environ["EXECUTE_ORDERS"] = "false"
    print(json.dumps(run(publish="--no-publish" not in argv), default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
