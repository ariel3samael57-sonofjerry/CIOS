"""Slippage model simulator for the paper backtest engine (queue #687).

Paper fills at the signal price are free; real fills are not. This
module injects variable slippage costs into paper backtests so they
reflect realistic execution. Three models, all pure functions:

* ``fixed_bps``: a constant cost in basis points (e.g. 5 bps).
* ``spread``: cross a fraction of the quoted bid/ask spread
  (default half the spread — the usual taker cost).
* ``sqrt_impact``: square-root market impact — the cost grows with the
  square root of the order's share of average daily volume, plus half
  the spread. Large orders cost disproportionately more.

``SlippageModel.apply(price, side, ...)`` returns the execution price
a taker would actually get. Paper only, no network.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


def fixed_bps_slippage(price: float, bps: float, side: str = "buy") -> float:
    """Execution price after a fixed ``bps`` cost (buy pays up, sell gets less)."""
    if price <= 0:
        raise ValueError("price must be positive")
    if bps < 0:
        raise ValueError("bps must be non-negative")
    if side == "buy":
        return price * (1.0 + bps / 10_000.0)
    if side == "sell":
        return price * (1.0 - bps / 10_000.0)
    raise ValueError(f"unknown side {side!r}")


def spread_slippage(price: float, spread_frac: float, fraction: float = 0.5,
                    side: str = "buy") -> float:
    """Execution price crossing ``fraction`` of the quoted spread.

    ``spread_frac`` is (ask - bid) / mid. A taker crossing half the
    spread pays ``spread_frac / 2``; ``fraction=1`` pays the full spread.
    """
    if price <= 0:
        raise ValueError("price must be positive")
    if spread_frac < 0:
        raise ValueError("spread_frac must be non-negative")
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("fraction must be between 0 and 1")
    cost = spread_frac * fraction
    if side == "buy":
        return price * (1.0 + cost)
    if side == "sell":
        return price * (1.0 - cost)
    raise ValueError(f"unknown side {side!r}")


def sqrt_impact_slippage(price: float, qty: float, adv: float,
                         impact_coeff: float = 0.01, spread_frac: float = 0.0,
                         side: str = "buy") -> float:
    """Execution price with square-root market impact.

    ``qty`` / ``adv`` is the order's share of average daily volume;
    impact is ``impact_coeff * sqrt(qty / adv)`` on top of half the
    spread. Zero quantity costs only the spread.
    """
    if price <= 0:
        raise ValueError("price must be positive")
    if qty < 0 or adv <= 0:
        raise ValueError("qty must be non-negative and adv positive")
    if impact_coeff < 0 or spread_frac < 0:
        raise ValueError("impact_coeff and spread_frac must be non-negative")
    cost = impact_coeff * math.sqrt(qty / adv) + spread_frac / 2.0
    if side == "buy":
        return price * (1.0 + cost)
    if side == "sell":
        return price * (1.0 - cost)
    raise ValueError(f"unknown side {side!r}")


@dataclass
class SlippageModel:
    """One named slippage model for a paper backtest run.

    ``kind`` is ``fixed_bps``, ``spread`` or ``sqrt_impact``; the other
    fields are that model's parameters. :meth:`apply` is the single
    entry point the paper broker calls per fill.
    """

    kind: str = "fixed_bps"
    bps: float = 5.0
    spread_fraction: float = 0.5
    impact_coeff: float = 0.01

    def apply(self, price: float, side: str = "buy", qty: float | None = None,
              spread_frac: float | None = None, adv: float | None = None) -> float:
        if self.kind == "fixed_bps":
            return fixed_bps_slippage(price, self.bps, side)
        if self.kind == "spread":
            if spread_frac is None:
                raise ValueError("spread model needs spread_frac")
            return spread_slippage(price, spread_frac, self.spread_fraction, side)
        if self.kind == "sqrt_impact":
            if qty is None or adv is None:
                raise ValueError("sqrt_impact model needs qty and adv")
            return sqrt_impact_slippage(price, qty, adv, self.impact_coeff,
                                        spread_frac or 0.0, side)
        raise ValueError(f"unknown slippage kind {self.kind!r}")
