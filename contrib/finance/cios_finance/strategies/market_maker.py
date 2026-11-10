"""Passive quotes (GQS V4 ``MarketMakerV4.provide_liquidity``).

The original priced quotes at ``best_bid * 0.9999`` / ``best_ask * 1.0001``
while its comment said "inside the spread"; those prices are outside it.
``quote`` returns both styles and never places orders (V4 had them
commented out). Quotes become intents only through the execution authority.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class Quote:
    symbol: str
    bid: float
    ask: float
    size: float


def quote(symbol: str, order_book: dict[str, Any], size: float = 0.01,
          offset: float = 0.0001, inside: bool = False) -> Optional[Quote]:
    bids, asks = order_book.get("bids") or [], order_book.get("asks") or []
    if not bids or not asks:
        return None
    best_bid, best_ask = float(bids[0][0]), float(asks[0][0])
    if best_ask <= best_bid:
        return None
    if inside:
        bid, ask = best_bid * (1 + offset), best_ask * (1 - offset)
        if bid >= ask:
            return None
    else:
        bid, ask = best_bid * (1 - offset), best_ask * (1 + offset)
    return Quote(symbol, bid, ask, size)
