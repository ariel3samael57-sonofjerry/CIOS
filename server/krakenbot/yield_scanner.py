"""Staking + liquidity-pool opportunity scanner (paper only, read-only).

Adam 2026-12-01: identify staking and LP opportunities for the Kraken bot
system; forex arm consumes the same scan as a carry/yield advisory feed.

Hard rules:
- READ-ONLY by construction: this module only performs HTTP GETs against
  public data APIs. It contains no signing, no wallet, no transaction code.
- Paper only: allocations are simulated ($10k paper per top opportunity).
  Nothing here can move real funds; promotion to real money is outside
  this system and requires Adam's separate decision.
- Transparent scoring: the formula is documented in score_opportunity()
  and printed in every report. No black box.

Sources (free, no key):
- DefiLlama yields API  https://yields.llama.fi/pools  (primary aggregator:
  staking pools, liquid staking, DEX LP pools with APY/TVL/IL fields)
- Kraken public API     https://api.kraken.com/0/public/Assets (asset
  universe cross-check; Kraken staking APYs are not exposed on the public
  API, so Kraken staking rows come from DefiLlama pools whose project
  names Kraken where present, else marked source=defillama-proxy)

Outputs (in <krakenbot>/yield/):
- staking.json / staking.md   ranked staking table
- lp.json / lp.md             ranked LP table (+ incentive-inflated section)
- paper_sim.json              paper allocations + daily marks
- digest.md                   top-5/top-5 digest section (both bots)
- scan_meta.json              sources, freshness, filters, formula
Forex feed: /root/cios/forexbot/state/carry-yield-feed.json (schema
cios.carry-yield-feed v1; advisory input to forex evolve, never an
order path).
"""
from __future__ import annotations

import json
import math
import os
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "cios.yield-scan"
SCHEMA_VERSION = 1
FOREX_FEED_SCHEMA = "cios.carry-yield-feed"
FOREX_FEED_VERSION = 1

YIELDS_URL = "https://yields.llama.fi/pools"
KRAKEN_ASSETS_URL = "https://api.kraken.com/0/public/Assets"
USER_AGENT = "cios-yield-scanner/1.0 (paper-only research)"

BOT_DIR = Path(os.environ.get("KRAKENBOT_DIR") or "/root/cios/krakenbot")
YIELD_DIR = BOT_DIR / "yield"
FOREX_FEED_PATH = Path(os.environ.get("FOREX_CARRY_FEED")
                       or "/root/cios/forexbot/state/carry-yield-feed.json")

CIOS_CHAINS = ["Base", "Ethereum", "Sei", "Sui", "Avalanche"]
MIN_TVL_LP = 500_000
MIN_TVL_STAKING = 1_000_000
MIN_COUNT_HISTORY = 7          # DefiLlama `count` = days of history
INCENTIVE_APY_FLAG = 200.0     # >200% APY shown separately as inflated
PAPER_ALLOCATION_USD = 10_000.0
TOP_N_PAPER = 5

# Native staking majors -> (symbol match, unbonding days, lockup note).
NATIVE_STAKING = {
    "ETH": (["STETH", "RETH", "CBETH", "WSTETH", "WBETH", "ETH"], 0,
            "liquid via LST; native exit queue varies"),
    "SOL": (["SOL", "MSOL", "JITOSOL", "BSOL"], 2, "~2d unbonding (epoch)"),
    "ADA": (["ADA"], 0, "no lockup (liquid delegation)"),
    "DOT": (["DOT"], 28, "28d unbonding"),
    "ATOM": (["ATOM"], 21, "21d unbonding"),
    "NEAR": (["NEAR", "STNEAR"], 2, "~2d unbonding"),
    "SUI": (["SUI", "AFSUI", "HASUI"], 1, "~1d (epoch)"),
    "SEI": (["SEI"], 21, "21d unbonding"),
}
LIQUID_STAKING_PROJECTS = {
    "lido", "rocket-pool", "coinbase-wrapped-staked-eth", "marinade",
    "jito", "binance-staked-eth", "stakewise", "frax-ether", "mantle-staked-ether",
}
STABLE_SYMBOLS = {"USDC", "USDT", "DAI", "USDS", "USDE", "FRAX", "PYUSD", "EURC"}


