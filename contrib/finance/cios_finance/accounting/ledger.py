"""FIFO tax ledger.

Merges GQS V1 ``TaxAccountant`` (FIFO_CLOSE rows, 20 % provision on gains
only), GQS V2/V3/V4 accountants and NeoCortex V3 ``SovereignAccountant``.

Fixes against the originals:
* V3 used ``datetime`` and NeoCortex used ``os`` without importing them.
* NeoCortex set ``tax_basis = qty * price * 0.22``, i.e. a tax on the whole
  notional of every trade, not on the gain.
* V4 taxed ``profit_usd * 0.20`` even when profit was negative.
* V1 ``main.py`` logged a fabricated trade (sell at price * 1.01) whenever
  confidence was high; only real fills reach this ledger now.
The CSV is written with the standard ``csv`` module (no pandas) and the
provision is an estimate, not tax advice.
"""

from __future__ import annotations

import csv
import os
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Deque, Dict, List, Optional

FIELDS = ["timestamp", "asset", "venue", "type", "qty", "buy_price", "sell_price", "fee",
          "capital_gain_usd", "tax_provision", "mode"]


@dataclass
class Lot:
    qty: float
    price: float
    fee: float = 0.0


class TaxLedger:
    def __init__(self, path: str | os.PathLike | None = None, tax_rate: float = 0.20):
        self.path = Path(path) if path else None
        self.tax_rate = tax_rate
        self.lots: Dict[str, Deque[Lot]] = defaultdict(deque)
        self.rows: List[dict] = []

    def buy(self, asset: str, qty: float, price: float, fee: float = 0.0) -> None:
        self.lots[asset].append(Lot(qty, price, fee))

    def sell(self, asset: str, qty: float, price: float, fee: float = 0.0,
             venue: str = "paper", mode: str = "paper", ts: Optional[datetime] = None) -> dict:
        """Close ``qty`` FIFO; returns the realised-gain row."""
        remaining, cost, buy_fees = qty, 0.0, 0.0
        q = self.lots[asset]
        while remaining > 1e-12 and q:
            lot = q[0]
            take = min(lot.qty, remaining)
            cost += take * lot.price
            buy_fees += lot.fee * (take / lot.qty) if lot.qty else 0.0
            lot.fee -= lot.fee * (take / lot.qty) if lot.qty else 0.0
            lot.qty -= take
            remaining -= take
            if lot.qty <= 1e-12:
                q.popleft()
        if remaining > 1e-12:
            raise ValueError(f"selling {qty} {asset} but only {qty - remaining} held")
        gain = qty * price - cost - fee - buy_fees
        row = {
            "timestamp": (ts or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
            "asset": asset, "venue": venue, "type": "FIFO_CLOSE", "qty": qty,
            "buy_price": cost / qty if qty else 0.0, "sell_price": price, "fee": fee + buy_fees,
            "capital_gain_usd": round(gain, 8),
            "tax_provision": round(gain * self.tax_rate, 8) if gain > 0 else 0.0,
            "mode": mode,
        }
        self.rows.append(row)
        self._append(row)
        return row

    def _append(self, row: dict) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        new = not self.path.exists()
        with self.path.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)

    def realised(self) -> float:
        return sum(r["capital_gain_usd"] for r in self.rows)

    def provision(self) -> float:
        return sum(r["tax_provision"] for r in self.rows)
