"""
Self‑development utilities for the Forex bot.
Enforces a hard cap on `units_per_trade` to prevent unchecked aggression.
"""

MAX_UNITS_PER_TRADE = 500_000

def enforce_units_cap(units_per_trade: int) -> None:
    """
    Validate that `units_per_trade` does not exceed the hard cap.
    Raises:
        ValueError: If the supplied value is greater than MAX_UNITS_PER_TRADE.
    """
    if units_per_trade > MAX_UNITS_PER_TRADE:
        raise ValueError(
            f"units_per_trade {units_per_trade} exceeds hard cap of {MAX_UNITS_PER_TRADE}"
        )

__all__ = ["enforce_units_cap", "MAX_UNITS_PER_TRADE"]
