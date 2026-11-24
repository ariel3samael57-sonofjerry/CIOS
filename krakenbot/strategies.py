"""
Grid trading strategy for ranging markets.

Paper-only implementation. No live orders.
"""

from dataclasses import dataclass, field
from typing import List, Optional
import math


@dataclass
class GridConfig:
    """Configuration for the grid strategy."""
    lower_bound: float
    upper_bound: float
    num_levels: int
    order_size: float
    fee_rate: float  # e.g., 0.0026 for 0.26%

    def __post_init__(self):
        if self.lower_bound >= self.upper_bound:
            raise ValueError("lower_bound must be less than upper_bound")
        if self.num_levels < 2:
            raise ValueError("num_levels must be at least 2")
        if self.order_size <= 0:
            raise ValueError("order_size must be positive")
        if self.fee_rate < 0:
            raise ValueError("fee_rate must be non-negative")


@dataclass
class GridLevel:
    """A single grid level."""
    price: float
    side: str  # 'buy' or 'sell'
    size: float
    filled: bool = False


class GridStrategy:
    """
    Grid trading strategy for ranging markets.
    
    - Bounded range [lower_bound, upper_bound]
    - Fixed number of levels
    - Fee-aware spacing (spacing > round-trip fees)
    - Auto-disable on breakout (price exits range)
    """

    def __init__(self, config: GridConfig):
        self.config = config
        self.levels: List[GridLevel] = []
        self.active = True
        self._build_grid()

    def _build_grid(self):
        """Build grid levels with fee-aware spacing."""
        self.levels = []
        price_step = (self.config.upper_bound - self.config.lower_bound) / (self.config.num_levels - 1)
        
        # Check if spacing is sufficient to cover round-trip fees
        # Round-trip fee cost per trade = 2 * fee_rate * price
        # We need price_step > 2 * fee_rate * avg_price
        avg_price = (self.config.lower_bound + self.config.upper_bound) / 2
        min_step_for_fees = 2 * self.config.fee_rate * avg_price
        
        if price_step <= min_step_for_fees:
            raise ValueError(
                f"Grid spacing {price_step:.6f} is too small to cover round-trip fees "
                f"(min required: {min_step_for_fees:.6f}). Increase range or reduce levels."
            )

        for i in range(self.config.num_levels):
            price = self.config.lower_bound + i * price_step
            # Alternate buy/sell: even indices are buys, odd are sells
            side = 'buy' if i % 2 == 0 else 'sell'
            self.levels.append(GridLevel(
                price=price,
                side=side,
                size=self.config.order_size
            ))

    def on_price_update(self, current_price: float) -> List[GridLevel]:
        """
        Process a price update. Returns list of newly triggered levels.
        
        Auto-disables if price breaks out of the grid range.
        """
        if not self.active:
            return []

        # Check for breakout
        if current_price < self.config.lower_bound or current_price > self.config.upper_bound:
            self.active = False
            return []

        triggered = []
        for level in self.levels:
            if level.filled:
                continue
            
            # Trigger buy if price drops to or below level
            # Trigger sell if price rises to or above level
            if level.side == 'buy' and current_price <= level.price:
                level.filled = True
                triggered.append(level)
            elif level.side == 'sell' and current_price >= level.price:
                level.filled = True
                triggered.append(level)

        return triggered

    def reset(self):
        """Reset all levels to unfilled state."""
        for level in self.levels:
            level.filled = False
        self.active = True

    def is_active(self) -> bool:
        """Check if strategy is still active (not broken out)."""
        return self.active

    def get_open_levels(self) -> List[GridLevel]:
        """Get all unfilled levels."""
        return [l for l in self.levels if not l.filled]

    def get_filled_levels(self) -> List[GridLevel]:
        """Get all filled levels."""
        return [l for l in self.levels if l.filled]


def create_grid_strategy(
    lower_bound: float,
    upper_bound: float,
    num_levels: int,
    order_size: float,
    fee_rate: float = 0.0026
) -> GridStrategy:
    """Factory function to create a GridStrategy."""
    config = GridConfig(
        lower_bound=lower_bound,
        upper_bound=upper_bound,
        num_levels=num_levels,
        order_size=order_size,
        fee_rate=fee_rate
    )
    return GridStrategy(config)


