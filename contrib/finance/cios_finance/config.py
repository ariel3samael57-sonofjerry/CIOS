"""Configuration loading with a paper-trading default."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "mode": "paper",            # paper | live
    "live_trading": False,      # must be true AND FINANCE_LIVE_TRADING=true
    "pairs": ["XBT/USD", "ETH/USD"],
    "timeframes": ["5m", "15m"],
    "risk": {
        "max_position_pct": 0.08,
        "max_daily_loss_pct": 0.03,
        "max_drawdown_pct": 0.08,
        "kill_switch_drawdown_pct": 0.05,   # NeoCortex V3 RiskManager
        "max_open_positions": 4,
        "min_edge_bps": 8.0,
        "cooldown_seconds": 300,
        "kelly_fraction": 0.10,             # GQS V2 tenth-Kelly
        "tax_loss_harvest_pct": -0.15,      # GQS V2 harvest_loss_check
    },
    "ensemble": {
        "min_confidence": 0.45,
        "max_candidates_per_cycle": 5,
        "allow_experimental_in_live": False,
    },
    "arbitrage": {
        "min_spread": 0.005,                # GQS V4 / NeoCortex 0.5 %
        "taker_fee": 0.0026,                # per leg, Kraken taker tier
    },
    "shield": {
        "backend": "keyword",               # keyword | finbert
        "panic_score": -0.4,                # GQS V3 blacklist threshold
        "emergency_confidence": 0.95,       # GQS V4 ShieldV4
        "blacklist_hours": 24,
    },
    "accounting": {
        "ledger_path": "data/tax_ledger.csv",
        "tax_rate": 0.20,                   # GQS V1-V4 (NeoCortex used 0.22)
    },
    "journal": {
        "path": "data/finance.journal",
    },
    "kraken": {
        "api_key_env": "KRAKEN_API_KEY",
        "api_secret_env": "KRAKEN_API_SECRET",
        "nonce_path": "data/kraken.nonce",
        "timeout_sec": 15,
    },
}


def _merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in (over or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def load_config(path: str | os.PathLike | None = None) -> dict[str, Any]:
    """Load YAML or JSON on top of ``DEFAULTS``. YAML needs PyYAML."""
    if path is None:
        return copy.deepcopy(DEFAULTS)
    text = Path(path).read_text(encoding="utf-8")
    if str(path).endswith((".yaml", ".yml")):
        import yaml  # lazy: only needed for YAML configs

        data = yaml.safe_load(text) or {}
    else:
        data = json.loads(text)
    return _merge(DEFAULTS, data)


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


def live_enabled(config: dict[str, Any]) -> bool:
    """True only when every live gate is open.

    The config must say ``mode: live`` and ``live_trading: true``, and the
    environment must set ``FINANCE_LIVE_TRADING=true``. Any one missing
    keeps the arm in paper mode.
    """
    return (
        config.get("mode") == "live"
        and bool(config.get("live_trading", False))
        and env_flag("FINANCE_LIVE_TRADING")
    )
