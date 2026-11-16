"""
Risk Governor (Reconstructed)
=============================
Hard safety layer between Opportunities and Execution Authority.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional
from ..opportunity.candidate import Opportunity


@dataclass
class RiskDecision:
    allowed: bool
    reason: str
    sized_pct: float = 0.0
    opportunity: Optional[Opportunity] = None


class RiskGovernor:
    def __init__(self, config: dict | None = None):
        cfg = (config or {}).get("risk", {})
        self.max_position_pct = cfg.get("max_position_pct", 0.08)
        self.max_daily_loss_pct = cfg.get("max_daily_loss_pct", 0.03)
        self.max_drawdown_pct = cfg.get("max_drawdown_pct", 0.08)
        self.max_open_positions = cfg.get("max_open_positions", 4)
        self.min_edge_bps = cfg.get("min_edge_bps", 8.0)
        self.cooldown_seconds = cfg.get("cooldown_seconds", 300)

        # Runtime state (in real system loaded from journal)
        self.open_positions = 0
        self.daily_pnl_pct = 0.0
        self.current_drawdown_pct = 0.0
        self.last_trade_ts: dict[str, float] = {}

    def evaluate(self, opp: Opportunity, now_ts: float = 0.0) -> RiskDecision:
        if opp.shadow:
            return RiskDecision(False, "shadow_opportunity_not_live_eligible", opportunity=opp)

        if abs(opp.ensemble_score) < 0.3:
            return RiskDecision(False, "ensemble_score_too_low", opportunity=opp)

        if opp.expected_value_bps < self.min_edge_bps:
            return RiskDecision(False, f"edge_below_minimum_{self.min_edge_bps}bps", opportunity=opp)

        if self.open_positions >= self.max_open_positions:
            return RiskDecision(False, "max_open_positions_reached", opportunity=opp)

        if self.daily_pnl_pct <= -self.max_daily_loss_pct:
            return RiskDecision(False, "daily_loss_limit_hit", opportunity=opp)

        if self.current_drawdown_pct >= self.max_drawdown_pct:
            return RiskDecision(False, "max_drawdown_hit", opportunity=opp)

        # Simple sizing: scale by score and edge, capped
        size = min(
            self.max_position_pct,
            self.max_position_pct * abs(opp.ensemble_score) * (opp.expected_value_bps / 20.0),
        )
        size = max(0.01, size)

        return RiskDecision(
            allowed=True,
            reason="passed_all_gates",
            sized_pct=size,
            opportunity=opp,
        )
