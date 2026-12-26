"""Backtester — one trade engine shared by both paper-trading arms.

Semantics (must match the forex arm's evaluator in
``forexbot-evolve.evaluate`` exactly, so the H4 reproduction check works):

* a position opens at the close of the bar where the desired position
  first becomes non-zero;
* when the desired position flips, the old position closes at that bar's
  close and the new one opens at the same close;
* spread/fee is charged once per completed trade, on close;
* any open position is closed at the final close (and charged).

All P&L is in price units; ``pips = price move / pip_size`` when a
``pip_size`` is given in the cost dict.
"""

import math
import statistics

__all__ = ["backtest"]


def _closes_of(data):
    if isinstance(data, dict):
        closes = data["close"]
    else:
        closes = data
    closes = [float(c) for c in closes]
    if not closes:
        raise ValueError("no closes")
    return closes


def _trade_cost(cost, entry, exit_, direction):
    """Cost of one completed trade, in price units.  ``cost`` may be::

        {'spread_pips': 1.5, 'pip_size': 0.0001}   # FX pips mode
        {'fee_rate': 0.001, 'slippage': 0.0}       # crypto/USD mode
        {'spread': 0.00015}                        # flat price-unit spread
        None                                       # no costs
    """
    if not cost:
        return 0.0
    total = 0.0
    if "spread_pips" in cost and "pip_size" in cost:
        total += float(cost["spread_pips"]) * float(cost["pip_size"])
    if "spread" in cost:
        total += float(cost["spread"])
    if "fee_rate" in cost:
        # Single-side fee on the closing notional, charged once per trade.
        total += float(cost["fee_rate"]) * abs(exit_)
    if "slippage" in cost:
        # Slippage worsens both the entry and the exit by the same amount.
        total += 2.0 * float(cost["slippage"])
    return total


def backtest(ohlc_or_closes, signals, cost=None, bars_per_year=None,
             strategy_class=None):
    """Backtest a desired-position series against closes.

    ``signals``: desired position per bar (+1 long, -1 short, 0 flat),
    same length as the closes.  Returns a dict with ``trades`` (list of
    dicts: entry_idx, exit_idx, direction, entry_price, exit_price,
    gross, cost, net, pnl, pnl_pips, gross_pips, net_pips when
    ``pip_size`` is given), ``n_trades``, ``win_rate``, ``profit_factor``,
    ``total_pnl``, ``total_pips``, ``avg_win``, ``avg_loss`` (mean losing
    trade pnl, negative), ``expectancy`` (mean trade pnl), ``sharpe``
    (per-trade Sharpe of trade returns pnl/entry; annualised by
    ``sqrt(bars_per_year / mean_bars_per_trade)`` only when
    ``bars_per_year`` is given), ``max_drawdown`` (positive magnitude, in
    pnl units, from the equity curve) and ``equity_curve`` (per-bar
    realised + unrealised pnl, starting at 0.0).  ``strategy_class``
    (e.g. 'scalping' / 'swing' / 'position' / 'aggressive_growth')
    is carried through as ``strategy_class`` in the result when given,
    so the evolve loop can keep the best candidate PER CLASS.
    ``turnover`` is trades per bar and ``signal_changes`` is the count
    of bars where the desired position changed — the class-aware
    activity measures (scalping turns over far more than position).
    """
    closes = _closes_of(ohlc_or_closes)
    signals = [int(s) for s in signals]
    n = len(closes)
    if len(signals) != n:
        raise ValueError("signals must have the same length as closes")
    pip_size = float(cost["pip_size"]) if cost and "pip_size" in cost else None

    trades = []
    equity_curve = [0.0] * n
    realised = 0.0
    pos = 0
    entry = None
    entry_idx = None
    for i in range(n):
        desired = signals[i]
        if desired != pos:
            if pos != 0:
                gross = pos * (closes[i] - entry)
                c = _trade_cost(cost, entry, closes[i], pos)
                net = gross - c
                trade = {
                    "entry_idx": entry_idx, "exit_idx": i,
                    "direction": pos,
                    "entry_price": entry, "exit_price": closes[i],
                    "gross": gross, "cost": c, "net": net, "pnl": net,
                }
                if pip_size:
                    trade["gross_pips"] = gross / pip_size
                    trade["net_pips"] = net / pip_size
                    trade["pnl_pips"] = net / pip_size
                trades.append(trade)
                realised += net
            if desired != 0:
                entry = closes[i]
                entry_idx = i
            else:
                entry = None
                entry_idx = None
            pos = desired
        unrealised = pos * (closes[i] - entry) if pos != 0 else 0.0
        equity_curve[i] = realised + unrealised
    if pos != 0:
        gross = pos * (closes[-1] - entry)
        c = _trade_cost(cost, entry, closes[-1], pos)
        net = gross - c
        trade = {
            "entry_idx": entry_idx, "exit_idx": n - 1,
            "direction": pos,
            "entry_price": entry, "exit_price": closes[-1],
            "gross": gross, "cost": c, "net": net, "pnl": net,
        }
        if pip_size:
            trade["gross_pips"] = gross / pip_size
            trade["net_pips"] = net / pip_size
            trade["pnl_pips"] = net / pip_size
        trades.append(trade)
        realised += net
        equity_curve[-1] = realised

    n_trades = len(trades)
    wins = [t["net"] for t in trades if t["net"] > 0]
    losses = [t["net"] for t in trades if t["net"] <= 0]
    total_pnl = sum(t["net"] for t in trades)
    gross_win = sum(wins)
    gross_loss = -sum(losses)
    if n_trades == 0:
        profit_factor = 0.0
    elif gross_loss == 0:
        profit_factor = float("inf")
    else:
        profit_factor = gross_win / gross_loss
    total_pips = (total_pnl / pip_size) if pip_size else None
    # Max drawdown (positive magnitude) from the equity curve.
    peak = 0.0
    max_dd = 0.0
    for eq in equity_curve:
        peak = max(peak, eq)
        max_dd = max(max_dd, peak - eq)
    # Per-trade Sharpe on trade returns (pnl / entry price).
    sharpe = 0.0
    if n_trades >= 2:
        rets = [t["net"] / t["entry_price"] for t in trades
                if t["entry_price"] != 0]
        if len(rets) >= 2:
            sd = statistics.pstdev(rets)
            mean = sum(rets) / len(rets)
            if sd > 0:
                sharpe = mean / sd
                if bars_per_year:
                    bars_per_trade = sum(
                        t["exit_idx"] - t["entry_idx"] + 1
                        for t in trades) / n_trades
                    if bars_per_trade > 0:
                        sharpe *= math.sqrt(bars_per_year
                                            / bars_per_trade)
    signal_changes = sum(1 for i in range(1, n)
                         if signals[i] != signals[i - 1])
    return {
        "strategy_class": strategy_class,
        "turnover": (n_trades / n) if n else 0.0,
        "signal_changes": signal_changes,
        "trades": trades,
        "n_trades": n_trades,
        "win_rate": (len(wins) / n_trades) if n_trades else 0.0,
        "profit_factor": profit_factor,
        "total_pnl": total_pnl,
        "total_pips": total_pips,
        "avg_win": (sum(wins) / len(wins)) if wins else 0.0,
        "avg_loss": (sum(losses) / len(losses)) if losses else 0.0,
        "expectancy": (total_pnl / n_trades) if n_trades else 0.0,
        "sharpe": sharpe,
        "max_drawdown": max_dd,
        "equity_curve": equity_curve,
    }
