"""
Walk-forward full-cost model for forex trading.
Models corrected spread, swap, slippage, and LLM/compute cost per trade.
Missing cost raises IncompleteCostError, never treated as zero.
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass


class IncompleteCostError(ValueError):
    """Raised when a required cost component is missing."""
    pass


@dataclass(frozen=True)
class TradeCosts:
    """Individual cost components and their sum for a single trade."""
    spread_cost: float
    swap_cost: float
    slippage_cost: float
    compute_cost: float
    total_cost: float

    def __post_init__(self):
        if any(c < 0 for c in (self.spread_cost, self.swap_cost, self.slippage_cost, self.compute_cost)):
            raise ValueError("Cost components must be non-negative")
        expected_total = self.spread_cost + self.swap_cost + self.slippage_cost + self.compute_cost
        if abs(self.total_cost - expected_total) > 1e-10:
            raise ValueError(f"Total cost {self.total_cost} != sum of components {expected_total}")


def compute_spread_cost(
    bid: float,
    ask: float,
    position_size: float,
    direction: str,
) -> float:
    """
    Compute corrected spread cost.

    Args:
        bid: Bid price
        ask: Ask price
        position_size: Position size in base currency units
        direction: 'long' or 'short'

    Returns:
        Spread cost in quote currency

    Raises:
        IncompleteCostError: If any input is None or invalid
    """
    if bid is None or ask is None or position_size is None or direction is None:
        raise IncompleteCostError("Missing required input for spread cost")
    if bid <= 0 or ask <= 0 or position_size <= 0:
        raise IncompleteCostError("Prices and position size must be positive")
    if direction not in ('long', 'short'):
        raise IncompleteCostError(f"Invalid direction: {direction}")

    spread = ask - bid
    if spread < 0:
        raise IncompleteCostError("Bid cannot exceed ask")

    # Long pays ask, sells at bid -> pays spread
    # Short sells at bid, buys at ask -> pays spread
    return spread * position_size


def compute_swap_cost(
    swap_long: Optional[float],
    swap_short: Optional[float],
    position_size: float,
    direction: str,
    days_held: int,
) -> float:
    """
    Compute swap (rollover) cost.

    Args:
        swap_long: Swap points for long position (per lot per day)
        swap_short: Swap points for short position (per lot per day)
        position_size: Position size in lots
        direction: 'long' or 'short'
        days_held: Number of days position held

    Returns:
        Swap cost in account currency (positive = cost, negative = credit)

    Raises:
        IncompleteCostError: If required swap rate is missing
    """
    if position_size is None or direction is None or days_held is None:
        raise IncompleteCostError("Missing required input for swap cost")
    if position_size <= 0 or days_held < 0:
        raise IncompleteCostError("Position size must be positive, days_held non-negative")

    if direction == 'long':
        if swap_long is None:
            raise IncompleteCostError("swap_long required for long position")
        rate = swap_long
    elif direction == 'short':
        if swap_short is None:
            raise IncompleteCostError("swap_short required for short position")
        rate = swap_short
    else:
        raise IncompleteCostError(f"Invalid direction: {direction}")

    return rate * position_size * days_held


def compute_slippage_cost(
    expected_price: float,
    filled_price: float,
    position_size: float,
    direction: str,
) -> float:
    """
    Compute slippage cost.

    Args:
        expected_price: Expected execution price
        filled_price: Actual filled price
        position_size: Position size in base currency units
        direction: 'long' or 'short'

    Returns:
        Slippage cost in quote currency (always non-negative)

    Raises:
        IncompleteCostError: If any input is missing
    """
    if any(v is None for v in (expected_price, filled_price, position_size, direction)):
        raise IncompleteCostError("Missing required input for slippage cost")
    if expected_price <= 0 or filled_price <= 0 or position_size <= 0:
        raise IncompleteCostError("Prices and position size must be positive")
    if direction not in ('long', 'short'):
        raise IncompleteCostError(f"Invalid direction: {direction}")

    if direction == 'long':
        # Long buys at filled_price, expected to buy at expected_price
        slippage = filled_price - expected_price
    else:
        # Short sells at filled_price, expected to sell at expected_price
        slippage = expected_price - filled_price

    return max(0.0, slippage) * position_size


def compute_compute_cost(
    llm_api_calls: Optional[int],
    cost_per_api_call: Optional[float],
    local_compute_ms: Optional[int],
    cost_per_ms: Optional[float],
) -> float:
    """
    Compute LLM API or local compute cost per trade.

    Args:
        llm_api_calls: Number of LLM API calls for this trade
        cost_per_api_call: Cost per API call in USD
        local_compute_ms: Local compute time in milliseconds
        cost_per_ms: Cost per millisecond of local compute in USD

    Returns:
        Compute cost in USD

    Raises:
        IncompleteCostError: If neither API nor local compute costs are fully specified
    """
    api_cost = 0.0
    local_cost = 0.0
    has_api = llm_api_calls is not None and cost_per_api_call is not None
    has_local = local_compute_ms is not None and cost_per_ms is not None

    if not has_api and not has_local:
        raise IncompleteCostError("Either LLM API costs or local compute costs must be provided")

    if has_api:
        if llm_api_calls < 0 or cost_per_api_call < 0:
            raise IncompleteCostError("API call count and cost must be non-negative")
        api_cost = llm_api_calls * cost_per_api_call

    if has_local:
        if local_compute_ms < 0 or cost_per_ms < 0:
            raise IncompleteCostError("Compute time and cost must be non-negative")
        local_cost = local_compute_ms * cost_per_ms

    return api_cost + local_cost


def compute_total_trade_cost(
    bid: float,
    ask: float,
    position_size: float,
    direction: str,
    swap_long: Optional[float] = None,
    swap_short: Optional[float] = None,
    days_held: int = 0,
    expected_price: Optional[float] = None,
    filled_price: Optional[float] = None,
    llm_api_calls: Optional[int] = None,
    cost_per_api_call: Optional[float] = None,
    local_compute_ms: Optional[int] = None,
    cost_per_ms: Optional[float] = None,
) -> TradeCosts:
    """
    Compute all cost components for a trade and return structured result.

    Args:
        bid, ask: Current bid/ask prices
        position_size: Position size in base currency units
        direction: 'long' or 'short'
        swap_long, swap_short: Swap points per lot per day
        days_held: Days position held
        expected_price, filled_price: For slippage calculation
        llm_api_calls, cost_per_api_call: LLM API cost params
        local_compute_ms, cost_per_ms: Local compute cost params

    Returns:
        TradeCosts with all components and total

    Raises:
        IncompleteCostError: If any required cost component is missing
    """
    spread_cost = compute_spread_cost(bid, ask, position_size, direction)
    swap_cost = compute_swap_cost(swap_long, swap_short, position_size, direction, days_held)

    if expected_price is None or filled_price is None:
        raise IncompleteCostError("expected_price and filled_price required for slippage")
    slippage_cost = compute_slippage_cost(expected_price, filled_price, position_size, direction)

    compute_cost = compute_compute_cost(llm_api_calls, cost_per_api_call, local_compute_ms, cost_per_ms)

    total_cost = spread_cost + swap_cost + slippage_cost + compute_cost

    return TradeCosts(
        spread_cost=spread_cost,
        swap_cost=swap_cost,
        slippage_cost=slippage_cost,
        compute_cost=compute_cost,
        total_cost=total_cost,
    )


def _self_test() -> None:
    """Run self-tests."""
    # Test spread cost
    spread = compute_spread_cost(1.0850, 1.0852, 100000, 'long')
    assert abs(spread - 20.0) < 1e-10, f"Spread cost: {spread}"
    spread_short = compute_spread_cost(1.0850, 1.0852, 100000, 'short')
    assert abs(spread_short - 20.0) < 1e-10

    # Test swap cost
    swap = compute_swap_cost(-0.5, 0.3, 1.0, 'long', 3)
    assert abs(swap - (-1.5)) < 1e-10, f"Swap long: {swap}"
    swap_short = compute_swap_cost(-0.5, 0.3, 1.0, 'short', 3)
    assert abs(swap_short - 0.9) < 1e-10

    # Test slippage cost
    slip = compute_slippage_cost(1.0850, 1.0851, 100000, 'long')
    assert abs(slip - 10.0) < 1e-10, f"Slippage long: {slip}"
    slip_short = compute_slippage_cost(1.0850, 1.0849, 100000, 'short')
    assert abs(slip_short - 10.0) < 1e-10
    # No slippage when filled at or better than expected
    assert compute_slippage_cost(1.0850, 1.0849, 100000, 'long') == 0.0
    assert compute_slippage_cost(1.0850, 1.0851, 100000, 'short') == 0.0

    # Test compute cost
    api_cost = compute_compute_cost(2, 0.01, None, None)
    assert abs(api_cost - 0.02) < 1e-10
    local_cost = compute_compute_cost(None, None, 500, 0.000001)
    assert abs(local_cost - 0.0005) < 1e-10
    both_cost = compute_compute_cost(1, 0.01, 1000, 0.000001)
    assert abs(both_cost - 0.011) < 1e-10

    # Test missing compute cost raises
    try:
        compute_compute_cost(None, None, None, None)
        assert False, "Should have raised"
    except IncompleteCostError:
        pass

    # Test total trade cost
    costs = compute_total_trade_cost(
        bid=1.0850, ask=1.0852, position_size=100000, direction='long',
        swap_long=-0.5, swap_short=0.3, days_held=2,
        expected_price=1.0851, filled_price=1.0852,
        llm_api_calls=1, cost_per_api_call=0.01,
    )
    assert abs(costs.spread_cost - 20.0) < 1e-10
    assert abs(costs.swap_cost - (-1.0)) < 1e-10
    assert abs(costs.slippage_cost - 10.0) < 1e-10
    assert abs(costs.compute_cost - 0.01) < 1e-10
    assert abs(costs.total_cost - 29.01) < 1e-10

    # Test missing slippage raises
    try:
        compute_total_trade_cost(
            bid=1.0850, ask=1.0852, position_size=100000, direction='long',
            swap_long=-0.5, swap_short=0.3, days_held=2,
            expected_price=None, filled_price=1.0852,
            llm_api_calls=1, cost_per_api_call=0.01,
        )
        assert False, "Should have raised"
    except IncompleteCostError:
        pass

    # Test missing swap raises
    try:
        compute_total_trade_cost(
            bid=1.0850, ask=1.0852, position_size=100000, direction='long',
            swap_long=None, swap_short=0.3, days_held=2,
            expected_price=1.0851, filled_price=1.0852,
            llm_api_calls=1, cost_per_api_call=0.01,
        )
        assert False, "Should have raised"
    except IncompleteCostError:
        pass

    print("All self-tests passed")


if __name__ == "__main__":
    _self_test()
