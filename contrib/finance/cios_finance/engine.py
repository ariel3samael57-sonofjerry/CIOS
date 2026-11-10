"""Decision engine (Kraken Alpha 13.0-reconstructed, extended).

data -> features -> alphas -> ensemble -> shield -> risk -> execution authority

Merged additions: features are built in one place (``features.build_features``),
the sentiment shield can halt the cycle or blacklist a pair, and each
decision writes one CIOS journal line.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Iterable, Optional

from .config import live_enabled
from .ensemble.scorer import EnsembleScorer
from .execution.authority import ExecutionAuthority
from .features.indicators import build_features
from .journal import FinanceJournal
from .risk.governor import RiskGovernor
from .shield.sentiment import SentimentShield
from .strategies.registry import AlphaRegistry, build_default_registry

log = logging.getLogger(__name__)


class Engine:
    def __init__(self, config: dict, journal: Optional[FinanceJournal] = None,
                 shield: Optional[SentimentShield] = None):
        self.config = config
        self.journal = journal or FinanceJournal(None)
        self.registry: AlphaRegistry = build_default_registry(config)
        self.scorer = EnsembleScorer(config)
        self.risk = RiskGovernor(config)
        self.shield = shield or SentimentShield.from_config(config)
        self.authority = ExecutionAuthority(live_trading=live_enabled(config))

    def run_cycle(self, pair: str, ohlc: Dict[str, Any], features: Optional[Dict[str, Any]] = None,
                  orderbook: Optional[Dict[str, Any]] = None,
                  headlines: Optional[Iterable[str]] = None) -> Dict[str, Any]:
        feats = build_features(ohlc, orderbook)
        feats.update(features or {})

        if headlines is not None:
            heads = list(headlines)
            score = self.shield.score(heads)
            if self.shield.update_blacklist(pair, score):
                self.journal.warn(f"shield blacklist {pair} score={score:.2f}")
            if not all(self.shield.validate_news(h) for h in heads):
                self.risk.halt("shield_emergency")
                self.journal.error("shield emergency stop")
        if self.shield.is_blacklisted(pair):
            return self._result(pair, [], [], [], [], skipped="blacklisted")

        signals = []
        for alpha in self.registry.all():
            try:
                sig = alpha.compute(ohlc, feats, orderbook, pair=pair)
                if sig is not None:
                    signals.append(sig)
            except Exception as exc:  # noqa: BLE001 - one alpha must not stop the cycle
                log.warning("Alpha %s failed: %s", alpha.alpha_id, exc)
                self.journal.warn(f"alpha {alpha.alpha_id} failed")

        opportunities = self.scorer.score(signals, pair, feats.get("regime", "unknown"),
                                          feats.get("liquidity_score", 0.5))
        decisions, intents = [], []
        for opp in opportunities:
            decision = self.risk.evaluate(opp)
            decisions.append(decision)
            if decision.allowed:
                intent = self.authority.create_intent(decision)
                if intent:
                    intents.append(intent)
                    self.risk.record_trade(pair)
            elif not opp.shadow:
                self.journal.debug(f"risk deny {pair} {decision.reason}")
        return self._result(pair, signals, opportunities, decisions, intents, features=feats)

    def _result(self, pair, signals, opportunities, decisions, intents, skipped=None, features=None):
        return {
            "pair": pair,
            "signals_count": len(signals),
            "opportunities": opportunities,
            "decisions": decisions,
            "intents_created": intents,
            "features": features or {},
            "skipped": skipped,
            "registry_summary": self.registry.summary(),
        }
