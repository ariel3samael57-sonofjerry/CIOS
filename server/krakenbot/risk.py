"""Risk gates used before any order intent is created."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Gate:
    ok: bool
    reason: str
    qty: float = 0.0


_UNSET = object()


def entry(balance, price, score, c, open_positions=0, daily_pnl=0.0, in_flight=0, spread=_UNSET):
    """Return a Gate. qty is fee-aware and capped by risk and position fraction.

    Unused config in the original 1.0.0 worker (daily loss, max positions,
    risk-per-trade, spread) is enforced here. daily_pnl is a signed fraction
    of starting-of-day equity (negative means a loss).

    `spread` is (ask-bid)/mid from a public Ticker. Omit it to leave older
    callers (and the backtest) unchanged. When provided, a missing value or a
    book wider than c.max_spread blocks the entry only (exits are untouched).
    """
    if price <= 0 or balance <= 0:
        return Gate(False, "no_cash_or_price")
    if score < c.min_conf:
        return Gate(False, "confidence")
    if open_positions + in_flight >= c.max_positions:
        return Gate(False, "max_positions")
    if daily_pnl <= -abs(c.daily_loss):
        return Gate(False, "daily_loss_kill_switch")
    if spread is not _UNSET:
        cap = float(getattr(c, "max_spread", 0.0) or 0.0)
        if spread is None or spread < 0:
            return Gate(False, "spread_unknown")
        if cap > 0 and float(spread) > cap:
            return Gate(False, "spread")
    # Remaining daily-loss budget, as a fraction of current balance.
    remaining_loss_budget = max(0.0, abs(c.daily_loss) + min(0.0, daily_pnl))
    risk_frac = min(c.risk, c.max_pos, remaining_loss_budget if remaining_loss_budget else c.risk)
    # Scale by confidence, but never below a quarter of the risk fraction.
    sized = balance * risk_frac * min(1.0, max(0.25, score))
    fee = getattr(c, "taker_fee", 0.0026)
    # Reserve taker fee on the buy so the notional plus fee stays inside the budget.
    if fee >= 1:
        return Gate(False, "invalid_fee")
    budget = sized / (1.0 + fee)
    qty = budget / price
    if qty <= 0:
        return Gate(False, "qty_zero")
    return Gate(True, "risk_pass", qty)


def exit_levels(entry_price, c):
    return entry_price * (1 - c.sl), entry_price * (1 + c.tp), entry_price * (1 - c.trail)


def should_exit(entry_price, price, peak_price, c):
    """Return an exit reason or None. Peak is the highest price since entry (long)."""
    stop, take, _trail_level = exit_levels(entry_price, c)
    if price <= stop:
        return "stop_loss"
    if price >= take:
        return "take_profit"
    if peak_price > entry_price and price <= peak_price * (1 - c.trail):
        return "trailing_stop"
    return None
