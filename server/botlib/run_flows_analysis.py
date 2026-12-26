"""Run a real cross-market flow analysis with whatever data exists.

PAPER ONLY -- reads public data, writes one JSON report. No orders,
no keys, no credentials.

Sources (all free, no signup):
  * Yahoo Finance chart JSON -- daily OHLCV for the MARKET_PROXIES ETFs
  * Kraken on-disk 5m OHLC CSVs (/root/cios/data/ohlc) -> daily BTC/ETH
  * Yahoo FX closes (no volume) for the currency strength index
  * DeFiLlama /protocols snapshot + /v2/historicalChainTvl history
    for the top DEXs (protocol-level TVL flow, 7d window)
  * Frankfurter/ECB for the FX reference check
Plus a reachability probe of the other free endpoints in the run log's
data-source survey (FRED CSV, CoinGecko, Binance public, Coinbase
public, Binance futures, World Bank).

Usage:  python3 run_flows_analysis.py [--out DIR]
Output: JSON report (default /root/cios/botlib/out/
        flows-analysis-2026-11-28.json) + human summary on stdout.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import flows

FX_SYMBOLS = {
    "EURUSD": "EURUSD=X", "USDJPY": "USDJPY=X", "GBPUSD": "GBPUSD=X",
    "USDCHF": "USDCHF=X", "USDCAD": "USDCAD=X", "AUDUSD": "AUDUSD=X",
    "NZDUSD": "NZDUSD=X", "USDCNY": "USDCNY=X",
}
# For correlation_in_currency: price currency is USD; to express USD
# prices in EUR divide by EURUSD; in JPY divide by 1/USDJPY, i.e.
# multiply by USDJPY -- equivalently divide by (1/USDJPY).
SURVEY_URLS = [
    ("FRED CSV (SP500)", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500"),
    ("CoinGecko ping", "https://api.coingecko.com/api/v3/ping"),
    ("Binance public ticker", "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"),
    ("Coinbase public ticker", "https://api.exchange.coinbase.com/products/BTC-USD/ticker"),
    ("Binance futures funding", "https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT"),
    ("World Bank indicator", "https://api.worldbank.org/v2/country/US/indicator/NY.GDP.MKTP.CD?format=json&per_page=1"),
    ("Stooq CSV (expect block)", "https://stooq.com/q/d/l/?s=spy.us&i=d"),
    ("ECB fxref", "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"),
]


def _probe(url, timeout=45):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
        return {"url": url, "status": r.status, "bytes": len(body),
                "ok": r.status == 200, "head": body[:120].decode("utf-8", "replace")}
    except Exception as exc:  # noqa: BLE001
        return {"url": url, "status": None, "bytes": 0, "ok": False,
                "head": repr(exc)[:200]}


def _clean(series):
    return [x if x is not None else 0.0 for x in series]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/root/cios/botlib/out")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    report = {"generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "paper_only": True, "markets": {}, "errors": []}

    # --- 1. Yahoo daily OHLCV for every volume-bearing proxy ----------
    # Keep date-indexed series so markets can be aligned on common dates.
    dated_prices, dated_flows = {}, {}

    def _add(market, dates, closes, vols, highs, lows, vic=False):
        dated_prices[market] = dict(zip(dates, closes))
        f = flows.flow_proxy(closes, vols, highs=highs, lows=lows,
                             volume_is_currency=vic)
        dated_flows[market] = dict(zip(dates, f))

    for market, meta in flows.MARKET_PROXIES.items():
        data = flows.fetch_free_daily(meta["symbol"], range="3mo", interval="1d")
        if "error" in data:
            report["errors"].append(data["error"])
            continue
        closes = _clean(data["close"])
        vols = _clean(data["volume"])
        # Yahoo crypto volume is already in USD, not in coins.
        vic = market in ("crypto_btc", "crypto_eth")
        _add(market, data["dates"], closes, vols,
             _clean(data["high"]), _clean(data["low"]), vic=vic)
        report["markets"][market] = {
            "symbol": meta["symbol"], "region": meta["region"],
            "currency": meta["currency"], "bars": len(closes),
            "last_close": closes[-1], "first_date": data["dates"][0],
            "last_date": data["dates"][-1],
            "volume_is_usd": vic}

    # --- 2. Kraken daily BTC/ETH via the public API (720 days avail.) --
    # The on-disk 5m CSVs span only ~14 days, so they cannot support a
    # 3-month daily analysis; the public API is the primary crypto
    # source and the on-disk files are the fallback.
    for pair, market in (("XXBTZUSD", "crypto_btc_kraken"),
                         ("XETHZUSD", "crypto_eth_kraken")):
        ohlc = flows.fetch_kraken_daily_ohlc(pair)
        if "error" in ohlc:
            report["errors"].append(ohlc["error"] + " -- trying on-disk")
            ohlc = flows.load_kraken_ohlc(pair, interval=5)
            if "error" in ohlc:
                report["errors"].append(ohlc["error"])
                continue
            ohlc = flows.aggregate_to_daily(ohlc)
            import datetime as _dt
            dates = ohlc["dates"]
            _add(market, dates, ohlc["close"], ohlc["volume"],
                 ohlc["high"], ohlc["low"])
        else:
            import datetime as _dt
            dates = [_dt.datetime.fromtimestamp(
                t, _dt.timezone.utc).strftime("%Y-%m-%d")
                for t in ohlc["ts"]]
            _add(market, dates, ohlc["close"], ohlc["volume"],
                 ohlc["high"], ohlc["low"])
        report["markets"][market] = {
            "symbol": pair, "region": "Global", "currency": "USD",
            "bars": len(dates), "last_close": ohlc["close"][-1],
            "first_date": dates[0], "last_date": dates[-1],
            "source": "kraken public API daily OHLC"}

    # --- 3. Align all series on common dates --------------------------
    common = sorted(set.intersection(
        *[set(d) for d in dated_prices.values()])) if dated_prices else []
    # Crypto trades 7 days/week, equities 5: the intersection is the
    # trading-day set (~64 bars over 3mo). Weekends are dropped for all.
    window = len(common)
    prices_a = {m: [dated_prices[m][d] for d in common]
                for m in dated_prices}
    flows_a = {m: [dated_flows[m][d] for d in common]
               for m in dated_flows}
    report["aligned_bars"] = window
    report["aligned_first_date"] = common[0] if common else None
    report["aligned_last_date"] = common[-1] if common else None

    # Kraken BTC/ETH legs duplicate the Yahoo crypto legs (same asset,
    # Kraken-only volume vs global volume). The flow map, correlations
    # and risk score use ONE crypto leg -- the Yahoo global one -- so
    # the same asset is not counted twice; the Kraken legs are reported
    # separately below as a cross-check (same sign = agreement).
    _DUPES = {"crypto_btc_kraken", "crypto_eth_kraken"}
    map_prices = {m: p for m, p in prices_a.items() if m not in _DUPES}
    map_flows = {m: f for m, f in flows_a.items() if m not in _DUPES}
    report["kraken_crosscheck"] = {
        m: {"net_flow": round(sum(flows_a[m]), 2),
            "last_close": prices_a[m][-1]}
        for m in _DUPES if m in flows_a}

    fmap = flows.flow_map(map_flows)
    fmap20 = flows.flow_map(map_flows, window=20)
    corr = flows.cross_market_correlations(map_flows, map_prices, max_lag=5)
    risk = flows.risk_on_off(map_flows)
    # Best GENUINE lead: lag > 0, different asset classes, not the same
    # asset measured twice (Kraken vs Yahoo) -- the headline "which
    # market moves first" finding, if any exists at all.
    _same_asset = {("crypto_btc", "crypto_btc_kraken"),
                   ("crypto_btc_kraken", "crypto_btc"),
                   ("crypto_eth", "crypto_eth_kraken"),
                   ("crypto_eth_kraken", "crypto_eth"),
                   ("equities_us", "equities_nasdaq"),
                   ("equities_nasdaq", "equities_us"),
                   ("bonds_us_long", "bonds_us_mid"),
                   ("bonds_us_mid", "bonds_us_long")}

    def _asset_class(m):
        return flows.MARKET_PROXIES.get(m, {}).get("asset_class", m)

    lagged = [d for d in corr["leads"]
              if d["best_lag"] > 0
              and (d["from_market"], d["to_market"]) not in _same_asset
              and _asset_class(d["from_market"]) != _asset_class(d["to_market"])]
    report["best_lagged_lead"] = lagged[0] if lagged else None
    report["best_lagged_lead_top5"] = [
        {"from": d["from_market"], "to": d["to_market"],
         "best_lag": d["best_lag"], "corr": round(d["corr"], 4)}
        for d in lagged[:5]]
    cross0 = [d for d in corr["leads"]
              if d["best_lag"] == 0
              and (d["from_market"], d["to_market"]) not in _same_asset
              and _asset_class(d["from_market"]) != _asset_class(d["to_market"])]
    report["best_cross_asset_lag0_top5"] = [
        {"from": d["from_market"], "to": d["to_market"],
         "corr": round(d["corr"], 4)} for d in cross0[:5]]
    report["flow_map_full"] = {
        m: {"net_flow": round(d["net_flow"], 2), "share": round(d["share"], 4),
            "rank": d["rank"]}
        for m, d in fmap["markets"].items()}
    report["flow_map_20d"] = {
        m: {"net_flow": round(d["net_flow"], 2), "share": round(d["share"], 4),
            "rank": d["rank"]}
        for m, d in fmap20["markets"].items()}
    report["rotations_top10"] = [
        {"from": r["from_market"], "to": r["to_market"],
         "magnitude": round(r["magnitude"], 2),
         "from_currency": r["from_currency"], "to_currency": r["to_currency"]}
        for r in fmap["rotations"][:10]]
    report["leads_top15"] = [
        {"from": d["from_market"], "to": d["to_market"],
         "best_lag": d["best_lag"], "corr": round(d["corr"], 4),
         "direction": d["direction"]} for d in corr["leads"][:15]]
    report["risk_on_off"] = {k: (round(v, 4) if isinstance(v, float) else v)
                             for k, v in risk.items()}

    # --- 4. Currencies: strength index + pair flows + robustness -----
    fx_prices = {}
    for pair, sym in FX_SYMBOLS.items():
        data = flows.fetch_free_daily(sym, range="3mo", interval="1d")
        if "error" in data:
            report["errors"].append(data["error"])
            continue
        fx_prices[pair] = _clean(data["close"])
    csi = flows.currency_strength_index(fx_prices)
    report["currency_strength"] = {
        "scores": {k: round(v, 6) for k, v in csi["scores"].items()},
        "ranked": csi["ranked"]}
    report["currency_pair_flows"] = {
        p: {"net_move": round(v["net_move"], 4), "direction": v["direction"]}
        for p, v in flows.currency_pair_flows(fx_prices).items()}
    xcc = flows.cross_currency_flow(flows_a, csi)
    report["cross_currency_rotations_top10"] = xcc["rotations"][:10]
    # Robustness: USD vs EUR vs JPY terms for the top lead pairs.
    fx_by_ccy = {}
    if "EURUSD" in fx_prices:
        fx_by_ccy["EUR"] = fx_prices["EURUSD"]
    if "USDJPY" in fx_prices:
        fx_by_ccy["JPY"] = [1.0 / x if x else 0.0 for x in fx_prices["USDJPY"]]
    robust = flows.currency_robustness(flows_a, prices_a, fx_by_ccy,
                                       bases=("USD", "EUR", "JPY"))
    report["currency_robustness_top10"] = [
        {"from": d["from_market"], "to": d["to_market"],
         "corr_by_currency": {k: round(v, 4) for k, v in d["corr_by_currency"].items()},
         "usd_only": d["usd_only"]} for d in robust[:10]]
    report["usd_only_pairs"] = [d for d in report["currency_robustness_top10"]
                                if d["usd_only"]]

    # --- 5. Pools: DeFiLlama snapshot + 7d TVL history for top DEXs --
    pool_data = flows.fetch_free_pool_data()
    report["pools"] = pool_data if "error" in pool_data else {
        "as_of": pool_data.get("as_of"),
        "n_dexes_total": pool_data.get("n_dexes_total"),
        "n_cexs_total": pool_data.get("n_cexs_total"),
        "top_dexes": [{k: d[k] for k in ("dex", "chains", "tvl_usd",
                                         "change_1d_pct", "change_7d_pct")
                       if k in d} for d in pool_data.get("dexes", [])[:15]],
        "top_cexs": [{k: d[k] for k in ("dex", "tvl_usd", "change_1d_pct",
                                        "change_7d_pct") if k in d}
                     for d in pool_data.get("cexs", [])[:10]],
        "chains_top10": dict(list(pool_data.get("chains", {}).items())[:10]),
        "total_dex_tvl_usd": pool_data.get("total_tvl_usd")}
    if "error" in pool_data:
        report["errors"].append(pool_data["error"])
    # 7-day protocol TVL flow for the top DEXs, derived from DeFiLlama's
    # reported 7d % change: tvl_7d_ago = tvl_now / (1 + change_7d/100).
    # (DeFiLlama's /v2/historicalChainTvl and /charts history endpoints
    # both 404 from this server, so two-snapshot TVL history is not
    # available; the derived flow is labelled as such, not as raw
    # snapshots. Per-pool snapshots remain a next step.)
    pool_flows_out = {"note": "protocol-level TVL flow derived from "
                              "DeFiLlama change_7d_pct (history endpoints "
                              "404); per-pool snapshots are the next step"}
    try:
        snaps = []
        for d in (pool_data.get("dexes") or [])[:10]:
            ch7 = d.get("change_7d_pct")
            tvl = d.get("tvl_usd") or 0.0
            if ch7 is None:
                continue
            ago = tvl / (1.0 + ch7 / 100.0) if ch7 != -100.0 else 0.0
            snaps.append({"ts": 0, "pool": d["dex"] + "-all",
                          "dex": d["dex"], "chain": "multi",
                          "token0": d["dex"], "token1": "TVL",
                          "tvl_usd": ago, "volume_usd": 0.0})
            snaps.append({"ts": 1, "pool": d["dex"] + "-all",
                          "dex": d["dex"], "chain": "multi",
                          "token0": d["dex"], "token1": "TVL",
                          "tvl_usd": tvl, "volume_usd": 0.0})
        pf = flows.pool_flow(snaps)
        pool_flows_out["pools_7d"] = [
            {"pool": p["pool"], "tvl_change_usd": round(p["tvl_change_usd"], 2),
             "tvl_change_pct": round(p["tvl_change_pct"], 4)}
            for p in pf["pools"]]
        pool_flows_out["total_tvl_change_usd"] = round(
            pf["total_tvl_change_usd"], 2)
        pool_flows_out["fastest_growing_7d"] = [
            p["pool"] for p in pf["fastest_growing"][:3]]
        pool_flows_out["fastest_shrinking_7d"] = [
            p["pool"] for p in pf["fastest_shrinking"][:3]]
    except Exception as exc:  # noqa: BLE001
        pool_flows_out["error"] = repr(exc)
    report["pool_flows_7d"] = pool_flows_out

    # --- 6. Flow signals for the two traded arms ----------------------
    btc_prices = prices_a.get("crypto_btc_kraken") or prices_a.get("crypto_btc")
    report["flow_signals"] = {
        "crypto_btc_last20": flows.flow_signals(
            flows_a, btc_prices, threshold=0.5,
            asset="crypto_btc_kraken" if "crypto_btc_kraken" in flows_a else "crypto_btc",
            lead_map=[d for d in corr["leads"] if d["to_market"].startswith("crypto")][:5],
            lookback=5)[-20:],
        "equities_us_last20": flows.flow_signals(
            flows_a, prices_a["equities_us"], threshold=0.5,
            asset="equities_us", lookback=5)[-20:],
    }

    # --- 7. Survey reachability probe ---------------------------------
    report["survey_probe"] = [_probe(url) for _, url in SURVEY_URLS]
    report["survey_probe_names"] = [n for n, _ in SURVEY_URLS]
    fx_ref = flows.fetch_free_fx("EUR")
    report["frankfurter"] = fx_ref

    path = os.path.join(args.out, "flows-analysis-2026-11-28.json")
    with open(path, "w") as fh:
        json.dump(report, fh, indent=2)
    print("wrote", path)

    # Human summary
    print("== FLOW MAP (full window, %d bars) ==" % window)
    for m, d in sorted(fmap["markets"].items(), key=lambda kv: kv[1]["rank"]):
        print("  #%d %-16s net=%15.0f share=%+.3f" % (d["rank"], m, d["net_flow"], d["share"]))
    print("== TOP ROTATIONS ==")
    for r in fmap["rotations"][:5]:
        print("  %s (%s) -> %s (%s)  mag=%.0f" % (
            r["from_market"], r["from_currency"], r["to_market"],
            r["to_currency"], r["magnitude"]))
    print("== RISK ==", risk["label"], round(risk["score"], 3))
    print("== BEST GENUINE LAGGED LEAD (lag>0, cross-asset) ==",
          report["best_lagged_lead"])
    print("== BEST CROSS-ASSET LAG-0 ==", report["best_cross_asset_lag0_top5"][:3])
    print("== TOP LEADS ==")
    for d in corr["leads"][:8]:
        print("  %s -> %s lag=%d corr=%+.3f" % (
            d["from_market"], d["to_market"], d["best_lag"], d["corr"]))
    print("== CURRENCY STRENGTH ==", csi["ranked"])
    print("  ", {k: round(v, 5) for k, v in csi["scores"].items()})
    print("== USD-ONLY PAIRS ==", [d for d in report["usd_only_pairs"]])
    if "top_dexes" in report["pools"]:
        print("== TOP DEXS (TVL) ==")
        for d in report["pools"]["top_dexes"][:8]:
            print("  %-15s $%12.0f 1d=%s 7d=%s" % (
                d["dex"], d["tvl_usd"], d.get("change_1d_pct"),
                d.get("change_7d_pct")))
        print("== CHAINS (TVL) ==", list(report["pools"]["chains_top10"].items())[:6])
    print("== ERRORS ==", report["errors"])


if __name__ == "__main__":
    main()