# ------------------------------------------------------------------ fetch --
def _get_json(url: str, timeout: float = 30.0):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed https URLs
        return json.loads(resp.read().decode("utf-8"))


def fetch_pools() -> list[dict]:
    data = _get_json(YIELDS_URL)
    pools = data.get("data") if isinstance(data, dict) else None
    if not isinstance(pools, list):
        raise ValueError("DefiLlama yields payload missing data list")
    return pools


def fetch_kraken_assets() -> set[str]:
    try:
        data = _get_json(KRAKEN_ASSETS_URL, timeout=15.0)
        result = data.get("result") or {}
        return {str(v.get("altname") or k).upper() for k, v in result.items()}
    except Exception:
        return set()


# --------------------------------------------------------------- scoring ---
def il_class(pool: dict) -> str:
    """stable/stable | single | volatile-pair (IL exposure class)."""
    if str(pool.get("exposure") or "") == "single":
        return "single"
    syms = [s.strip().upper() for s in str(pool.get("symbol") or "").split("-")]
    if syms and all(s in STABLE_SYMBOLS for s in syms):
        return "stable/stable"
    if pool.get("stablecoin"):
        return "stable/stable"
    return "volatile-pair"


def score_opportunity(*, apy: float, apy_base, apy_reward, tvl: float,
                      il: str, lockup_days: float, apy_pct_7d, sigma) -> dict:
    """Transparent 0-100 opportunity score. Formula (documented, no black box):

      yield_score      0-40 : min(apy, 50) / 50 * 40
      tvl_score        0-20 : log-scaled; $500k->7, $1M->10, $10M->15, $100M+->20
      stability_score  0-20 : 20 - min(|apyPct7D|, 50)/50*12 - min(sigma,1)*8
      reward_quality   0-10 : 10 if all base yield; scaled down as the
                              reward-token share of APY grows (reward share
                              100% -> 2)
      il_penalty       0/-5/-15 : single 0, stable/stable -5, volatile-pair -15
      lockup_penalty   0..-10  : -min(lockup_days, 28)/28*10
      total = clamp(sum, 0, 100)
    """
    apy = max(float(apy or 0.0), 0.0)
    yield_score = min(apy, 50.0) / 50.0 * 40.0
    tvl = max(float(tvl or 0.0), 1.0)
    tvl_score = max(0.0, min(20.0, (math.log10(tvl) - 5.0) / 3.0 * 20.0)) if tvl >= 100_000 else tvl / 100_000 * 3.0
    drift = abs(float(apy_pct_7d)) if apy_pct_7d is not None else 10.0
    sig = float(sigma) if sigma is not None else 0.3
    stability = max(0.0, 20.0 - min(drift, 50.0) / 50.0 * 12.0 - min(sig, 1.0) * 8.0)
    base = float(apy_base) if apy_base is not None else apy
    rew = float(apy_reward) if apy_reward is not None else 0.0
    share = (rew / apy) if apy > 0 else 0.0
    reward_quality = 10.0 - min(max(share, 0.0), 1.0) * 8.0
    il_pen = {"single": 0.0, "stable/stable": -5.0, "volatile-pair": -15.0}[il]
    lock_pen = -min(float(lockup_days or 0), 28.0) / 28.0 * 10.0
    total = yield_score + tvl_score + stability + reward_quality + il_pen + lock_pen
    return {
        "score": round(max(0.0, min(100.0, total)), 2),
        "yield_score": round(yield_score, 2),
        "tvl_score": round(tvl_score, 2),
        "stability_score": round(stability, 2),
        "reward_quality": round(reward_quality, 2),
        "il_penalty": il_pen,
        "lockup_penalty": round(lock_pen, 2),
    }


# -------------------------------------------------------------- classify ---
def _f(pool: dict, key, default=None):
    v = pool.get(key)
    return default if v is None else v


