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
