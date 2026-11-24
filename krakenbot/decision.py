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
from typing import Optional
import math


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
    
    # Calculate volatility relative to price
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


def should_trade(regime: str, confidence: float = 0.5) -> bool:
    """
    Determine if trading should proceed based on regime and confidence.
    
    Args:
        regime: Market regime
        confidence: Confidence score (0.0 to 1.0)
        
    Returns:
        True if trading should proceed
    """
    # Never trade in low liquidity
    if regime == 'low_liquidity':
        return False
    
    # Require higher confidence for high volatility
    if regime == 'high_vol':
        return confidence >= 0.7
    
    # Standard confidence threshold
    return confidence >= confidence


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
            weight = self.weights.get(signal.name, 1.0 / len(signals))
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