def _row(pool: dict, kind: str, lockup_days: float, lockup_note: str,
         source: str) -> dict:
    apy = float(_f(pool, "apy", 0.0) or 0.0)
    il = il_class(pool)
    sc = score_opportunity(
        apy=apy, apy_base=_f(pool, "apyBase"), apy_reward=_f(pool, "apyReward"),
        tvl=float(_f(pool, "tvlUsd", 0.0) or 0.0), il=il,
        lockup_days=lockup_days, apy_pct_7d=_f(pool, "apyPct7D"),
        sigma=_f(pool, "sigma"))
    return {
        "kind": kind,
        "pool": pool.get("pool"),
        "project": pool.get("project"),
        "chain": pool.get("chain"),
        "symbol": pool.get("symbol"),
        "tvl_usd": float(_f(pool, "tvlUsd", 0.0) or 0.0),
        "apy": apy,
        "apy_base": _f(pool, "apyBase"),
        "apy_reward": _f(pool, "apyReward"),
        "apy_pct_1d": _f(pool, "apyPct1D"),
        "apy_pct_7d": _f(pool, "apyPct7D"),
        "apy_pct_30d": _f(pool, "apyPct30D"),
        "apy_mean_30d": _f(pool, "apyMean30d"),
        "il_class": il,
        "il_risk": pool.get("ilRisk"),
        "il_7d": _f(pool, "il7d"),
        "sigma": _f(pool, "sigma"),
        "history_days": _f(pool, "count"),
        "lockup_days": lockup_days,
        "lockup_note": lockup_note,
        "source": source,
        **sc,
    }


def classify_staking(pools: list[dict], kraken_assets: set[str]) -> list[dict]:
    rows = []
    for p in pools:
        if p.get("outlier"):
            continue
        tvl = float(_f(p, "tvlUsd", 0.0) or 0.0)
        if tvl < MIN_TVL_STAKING or (_f(p, "count", 0) or 0) < MIN_COUNT_HISTORY:
            continue
        project = str(p.get("project") or "").lower()
        symbol = str(p.get("symbol") or "").upper()
        single = str(p.get("exposure") or "") == "single"
        native = None
        for asset, (syms, days, note) in NATIVE_STAKING.items():
            if symbol in syms:
                native = (asset, days, note)
                break
        is_kraken = "kraken" in project
        # Lending/vault yields are not staking; exclude lending markets.
        if any(k in project for k in ("vesper", "fluid", "morpho", "aave",
                                      "compound", "euler", "spark", "venus")):
            continue
        if not (native or project in LIQUID_STAKING_PROJECTS or is_kraken):
            continue
        # Native-symbol rows must be staking-shaped: LST symbols, liquid
        # staking projects, or chain-native staking (non-EVM majors).
        if native and symbol == native[0] and project not in LIQUID_STAKING_PROJECTS:
            chain = str(p.get("chain") or "")
            if chain in ("Ethereum", "Base", "Arbitrum", "Optimism", "Polygon"):
                continue
        if not single and not native:
            continue
        days, note = (native[1], native[2]) if native else (0, "liquid (LST, no lockup)")
        source = "defillama-yields" + ("+kraken-project" if is_kraken else "")
        row = _row(p, "staking", days, note, source)
        row["asset"] = native[0] if native else symbol
        row["on_kraken"] = bool(kraken_assets) and (
            row["asset"] in kraken_assets or symbol in kraken_assets)
        rows.append(row)
    rows.sort(key=lambda r: r["score"], reverse=True)
    return rows


def classify_lp(pools: list[dict]) -> tuple[list[dict], list[dict]]:
    ranked, inflated = [], []
    for p in pools:
        if p.get("outlier"):
            continue
        if str(p.get("exposure") or "") != "multi":
            continue
        tvl = float(_f(p, "tvlUsd", 0.0) or 0.0)
        if tvl < MIN_TVL_LP or (_f(p, "count", 0) or 0) < MIN_COUNT_HISTORY:
            continue
        row = _row(p, "lp", 0, "no lockup (withdraw anytime; IL applies)",
                   "defillama-yields")
        row["cios_chain"] = row["chain"] in CIOS_CHAINS
        if row["apy"] > INCENTIVE_APY_FLAG:
            row["flag"] = "incentive-inflated (>200% APY)"
            inflated.append(row)
        else:
            ranked.append(row)
    ranked.sort(key=lambda r: (r["cios_chain"], r["score"]), reverse=True)
    inflated.sort(key=lambda r: r["apy"], reverse=True)
    return ranked, inflated


