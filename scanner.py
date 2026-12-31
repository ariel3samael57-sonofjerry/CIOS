#!/usr/bin/env python3
"""
LP Scanner with token-quality gates.
Paper-only: no private keys, no transactions, no live-trading code path.
"""
from __future__ import annotations
import json
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

STATE_DIR = Path("/root/cios/state/uniswap-lp")
REPORT_DIR = Path("/root/cios/out")
DENYLIST_PATH = STATE_DIR / "memecoin_denylist.json"

# Gate thresholds (paper-only defaults)
MIN_POOL_AGE_DAYS = 7
MIN_TOKEN_AGE_DAYS = 30
MIN_MARKET_CAP_USD = 50_000
MAX_APR_APY_DIVERGENCE_PCT = 50  # APR vs apyMean30d divergence cap
MAX_VOL_TVL_RATIO = 10  # vol/TVL sanity cap


@dataclass
class PoolMetrics:
    address: str
    token0: str
    token1: str
    fee: int
    tvl_usd: float
    volume_usd_24h: float
    apr: float
    apy_mean_30d: float
    pool_age_days: int
    token0_age_days: int
    token1_age_days: int
    token0_market_cap: float
    token1_market_cap: float
    is_outlier: bool = False
    investable: bool = False
    flagged_reason: str = ""


def load_denylist() -> set[str]:
    if DENYLIST_PATH.exists():
        try:
            with open(DENYLIST_PATH) as f:
                data = json.load(f)
                return set(data.get("addresses", []))
        except Exception:
            pass
    return set()


