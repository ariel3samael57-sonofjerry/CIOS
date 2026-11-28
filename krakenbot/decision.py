"""
Decision utilities for Kraken bot.

This module defines a configurable minimum confidence threshold and a function
to aggregate signal scores while filtering out low‑confidence signals.
"""

MIN_CONF = 0.70

def aggregate_signal_score(signals):
    """
    Aggregate the weighted scores of a list of signals, rejecting any
    signal whose confidence is below MIN_CONF.

    Parameters
    ----------
    signals : iterable
        Each element should be a mapping with at least the keys:
        - 'confidence': float, the confidence level of the signal.
        - 'weight': float, the weight to add to the aggregate score.

    Returns
    -------
    float
        The sum of weights for signals meeting the confidence threshold.
    """
    total = 0.0
    for sig in signals:
        try:
            conf = float(sig.get('confidence', 0))
            weight = float(sig.get('weight', 0))
        except (TypeError, ValueError):
            # Skip malformed entries
            continue
        if conf >= MIN_CONF:
            total += weight
    return total

