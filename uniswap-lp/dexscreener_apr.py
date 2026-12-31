#!/usr/bin/env python3
"""
DexScreener fee APR computation for MYST/USDC.e pool.
Pair: 0x461c174297C12CA9e8b6D1AB7aB98A7c93020522 (QuickSwap/Polygon)
Fee tier: 0.3% (0.003)
Formula: (vol24h * fee_tier / TVL) * 365 * 100  -> percentage
"""
import json
import time
import urllib.request
from pathlib import Path
from typing import Dict, Optional, Tuple

DEXSCREENER_URL = "https://api.dexscreener.com/latest/dex/pairs/polygon/0x461c174297C12CA9e8b6D1AB7aB98A7c93020522"
FEE_TIER = 0.003  # 0.3%
STATE_DIR = Path("/root/cios/state/uniswap-lp")
STATE_FILE = STATE_DIR / "myst_apr_state.json"
HELD_APR = 3.35  # fallback from Dec 21
SANITY_MIN = 0.0
SANITY_MAX = 500.0  # clamp absurd values


def fetch_dexscreener_pair() -> Optional[Dict]:
    """Fetch pair data from DexScreener. Returns None on failure."""
    try:
        req = urllib.request.Request(DEXSCREENER_URL, headers={"User-Agent": "cios-lp/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
        pairs = data.get("pairs", [])
        if not pairs:
            return None
        return pairs[0]
    except Exception:
        return None


def compute_fee_apr(pair: Dict) -> Tuple[float, Dict]:
    """
    Compute fee APR from pair data.
    Returns (apr_percent, inputs_dict)
    """
    vol24h = float(pair.get("volume", {}).get("h24", 0) or 0)
    tvl = float(pair.get("liquidity", {}).get("usd", 0) or 0)
    fee_tier = float(pair.get("feeTier", FEE_TIER) or FEE_TIER)

    inputs = {
        "vol24h_usd": vol24h,
        "tvl_usd": tvl,
        "fee_tier": fee_tier,
        "pair_address": "0x461c174297C12CA9e8b6D1AB7aB98A7c93020522",
        "source": "dexscreener",
        "fetched_at": int(time.time()),
    }

    if tvl <= 0:
        return 0.0, inputs

    daily_fees = vol24h * fee_tier
    apr = (daily_fees / tvl) * 365 * 100  # percentage

    # sanity clamp
    if apr < SANITY_MIN:
        apr = SANITY_MIN
    elif apr > SANITY_MAX:
        apr = SANITY_MAX

    return apr, inputs


def load_state() -> Dict:
    """Load persisted APR state."""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {"apr": HELD_APR, "apr_source": "held", "stale": True, "inputs": {}}


def save_state(state: Dict) -> None:
    """Persist APR state atomically."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2))
    tmp.replace(STATE_FILE)


def get_myst_apr() -> Dict:
    """
    Main entry: fetch, compute, persist, return report dict.
    Report includes: apr, apr_source, stale, inputs, fetched_at
    """
    pair = fetch_dexscreener_pair()
    now = int(time.time())

    if pair is None:
        # fetch failed: fall back to held value, mark stale
        state = load_state()
        state["stale"] = True
        state["apr_source"] = "held_fallback"
        state["last_fetch_attempt"] = now
        save_state(state)
        return {
            "apr": state["apr"],
            "apr_source": "held_fallback",
            "stale": True,
            "inputs": state.get("inputs", {}),
            "fetched_at": now,
            "error": "dexscreener_fetch_failed",
        }

    apr, inputs = compute_fee_apr(pair)

    state = {
        "apr": round(apr, 4),
        "apr_source": "dexscreener_computed",
        "stale": False,
        "inputs": inputs,
        "updated_at": now,
    }
    save_state(state)

    return {
        "apr": state["apr"],
        "apr_source": "dexscreener_computed",
        "stale": False,
        "inputs": inputs,
        "fetched_at": now,
    }


if __name__ == "__main__":
    report = get_myst_apr()
    print(json.dumps(report, indent=2))
