"""
Utility functions for computing paper exposure from a local snapshot of positions.

The snapshot is expected to be a mapping from symbol to a dictionary containing at least:
    - ``quantity``: the signed quantity of the position (positive for long, negative for short)
    - ``price``: the average price at which the position was entered

Functions:
    compute_exposure(positions) -> (gross, net)
        Returns the gross and net exposure in the same currency as the price values.
    check_exposure_cap(positions, cap) -> bool
        Returns True if both the gross exposure and the absolute net exposure are
        less than or equal to the supplied cap.
"""

from __future__ import annotations

__all__ = ["compute_exposure", "check_exposure_cap"]


def compute_exposure(positions: dict) -> tuple[float, float]:
    """
    Compute the gross and net exposure from a snapshot of positions.

    Parameters
    ----------
    positions : dict
        Mapping of symbol to position dict. Each position dict must contain
        ``quantity`` and ``price`` keys.

    Returns
    -------
    tuple[float, float]
        (gross_exposure, net_exposure)
    """
    gross = 0.0
    net = 0.0
    for pos in positions.values():
        qty = float(pos.get("quantity", 0))
        price = float(pos.get("price", 0))
        exposure = qty * price
        gross += abs(exposure)
        net += exposure
    return gross, net


def check_exposure_cap(positions: dict, cap: float) -> bool:
    """
    Check whether the exposure from the given positions is within the specified cap.

    The check ensures that both the gross exposure and the absolute net exposure
    do not exceed the cap.

    Parameters
    ----------
    positions : dict
        Snapshot of positions as described in ``compute_exposure``.
    cap : float
        Exposure cap threshold.

    Returns
    -------
    bool
        True if exposure is within limits, False otherwise.
    """
    gross, net = compute_exposure(positions)
    return gross <= cap and abs(net) <= cap

