"""
paper_slippage.py
-----------------
Utility functions for estimating slippage on paper (offline) trades.
The model is deliberately conservative: it caps slippage at a configurable
percentage of the order price and always returns a non‑negative absolute
value.  This is intended for back‑testing and review of paper fills where
no live market impact is present.
"""

from __future__ import annotations

def calculate_conservative_slippage(
    order_price: float,
    fill_price: float,
    max_slippage_pct: float = 0.001,
) -> float:
    """
    Compute a conservative slippage estimate.

    Parameters
    ----------
    order_price: float
        The price at which the order was placed.
    fill_price: float
        The price at which the order was filled in the paper simulation.
    max_slippage_pct: float, optional
        Maximum allowed slippage as a fraction of the order price.
        Default is 0.1 % (0.001).

    Returns
    -------
    float
        The slippage amount, capped at ``max_slippage_pct * order_price``.
        Always non‑negative.
    """
    # Absolute price difference
    raw_slippage = abs(fill_price - order_price)
    # Upper bound based on the configured percentage
    cap = max_slippage_pct * order_price
    return min(raw_slippage, cap)


def is_slippage_acceptable(
    order_price: float,
    fill_price: float,
    max_slippage_pct: float = 0.001,
) -> bool:
    """
    Return ``True`` if the slippage between ``order_price`` and ``fill_price``
    does not exceed the conservative ``max_slippage_pct`` threshold.
    """
    # Compare the raw difference, not the capped estimate: the capped value
    # can never exceed the cap, and comparing it with ``<`` wrongly rejected
    # a fill exactly at the threshold (job #2731).
    return abs(fill_price - order_price) <= max_slippage_pct * order_price

