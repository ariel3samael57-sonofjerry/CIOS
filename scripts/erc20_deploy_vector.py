#!/usr/bin/env python3
"""Minimal ERC-20 deploy vector for #2466 harness (testnet only)."""
VECTOR = {
    "ctor": (1000000, "Test", "TST", 18),
    "meta": {"name": "Test", "symbol": "TST", "decimals": 18, "supply": 1000000},
    "post": {"balances": {"deployer": 1000000}, "total": 1000000},
}
