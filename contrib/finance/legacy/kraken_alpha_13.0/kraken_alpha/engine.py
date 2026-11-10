"""
Main Engine (Reconstructed)
===========================
Orchestrates: data → features → alphas → ensemble → risk → execution authority.
"""

from __future__ import annotations
from typing import Dict, Any, List
import logging

from .alphas.registry import build_default_registry, AlphaRegistry
from .ensemble.scorer import EnsembleScorer
from .risk.governor import RiskGovernor
from .execution.authority import ExecutionAuthority
from .opportunity.candidate import Opportunity

log = logging.getLogger(__name__)


class Engine:
    def __init__(self, config: dict):
        self.config = config
        self.registry: AlphaRegistry = build_default_registry(config)
        self.scorer = EnsembleScorer(config)
        self.risk = RiskGovernor(config)
        self.authority = ExecutionAuthority(
            live_trading=bool(config.get("live_trading", False))
        )

    def run_cycle(
        self,
        pair: str,
        ohlc: Dict[str, Any],
        features: Dict[str, Any],
        orderbook: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        """
        One full decision cycle for a single pair.
        Returns diagnostics including live vs shadow opportunities.
        """
        # 1. Run all alphas
        signals = []
        for alpha in self.registry.all():
            try:
                sig = alpha.compute(ohlc, features, orderbook, pair=pair)
                if sig is not None:
                    signals.append(sig)
            except Exception as e:
                log.warning("Alpha %s failed: %s", alpha.alpha_id, e)

        # 2. Ensemble
        regime = features.get("regime", "unknown")
        liquidity = features.get("liquidity_score", 0.5)
        opportunities = self.scorer.score(signals, pair, regime, liquidity)

        # 3. Risk + possible intent creation
        intents = []
        decisions = []
        for opp in opportunities:
            decision = self.risk.evaluate(opp)
            decisions.append(decision)
            if decision.allowed:
                intent = self.authority.create_intent(decision)
                if intent:
                    intents.append(intent)

        return {
            "pair": pair,
            "signals_count": len(signals),
            "opportunities": opportunities,
            "decisions": decisions,
            "intents_created": intents,
            "registry_summary": self.registry.summary(),
        }
