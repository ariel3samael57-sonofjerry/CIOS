"""
Execution Authority (Reconstructed)
===================================
THE single place in the system that is allowed to create order intents.
No Alpha or Opportunity module may bypass this.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, Any
import time
import uuid

from ..risk.governor import RiskDecision


@dataclass
class OrderIntent:
    intent_id: str
    pair: str
    side: str                 # "buy" | "sell"
    size_pct: float
    order_type: str = "limit"
    limit_price: Optional[float] = None
    source_opportunity_id: Optional[str] = None
    alpha_contributors: list[str] = field(default_factory=list)
    created_ts: float = field(default_factory=time.time)
    status: str = "pending"   # pending | submitted | filled | cancelled | rejected
    metadata: dict[str, Any] = field(default_factory=dict)


class ExecutionAuthority:
    """
    Only this class may produce OrderIntents that can reach the Kraken adapter.
    """

    def __init__(self, live_trading: bool = False):
        self.live_trading = live_trading
        self._intents: list[OrderIntent] = []

    def create_intent(self, decision: RiskDecision) -> Optional[OrderIntent]:
        if not decision.allowed or decision.opportunity is None:
            return None

        if not self.live_trading:
            # In paper mode we still create the intent for journal / simulation
            pass

        opp = decision.opportunity
        side = "buy" if opp.direction > 0 else "sell"

        intent = OrderIntent(
            intent_id=str(uuid.uuid4()),
            pair=opp.pair,
            side=side,
            size_pct=decision.sized_pct,
            alpha_contributors=opp.contributing_alphas,
            metadata={
                "ensemble_score": opp.ensemble_score,
                "expected_value_bps": opp.expected_value_bps,
                "regime": opp.regime,
                "shadow": opp.shadow,
            },
        )
        self._intents.append(intent)
        return intent

    def list_pending(self) -> list[OrderIntent]:
        return [i for i in self._intents if i.status == "pending"]