# --- appended from PR #201 (KRAKEN F2) ---
"""
Kraken Bot Strategies: Signal Confluence and Chop/Regime Filter

Paper-only module. No live trading.
Requires >=2 agreeing signals for entry.
Skips entries in low-ADX/choppy regimes.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import math


@dataclass
class Signal:
    """Represents a single trading signal."""
    name: str
    direction: int  # 1 for long, -1 for short, 0 for neutral
    strength: float = 1.0  # 0.0 to 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RegimeState:
    """Represents the current market regime."""
    adx: float
    is_choppy: bool
    trend_strength: float  # 0.0 to 1.0


class SignalConfluenceFilter:
    """
    Filters signals based on confluence and market regime.
    
    Requirements:
    - At least 2 agreeing signals required for entry
    - Skip entries in low-ADX/choppy regimes
    - Measure false-positive rate before/after per signal
    """
    
    def __init__(self, min_signals: int = 2, min_adx: float = 20.0):
        """
        Initialize the confluence filter.
        
        Args:
            min_signals: Minimum number of agreeing signals required (default: 2)
            min_adx: Minimum ADX value to consider regime non-choppy (default: 20.0)
        """
        self.min_signals = min_signals
        self.min_adx = min_adx
        self._signal_stats: Dict[str, Dict[str, int]] = {}
    
    def _update_signal_stats(self, signal_name: str, was_correct: bool):
        """Update statistics for a signal's performance."""
        if signal_name not in self._signal_stats:
            self._signal_stats[signal_name] = {'total': 0, 'correct': 0}
        
        self._signal_stats[signal_name]['total'] += 1
        if was_correct:
            self._signal_stats[signal_name]['correct'] += 1
    
    def get_false_positive_rate(self, signal_name: str) -> float:
        """
        Get the false positive rate for a specific signal.
        
        Args:
            signal_name: Name of the signal
            
        Returns:
            False positive rate (0.0 to 1.0), or 0.0 if no data
        """
        stats = self._signal_stats.get(signal_name)
        if not stats or stats['total'] == 0:
            return 0.0
        
        false_positives = stats['total'] - stats['correct']
        return false_positives / stats['total']
    
    def assess_regime(self, adx: float) -> RegimeState:
        """
        Assess the current market regime based on ADX.
        
        Args:
            adx: Average Directional Index value
            
        Returns:
            RegimeState object describing the regime
        """
        is_choppy = adx < self.min_adx
        trend_strength = min(1.0, max(0.0, (adx - self.min_adx) / (50.0 - self.min_adx))) if adx >= self.min_adx else 0.0
        
        return RegimeState(
            adx=adx,
            is_choppy=is_choppy,
            trend_strength=trend_strength
        )
    
    def filter_signals(self, signals: List[Signal], adx: float) -> Optional[int]:
        """
        Filter signals based on confluence and regime.
        
        Args:
            signals: List of signals to evaluate
            adx: Current ADX value
            
        Returns:
            Direction (1 for long, -1 for short) if entry is allowed, None otherwise
        """
        # Assess regime
        regime = self.assess_regime(adx)
        
        # Skip entries in choppy regimes
        if regime.is_choppy:
            return None
        
        # Count agreeing signals by direction
        long_signals = [s for s in signals if s.direction == 1]
        short_signals = [s for s in signals if s.direction == -1]
        
        # Require minimum number of agreeing signals
        if len(long_signals) >= self.min_signals:
            return 1
        elif len(short_signals) >= self.min_signals:
            return -1
        
        return None
    
    def record_outcome(self, signals: List[Signal], direction: int, was_correct: bool):
        """
        Record the outcome of a trade for signal performance tracking.
        
        Args:
            signals: List of signals that were used
            direction: Direction of the trade (1 or -1)
            was_correct: Whether the trade was profitable
        """
        for signal in signals:
            if signal.direction == direction:
                self._update_signal_stats(signal.name, was_correct)


# Default instance for use in the bot
confluence_filter = SignalConfluenceFilter(min_signals=2, min_adx=20.0)