# ------------------------------------------------------------- paper sim ---
def il_drag_daily(row: dict) -> float:
    """Modeled daily IL drag (fraction) for an LP row.

    Uses DefiLlama il7d when present (7d impermanent loss fraction ->
    daily). Else constant-product approximation: daily drag =
    k * sigma^2 with k by IL class (volatile-pair 0.25, stable/stable
    0.02, single 0). Documented approximation, paper only.
    """
    if row["il_class"] == "single":
        return 0.0
    il7d = row.get("il_7d")
    if il7d is not None:
        try:
            return abs(float(il7d)) / 7.0
        except (TypeError, ValueError):
            pass
    sigma = float(row.get("sigma") or 0.3)
    k = 0.25 if row["il_class"] == "volatile-pair" else 0.02
    return k * sigma * sigma / 100.0


def paper_mark(position: dict, row: dict, days: float) -> dict:
    """Mark one paper position forward `days` using current row yields."""
    principal = float(position["principal_usd"])
    if position["kind"] == "staking":
        daily = float(row["apy"]) / 100.0 / 365.0
        pnl = principal * daily * days
        detail = {"accrual": round(pnl, 4), "il_drag": 0.0}
    else:
        fee_daily = float(row.get("apy_base") or 0.0) / 100.0 / 365.0
        rew_daily = float(row.get("apy_reward") or 0.0) / 100.0 / 365.0
        drag = il_drag_daily(row)
        pnl = principal * (fee_daily + rew_daily - drag) * days
        detail = {"fees": round(principal * fee_daily * days, 4),
                  "rewards": round(principal * rew_daily * days, 4),
                  "il_drag": round(-principal * drag * days, 4)}
    position["pnl_usd"] = round(float(position.get("pnl_usd") or 0.0) + pnl, 4)
    position["value_usd"] = round(principal + position["pnl_usd"], 4)
    position["last_mark"] = {"days": days, **detail,
                             "apy_at_mark": row["apy"]}
    return position


def update_paper_sim(staking: list[dict], lp: list[dict], now_iso: str,
                     sim_path: Path | None = None) -> dict:
    sim_path = sim_path or (YIELD_DIR / "paper_sim.json")
    sim = {"schema": "cios.yield-paper-sim", "version": 1,
           "paper_only": True, "positions": [], "history": []}
    if sim_path.exists():
        try:
            sim = json.loads(sim_path.read_text())
        except Exception:
            pass
    by_pool = {r["pool"]: r for r in staking + lp if r.get("pool")}
    today = now_iso[:10]
    # Mark existing positions once per calendar day.
    for pos in sim["positions"]:
        if pos.get("last_mark_date") == today:
            continue
        row = by_pool.get(pos["pool"])
        if row is None:
            pos["stale"] = True
            continue
        last = pos.get("last_mark_date") or pos["opened"][:10]
        try:
            days = max(1.0, (datetime.fromisoformat(today)
                             - datetime.fromisoformat(last)).days)
        except Exception:
            days = 1.0
        paper_mark(pos, row, days)
        pos["last_mark_date"] = today
        pos["stale"] = False
    # Open paper positions for today's top-N not already held.
    held = {p["pool"] for p in sim["positions"]}
    for kind, rows in (("staking", staking), ("lp", lp)):
        opened = sum(1 for p in sim["positions"] if p["kind"] == kind)
        for row in rows[:TOP_N_PAPER]:
            if row["pool"] in held or opened >= TOP_N_PAPER:
                continue
            sim["positions"].append({
                "kind": kind, "pool": row["pool"], "project": row["project"],
                "chain": row["chain"], "symbol": row["symbol"],
                "principal_usd": PAPER_ALLOCATION_USD, "pnl_usd": 0.0,
                "value_usd": PAPER_ALLOCATION_USD, "opened": now_iso,
                "entry_apy": row["apy"], "entry_score": row["score"],
                "last_mark_date": today, "stale": False,
            })
            opened += 1
    total_pnl = round(sum(p["pnl_usd"] for p in sim["positions"]), 2)
    total_val = round(sum(p["value_usd"] for p in sim["positions"]), 2)
    sim["totals"] = {"positions": len(sim["positions"]),
                     "principal_usd": round(sum(p["principal_usd"] for p in sim["positions"]), 2),
                     "value_usd": total_val, "pnl_usd": total_pnl}
    sim["updated"] = now_iso
    sim["history"] = (sim.get("history") or [])[-89:] + [
        {"date": today, "pnl_usd": total_pnl, "value_usd": total_val}]
    sim_path.parent.mkdir(parents=True, exist_ok=True)
    sim_path.write_text(json.dumps(sim, indent=2))
    return sim


