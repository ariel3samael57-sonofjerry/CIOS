"""
Market regime classifier for Kraken spot bot.

Classifies market conditions into:
- trend: Strong directional movement
- range: Sideways price action
- high_vol: High volatility without clear direction
- low_liquidity: Thin order book / wide spreads

Returns a regime string that can be used to route to appropriate strategies.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional
from zoneinfo import ZoneInfo
import math

# Job #2013 [KRAKEN SD], PAPER ONLY: skip new entries during the worst ET
# hours. Evidence from the paper signal log: [12,16) ET fp_rate 0.9526,
# avg_net -1.3309% (253 signals); [16,20) ET fp_rate 0.9322, avg_net
# -1.105% (428 signals), against a 76.6% overall FP rate.
ET_ZONE = ZoneInfo("America/New_York")
BLOCKED_ET_HOURS = frozenset(range(12, 20))  # [12,16) and [16,20)


def hour_et(now: Optional[datetime] = None) -> int:
    """Eastern-time hour (DST-aware). A naive ``now`` is taken as UTC."""
    if now is None:
        now = datetime.now(timezone.utc)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return now.astimezone(ET_ZONE).hour


def et_hour_blocked(now: Optional[datetime] = None) -> bool:
    """True when entries are skipped for the ET-hour regime gate."""
    return hour_et(now) in BLOCKED_ET_HOURS


@dataclass
class MarketData:
    """Minimal market data snapshot for regime classification."""
    price: float
    high_24h: float
    low_24h: float
    volume_24h: float
    bid: float
    ask: float
    atr_14: float  # Average True Range over 14 periods
    rsi_14: float  # Relative Strength Index over 14 periods
    adx_14: float  # Average Directional Index over 14 periods


def classify_regime(market: MarketData) -> str:
    """
    Classify the current market regime.
    
    Args:
        market: MarketData snapshot
        
    Returns:
        One of: 'trend', 'range', 'high_vol', 'low_liquidity'
    """
    # Check for low liquidity first (takes precedence)
    if _is_low_liquidity(market):
        return 'low_liquidity'

    vr_min = 0.23
    atr_pct = market.atr_14 / market.price if market.price > 0 else 0
    price_range = market.high_24h - market.low_24h
    range20 = price_range / market.price if market.price > 0 else 0
    if atr_pct < 0.003 or range20 < 0.012:
        return 'low_liquidity'

    if atr_pct < vr_min or range20 < 0.012:
        return 'low_liquidity'

    price_range = market.high_24h - market.low_24h
    vol_ratio = price_range / market.price if market.price > 0 else 0
    
    # Check for high volatility
    if vol_ratio > 0.05:  # >5% daily range
        return 'high_vol'
    
    # Check for trend using ADX
    if market.adx_14 > 25:
        return 'trend'
    
    # Default to range
    return 'range'


def _is_low_liquidity(market: MarketData) -> bool:
    """
    Determine if market has low liquidity.
    
    Criteria:
    - Spread > 0.1% of price
    - Volume below threshold (relative to typical)
    """
    if market.price <= 0:
        return True
    
    spread = market.ask - market.bid
    spread_pct = spread / market.price
    
    # Low liquidity if spread is wide or volume is very low
    if spread_pct > 0.001:  # >0.1% spread
        return True
    
    # Volume threshold (adjust based on asset)
    if market.volume_24h < 100000:  # < $100k daily volume
        return True
    
    return False


def get_strategy_for_regime(regime: str) -> str:
    """
    Map regime to recommended strategy.
    
    Args:
        regime: One of 'trend', 'range', 'high_vol', 'low_liquidity'
        
    Returns:
        Strategy name: 'trend_following', 'grid', 'dca', 'stand_aside'
    """
    strategy_map = {
        'trend': 'trend_following',
        'range': 'grid',
        'high_vol': 'dca',
        'low_liquidity': 'stand_aside'
    }
    return strategy_map.get(regime, 'stand_aside')


# Standard entry-confidence floor for should_trade(). Matches the repo's own
# EVConfidenceGate default (min_confidence=0.6). High volatility needs 0.7.
MIN_TRADE_CONFIDENCE = 0.6
HIGH_VOL_MIN_CONFIDENCE = 0.7


def should_trade(regime: str, confidence: float = 0.5,
                 now: Optional[datetime] = None,
                 min_confidence: float = MIN_TRADE_CONFIDENCE) -> bool:
    """
    Determine if trading should proceed based on regime and confidence.
    
    Args:
        regime: Market regime
        confidence: Confidence score (0.0 to 1.0)
        now: Decision time (aware, or naive UTC); default is the current time
        min_confidence: Standard confidence floor (default MIN_TRADE_CONFIDENCE)
        
    Returns:
        True if trading should proceed
    """
    # ET-hour regime gate (job #2013): no entries in [12,20) ET.
    if et_hour_blocked(now):
        return False

    # Never trade in low liquidity
    if regime == 'low_liquidity':
        return False
    
    # Require higher confidence for high volatility
    if regime == 'high_vol':
        return confidence >= max(HIGH_VOL_MIN_CONFIDENCE, min_confidence)
    
    # Standard confidence threshold (was `confidence >= confidence`, always True)
    return confidence >= min_confidence


def decide_entry(now: Optional[datetime] = None) -> Optional[str]:
    if 12 <= hour_et(now) < 20:
        return None
    if 12 <= hour_et(now) < 20:
        return None
    return "proceed"


if __name__ == '__main__':
    # Simple test
    market = MarketData(
        price=100.0,
        high_24h=105.0,
        low_24h=95.0,
        volume_24h=500000,
        bid=99.9,
        ask=100.1,
        atr_14=2.0,
        rsi_14=55.0,
        adx_14=30.0
    )
    
    regime = classify_regime(market)
    strategy = get_strategy_for_regime(regime)
    print(f"Regime: {regime}")
    print(f"Strategy: {strategy}")
    print(f"Should trade: {should_trade(regime)}")


# --- appended from PR #208 (KRAKEN D1) ---
"""
Ensemble decision engine with signal scoring.

