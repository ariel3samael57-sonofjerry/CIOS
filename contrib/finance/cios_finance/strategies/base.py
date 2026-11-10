"""
Alpha Base Interface (Reconstructed)
====================================
All Alpha 09–68 modules must implement this contract.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
import pandas as pd


@dataclass
class AlphaSignal:
    """Standardized output from any Alpha module."""
    alpha_id: str
    pair: str
    direction: float              # -1.0 (strong short) … +1.0 (strong long)
    confidence: float             # 0.0 … 1.0
    horizon: str                  # "1m" | "5m" | "10m" | "15m"
    edge_estimate_bps: float      # expected edge after fees/slippage
    family: str
    reconstructed: bool = True    # True = not original proprietary formula
    is_experimental: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def is_actionable(self, min_confidence: float = 0.45) -> bool:
        return abs(self.direction) > 0.1 and self.confidence >= min_confidence


class AlphaBase(ABC):
    """
    Base class for every Alpha in the 9–68 range.
    Subclasses must set class attributes and implement compute().
    """

    alpha_id: str = "alpha_XX"
    family: str = "unknown"           # trend | momentum | breakout | mean_reversion | volume | relative_strength
    version: str = "reconstructed"
    is_experimental: bool = False
    reconstructed: bool = True

    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}

    @abstractmethod
    def compute(
        self,
        ohlc: dict[str, pd.DataFrame],      # keys = timeframes
        features: dict[str, Any],
        orderbook: Optional[dict] = None,
        pair: str = "",
    ) -> Optional[AlphaSignal]:
        """
        Produce a single AlphaSignal or None if no signal.
        Must be pure / side-effect free.
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.alpha_id} family={self.family} experimental={self.is_experimental}>"
