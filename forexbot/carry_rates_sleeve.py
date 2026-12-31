#!/usr/bin/env python3
"""
Vol-targeted carry sleeve (propose-only, paper-only).
Accepts rate/price rows as plain data structures or a JSONL file.
Emits proposals with executed=False. Deterministic sizing. Stdlib only.
"""
from __future__ import annotations
import json
import math
import sys
from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class RateRow:
    symbol: str
    base_ccy: str
    quote_ccy: str
    rate_base: float      # annualized deposit rate for base currency
    rate_quote: float     # annualized deposit rate for quote currency
    spot: float           # current spot rate (quote per base)
    spread_bps: float     # bid-ask spread in basis points
    swap_long_bps: float  # swap points for long base (bps per day)
    swap_short_bps: float # swap points for short base (bps per day)
    vol_annual: float     # annualized realized vol (decimal, e.g. 0.10 = 10%)


@dataclass(frozen=True)
class Proposal:
    symbol: str
    side: str             # "long" or "short"
    size: float           # notional in base currency
    expected_carry_bps: float  # net carry after costs (bps per day)
    vol_target: float     # annual vol target used for sizing
    executed: bool        # always False for this sleeve

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "side": self.side,
            "size": self.size,
            "expected_carry_bps": self.expected_carry_bps,
            "vol_target": self.vol_target,
            "executed": self.executed,
        }


def _net_carry_bps(row: RateRow, side: str) -> float:
    """Daily net carry in bps after swap costs."""
    rate_diff_bps = (row.rate_base - row.rate_quote) * 10000.0 / 365.0
    if side == "long":
        swap_cost_bps = row.swap_long_bps
    else:
        swap_cost_bps = row.swap_short_bps
    spread_cost_bps = row.spread_bps / 2.0  # half-spread on entry
    return rate_diff_bps - swap_cost_bps - spread_cost_bps


def _vol_target_size(row: RateRow, vol_target: float, max_notional: float) -> float:
    """Deterministic vol-targeted notional in base currency."""
    if row.vol_annual <= 0.0:
        return 0.0
    # Size so that position vol = vol_target * notional
    # notional * vol_annual = vol_target * notional_target => notional_target = vol_target / vol_annual * notional
    # We fix notional = 1.0 for the ratio, then scale by max_notional
    raw = vol_target / row.vol_annual
    return min(raw, 1.0) * max_notional


def generate_proposals(
    rows: Sequence[RateRow],
    vol_target: float = 0.10,
    max_notional_per_symbol: float = 100000.0,
    min_net_carry_bps: float = 0.0,
    max_spread_bps: float = 50.0,
) -> List[Proposal]:
    """
    Generate carry proposals for symbols where spread allows and net carry > 0.
    Long when base rate > quote rate, short when quote rate > base rate.
    """
    proposals: List[Proposal] = []
    for row in rows:
        if row.spread_bps > max_spread_bps:
            continue
        if row.vol_annual <= 0.0:
            continue

        # Determine direction from rate differential
        rate_diff = row.rate_base - row.rate_quote
        if abs(rate_diff) < 1e-6:
            continue

        side = "long" if rate_diff > 0 else "short"
        net_carry = _net_carry_bps(row, side)

        if net_carry <= min_net_carry_bps:
            continue

        size = _vol_target_size(row, vol_target, max_notional_per_symbol)
        if size <= 0.0:
            continue

        proposals.append(Proposal(
            symbol=row.symbol,
            side=side,
            size=size,
            expected_carry_bps=net_carry,
            vol_target=vol_target,
            executed=False,
        ))
    return proposals


def load_rows_from_jsonl(path: str) -> List[RateRow]:
    """Load RateRow objects from a JSONL file (one JSON object per line)."""
    rows: List[RateRow] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            rows.append(RateRow(
                symbol=obj["symbol"],
                base_ccy=obj["base_ccy"],
                quote_ccy=obj["quote_ccy"],
                rate_base=float(obj["rate_base"]),
                rate_quote=float(obj["rate_quote"]),
                spot=float(obj["spot"]),
                spread_bps=float(obj["spread_bps"]),
                swap_long_bps=float(obj["swap_long_bps"]),
                swap_short_bps=float(obj["swap_short_bps"]),
                vol_annual=float(obj["vol_annual"]),
            ))
    return rows


def _seed_rows() -> List[RateRow]:
    """Deterministic seed data for self-test (7 majors + 3 crosses)."""
    return [
        # Majors
        RateRow("EURUSD", "EUR", "USD", 0.035, 0.050, 1.0850, 1.5, -5.0, -12.0, 0.095),
        RateRow("GBPUSD", "GBP", "USD", 0.045, 0.050, 1.2650, 1.8, -8.0, -15.0, 0.105),
        RateRow("USDJPY", "USD", "JPY", 0.050, 0.001, 149.50, 1.2, 12.0, -3.0, 0.085),
        RateRow("USDCHF", "USD", "CHF", 0.050, 0.010, 0.8950, 2.0, 5.0, -10.0, 0.075),
        RateRow("AUDUSD", "AUD", "USD", 0.040, 0.050, 0.6550, 2.5, -10.0, -18.0, 0.115),
        RateRow("USDCAD", "USD", "CAD", 0.050, 0.045, 1.3550, 1.8, 3.0, -8.0, 0.080),
        RateRow("NZDUSD", "NZD", "USD", 0.0525, 0.050, 0.6050, 3.0, -12.0, -20.0, 0.120),
        # Crosses with wider spreads but favorable carry
        RateRow("EURGBP", "EUR", "GBP", 0.035, 0.045, 0.8570, 4.0, -15.0, -25.0, 0.065),
        RateRow("EURJPY", "EUR", "JPY", 0.035, 0.001, 162.20, 3.5, 8.0, -20.0, 0.110),
        RateRow("GBPJPY", "GBP", "JPY", 0.045, 0.001, 189.10, 4.5, 10.0, -22.0, 0.130),
    ]