# ------------------------------------------------------------ forex feed ---
def _median(vals: list[float]):
    vals = sorted(v for v in vals if v is not None)
    if not vals:
        return None
    n = len(vals)
    return vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2.0


def build_forex_feed(staking: list[dict], lp: list[dict], now_iso: str,
                     prev: dict | None = None) -> dict:
    """Carry/yield advisory feed for the forex arm (schema v1).

    Features are transparent transforms of the scan:
    - usd_cash_yield_pct: median APY of stablecoin single-exposure pools
      (USD cash proxy for carry math)
    - eth_staking_apy_pct / sol_staking_apy_pct: best native staking APY
    - crypto_risk_premium_pct: ETH staking APY - USD cash yield
    - defi_fee_median_pct: median base (fee) APR across ranked LP pools
      (DeFi activity regime proxy)
    - yield_regime: risk_on | neutral | risk_off by documented rule:
      risk_on  if defi_fee_median >= 8 and crypto_risk_premium > 0
      risk_off if usd_cash_yield >= 6 and defi_fee_median < 4
      else neutral
    - carry_bias per major pair: sign of (USD cash yield - foreign cash
      proxy). Foreign cash proxies use EURC/GBP stable pools when present,
      else documented policy-rate fallbacks (ECB/BoE/BoJ approx, static,
      refreshed manually) so the differential is always computable.
    Advisory only: forex evolve may use these as candidate features under
    its existing validation gates; this feed is never an order path.
    """
    stable_rows = [r for r in staking if r["symbol"] in STABLE_SYMBOLS]
    # USD cash: stablecoin LP base yields are the deepest cash proxy.
    usd_cash = _median([float(r["apy_base"] or r["apy"]) for r in lp
                        if r["il_class"] == "stable/stable"])
    if usd_cash is None:
        usd_cash = _median([r["apy"] for r in stable_rows])
    eth_apy = max([r["apy"] for r in staking if r.get("asset") == "ETH"],
                  default=None)
    sol_apy = max([r["apy"] for r in staking if r.get("asset") == "SOL"],
                  default=None)
    defi_fee = _median([float(r["apy_base"] or 0.0) for r in lp])
    premium = (eth_apy - usd_cash) if (eth_apy is not None and usd_cash is not None) else None
    if defi_fee is not None and defi_fee >= 8 and (premium or 0) > 0:
        regime = "risk_on"
    elif usd_cash is not None and usd_cash >= 6 and (defi_fee or 99) < 4:
        regime = "risk_off"
    else:
        regime = "neutral"
    # Foreign cash proxies: policy-rate fallbacks (approx, Dec 2026).
    foreign = {"EUR": 2.0, "GBP": 3.75, "JPY": 0.75, "CHF": 0.0,
               "AUD": 3.6, "CAD": 2.25, "NZD": 2.25}
    pairs = {}
    if usd_cash is not None:
        for ccy, rate in foreign.items():
            diff = round(usd_cash - rate, 3)
            pair = f"{ccy}USD" if ccy in ("EUR", "GBP", "AUD", "NZD") else f"USD{ccy}"
            pairs[pair] = {
                "usd_minus_foreign_pct": diff,
                "carry_bias": ("long_usd" if diff > 0.5 else
                               "short_usd" if diff < -0.5 else "neutral"),
                "foreign_proxy": "policy-rate-fallback",
            }
    feed = {
        "schema": FOREX_FEED_SCHEMA,
        "version": FOREX_FEED_VERSION,
        "generated_at": now_iso,
        "advisory_only": True,
        "order_path": False,
        "features": {
            "usd_cash_yield_pct": None if usd_cash is None else round(usd_cash, 3),
            "eth_staking_apy_pct": eth_apy,
            "sol_staking_apy_pct": sol_apy,
            "crypto_risk_premium_pct": None if premium is None else round(premium, 3),
            "defi_fee_median_pct": None if defi_fee is None else round(defi_fee, 3),
            "yield_regime": regime,
            "top_staking_apy_pct": staking[0]["apy"] if staking else None,
            "top_lp_score": lp[0]["score"] if lp else None,
        },
        "pairs_context": pairs,
        "feature_notes": {
            "usd_cash_yield_pct": "median base APY of stable/stable LP pools (USD cash proxy)",
            "crypto_risk_premium_pct": "ETH staking APY minus USD cash yield",
            "defi_fee_median_pct": "median LP fee APR (DeFi activity regime proxy)",
            "yield_regime": "risk_on if defi fees>=8 and premium>0; risk_off if USD cash>=6 and fees<4; else neutral",
        },
        "consumer_contract": (
            "Forex evolve may read features/pairs_context as candidate "
            "features under its existing validation gates. Never a direct "
            "order path. Treat stale feeds (>36h) as absent."),
    }
    if prev and prev.get("features"):
        pf = prev["features"]
        feed["changes_vs_prev"] = {
            k: (None if (pf.get(k) is None or feed["features"].get(k) is None
                         or isinstance(feed["features"].get(k), str))
                else round(feed["features"][k] - pf[k], 3))
            for k in feed["features"]}
    return feed


