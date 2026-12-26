"""Virtual paper account: cash and open positions, persisted across restarts.

Fixes the two known paper limits: sizing now uses this virtual balance
(fills reduce and increase it) instead of the real Kraken balance, and open
paper positions survive a restart. State is a small JSON file written
atomically next to the journal.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

DEFAULT_START = 1000.0
TAKER_FEE = 0.0026
MAKER_FEE = 0.0016  # paper-only maker rate (Kraken USD spot maker vs 0.26% taker)


def paper_fee(liquidity="taker"):
    """Paper simulator fee rate. Never used on a live order path."""
    return MAKER_FEE if liquidity == "maker" else TAKER_FEE


def qualify_maker_fill(side, limit_px, market_px, spread=None):
    """Simulate a post-only limit fill in the paper book.

    A buy (sell) is a maker only if the limit does not cross the market.
    With no spread, a limit at or below (above) last is a touching maker fill
    at the limit. Returns (filled, fill_px, liquidity).
    """
    try:
        limit_px = float(limit_px)
        market_px = float(market_px)
    except (TypeError, ValueError):
        return False, None, "taker"
    if limit_px <= 0 or market_px <= 0:
        return False, None, "taker"
    # Paper fee model: a non-crossing post-only limit is assumed to get the
    # queue and fills immediately at the limit (maker). Crossing is taker and
    # is rejected in maker-only mode (filled=False, liquidity="taker").
    if side == "buy":
        ask = market_px
        if spread is not None and float(spread) >= 0:
            ask = market_px * (1 + float(spread) / 2.0)
        if limit_px > ask:
            return False, None, "taker"
        return True, limit_px, "maker"
    bid = market_px
    if spread is not None and float(spread) >= 0:
        bid = market_px * (1 - float(spread) / 2.0)
    if limit_px < bid:
        return False, None, "taker"
    return True, limit_px, "maker"


class PaperBook:
    def __init__(self, path, start_cash: float | None = None):
        self.path = Path(path)
        self.start_cash = float(start_cash if start_cash is not None else DEFAULT_START)
        self.cash = self.start_cash
        self.positions = {}
        self.realized = 0.0
        self.fees = 0.0
        self.trades = 0
        self.wins = 0
        self.restored = False
        self.load()

    # ---- persistence ---------------------------------------------------
    def load(self) -> None:
        if not self.path.exists():
            return
        try:
            j = json.loads(self.path.read_text())
        except Exception:
            # Keep the unreadable file for inspection; start clean.
            os.replace(self.path, self.path.with_suffix(".corrupt-%d" % int(time.time())))
            return
        self.start_cash = float(j.get("start_cash", self.start_cash))
        self.cash = float(j.get("cash", self.start_cash))
        self.positions = {k: dict(v) for k, v in j.get("positions", {}).items()}
        self.realized = float(j.get("realized", 0.0))
        self.fees = float(j.get("fees", 0.0))
        self.trades = int(j.get("trades", 0))
        self.wins = int(j.get("wins", 0))
        self.restored = True

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({
            "version": 1, "start_cash": self.start_cash, "cash": self.cash,
            "positions": self.positions, "realized": self.realized, "fees": self.fees,
            "trades": self.trades, "wins": self.wins, "updated": time.time(),
        }, indent=1, sort_keys=True))
        os.replace(tmp, self.path)

    # ---- accounting ----------------------------------------------------
    def buy(self, pair: str, qty: float, price: float, fee: float, cl_ord_id=None,
            policy=None, liquidity=None, ts=None) -> bool:
        if qty <= 0 or price <= 0 or pair in self.positions:
            return False
        notional = qty * price
        f = notional * fee
        cost = notional + f
        if cost > self.cash + 1e-9:
            return False
        self.cash -= cost
        self.fees += f
        rec = {"qty": qty, "entry": price, "peak": price, "mark": price,
               "cost": cost, "ts": time.time() if ts is None else float(ts),
               "cl_ord_id": cl_ord_id, "entry_fee_rate": float(fee),
               "liquidity": liquidity or "taker"}
        if policy:
            rec["policy"] = dict(policy)
        self.positions[pair] = rec
        self.save()
        return True

    def mark(self, pair: str, price: float) -> None:
        p = self.positions.get(pair)
        if p is not None and price > 0:
            p["mark"] = price
            p["peak"] = max(p.get("peak", p["entry"]), price)

    def sell(self, pair: str, price: float, fee: float) -> dict | None:
        p = self.positions.pop(pair, None)
        if p is None:
            return None
        gross = p["qty"] * price
        f = gross * fee
        proceeds = gross - f
        pnl = proceeds - p["cost"]
        self.cash += proceeds
        self.fees += f
        self.realized += pnl
        self.trades += 1
        if pnl > 0:
            self.wins += 1
        self.save()
        return {"pair": pair, "qty": p["qty"], "entry": p["entry"], "exit": price, "pnl": pnl, "fee": f}

    def equity(self) -> float:
        return self.cash + sum(p["qty"] * p.get("mark", p["entry"]) for p in self.positions.values())