def _run_self_test() -> int:
    rows = _seed_rows()

    # Test 1: Deterministic sizing - identical input yields identical output
    props1 = generate_proposals(rows, vol_target=0.10, max_notional_per_symbol=100000.0)
    props2 = generate_proposals(rows, vol_target=0.10, max_notional_per_symbol=100000.0)
    assert len(props1) == len(props2), "Proposal count mismatch"
    for p1, p2 in zip(props1, props2):
        assert p1.symbol == p2.symbol
        assert p1.side == p2.side
        assert abs(p1.size - p2.size) < 1e-9, f"Size not deterministic for {p1.symbol}"
        assert abs(p1.expected_carry_bps - p2.expected_carry_bps) < 1e-9
        assert p1.vol_target == p2.vol_target
        assert p1.executed == p2.executed == False

    # Test 2: All proposals have executed=False
    for p in props1:
        assert p.executed is False, f"Proposal {p.symbol} has executed=True"

    # Test 3: Costs reduce net carry vs raw rate differential
    for row in rows:
        rate_diff_bps = (row.rate_base - row.rate_quote) * 10000.0 / 365.0
        side = "long" if rate_diff_bps > 0 else "short"
        net = _net_carry_bps(row, side)
        # Net carry should be <= raw rate diff (costs are non-negative)
        assert net <= rate_diff_bps + 1e-9, f"Costs didn't reduce carry for {row.symbol}"

    # Test 4: Vol targeting scales size inversely with vol
    # Find two symbols with different vols but same direction
    usdjpy = next(r for r in rows if r.symbol == "USDJPY")
    gbpjpy = next(r for r in rows if r.symbol == "GBPJPY")
    size_usdjpy = _vol_target_size(usdjpy, 0.10, 100000.0)
    size_gbpjpy = _vol_target_size(gbpjpy, 0.10, 100000.0)
    # USDJPY vol=0.085, GBPJPY vol=0.130 -> USDJPY should get larger size
    assert size_usdjpy > size_gbpjpy, "Vol targeting not working correctly"

    # Test 5: Spread filter excludes wide-spread symbols
    wide_spread_rows = rows + [RateRow("EXOTIC", "ABC", "XYZ", 0.10, 0.01, 1.0, 100.0, 0.0, 0.0, 0.15)]
    props_wide = generate_proposals(wide_spread_rows, max_spread_bps=50.0)
    symbols = {p.symbol for p in props_wide}
    assert "EXOTIC" not in symbols, "Wide spread symbol not filtered"

    # Test 6: JSONL round-trip
    import tempfile
    import os
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
        for row in rows[:3]:
            f.write(json.dumps({
                "symbol": row.symbol,
                "base_ccy": row.base_ccy,
                "quote_ccy": row.quote_ccy,
                "rate_base": row.rate_base,
                "rate_quote": row.rate_quote,
                "spot": row.spot,
                "spread_bps": row.spread_bps,
                "swap_long_bps": row.swap_long_bps,
                "swap_short_bps": row.swap_short_bps,
                "vol_annual": row.vol_annual,
            }) + "\n")
        tmp_path = f.name
    try:
        loaded = load_rows_from_jsonl(tmp_path)
        assert len(loaded) == 3
        for orig, ld in zip(rows[:3], loaded):
            assert orig.symbol == ld.symbol
            assert abs(orig.rate_base - ld.rate_base) < 1e-9
            assert abs(orig.vol_annual - ld.vol_annual) < 1e-9
    finally:
        os.unlink(tmp_path)

    # Print summary for evidence
    print("Self-test passed. Proposals:")
    for p in props1:
        print(f"  {p.symbol} {p.side} size={p.size:.2f} carry={p.expected_carry_bps:.4f}bps/day vol_target={p.vol_target} executed={p.executed}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        sys.exit(_run_self_test())

    # CLI: read JSONL from file or stdin, emit proposals as JSONL
    if len(sys.argv) > 1:
        rows = load_rows_from_jsonl(sys.argv[1])
    else:
        rows = []
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            rows.append(RateRow(
                symbol=obj["symbol"],
                base_ccy=obj["base_ccy"],
                quote_ccy=obj["quote_ccy"],
                rate_base=float(obj["rate_base"]),
                rate_quote=float(obj["rate_quote"]),
                spot=float(obj["spot"]),
                spread_bps=float(obj["spread_bps"]),
                swap_long_bps=float(obj["swap_long_bps"]),
                swap_short_bps=float(obj["swap_short_bps"]),
                vol_annual=float(obj["vol_annual"]),
            ))

    proposals = generate_proposals(rows)
    for p in proposals:
        print(json.dumps(p.to_dict()))
