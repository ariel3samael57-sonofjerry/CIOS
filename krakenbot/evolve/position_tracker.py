"""Position tracker with average cost and PnL calculation."""

from __future__ import annotations

from typing import Any


class PositionTracker:
    """Track position, average cost, realized and unrealized PnL."""

    __slots__ = ("quantity", "avg_cost", "realized")

    def __init__(self) -> None:
        self.quantity: int = 0
        self.avg_cost: float = 0.0
        self.realized: float = 0.0

    def _validate_qty_price(self, qty: int, price: float) -> None:
        if qty <= 0:
            raise ValueError("quantity must be > 0")
        if price < 0:
            raise ValueError("price must be >= 0")

    def buy(self, qty: int, price: float) -> None:
        """Increase position and recalculate average cost."""
        self._validate_qty_price(qty, price)
        total_cost = self.avg_cost * self.quantity + qty * price
        self.quantity += qty
        self.avg_cost = total_cost / self.quantity if self.quantity else 0.0

    def sell(self, qty: int, price: float) -> None:
        """Reduce position, record realized PnL."""
        self._validate_qty_price(qty, price)
        if qty > self.quantity:
            raise ValueError("cannot sell more than held")
        self.realized += qty * (price - self.avg_cost)
        self.quantity -= qty
        if self.quantity == 0:
            self.avg_cost = 0.0

    def unrealized(self, price: float) -> float:
        """Calculate unrealized PnL at given market price."""
        if price < 0:
            raise ValueError("price must be >= 0")
        return self.quantity * (price - self.avg_cost)


if __name__ == "__main__":
    # Self‑test vectors
    pt = PositionTracker()
    pt.buy(10, 100)
    pt.buy(10, 110)
    assert pt.quantity == 20
    assert abs(pt.avg_cost - 105.0) < 1e-9

    pt.sell(5, 120)
    assert abs(pt.realized - 75.0) < 1e-9
    assert pt.quantity == 15

    assert abs(pt.unrealized(130) - 375.0) < 1e-9

    # Error cases
    try:
        pt.sell(16, 120)
        assert False, "expected ValueError for oversell"
    except ValueError:
        pass

    for func in (pt.buy, pt.sell):
        try:
            func(0, 100)
            assert False, "expected ValueError for non‑positive qty"
        except ValueError:
            pass
        try:
            func(1, -1)
            assert False, "expected ValueError for negative price"
        except ValueError:
            pass

    print("PASS")
