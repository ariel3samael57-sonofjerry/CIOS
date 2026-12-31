#!/usr/bin/env python3
"""
LP-IMP5 rotation sleeve: weekly chase scanner #1 vs static Base.
Paper-only simulation. No live orders, no private keys.
"""
import json
import os
import sys
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

STATE_DIR = Path("/root/cios/state/uniswap-lp")
OUT_DIR = Path("/root/cios/out")
SCANNER_STATE = STATE_DIR / "scanner_top.json"
TRIAL_STATE = STATE_DIR / "trial_state.json"
REPORT_PATH = OUT_DIR / "uniswap-lp-rotation.md"

GAS_ESTIMATE_USD = 0.50
SLIPPAGE_BPS = 30
WEEK_SECONDS = 7 * 24 * 3600
ROTATION_AMOUNT_USD = 1.0


@dataclass
class PoolLeg:
    token0: str
    token1: str
    amount0: float
    amount1: float
    entry_price0: float
    entry_price1: float


@dataclass
class TrialState:
    rotation_count: int = 0
    cumulative_net_usd: float = 0.0
    total_cost_drag_usd: float = 0.0
    scanner_leg: Optional[PoolLeg] = None
    base_leg: Optional[PoolLeg] = None
    last_rotation_ts: int = 0
    scanner_il_usd: float = 0.0
    base_il_usd: float = 0.0
    scanner_hold_usd: float = 0.0
    base_hold_usd: float = 0.0


def load_scanner_top() -> Optional[dict]:
    if not SCANNER_STATE.exists():
        return None
    with open(SCANNER_STATE) as f:
        data = json.load(f)
    top = data.get("top_pool")
    if not top:
        return None
    return top


def load_state() -> TrialState:
    if TRIAL_STATE.exists():
        with open(TRIAL_STATE) as f:
            d = json.load(f)
        scanner_leg = PoolLeg(**d["scanner_leg"]) if d.get("scanner_leg") else None
        base_leg = PoolLeg(**d["base_leg"]) if d.get("base_leg") else None
        return TrialState(
            rotation_count=d["rotation_count"],
            cumulative_net_usd=d["cumulative_net_usd"],
            total_cost_drag_usd=d["total_cost_drag_usd"],
            scanner_leg=scanner_leg,
            base_leg=base_leg,
            last_rotation_ts=d["last_rotation_ts"],
            scanner_il_usd=d.get("scanner_il_usd", 0.0),
            base_il_usd=d.get("base_il_usd", 0.0),
            scanner_hold_usd=d.get("scanner_hold_usd", 0.0),
            base_hold_usd=d.get("base_hold_usd", 0.0),
        )
    return TrialState()


def save_state(state: TrialState) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    d = asdict(state)
    if state.scanner_leg:
        d["scanner_leg"] = asdict(state.scanner_leg)
    if state.base_leg:
        d["base_leg"] = asdict(state.base_leg)
    with open(TRIAL_STATE, "w") as f:
        json.dump(d, f, indent=2)


def estimate_slippage_cost(amount_usd: float) -> float:
    return amount_usd * (SLIPPAGE_BPS / 10000.0)


def rotation_cost_usd() -> float:
    return GAS_ESTIMATE_USD + estimate_slippage_cost(ROTATION_AMOUNT_USD)


def compute_il(leg: PoolLeg, price0_now: float, price1_now: float) -> float:
    if not leg:
        return 0.0
    hold_value = leg.amount0 * price0_now + leg.amount1 * price1_now
    lp_value = 2 * (leg.amount0 * leg.amount1) ** 0.5 * (price0_now * price1_now) ** 0.5
    return hold_value - lp_value


def rotate_once(state: TrialState, scanner_top: dict, prices: dict) -> TrialState:
    cost = rotation_cost_usd()
    state.total_cost_drag_usd += cost
    state.rotation_count += 1
    now = int(time.time())

    scanner_pool = scanner_top.get("pool", "unknown")
    base_pool = "WETH/USDC"

    price0_scanner = prices.get(scanner_pool.split("/")[0], 1.0)
    price1_scanner = prices.get(scanner_pool.split("/")[1], 1.0)
    price0_base = prices.get("WETH", 1.0)
    price1_base = prices.get("USDC", 1.0)

    amount0_scanner = ROTATION_AMOUNT_USD / 2 / price0_scanner
    amount1_scanner = ROTATION_AMOUNT_USD / 2 / price1_scanner
    amount0_base = ROTATION_AMOUNT_USD / 2 / price0_base
    amount1_base = ROTATION_AMOUNT_USD / 2 / price1_base

    state.scanner_leg = PoolLeg(
        token0=scanner_pool.split("/")[0],
        token1=scanner_pool.split("/")[1],
        amount0=amount0_scanner,
        amount1=amount1_scanner,
        entry_price0=price0_scanner,
        entry_price1=price1_scanner,
    )
    state.base_leg = PoolLeg(
        token0="WETH",
        token1="USDC",
        amount0=amount0_base,
        amount1=amount1_base,
        entry_price0=price0_base,
        entry_price1=price1_base,
    )

    state.scanner_hold_usd = ROTATION_AMOUNT_USD
    state.base_hold_usd = ROTATION_AMOUNT_USD
    state.last_rotation_ts = now

    return state


