"""Cross-exchange gap finder.

Merges GQS V3 ``ArbitrageEngine.find_gap`` (sync, one direction), the
``modules/arbitrage_v4`` import that GQS V4 ``main_v4.py`` referenced but
never shipped, and NeoCortex V3 ``main.run_asset_cycle`` (whose
``modules/connectors.ExchangeBridge`` was also never shipped).

Changes: both directions are checked, fees are subtracted from the gross
spread before comparing with ``min_spread``, and the result is a plain
``ArbGap``. Nothing here places orders; gaps go through the risk governor
and execution authority like any other opportunity.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class ArbGap:
    symbol: str
    buy_venue: str
    sell_venue: str
    buy_price: float
    sell_price: float
    gross_spread: float
    net_spread: float

    @property
    def side(self) -> str:  # GQS V3 naming
        return f"BUY_{self.buy_venue}_SELL_{self.sell_venue}"


def find_gap(symbol: str, ticker_a: dict[str, Any], ticker_b: dict[str, Any],
             venue_a: str = "A", venue_b: str = "B", taker_fee: float = 0.0026,
             min_spread: float = 0.005) -> Optional[ArbGap]:
    """Return the better profitable direction, or ``None``.

    ``ticker_*`` need ``bid`` and ``ask`` (the ccxt ``fetch_ticker`` shape).
    """
    best: Optional[ArbGap] = None
    for buy_v, buy_t, sell_v, sell_t in ((venue_a, ticker_a, venue_b, ticker_b),
                                         (venue_b, ticker_b, venue_a, ticker_a)):
        ask, bid = buy_t.get("ask"), sell_t.get("bid")
        if not ask or not bid or ask <= 0:
            continue
        gross = (bid - ask) / ask
        net = gross - 2 * taker_fee
        if net >= min_spread and (best is None or net > best.net_spread):
            best = ArbGap(symbol, buy_v, sell_v, float(ask), float(bid), float(gross), float(net))
    return best


class ArbitrageEngine:
    """Async wrapper over two connectors exposing ``fetch_ticker``."""

    def __init__(self, exch_a, exch_b, venue_a: str = "binance", venue_b: str = "kraken",
                 taker_fee: float = 0.0026, min_spread: float = 0.005):
        self.exch_a, self.exch_b = exch_a, exch_b
        self.venue_a, self.venue_b = venue_a, venue_b
        self.taker_fee, self.min_spread = taker_fee, min_spread

    async def find_gap(self, symbol: str) -> Optional[ArbGap]:
        t1 = await self.exch_a.fetch_ticker(symbol)
        t2 = await self.exch_b.fetch_ticker(symbol)
        return find_gap(symbol, t1, t2, self.venue_a, self.venue_b, self.taker_fee, self.min_spread)
