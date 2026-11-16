"""Opportunity Candidate (Reconstructed)"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Any


@dataclass
class Opportunity:
    pair: str
    direction: float                 # -1 … +1
    ensemble_score: float
    expected_value_bps: float
    contributing_alphas: List[str]
    regime: str
    liquidity_score: float
    suggested_size_pct: float = 0.0
    shadow: bool = False             # True if any experimental/reconstructed alpha contributed
    metadata: dict[str, Any] = field(default_factory=dict)

    def is_live_eligible(self) -> bool:
        return not self.shadow and abs(self.ensemble_score) > 0.3