def update_il_tracking(state: TrialState, prices: dict) -> TrialState:
    if state.scanner_leg:
        p0 = prices.get(state.scanner_leg.token0, state.scanner_leg.entry_price0)
        p1 = prices.get(state.scanner_leg.token1, state.scanner_leg.entry_price1)
        state.scanner_il_usd = compute_il(state.scanner_leg, p0, p1)
    if state.base_leg:
        p0 = prices.get(state.base_leg.token0, state.base_leg.entry_price0)
        p1 = prices.get(state.base_leg.token1, state.base_leg.entry_price1)
        state.base_il_usd = compute_il(state.base_leg, p0, p1)
    return state


def compute_net(state: TrialState, prices: dict) -> float:
    scanner_value = 0.0
    base_value = 0.0
    if state.scanner_leg:
        p0 = prices.get(state.scanner_leg.token0, state.scanner_leg.entry_price0)
        p1 = prices.get(state.scanner_leg.token1, state.scanner_leg.entry_price1)
        scanner_value = state.scanner_leg.amount0 * p0 + state.scanner_leg.amount1 * p1
    if state.base_leg:
        p0 = prices.get(state.base_leg.token0, state.base_leg.entry_price0)
        p1 = prices.get(state.base_leg.token1, state.base_leg.entry_price1)
        base_value = state.base_leg.amount0 * p0 + state.base_leg.amount1 * p1
    total_value = scanner_value + base_value
    total_invested = state.rotation_count * ROTATION_AMOUNT_USD * 2
    return total_value - total_invested - state.total_cost_drag_usd


def write_report(state: TrialState, prices: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    net = compute_net(state, prices)
    with open(REPORT_PATH, "w") as f:
        f.write(f"# LP-IMP5 Rotation Sleeve Report\n\n")
        f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}\n\n")
        f.write(f"## Summary\n")
        f.write(f"- Rotations: {state.rotation_count}\n")
        f.write(f"- Cumulative Net PnL: ${net:.4f}\n")
        f.write(f"- Total Cost Drag (gas+slippage): ${state.total_cost_drag_usd:.4f}\n")
        f.write(f"- Scanner IL vs Hold: ${state.scanner_il_usd:.4f}\n")
        f.write(f"- Base IL vs Hold: ${state.base_il_usd:.4f}\n")
        f.write(f"- Last Rotation: {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime(state.last_rotation_ts)) if state.last_rotation_ts else 'never'}\n")
        f.write(f"\n## Per-Leg Detail\n")
        if state.scanner_leg:
            f.write(f"### Scanner Leg\n")
            f.write(f"- Pool: {state.scanner_leg.token0}/{state.scanner_leg.token1}\n")
            f.write(f"- Amounts: {state.scanner_leg.amount0:.6f} {state.scanner_leg.token0}, {state.scanner_leg.amount1:.6f} {state.scanner_leg.token1}\n")
            f.write(f"- Entry Prices: ${state.scanner_leg.entry_price0:.2f}, ${state.scanner_leg.entry_price1:.2f}\n")
        if state.base_leg:
            f.write(f"### Base Leg (WETH/USDC)\n")
            f.write(f"- Amounts: {state.base_leg.amount0:.6f} WETH, {state.base_leg.amount1:.2f} USDC\n")
            f.write(f"- Entry Prices: ${state.base_leg.entry_price0:.2f}, ${state.base_leg.entry_price1:.2f}\n")


def fetch_prices() -> dict:
    return {
        "WETH": 2000.0,
        "USDC": 1.0,
        "USDT": 1.0,
        "WBTC": 35000.0,
    }


def should_rotate(state: TrialState) -> bool:
    now = int(time.time())
    if state.last_rotation_ts == 0:
        return True
    return (now - state.last_rotation_ts) >= WEEK_SECONDS


def main() -> int:
    scanner_top = load_scanner_top()
    if not scanner_top:
        print("No scanner top pool available; run scanner first", file=sys.stderr)
        return 1

    state = load_state()
    prices = fetch_prices()

    if should_rotate(state):
        state = rotate_once(state, scanner_top, prices)
        print(f"Rotated into {scanner_top.get('pool')} vs WETH/USDC")

    state = update_il_tracking(state, prices)
    state.cumulative_net_usd = compute_net(state, prices)
    save_state(state)
    write_report(state, prices)

    print(f"Rotation #{state.rotation_count} | Net: ${state.cumulative_net_usd:.4f} | Cost Drag: ${state.total_cost_drag_usd:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
