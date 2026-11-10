"""Paper broker: simulated fills, no network. The default order manager."""

from __future__ import annotations

import time
import uuid
from typing import Any, Dict, List


class PaperBroker:
    """Implements the ``LiveOrderManager`` protocol from integration.adapter."""

    def __init__(self, equity: float = 10_000.0, fee_rate: float = 0.0026,
                 prices: Dict[str, float] | None = None):
        self.equity = equity
        self.fee_rate = fee_rate
        self.prices = dict(prices or {})
        self.positions: Dict[str, Dict[str, float]] = {}
        self.fills: List[Dict[str, Any]] = []
        self.start_equity = equity

    def set_price(self, pair: str, price: float) -> None:
        self.prices[pair] = price

    def submit_intent(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        pair = intent["pair"]
        price = intent.get("limit_price") or self.prices.get(pair)
        if not price:
            return {"status": "rejected", "reason": "no_price"}
        notional = self.equity * float(intent["size_pct"])
        qty = notional / price
        fee = notional * self.fee_rate
        sign = 1 if intent["side"] == "buy" else -1
        pos = self.positions.setdefault(pair, {"qty": 0.0, "avg": 0.0})
        new_qty = pos["qty"] + sign * qty
        if pos["qty"] == 0 or (pos["qty"] > 0) == (sign > 0):
            pos["avg"] = (pos["avg"] * abs(pos["qty"]) + price * qty) / max(abs(new_qty), 1e-12)
        pos["qty"] = new_qty
        self.equity -= fee
        fill = {"fill_id": str(uuid.uuid4()), "intent_id": intent.get("intent_id"), "pair": pair,
                "side": intent["side"], "qty": qty, "price": price, "fee": fee, "ts": time.time(),
                "status": "filled", "mode": "paper"}
        self.fills.append(fill)
        return fill

    def get_open_positions(self) -> List[Dict[str, Any]]:
        return [{"pair": p, **v} for p, v in self.positions.items() if abs(v["qty"]) > 1e-12]

    def get_daily_pnl_pct(self) -> float:
        return (self.equity - self.start_equity) / self.start_equity
