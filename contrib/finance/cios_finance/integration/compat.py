"""
Compatibility helpers for common shapes from prior V12 / live builds.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
import time


def make_event(
    event_type: str,
    pair: str,
    payload: Dict[str, Any],
    ts: Optional[float] = None,
) -> Dict[str, Any]:
    """Shape compatible with the 'events' table used in prior reconstructions."""
    return {
        "ts": ts or time.time(),
        "event_type": event_type,
        "pair": pair,
        "payload": payload,
        "source": "alpha968",
    }


def make_intent_row(intent_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize to the intents schema commonly used in the live framework."""
    return {
        "intent_id": intent_dict.get("intent_id"),
        "ts": intent_dict.get("created_ts") or intent_dict.get("ts"),
        "pair": intent_dict.get("pair") or intent_dict.get("symbol"),
        "side": intent_dict.get("side"),
        "size_pct": intent_dict.get("size_pct"),
        "status": intent_dict.get("status", "pending"),
        "source": intent_dict.get("source", "alpha968_ensemble"),
        "metadata": intent_dict.get("metadata", {}),
        "alpha_contributors": intent_dict.get("alpha_contributors", []),
    }


def extract_ohlc_from_market(market_snapshot: Dict[str, Any]) -> Dict[str, Any]:
    """
    Helper to pull multi-TF OHLC out of whatever structure
    your existing market.py / scan path produces.
    Adjust keys to match your actual objects.
    """
    # Common patterns seen in prior threads
    if "ohlc" in market_snapshot:
        return market_snapshot["ohlc"]
    if "candles" in market_snapshot:
        return market_snapshot["candles"]
    # Fallback: assume the snapshot itself is already {tf: df}
    return market_snapshot
