"""
Signal triage for forex ensemble.
Deterministic ranking when caps bind. Agent advisory shadow-only.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import time
import json


class SignalSide(Enum):
    LONG = "long"
    SHORT = "short"
    FLAT = "flat"


@dataclass(order=True)
class Signal:
    score: float
    symbol: str = field(compare=False)
    side: SignalSide = field(compare=False)
    source: str = field(compare=False)  # "deterministic" | "agent"
    timestamp: float = field(default_factory=time.time, compare=False)
    metadata: Dict = field(default_factory=dict, compare=False)
    executed: bool = field(default=False, compare=False)
    shadow_id: Optional[str] = field(default=None, compare=False)


@dataclass
class TriageConfig:
    max_positions_per_symbol: int = 1
    max_same_direction_per_symbol: int = 1
    max_total_positions: int = 10
    agent_shadow_only: bool = True


@dataclass
class TriageResult:
    accepted: List[Signal]
    rejected: List[Signal]
    counterfactuals: List[Dict]


class SignalTriage:
    def __init__(self, config: Optional[TriageConfig] = None):
        self.config = config or TriageConfig()
        self.open_positions: Dict[str, List[Signal]] = {}  # symbol -> list of open signals
        self.counterfactual_log: List[Dict] = []

    def _count_open(self, symbol: str, side: SignalSide) -> Tuple[int, int]:
        """Return (same_direction_count, total_count) for symbol."""
        positions = self.open_positions.get(symbol, [])
        same_dir = sum(1 for s in positions if s.side == side)
        return same_dir, len(positions)

    def _would_exceed_caps(self, signal: Signal) -> Tuple[bool, str]:
        same_dir, total = self._count_open(signal.symbol, signal.side)
        if same_dir >= self.config.max_same_direction_per_symbol:
            return True, f"same_direction_cap:{same_dir}/{self.config.max_same_direction_per_symbol}"
        if total >= self.config.max_positions_per_symbol:
            return True, f"position_cap:{total}/{self.config.max_positions_per_symbol}"
        all_total = sum(len(v) for v in self.open_positions.values())
        if all_total >= self.config.max_total_positions:
            return True, f"total_cap:{all_total}/{self.config.max_total_positions}"
        return False, ""

    def triage(self, signals: List[Signal]) -> TriageResult:
        """
        Rank and filter signals deterministically.
        Higher score first. Agent signals shadow-only unless graded.
        """
        # Sort by score descending (deterministic tie-break: timestamp, then source)
        sorted_signals = sorted(
            signals,
            key=lambda s: (-s.score, s.timestamp, s.source)
        )

        accepted = []
        rejected = []
        counterfactuals = []

        for signal in sorted_signals:
            exceeds, reason = self._would_exceed_caps(signal)

            if exceeds:
                rejected.append(signal)
                counterfactuals.append({
                    "signal": {
                        "symbol": signal.symbol,
                        "side": signal.side.value,
                        "score": signal.score,
                        "source": signal.source,
                    },
                    "rejected_reason": reason,
                    "open_positions_snapshot": {
                        sym: [{"side": s.side.value, "score": s.score, "source": s.source} for s in pos]
                        for sym, pos in self.open_positions.items()
                    },
                    "timestamp": time.time(),
                })
                continue

            # Agent signals: shadow-only unless explicitly graded and approved
            if signal.source == "agent" and self.config.agent_shadow_only:
                signal.executed = False
                signal.shadow_id = f"shadow_{signal.symbol}_{int(signal.timestamp*1000)}"
                counterfactuals.append({
                    "signal": {
                        "symbol": signal.symbol,
                        "side": signal.side.value,
                        "score": signal.score,
                        "source": signal.source,
                        "shadow_id": signal.shadow_id,
                    },
                    "status": "shadow_queued",
                    "timestamp": time.time(),
                })
            else:
                signal.executed = True

            accepted.append(signal)

            # Track as open position
            if signal.symbol not in self.open_positions:
                self.open_positions[signal.symbol] = []
            self.open_positions[signal.symbol].append(signal)

        self.counterfactual_log.extend(counterfactuals)
        return TriageResult(accepted=accepted, rejected=rejected, counterfactuals=counterfactuals)

    def close_position(self, symbol: str, side: SignalSide) -> bool:
        """Remove a position from open tracking."""
        positions = self.open_positions.get(symbol, [])
        for i, s in enumerate(positions):
            if s.side == side:
                positions.pop(i)
                if not positions:
                    del self.open_positions[symbol]
                return True
        return False

    def get_counterfactuals(self, since: float = 0) -> List[Dict]:
        return [c for c in self.counterfactual_log if c["timestamp"] >= since]

    def clear_counterfactuals(self) -> None:
        self.counterfactual_log.clear()


def create_signal(
    symbol: str,
    side: SignalSide,
    score: float,
    source: str,
    metadata: Optional[Dict] = None,
) -> Signal:
    """Factory for creating signals with validation."""
    if source not in ("deterministic", "agent"):
        raise ValueError(f"Invalid source: {source}")
    if not -1.0 <= score <= 1.0:
        raise ValueError(f"Score must be in [-1, 1], got {score}")
    return Signal(
        score=score,
        symbol=symbol,
        side=side,
        source=source,
        metadata=metadata or {},
    )
