"""Kelly Criterion optimizer for paper position sizing (queue #685).

``fractional_kelly`` in ``sizing.py`` evaluates the Kelly fraction for
one (win rate, payoff ratio) pair. This module optimizes it: given a
history of paper trades, it finds the Kelly fraction that maximizes
log-growth (the Kelly objective) and sizes positions from it. Pure
functions, no network, paper only.
"""

from __future__ import annotations

import math

from .sizing import fractional_kelly


def kelly_fraction(win_rate: float, rr_ratio: float) -> float:
    """Full Kelly fraction f* = W - (1 - W) / R, floored at 0.

    Returns 0 when the edge is negative (do not bet). Unbounded above
    in theory; callers should cap it (see :func:`kelly_position_size`).
    """
    if win_rate <= 0 or rr_ratio <= 0:
        return 0.0
    return max(0.0, win_rate - (1.0 - win_rate) / rr_ratio)


def _log_growth(trades: list, fraction: float) -> float:
    """Mean log wealth growth per trade at a Kelly ``fraction``.

    Each trade is ``(win: bool, payoff: float)`` where ``payoff`` is the
    profit (win) or loss (loss) as a fraction of the staked amount
    (e.g. a 2:1 winner is 2.0, a full loser is 1.0). Ruin (wealth <= 0)
    scores -inf so the optimizer never picks it.
    """
    total = 0.0
    for win, payoff in trades:
        if win:
            total += math.log1p(fraction * payoff)
        else:
            remaining = 1.0 - fraction * payoff
            if remaining <= 0:
                return float("-inf")
            total += math.log(remaining)
    return total / len(trades) if trades else 0.0


def optimize_kelly_fraction(trades: list, fractions: tuple = (0.05, 0.1, 0.25, 0.5, 1.0),
                            max_fraction: float = 1.0) -> dict:
    """Grid-search the Kelly fraction maximizing log-growth on history.

    ``trades`` is a list of ``(win: bool, payoff: float)``. Returns
    ``{"fraction": best, "log_growth": value, "win_rate": w, "payoff": r}``
    where ``w``/``r`` are the empirical win rate and mean win/loss
    payoff ratio the optimizer used. Fractions above ``max_fraction``
    are never considered; with no usable history the answer is 0.
    """
    usable = [(bool(w), float(p)) for w, p in trades
              if p is not None and float(p) > 0]
    if not usable:
        return {"fraction": 0.0, "log_growth": 0.0, "win_rate": 0.0, "payoff": 0.0}
    wins = [t for t in usable if t[0]]
    win_rate = len(wins) / len(usable)
    mean_win = sum(p for _, p in wins) / len(wins) if wins else 0.0
    losses = [p for w, p in usable if not w]
    mean_loss = sum(losses) / len(losses) if losses else 0.0
    payoff = (mean_win / mean_loss) if mean_loss > 0 else 0.0
    best_fraction, best_growth = 0.0, 0.0
    for fraction in fractions:
        if fraction <= 0 or fraction > max_fraction:
            continue
        growth = _log_growth(usable, fraction)
        if growth > best_growth:
            best_fraction, best_growth = fraction, growth
    return {"fraction": best_fraction, "log_growth": best_growth,
            "win_rate": win_rate, "payoff": payoff}


def kelly_position_size(win_rate: float, rr_ratio: float, equity: float,
                        fraction: float = 0.10, cap_pct: float = 0.08) -> float:
    """Position size in currency from a Kelly fraction, capped.

    The Kelly-implied fraction of equity is ``fractional_kelly(...)``;
    the result is capped at ``cap_pct`` of equity and floored at 0.
    Never returns more than the cap, even for a large edge.
    """
    if equity <= 0:
        return 0.0
    size = fractional_kelly(win_rate, rr_ratio, fraction) * equity
    return max(0.0, min(size, cap_pct * equity))
