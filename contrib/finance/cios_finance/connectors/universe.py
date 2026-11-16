"""Asset universe (NeoCortex config/assets.json + GQS top-500 scan)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

DEFAULT_UNIVERSE = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "EUR/USD", "XAU/USD"]
_CONFIG = Path(__file__).resolve().parents[2] / "config" / "universe.json"


def load_universe(path: str | Path | None = None) -> List[str]:
    p = Path(path) if path else _CONFIG
    if p.is_file():
        return list(json.loads(p.read_text())["universe"])
    return list(DEFAULT_UNIVERSE)


def top_universe(crypto=None, mt5=None, n_crypto: int = 400, n_mt5: int = 100) -> List[str]:
    """GQS V1 ``get_top_500_universe``; falls back to ``load_universe()``.

    The original swallowed every exception with a bare ``except``; errors
    are now only caught per source.
    """
    out: List[str] = []
    if crypto is not None:
        try:
            out += crypto.top_by_volume(n_crypto)
        except Exception:  # noqa: BLE001 - network / venue errors
            pass
    if mt5 is not None:
        try:
            out += mt5.symbols(n_mt5)
        except Exception:  # noqa: BLE001
            pass
    return out or load_universe()
