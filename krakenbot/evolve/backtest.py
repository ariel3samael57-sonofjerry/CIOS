"""Correlation-filter backtest harness (paper/evolve only, job #2483).

Bar-by-bar simulation that applies the correlation-matrix entry filter
(krakenbot.paper_policy.corr_matrix_ok, genes corr_max/corr_win from
job #2481) on top of a simple momentum signal, so evolve candidates
carrying corr genes are evaluated honestly instead of against a
backtest that ignores the filter.

Semantics:
- Warmup: no entries until `corr_win` closes exist for the pair.
- Signal: close above its 20-bar SMA -> long candidate (spot, paper).
- Entry gate: corr_matrix_ok(candidate, open_pairs, closes_up_to_t,
  corr_max, corr_win). Blocked entries are counted, not taken.
- Exit: fixed horizon of `hold_bars` bars at the close.
- Fees: flat round-trip fee fraction applied to every closed trade.
- corr_max >= 1.0 disables the filter and must reproduce the
  no-filter baseline exactly (incumbent genome default).

Paper-only: no order paths, no keys, no network.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from krakenbot.paper_policy import corr_matrix_ok


@dataclass
class Trade:
    pair: str
    entry_idx: int
    exit_idx: int
    entry_px: float
    exit_px: float
    net_ret: float


@dataclass
class BacktestResult:
    trades: list = field(default_factory=list)
    blocked_corr: int = 0
    blocked_reasons: dict = field(default_factory=dict)
    net_return: float = 0.0

    @property
    def n_trades(self) -> int:
        return len(self.trades)

    @property
    def win_rate(self) -> float:
        if not self.trades:
            return 0.0
        return sum(1 for t in self.trades if t.net_ret > 0) / len(self.trades)


def _sma(xs, n):
    if len(xs) < n:
        return None
    return sum(xs[-n:]) / n


def run_corr_backtest(closes_by_pair, corr_max=1.0, corr_win=60,
                      hold_bars=10, fee_frac=0.002, sma_bars=20):
    """Run the corr-filter backtest.

    closes_by_pair: {pair: [close, ...]} bar-aligned series.
    Returns BacktestResult. Deterministic; no I/O.
    """
    pairs = sorted(closes_by_pair)
    series = {}
    for p in pairs:
        v = closes_by_pair[p]
        if isinstance(v, dict):
            v = v.get("closes") or []
        series[p] = [float(x) for x in v]
    n_bars = min((len(series[p]) for p in pairs), default=0)
    result = BacktestResult()
    open_pos = {}  # pair -> (entry_idx, entry_px)

    for t in range(n_bars):
        # exits first: fixed-horizon close
        for pair in list(open_pos):
            entry_idx, entry_px = open_pos[pair]
            if t - entry_idx >= hold_bars:
                exit_px = series[pair][t]
                net = (exit_px / entry_px - 1.0) - fee_frac
                result.trades.append(Trade(pair, entry_idx, t, entry_px, exit_px, net))
                result.net_return += net
                del open_pos[pair]
        if t < corr_win:
            continue
        closes_up_to_t = {p: series[p][: t + 1] for p in pairs}
        for pair in pairs:
            if pair in open_pos:
                continue
            px = series[pair][t]
            sma = _sma(series[pair][: t + 1], sma_bars)
            if sma is None or px <= sma:
                continue
            ok, reason = corr_matrix_ok(
                pair, sorted(open_pos), closes_up_to_t, corr_max, corr_win)
            if not ok:
                result.blocked_corr += 1
                result.blocked_reasons[reason] = result.blocked_reasons.get(reason, 0) + 1
                continue
            open_pos[pair] = (t, px)
    # close anything still open at the last bar
    for pair, (entry_idx, entry_px) in list(open_pos.items()):
        exit_px = series[pair][n_bars - 1]
        net = (exit_px / entry_px - 1.0) - fee_frac
        result.trades.append(Trade(pair, entry_idx, n_bars - 1, entry_px, exit_px, net))
        result.net_return += net
    return result


def genome_corr_params(genome):
    """(corr_max, corr_win) from a genome dict with incumbent defaults."""
    g = genome or {}
    try:
        corr_max = float(g.get("corr_max", 1.0))
    except (TypeError, ValueError):
        corr_max = 1.0
    try:
        corr_win = int(g.get("corr_win", 60))
    except (TypeError, ValueError):
        corr_win = 60
    return corr_max, corr_win