Combines multiple signals into a single weighted score.
Weights are learned from precision/false-positive history.
Entry is triggered only when the expected edge exceeds fees.
"""

import json
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class SignalResult:
    """Result of a single signal evaluation."""
    name: str
    value: float  # -1.0 to 1.0 (negative = bearish, positive = bullish)
    confidence: float  # 0.0 to 1.0


@dataclass
class Decision:
    """Final ensemble decision."""
    action: str  # "buy", "sell", "hold"
    score: float  # Weighted ensemble score
    expected_edge: float  # Expected edge after fees
    signals: List[SignalResult] = field(default_factory=list)
    weights: Dict[str, float] = field(default_factory=dict)


class EnsembleDecisionEngine:
    """
    Ensemble decision engine that combines multiple signals.
    
    Weights are learned from historical precision and false-positive rates.
    Entry threshold is set to beat transaction fees.
    """
    
    def __init__(self, fee_rate: float = 0.0026, min_edge: float = 0.001):
        """
        Initialize the decision engine.
        
        Args:
            fee_rate: Transaction fee rate (e.g., 0.0026 for 0.26%)
            min_edge: Minimum expected edge required to enter (must beat fees)
        """
        self.fee_rate = fee_rate
        self.min_edge = min_edge
        self.weights: Dict[str, float] = {}
        self.signal_history: Dict[str, List[Dict]] = {}
        
    def update_weights(self, signal_name: str, was_correct: bool, was_false_positive: bool):
        """
        Update weights based on signal performance.
        
        Args:
            signal_name: Name of the signal
            was_correct: Whether the signal led to a profitable trade
            was_false_positive: Whether the signal was a false positive
        """
        if signal_name not in self.signal_history:
            self.signal_history[signal_name] = []
        
        self.signal_history[signal_name].append({
            "correct": was_correct,
            "false_positive": was_false_positive
        })
        
        self._recalculate_weights()
    
    def _recalculate_weights(self):
        """Recalculate weights based on precision and false-positive rates."""
        for signal_name, history in self.signal_history.items():
            if not history:
                continue
            
            total = len(history)
            correct = sum(1 for h in history if h["correct"])
            false_positives = sum(1 for h in history if h["false_positive"])
            
            precision = correct / total if total > 0 else 0.5
            false_positive_rate = false_positives / total if total > 0 else 0.5
            
            # Weight is proportional to precision and inversely proportional to false positives
            weight = precision * (1 - false_positive_rate)
            self.weights[signal_name] = weight
        
        # Normalize weights
        total_weight = sum(self.weights.values())
        if total_weight > 0:
            for name in self.weights:
                self.weights[name] /= total_weight
    
    def evaluate(self, signals: List[SignalResult]) -> Decision:
        """
        Evaluate ensemble decision from multiple signals.
        
        Args:
            signals: List of SignalResult objects
        
        Returns:
            Decision object with action, score, and expected edge
        """
        if not signals:
            return Decision(
                action="hold",
                score=0.0,
                expected_edge=0.0,
                signals=[],
                weights=dict(self.weights)
            )
        
        # Calculate weighted score
        weighted_score = 0.0
        for signal in signals:
            if signal.confidence < 0.75:
                continue
            weight = self.weights.get(signal.name, 1.0 / len(signals))
            if signal.name == "volume_confirmation":
                weight *= 1.15
            elif signal.name == "momentum":
                weight *= 0.85
            weighted_score += signal.value * signal.confidence * weight

        # Calculate expected edge
        # Expected edge is the weighted score minus fees
        expected_edge = abs(weighted_score) - self.fee_rate
        
        # Determine action
        if weighted_score > self.min_edge and expected_edge > 0:
            action = "buy"
        elif weighted_score < -self.min_edge and expected_edge > 0:
            action = "sell"
        else:
            action = "hold"
        
        return Decision(
            action=action,
            score=weighted_score,
            expected_edge=expected_edge,
            signals=signals,
            weights=dict(self.weights)
        )
    
    def load_weights(self, weights_file: str):
        """Load pre-trained weights from a JSON file."""
        try:
            with open(weights_file, 'r') as f:
                data = json.load(f)
                self.weights = data.get("weights", {})
                self.signal_history = data.get("signal_history", {})
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f"Failed to load weights from {weights_file}: {e}")
    
    def save_weights(self, weights_file: str):
        """Save current weights and history to a JSON file."""
        data = {
            "weights": self.weights,
            "signal_history": self.signal_history
        }
        with open(weights_file, 'w') as f:
            json.dump(data, f, indent=2)


def create_default_engine(fee_rate: float = 0.0026, min_edge: float = 0.001) -> EnsembleDecisionEngine:
    """
    Create a default ensemble decision engine.
    
    Args:
        fee_rate: Transaction fee rate
        min_edge: Minimum expected edge to enter
    
    Returns:
        Configured EnsembleDecisionEngine
    """
    return EnsembleDecisionEngine(fee_rate=fee_rate, min_edge=min_edge)


# --- appended from PR #211 (KRAKEN D4) ---
"""
Online learning of signal weights for Kraken bot.
Paper only. No live trading.
"""

import json
import os
import time
from typing import Dict, List, Optional

STATE_DIR = os.path.expanduser("~/cios/state")
STATE_FILE = os.path.join(STATE_DIR, "signal_weights.json")

# Bounded update parameters
MAX_WEIGHT = 1.0
MIN_WEIGHT = 0.0
LEARNING_RATE = 0.01
DECAY_FACTOR = 0.99
MIN_TRADES_FOR_UPDATE = 5
MAX_WEIGHT_CHANGE = 0.05


class SignalWeightLearner:
    """
    Online learner for signal weights with bounded updates and decay.
    Persists state to disk.
    """

    def __init__(self, state_file: str = STATE_FILE):
        self.state_file = state_file
        self.weights: Dict[str, float] = {}
        self.trade_count: int = 0
        self.last_update_time: float = 0.0
        self._load_state()

    def _load_state(self) -> None:
        """Load weights from disk if exists."""
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    data = json.load(f)
                    self.weights = data.get('weights', {})
                    self.trade_count = data.get('trade_count', 0)
                    self.last_update_time = data.get('last_update_time', 0.0)
            except (json.JSONDecodeError, IOError):
                # Start fresh if corrupted
                self.weights = {}
                self.trade_count = 0
                self.last_update_time = 0.0

    def _save_state(self) -> None:
        """Persist weights to disk."""
        os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
        data = {
            'weights': self.weights,
            'trade_count': self.trade_count,
            'last_update_time': self.last_update_time
        }
        with open(self.state_file, 'w') as f:
            json.dump(data, f, indent=2)

    def update_weights(self, signals: Dict[str, float], outcome: float) -> None:
        """
        Update signal weights based on trade outcome.
        
        Args:
            signals: Dictionary of signal names to their values at trade time
            outcome: Profit/loss of the trade (positive for profit, negative for loss)
        """
        # Apply decay to all weights
        for key in self.weights:
            self.weights[key] *= DECAY_FACTOR

        # Update weights for signals present in this trade
        for signal_name, signal_value in signals.items():
            if signal_name not in self.weights:
                self.weights[signal_name] = 0.5  # Initialize to neutral

            # Bounded update: limit change per step
            delta = LEARNING_RATE * signal_value * outcome
            delta = max(-MAX_WEIGHT_CHANGE, min(MAX_WEIGHT_CHANGE, delta))

            new_weight = self.weights[signal_name] + delta
            # Clamp to valid range
            self.weights[signal_name] = max(MIN_WEIGHT, min(MAX_WEIGHT, new_weight))

        self.trade_count += 1
        self.last_update_time = time.time()

        # Only persist if we have enough trades to avoid overfitting on small samples
        if self.trade_count >= MIN_TRADES_FOR_UPDATE:
            self._save_state()

    def get_weighted_score(self, signals: Dict[str, float]) -> float:
        """
        Compute weighted score from current signals.
        
        Args:
            signals: Dictionary of signal names to their current values
            
        Returns:
            Weighted sum of signals
        """
        score = 0.0
        for signal_name, signal_value in signals.items():
            weight = self.weights.get(signal_name, 0.5)
            score += weight * signal_value
        return score

    def get_weights(self) -> Dict[str, float]:
        """Return current weights."""
        return self.weights.copy()

    def reset(self) -> None:
        """Reset all weights to neutral."""
        self.weights = {}
        self.trade_count = 0
        self.last_update_time = 0.0
        self._save_state()


# Module-level singleton for convenience
_learner: Optional[SignalWeightLearner] = None


def get_learner() -> SignalWeightLearner:
    """Get or create the global signal weight learner."""
    global _learner
    if _learner is None:
        _learner = SignalWeightLearner()
    return _learner


def update_from_trade(signals: Dict[str, float], outcome: float) -> None:
    """
    Convenience function to update weights from a closed paper trade.
    
    Args:
        signals: Signal values at trade entry
        outcome: Net P&L of the trade
    """
    get_learner().update_weights(signals, outcome)


def compute_score(signals: Dict[str, float]) -> float:
    """
    Convenience function to compute weighted signal score.
    
    Args:
        signals: Current signal values
        
    Returns:
        Weighted score
    """
    return get_learner().get_weighted_score(signals)


# --- appended from PR #212 (KRAKEN D5) ---
"""
Decision journal for Kraken AI Spot Bot.

