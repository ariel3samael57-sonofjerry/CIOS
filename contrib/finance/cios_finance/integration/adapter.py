"""
Live Framework Adapter (Kraken Alpha 13.0-reconstructed, fixed in the merge)
==================================================
This module is the bridge between:
  - The new Alpha 9-68 Opportunity / Ensemble / Risk layer
  - Your existing live execution framework
    (nonce, order tracking, reconciliation, SQLite intents/positions/events,
     Kraken client, botctl live gates)

Design rules enforced here:
1. The Alpha engine NEVER talks to Kraken directly.
2. Only the existing Execution / Order Manager of your live framework
   may submit real orders.
3. We only produce validated OrderIntents (or a compatible dict) that
   your existing system already knows how to consume.
4. Shadow / reconstructed alphas remain isolated.

Fixes in the merge:
* The original called ``engine.run_cycle`` (which already creates intents)
  and then called ``authority.create_intent`` again for every allowed
  decision, so each trade produced two intents. Intents now come only from
  the engine.
* Live risk state (open positions, daily P&L) is synced *before* the cycle
  instead of after it, so the governor sees it.
* Paper mode routes intents to ``PaperBroker`` when no order manager is
  given, and every submission writes a CIOS journal line.
"""

from __future__ import annotations

import logging
import time
from dataclasses import asdict
from typing import Any, Dict, List, Optional, Protocol

from ..config import live_enabled
from ..engine import Engine
from ..journal import FinanceJournal
from ..execution.authority import OrderIntent, ExecutionAuthority
from ..execution.paper import PaperBroker
from ..opportunity.candidate import Opportunity
from ..risk.governor import RiskDecision

log = logging.getLogger(__name__)


class LiveOrderManager(Protocol):
    """
    Protocol that your existing live framework's order manager
    should satisfy (or that we adapt to).
    """
    def submit_intent(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Accept a validated intent and return submission result."""
        ...

    def get_open_positions(self) -> List[Dict[str, Any]]:
        ...

    def get_daily_pnl_pct(self) -> float:
        ...


class AlphaLiveAdapter:
    """
    Main integration point.

    Usage inside your existing live loop / botctl start-live:

        adapter = AlphaLiveAdapter(config, live_order_manager=your_existing_manager)
        result = adapter.run_pair_cycle(pair, ohlc, features, orderbook)
    """

    def __init__(
        self,
        config: dict,
        live_order_manager: Optional[LiveOrderManager] = None,
        dry_run: bool = True,
        journal: Optional[FinanceJournal] = None,
        paper_broker: Optional[PaperBroker] = None,
    ):
        self.config = config
        self.journal = journal or FinanceJournal(config.get("journal", {}).get("path"))
        self.engine = Engine(config, journal=self.journal)
        self.live_order_manager = live_order_manager
        self.dry_run = dry_run or not live_enabled(config)
        self.paper = paper_broker or PaperBroker()

        # Keep a local ExecutionAuthority for intent creation & journaling
        self.authority: ExecutionAuthority = self.engine.authority

    def run_pair_cycle(
        self,
        pair: str,
        ohlc: Dict[str, Any],
        features: Dict[str, Any],
        orderbook: Optional[Dict[str, Any]] = None,
        headlines: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Full decision cycle for one pair.
        Returns a rich diagnostic dict that your existing journal / events
        table can store.
        """
        manager = self.paper if (self.dry_run or self.live_order_manager is None) else self.live_order_manager
        try:
            self.engine.risk.open_positions = len(manager.get_open_positions())
            self.engine.risk.daily_pnl_pct = manager.get_daily_pnl_pct()
        except Exception as e:
            log.warning("Could not sync risk state: %s", e)

        cycle_result = self.engine.run_cycle(pair, ohlc, features, orderbook, headlines)
        intents_iter = iter(cycle_result["intents_created"])

        submitted = []
        rejected = []

        for decision in cycle_result["decisions"]:
            if not decision.allowed:
                rejected.append({
                    "reason": decision.reason,
                    "opportunity": self._opp_to_dict(decision.opportunity) if decision.opportunity else None,
                })
                continue

            intent = next(intents_iter, None)
            if intent is None:
                continue

            intent_dict = self._intent_to_compatible_dict(intent)

            if self.dry_run or self.live_order_manager is None:
                # Paper: simulated fill, never touches a venue
                fill = self.paper.submit_intent(intent_dict)
                intent.status = "paper"
                submitted.append({**intent_dict, "mode": "paper", "paper_fill": fill})
                self.journal.info(f"paper {intent.side} {pair} {intent.size_pct:.3f}")
            else:
                # Hand off to the REAL live order manager
                try:
                    result = self.live_order_manager.submit_intent(intent_dict)
                    intent.status = result.get("status", "submitted")
                    submitted.append({**intent_dict, "live_result": result})
                    self.journal.info(f"live {intent.side} {pair} {intent.size_pct:.3f}")
                except Exception as e:
                    log.error("Live submission failed for %s: %s", pair, e)
                    self.journal.error(f"live submit failed {pair}")
                    intent.status = "rejected"
                    rejected.append({"reason": str(e), "intent": intent_dict})

        return {
            "pair": pair,
            "timestamp": time.time(),
            "signals_count": cycle_result["signals_count"],
            "opportunities": [self._opp_to_dict(o) for o in cycle_result["opportunities"]],
            "submitted_intents": submitted,
            "rejected": rejected,
            "registry_summary": cycle_result["registry_summary"],
            "dry_run": self.dry_run,
        }

    def _intent_to_compatible_dict(self, intent: OrderIntent) -> Dict[str, Any]:
        """
        Convert our OrderIntent into a shape that matches the
        'intents' table / objects used by the previous V12 / live builds.
        Adjust field names here if your existing schema differs.
        """
        return {
            "intent_id": intent.intent_id,
            "pair": intent.pair,
            "side": intent.side,
            "size_pct": intent.size_pct,
            "order_type": intent.order_type,
            "limit_price": intent.limit_price,
            "source": "cios_finance_ensemble",
            "alpha_contributors": intent.alpha_contributors,
            "created_ts": intent.created_ts,
            "status": intent.status,
            "metadata": intent.metadata,
            # Common fields seen in prior threads
            "ts": intent.created_ts,
            "symbol": intent.pair,
        }

    def _opp_to_dict(self, opp: Optional[Opportunity]) -> Optional[Dict[str, Any]]:
        if opp is None:
            return None
        return {
            "pair": opp.pair,
            "direction": opp.direction,
            "ensemble_score": opp.ensemble_score,
            "expected_value_bps": opp.expected_value_bps,
            "contributing_alphas": opp.contributing_alphas,
            "regime": opp.regime,
            "liquidity_score": opp.liquidity_score,
            "shadow": opp.shadow,
            "suggested_size_pct": opp.suggested_size_pct,
        }
