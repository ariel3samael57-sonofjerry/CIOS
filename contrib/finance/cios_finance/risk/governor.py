"""Risk Governor (Kraken Alpha 13.0-reconstructed, extended).

Hard safety layer between opportunities and the execution authority.

Added in the merge:
* ``cooldown_seconds`` was read from config but never enforced; now it is.
* NeoCortex kill switch (``kill_switch_drawdown_pct``) latches ``halted``.
* Shield halt: when the sentiment shield trips, ``halt()`` blocks all pairs.
* Optional fractional-Kelly cap when an opportunity carries ``win_rate``
  and ``rr`` metadata (GQS V2).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional

from ..opportunity.candidate import Opportunity
from .sizing import fractional_kelly, kill_switch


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
        self.kill_switch_pct = cfg.get("kill_switch_drawdown_pct", 0.05)
        self.max_open_positions = cfg.get("max_open_positions", 4)
        self.min_edge_bps = cfg.get("min_edge_bps", 8.0)
        self.cooldown_seconds = cfg.get("cooldown_seconds", 300)
        self.kelly_fraction = cfg.get("kelly_fraction", 0.10)

        self.open_positions = 0
        self.daily_pnl_pct = 0.0
        self.current_drawdown_pct = 0.0
        self.last_trade_ts: dict[str, float] = {}
        self.halted: Optional[str] = None

    def halt(self, reason: str) -> None:
        self.halted = reason

    def resume(self) -> None:
        self.halted = None

    def record_trade(self, pair: str, ts: float | None = None) -> None:
        self.last_trade_ts[pair] = time.time() if ts is None else ts

    def evaluate(self, opp: Opportunity, now_ts: float | None = None) -> RiskDecision:
        now = time.time() if now_ts is None else now_ts
        if self.halted:
            return RiskDecision(False, f"halted_{self.halted}", opportunity=opp)
        if kill_switch(self.current_drawdown_pct, self.kill_switch_pct):
            self.halt("kill_switch")
            return RiskDecision(False, "kill_switch_drawdown", opportunity=opp)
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
        last = self.last_trade_ts.get(opp.pair)
        if last is not None and now - last < self.cooldown_seconds:
            return RiskDecision(False, "cooldown_active", opportunity=opp)

        size = min(self.max_position_pct,
                   self.max_position_pct * abs(opp.ensemble_score) * (opp.expected_value_bps / 20.0))
        win, rr = opp.metadata.get("win_rate"), opp.metadata.get("rr")
        if win is not None and rr is not None:
            size = min(size, fractional_kelly(win, rr, self.kelly_fraction))
            if size <= 0:
                return RiskDecision(False, "kelly_non_positive", opportunity=opp)
        size = max(0.01, size)
        return RiskDecision(True, "passed_all_gates", sized_pct=size, opportunity=opp)