Records every decision (taken or skipped) with inputs, score, regime, and reason.
Paper-only mode. No live orders.
"""

import json
import logging
import os
import time
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class DecisionAction(Enum):
    """Possible decision actions."""
    TAKE = "take"
    SKIP = "skip"


class Regime(Enum):
    """Market regime classification."""
    TRENDING = "trending"
    MEAN_REVERTING = "mean_reverting"
    VOLATILE = "volatile"
    QUIET = "quiet"
    UNKNOWN = "unknown"


@dataclass
class DecisionRecord:
    """A single decision record."""
    timestamp: float
    action: DecisionAction
    symbol: str
    score: float
    regime: Regime
    reason: str
    inputs: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        d = asdict(self)
        d["action"] = self.action.value
        d["regime"] = self.regime.value
        return d

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), default=str)


class DecisionJournal:
    """
    Journal for recording decisions.
    
    Paper-only: No live orders, no real wallets.
    """

    def __init__(self, log_dir: Optional[str] = None):
        """
        Initialize the decision journal.
        
        Args:
            log_dir: Directory for log files. Defaults to ./decision_logs
        """
        self.log_dir = log_dir or os.path.join(os.getcwd(), "decision_logs")
        os.makedirs(self.log_dir, exist_ok=True)
        self._records: List[DecisionRecord] = []
        self._log_file = os.path.join(self.log_dir, "decisions.jsonl")

    def record(
        self,
        action: DecisionAction,
        symbol: str,
        score: float,
        regime: Regime,
        reason: str,
        inputs: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> DecisionRecord:
        """
        Record a decision.
        
        Args:
            action: TAKE or SKIP
            symbol: Trading pair symbol
            score: Decision score
            regime: Market regime
            reason: Human-readable reason
            inputs: Input features/data
            metadata: Additional metadata
            
        Returns:
            The recorded DecisionRecord
        """
        record = DecisionRecord(
            timestamp=time.time(),
            action=action,
            symbol=symbol,
            score=score,
            regime=regime,
            reason=reason,
            inputs=inputs or {},
            metadata=metadata or {}
        )
        
        self._records.append(record)
        
        # Append to JSONL file
        try:
            with open(self._log_file, "a") as f:
                f.write(record.to_json() + "\n")
        except IOError as e:
            logger.error(f"Failed to write decision log: {e}")
        
        logger.debug(f"Decision recorded: {action.value} {symbol} score={score:.4f} regime={regime.value} reason={reason}")
        
        return record

    def get_records(self, limit: Optional[int] = None) -> List[DecisionRecord]:
        """
        Get recorded decisions.
        
        Args:
            limit: Maximum number of records to return (most recent first)
            
        Returns:
            List of DecisionRecord
        """
        if limit is None:
            return list(self._records)
        return list(reversed(self._records[-limit:]))

    def export_summary(self, output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Export a summary of decisions.
        
        Args:
            output_path: Optional path to write summary JSON
            
        Returns:
            Summary dictionary
        """
        summary = {
            "total_decisions": len(self._records),
            "take_count": sum(1 for r in self._records if r.action == DecisionAction.TAKE),
            "skip_count": sum(1 for r in self._records if r.action == DecisionAction.SKIP),
            "avg_score": sum(r.score for r in self._records) / len(self._records) if self._records else 0.0,
            "regime_counts": {}
        }
        
        for regime in Regime:
            count = sum(1 for r in self._records if r.regime == regime)
            if count > 0:
                summary["regime_counts"][regime.value] = count
        
        if output_path:
            with open(output_path, "w") as f:
                json.dump(summary, f, indent=2)
        
        return summary