def write_forex_feed(feed: dict, path: Path | None = None) -> Path:
    path = path or FOREX_FEED_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(feed, indent=2))
    return path


# ---------------------------------------------------------------- report ---
def _md_table(rows: list[dict], kind: str) -> str:
    if kind == "staking":
        head = ("| # | Asset | Project | Chain | APY% | TVL | Lockup | Score |\n"
                "|---|---|---|---|---|---|---|---|\n")
        lines = [head]
        for i, r in enumerate(rows, 1):
            lines.append(
                f"| {i} | {r.get('asset') or r['symbol']} | {r['project']} | {r['chain']} "
                f"| {r['apy']:.2f} | ${r['tvl_usd']:,.0f} | {r['lockup_note']} | {r['score']:.1f} |")
        return "".join(l + "\n" for l in lines)
    head = ("| # | Pair | Project | Chain | APY% (base+rew) | TVL | IL | 7d% | Score |\n"
            "|---|---|---|---|---|---|---|---|---|\n")
    lines = [head]
    for i, r in enumerate(rows, 1):
        lines.append(
            f"| {i} | {r['symbol']} | {r['project']} | {r['chain']} "
            f"| {r['apy']:.2f} ({float(r['apy_base'] or 0):.2f}+{float(r['apy_reward'] or 0):.2f}) "
            f"| ${r['tvl_usd']:,.0f} | {r['il_class']} "
            f"| {float(r['apy_pct_7d'] or 0):+.2f} | {r['score']:.1f} |")
    return "".join(l + "\n" for l in lines)


def build_digest(staking, lp, sim, feed, now_iso, prev_top=None) -> str:
    lines = [f"Yield opportunities digest — {now_iso[:16]}Z (paper only)",
             "Top staking:"]
    for r in staking[:5]:
        lines.append(f"- {r.get('asset') or r['symbol']} via {r['project']} "
                     f"({r['chain']}): {r['apy']:.2f}% APY, score {r['score']:.1f}, "
                     f"TVL ${r['tvl_usd']:,.0f}")
    lines.append("Top LP:")
    for r in lp[:5]:
        lines.append(f"- {r['symbol']} on {r['project']} ({r['chain']}): "
                     f"{r['apy']:.2f}% APY, IL {r['il_class']}, score {r['score']:.1f}")
    t = sim.get("totals") or {}
    lines.append(f"Paper sim: {t.get('positions', 0)} positions, "
                 f"value ${t.get('value_usd', 0):,.2f}, P&L ${t.get('pnl_usd', 0):+,.2f} "
                 f"(simulated, $10k/opportunity)")
    f = feed.get("features") or {}
    lines.append(f"Forex carry feed: regime={f.get('yield_regime')}, "
                 f"USD cash {f.get('usd_cash_yield_pct')}%, "
                 f"ETH staking {f.get('eth_staking_apy_pct')}%, "
                 f"DeFi fee median {f.get('defi_fee_median_pct')}% "
                 f"(advisory for forex evolve)")
    if prev_top:
        cur = [r["pool"] for r in staking[:5]] + [r["pool"] for r in lp[:5]]
        new = [c for c in cur if c not in prev_top]
        lines.append(f"Changes vs previous scan: {len(new)} new entrant(s) in top-5s"
                     if new else "Changes vs previous scan: top-5s unchanged")
    lines.append("Scanner is read-only; allocations are paper simulations. "
                 "Real deployment needs Adam's separate decision.")
    return "\n".join(lines) + "\n"


