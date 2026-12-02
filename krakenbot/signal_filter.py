"""
Signal filter for Kraken SD.

Implements a block-only gate for weak entry signals.
"""

from typing import List, Dict, Any


class SignalFilter:
    def __init__(self, enable_ema_gate: bool = False, ema_precision_threshold: float = 0.3):
        """
        Initialize SignalFilter.

        Args:
            enable_ema_gate: If True, reject entries supported only by 'flag:ema_cross'
                             unless another component agrees.
            ema_precision_threshold: Minimum realized precision required for 'flag:ema_cross'
                                     to be considered valid support.
        """
        self.enable_ema_gate = enable_ema_gate
        self.ema_precision_threshold = ema_precision_threshold

    def filter_entry(self, entry: Dict[str, Any]) -> bool:
        """
        Determine if an entry should be allowed.

        Args:
            entry: Dictionary containing 'signals' (list of signal flags) and
                   'precision' (realized precision for the primary signal).

        Returns:
            True if the entry is allowed, False if blocked.
        """
        if not self.enable_ema_gate:
            return True

        signals: List[str] = entry.get("signals", [])
        precision: float = entry.get("precision", 0.0)

        # Check if 'flag:ema_cross' is the only support
        if "flag:ema_cross" in signals:
            other_support = [s for s in signals if s != "flag:ema_cross"]
            if not other_support:
                # Only support is ema_cross; check precision
                if precision < self.ema_precision_threshold:
                    return False

        return True