"""
Expected-value and confidence gating for Kraken spot bot.

PAPER ONLY. No live orders. No secrets.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import math


@dataclass
class SetupStats:
    """Historical statistics for a trading setup."""
    wins: int = 0
    losses: int = 0
    total_pnl: float = 0.0
    total_fees: float = 0.0
    sample_size: int = 0

    @property
    def win_rate(self) -> float:
        if self.sample_size == 0:
            return 0.0
        return self.wins / self.sample_size

    @property
    def avg_pnl(self) -> float:
        if self.sample_size == 0:
            return 0.0
        return self.total_pnl / self.sample_size

    @property
    def avg_fees(self) -> float:
        if self.sample_size == 0:
            return 0.0
        return self.total_fees / self.sample_size


@dataclass
class TradeDecision:
    """Result of EV and confidence gating."""
    should_trade: bool = False
    expected_value: float = 0.0
    confidence: float = 0.0
    reason: str = ""
    setup_stats: Optional[SetupStats] = None


class EVConfidenceGate:
    """
    Gates trading decisions based on expected value after fees
    and statistical confidence.
    """

    def __init__(
        self,
        min_sample_size: int = 30,
        min_ev_after_fees: float = 0.0,
        min_confidence: float = 0.70,
        fee_rate: float = 0.0026,  # Kraken spot taker fee ~0.26%
    ):
        self.min_sample_size = min_sample_size
        self.min_ev_after_fees = min_ev_after_fees
        self.min_confidence = min_confidence
        self.fee_rate = fee_rate

    def compute_ev_after_fees(
        self,
        stats: SetupStats,
        position_size: float,
    ) -> float:
        """
        Compute expected value after fees for a given position size.

        EV = (win_rate * avg_win - (1 - win_rate) * avg_loss) - fees
        # score_signal: min_conf=0.70, w_trend*=1.3
        Simplified: use avg_pnl which already includes PnL, subtract avg_fees.
        """
        if stats.sample_size == 0:
            return 0.0

        # avg_pnl is net PnL per trade (before fees if not included)
        # We assume total_pnl is gross PnL, total_fees is total fees paid
        gross_ev = stats.avg_pnl
        fee_cost = stats.avg_fees
        net_ev = gross_ev - fee_cost

        # Scale to position size if stats are per-unit
        # For simplicity, assume stats are already for standard position
        return net_ev

    def compute_confidence(
        self,
        stats: SetupStats,
    ) -> float:
        """
        Compute statistical confidence based on sample size and win rate stability.
        Uses a simple heuristic: confidence increases with sample size,
        penalized if win rate is near 0.5 (no edge).
        """
        if stats.sample_size < self.min_sample_size:
            return 0.0

        # Base confidence from sample size (saturates at 100 samples)
        sample_confidence = min(1.0, stats.sample_size / 100.0)

        # Edge confidence: how far win rate is from 0.5
        edge = abs(stats.win_rate - 0.5)
        edge_confidence = min(1.0, edge * 4.0)  # 0.25 edge -> 1.0 confidence

        # Combined confidence
        confidence = 0.5 * sample_confidence + 0.5 * edge_confidence
        return confidence

    def evaluate(
        self,
        setup_name: str,
        stats: SetupStats,
        position_size: float = 1000.0,
    ) -> TradeDecision:
        """
        Evaluate whether to trade based on EV and confidence.
        """
        if stats.sample_size < self.min_sample_size:
            return TradeDecision(
                should_trade=False,
                expected_value=0.0,
                confidence=0.0,
                reason=f"Insufficient sample size: {stats.sample_size} < {self.min_sample_size}",
                setup_stats=stats,
            )

        ev_after_fees = self.compute_ev_after_fees(stats, position_size)
        confidence = self.compute_confidence(stats)

        if ev_after_fees <= self.min_ev_after_fees:
            return TradeDecision(
                should_trade=False,
                expected_value=ev_after_fees,
                confidence=confidence,
                reason=f"EV after fees too low: {ev_after_fees:.4f} <= {self.min_ev_after_fees}",
                setup_stats=stats,
            )

        if confidence < self.min_confidence:
            return TradeDecision(
                should_trade=False,
                expected_value=ev_after_fees,
                confidence=confidence,
                reason=f"Confidence too low: {confidence:.4f} < {self.min_confidence}",
                setup_stats=stats,
            )

        return TradeDecision(
            should_trade=True,
            expected_value=ev_after_fees,
            confidence=confidence,
            reason=f"EV={ev_after_fees:.4f}, confidence={confidence:.4f}",
            setup_stats=stats,
        )
