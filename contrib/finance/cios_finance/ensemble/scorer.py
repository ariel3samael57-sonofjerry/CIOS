"""
Ensemble Scorer (Reconstructed)
===============================
Aggregates AlphaSignals into Opportunities.
Strictly isolates experimental / reconstructed alphas into shadow mode.
"""

from __future__ import annotations
from typing import List, Dict, Any
from collections import defaultdict
import numpy as np

from ..strategies.base import AlphaSignal
from ..opportunity.candidate import Opportunity


class EnsembleScorer:
    def __init__(self, config: dict | None = None):
        self.config = config or {}
        self.min_confidence = self.config.get("ensemble", {}).get("min_confidence", 0.45)
        self.allow_experimental_in_live = self.config.get("ensemble", {}).get("allow_experimental_in_live", False)

    def score(
        self,
        signals: List[AlphaSignal],
        pair: str,
        regime: str = "unknown",
        liquidity_score: float = 0.5,
    ) -> List[Opportunity]:
        if not signals:
            return []

        # Separate live-eligible vs shadow
        live_signals = []
        shadow_signals = []
        for s in signals:
            if s.is_experimental or s.reconstructed:
                if self.allow_experimental_in_live:
                    live_signals.append(s)
                else:
                    shadow_signals.append(s)
            else:
                live_signals.append(s)

        opportunities = []

        # Live opportunity (only from non-experimental)
        if live_signals:
            opp = self._aggregate(live_signals, pair, regime, liquidity_score, shadow=False)
            if opp:
                opportunities.append(opp)

        # Shadow opportunity (for diagnostics / missed-opportunity analysis)
        if shadow_signals:
            shadow_opp = self._aggregate(shadow_signals, pair, regime, liquidity_score, shadow=True)
            if shadow_opp:
                opportunities.append(shadow_opp)

        return opportunities

    def _aggregate(
        self,
        signals: List[AlphaSignal],
        pair: str,
        regime: str,
        liquidity_score: float,
        shadow: bool,
    ) -> Opportunity | None:
        # Confidence-weighted average direction
        total_w = 0.0
        weighted_dir = 0.0
        total_edge = 0.0
        alphas = []

        for s in signals:
            if not s.is_actionable(self.min_confidence):
                continue
            w = s.confidence
            weighted_dir += s.direction * w
            total_w += w
            total_edge += s.edge_estimate_bps * w
            alphas.append(s.alpha_id)

        if total_w < 1e-6:
            return None

        direction = weighted_dir / total_w
        score = abs(direction) * (total_w / len(signals))  # simple ensemble strength
        edge = total_edge / total_w

        return Opportunity(
            pair=pair,
            direction=float(np.clip(direction, -1, 1)),
            ensemble_score=float(score),
            expected_value_bps=float(edge),
            contributing_alphas=alphas,
            regime=regime,
            liquidity_score=liquidity_score,
            shadow=shadow,
        )
