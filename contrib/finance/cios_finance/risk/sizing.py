"""Sizing and stop rules from GQS V2 ``RiskShieldV2`` and NeoCortex V3 ``RiskManager``."""

from __future__ import annotations

from typing import Optional

import pandas as pd


def fractional_kelly(win_rate: float, rr_ratio: float, fraction: float = 0.10) -> float:
    """Kelly % = W - (1 - W) / R, scaled by ``fraction`` (GQS V2 used 0.1)."""
    if win_rate <= 0 or rr_ratio <= 0:
        return 0.0
    return max(0.0, (win_rate - (1 - win_rate) / rr_ratio) * fraction)


def harvest_loss_check(pnl_pct: float, threshold: float = -0.15) -> bool:
    """True when a position is down past ``threshold`` (tax-loss harvest signal)."""
    return pnl_pct < threshold


def kill_switch(total_drawdown: float, limit: float = 0.05) -> bool:
    """NeoCortex: stop everything when drawdown exceeds ``limit``.

    Accepts the drawdown either as a negative return (-0.06) or a positive
    magnitude (0.06).
    """
    return abs(total_drawdown) > limit if total_drawdown != 0 else False


def correlation_ok(symbol: str, returns: Optional[pd.DataFrame], max_corr: float = 0.80) -> bool:
    """Block a symbol whose returns correlate above ``max_corr`` with the book.

    GQS V2 left this as a stub that always returned True. ``returns`` holds
    one column per held symbol plus ``symbol``.
    """
    if returns is None or returns.empty or symbol not in returns:
        return True
    others = returns.drop(columns=[symbol])
    if others.empty:
        return True
    corr = others.corrwith(returns[symbol]).abs()
    return not bool((corr > max_corr).mean() >= 0.8 or corr.max() > 0.95)
