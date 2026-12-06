"""Job #2483: corr-filter backtest harness tests (paper only)."""

import math

from krakenbot.evolve.backtest import genome_corr_params, run_corr_backtest


def _series(base, drift, n=200, phase=0.0):
    return [base * (1 + drift) ** i * (1 + 0.01 * math.sin(i / 5 + phase))
            for i in range(n)]


def test_disabled_filter_matches_baseline():
    closes = {"AAA/USD": _series(100, 0.002), "BBB/USD": _series(50, 0.002)}
    base = run_corr_backtest(closes, corr_max=1.0, corr_win=60)
    off = run_corr_backtest(closes, corr_max=5.0, corr_win=60)
    assert base.n_trades == off.n_trades > 0
    assert base.net_return == off.net_return
    assert base.blocked_corr == 0


def test_correlated_pair_blocked():
    # Identical return streams -> |corr| = 1 > 0.8 once one is open.
    a = _series(100, 0.003)
    b = [x * 2 for x in a]
    closes = {"AAA/USD": a, "BBB/USD": b}
    res = run_corr_backtest(closes, corr_max=0.8, corr_win=60)
    assert res.blocked_corr > 0
    assert res.blocked_reasons.get("corr_matrix", 0) > 0
    base = run_corr_backtest(closes, corr_max=1.0, corr_win=60)
    assert res.n_trades < base.n_trades


def test_uncorrelated_pair_allowed():
    a = _series(100, 0.003)
    b = _series(50, 0.003, phase=2.5)
    # invert b's wiggle so returns are near-uncorrelated
    b = [50 * (1.003 ** i) * (1 + 0.01 * math.cos(i / 3)) for i in range(200)]
    closes = {"AAA/USD": a, "BBB/USD": b}
    res = run_corr_backtest(closes, corr_max=0.8, corr_win=60)
    assert res.n_trades > 0


def test_insufficient_data_fails_open():
    closes = {"AAA/USD": _series(100, 0.003, n=30)}
    res = run_corr_backtest(closes, corr_max=0.5, corr_win=60)
    assert res.n_trades == 0  # warmup never reached, no crash


def test_genome_params_defaults_and_parse():
    assert genome_corr_params({}) == (1.0, 60)
    assert genome_corr_params({"corr_max": 0.7, "corr_win": 120}) == (0.7, 120)
    assert genome_corr_params({"corr_max": "x", "corr_win": None}) == (1.0, 60)