def save_denylist(addresses: set[str]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with open(DENYLIST_PATH, "w") as f:
        json.dump({"addresses": sorted(addresses), "updated": int(time.time())}, f)


def check_gates(pool: PoolMetrics, denylist: set[str]) -> tuple[bool, str]:
    """Return (passes, reason). Empty reason means passes."""
    # Denylist check
    if pool.address.lower() in {a.lower() for a in denylist}:
        return False, "denylisted"
    if pool.token0.lower() in {a.lower() for a in denylist}:
        return False, "token0 denylisted"
    if pool.token1.lower() in {a.lower() for a in denylist}:
        return False, "token1 denylisted"

    # Age gates
    if pool.pool_age_days < MIN_POOL_AGE_DAYS:
        return False, f"pool age {pool.pool_age_days}d < {MIN_POOL_AGE_DAYS}d"
    if pool.token0_age_days < MIN_TOKEN_AGE_DAYS:
        return False, f"token0 age {pool.token0_age_days}d < {MIN_TOKEN_AGE_DAYS}d"
    if pool.token1_age_days < MIN_TOKEN_AGE_DAYS:
        return False, f"token1 age {pool.token1_age_days}d < {MIN_TOKEN_AGE_DAYS}d"

    # Market cap floor
    if pool.token0_market_cap < MIN_MARKET_CAP_USD:
        return False, f"token0 market cap ${pool.token0_market_cap:,.0f} < ${MIN_MARKET_CAP_USD:,.0f}"
    if pool.token1_market_cap < MIN_MARKET_CAP_USD:
        return False, f"token1 market cap ${pool.token1_market_cap:,.0f} < ${MIN_MARKET_CAP_USD:,.0f}"

    # APR vs apyMean30d divergence
    if pool.apy_mean_30d > 0:
        divergence = abs(pool.apr - pool.apy_mean_30d) / pool.apy_mean_30d * 100
        if divergence > MAX_APR_APY_DIVERGENCE_PCT:
            return False, f"APR/APY divergence {divergence:.1f}% > {MAX_APR_APY_DIVERGENCE_PCT}%"

    # vol/TVL sanity
    if pool.tvl_usd > 0:
        vol_tvl = pool.volume_usd_24h / pool.tvl_usd
        if vol_tvl > MAX_VOL_TVL_RATIO:
            return False, f"vol/TVL {vol_tvl:.1f}x > {MAX_VOL_TVL_RATIO}x"

    return True, ""


def scan_pools(pools: list[dict[str, Any]]) -> dict[str, list[dict]]:
    """Scan pools, apply gates, return categorized results."""
    denylist = load_denylist()
    investable = []
    flagged = []

    for raw in pools:
        pool = PoolMetrics(
            address=raw["address"],
            token0=raw["token0"],
            token1=raw["token1"],
            fee=raw["fee"],
            tvl_usd=raw["tvl_usd"],
            volume_usd_24h=raw["volume_usd_24h"],
            apr=raw["apr"],
            apy_mean_30d=raw.get("apy_mean_30d", raw["apr"]),
            pool_age_days=raw["pool_age_days"],
            token0_age_days=raw["token0_age_days"],
            token1_age_days=raw["token1_age_days"],
            token0_market_cap=raw["token0_market_cap"],
            token1_market_cap=raw["token1_market_cap"],
            is_outlier=raw.get("is_outlier", False),
        )

        passes, reason = check_gates(pool, denylist)
        pool.investable = passes and not pool.is_outlier
        pool.flagged_reason = reason if not passes else ("outlier" if pool.is_outlier else "")

        result = asdict(pool)
        if pool.investable:
            investable.append(result)
        else:
            flagged.append(result)

    # Sort investable by APR descending
    investable.sort(key=lambda x: x["apr"], reverse=True)

    return {"investable": investable, "flagged": flagged}


def write_report(results: dict[str, list[dict]], suffix: str = "") -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d-%H%M%S")
    path = REPORT_DIR / f"uniswap-lp{suffix}-{ts}.md"
    with open(path, "w") as f:
        f.write(f"# LP Scanner Report {ts}\n\n")
        f.write(f"## Investable ({len(results['investable'])})\n\n")
        for p in results["investable"]:
            f.write(f"- {p['address']} {p['token0']}/{p['token1']} fee={p['fee']} "
                    f"APR={p['apr']:.2f}% TVL=${p['tvl_usd']:,.0f}\n")
        f.write(f"\n## Flagged ({len(results['flagged'])})\n\n")
        for p in results["flagged"]:
            reason = p["flagged_reason"] or "outlier"
            f.write(f"- {p['address']} {p['token0']}/{p['token1']} fee={p['fee']} "
                    f"APR={p['apr']:.2f}% TVL=${p['tvl_usd']:,.0f} REASON={reason}\n")
    return path


if __name__ == "__main__":
    # Self-test with fixtures
    eth_pod = {
        "address": "0xETH_POD_POOL",
        "token0": "0xETH",
        "token1": "0xPOD",
        "fee": 3000,
        "tvl_usd": 100_000,
        "volume_usd_24h": 500_000,
        "apr": 500.0,
        "apy_mean_30d": 50.0,
        "pool_age_days": 3,
        "token0_age_days": 365,
        "token1_age_days": 5,
        "token0_market_cap": 200_000_000_000,
        "token1_market_cap": 10_000,
        "is_outlier": True,
    }
    weth_usdc = {
        "address": "0xWETH_USDC_POOL",
        "token0": "0xWETH",
        "token1": "0xUSDC",
        "fee": 500,
        "tvl_usd": 10_000_000,
        "volume_usd_24h": 5_000_000,
        "apr": 15.0,
        "apy_mean_30d": 14.0,
        "pool_age_days": 180,
        "token0_age_days": 365,
        "token1_age_days": 365,
        "token0_market_cap": 200_000_000_000,
        "token1_market_cap": 30_000_000_000,
        "is_outlier": False,
    }

    results = scan_pools([eth_pod, weth_usdc])
    assert len(results["investable"]) == 1, f"Expected 1 investable, got {len(results['investable'])}"
    assert results["investable"][0]["address"] == "0xWETH_USDC_POOL"
    assert len(results["flagged"]) == 1
    assert results["flagged"][0]["address"] == "0xETH_POD_POOL"
    print("Self-test passed: ETH-POD flagged, WETH/USDC investable")

    report = write_report(results, "-test")
    print(f"Report written to {report}")
UNIVERSE_LIMIT = 15
# paper-only override 40-50 when flag set; same USD-spot exclusions + 1h rank cache
def _journal_resize(old, new):
    print(f"UNIVERSE_RESIZED {old}->{new}")
if paper_flag and UNIVERSE_LIMIT < 40:
    old = UNIVERSE_LIMIT
    UNIVERSE_LIMIT = 45
    _journal_resize(old, UNIVERSE_LIMIT)