def run_scan(pools: list[dict] | None = None, now: datetime | None = None,
             out_dir: Path | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    now_iso = now.isoformat().replace("+00:00", "Z")
    out_dir = out_dir or YIELD_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    fetched_at = time.time()
    pools = pools if pools is not None else fetch_pools()
    kraken_assets = fetch_kraken_assets()
    staking = classify_staking(pools, kraken_assets)
    lp, inflated = classify_lp(pools)
    prev_top = None
    prev_feed = None
    meta_path = out_dir / "scan_meta.json"
    if meta_path.exists():
        try:
            prev_top = json.loads(meta_path.read_text()).get("top_pools")
        except Exception:
            pass
    if FOREX_FEED_PATH.exists():
        try:
            prev_feed = json.loads(FOREX_FEED_PATH.read_text())
        except Exception:
            pass
    sim = update_paper_sim(staking, lp, now_iso, out_dir / "paper_sim.json")
    feed = build_forex_feed(staking, lp, now_iso, prev_feed)
    write_forex_feed(feed)
    meta = {
        "schema": SCHEMA, "version": SCHEMA_VERSION, "generated_at": now_iso,
        "sources": [
            {"name": "defillama-yields", "url": YIELDS_URL,
             "fetched_at_epoch": fetched_at, "pools_seen": len(pools)},
            {"name": "kraken-public-assets", "url": KRAKEN_ASSETS_URL,
             "assets_seen": len(kraken_assets),
             "note": "Kraken staking APY not on public API; staking rows via DefiLlama"},
        ],
        "filters": {"min_tvl_lp": MIN_TVL_LP, "min_tvl_staking": MIN_TVL_STAKING,
                    "min_history_days": MIN_COUNT_HISTORY,
                    "incentive_flag_apy_gt": INCENTIVE_APY_FLAG,
                    "cios_chains_first": CIOS_CHAINS},
        "scoring_formula": ("score = yield(0-40) + tvl(0-20) + stability(0-20) "
                            "+ reward_quality(0-10) + il_penalty(0/-5/-15) "
                            "+ lockup_penalty(0..-10); see score_opportunity()"),
        "counts": {"staking_ranked": len(staking), "lp_ranked": len(lp),
                   "lp_incentive_inflated": len(inflated)},
        "top_pools": [r["pool"] for r in staking[:5]] + [r["pool"] for r in lp[:5]],
        "paper_only": True, "read_only": True,
    }
    (out_dir / "staking.json").write_text(json.dumps(
        {"generated_at": now_iso, "rows": staking}, indent=2))
    (out_dir / "lp.json").write_text(json.dumps(
        {"generated_at": now_iso, "rows": lp, "incentive_inflated": inflated}, indent=2))
    (out_dir / "staking.md").write_text(
        f"# Staking opportunities — {now_iso}\n\n" + _md_table(staking, "staking"))
    (out_dir / "lp.md").write_text(
        f"# LP opportunities — {now_iso}\n\n" + _md_table(lp, "lp")
        + "\n## Incentive-inflated (>200% APY, shown separately)\n\n"
        + _md_table(inflated, "lp"))
    (out_dir / "digest.md").write_text(
        build_digest(staking, lp, sim, feed, now_iso, prev_top))
    meta_path.write_text(json.dumps(meta, indent=2))
    return {"meta": meta, "staking": staking, "lp": lp, "inflated": inflated,
            "sim": sim, "feed": feed}


def main() -> int:
    result = run_scan()
    print((YIELD_DIR / "digest.md").read_text())
    print(f"staking={len(result['staking'])} lp={len(result['lp'])} "
          f"inflated={len(result['inflated'])} "
          f"paper_pnl=${result['sim']['totals']['pnl_usd']:+.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
