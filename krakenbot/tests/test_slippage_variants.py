"""Tests for krakenbot/evolve/slippage_variants.py (jobs #5036/#4652/#4848, paper only)."""

import json

import pytest

from krakenbot.evolve.slippage_variants import (
    Model,
    compare,
    crossover_pairs,
    load_bars,
    main,
    slip,
    trade_returns,
)

BAR = (101.0, 99.0, 100.0, 50.0)  # high, low, close, volume -> range 2%, quote volume 5000


def test_model_validation():
    with pytest.raises(ValueError):
        Model("x", "magic")
    with pytest.raises(ValueError):
        Model("x", "fixed", -1.0)
    with pytest.raises(ValueError):
        Model("x", "impact", 0.1, cap=0)


def test_none_and_fixed():
    assert slip(Model("n"), BAR) == 0.0
    assert slip(Model("f", "fixed", 10.0), BAR) == pytest.approx(0.001)


def test_impact_hits_cap_on_thin_bars():
    thin = (101.0, 99.0, 100.0, 0.5)  # quote volume 50
    assert slip(Model("i", "impact", 0.1, cap=0.04), thin, 1000.0) == 0.04


def test_range_scales_with_bar_range_and_caps():
    assert slip(Model("r", "range", 0.5), BAR) == pytest.approx(0.01)
    wild = (120.0, 80.0, 100.0, 50.0)
    assert slip(Model("r", "range", 0.5), wild) > slip(Model("r", "range", 0.5), BAR)
    assert slip(Model("r", "range", 10.0, cap=0.03), wild) == 0.03


def test_impact_is_sqrt_in_size_and_falls_with_volume():
    m = Model("i", "impact", 0.01)
    small, big = slip(m, BAR, 1000.0), slip(m, BAR, 4000.0)
    assert big == pytest.approx(2 * small)
    thick = (101.0, 99.0, 100.0, 5000.0)
    assert slip(m, thick, 1000.0) < small
    assert slip(m, (101.0, 99.0, 100.0, 0.0), 1000.0) == m.cap  # no volume -> cap


def wave_bars():
    closes = [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]
    return [(c + 0.5, c - 0.5, float(c), 100.0) for c in closes]


def test_crossover_pairs_and_validation():
    closes = [b[2] for b in wave_bars()]
    pairs = crossover_pairs(closes, 3, 8)
    assert pairs and all(i < j for i, j in pairs)
    with pytest.raises(ValueError):
        crossover_pairs(closes, 8, 3)


def test_trade_returns_slippage_lowers_returns_monotonically():
    bars = wave_bars()
    r0 = trade_returns(bars, Model("n"), 3, 8, fee=0.0)
    r5 = trade_returns(bars, Model("f5", "fixed", 5.0), 3, 8, fee=0.0)
    r10 = trade_returns(bars, Model("f10", "fixed", 10.0), 3, 8, fee=0.0)
    assert r0 and len(r0) == len(r5) == len(r10)
    assert all(a > b > c for a, b, c in zip(r0, r5, r10))
    # a fixed 10 bps per side scales the sell/buy ratio by (1 - 0.001) / (1 + 0.001)
    assert (1 + r10[0]) / (1 + r0[0]) == pytest.approx(0.999 / 1.001, rel=1e-9)


def test_load_bars_skips_bad_rows_and_cli(tmp_path, capsys):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{b[2]},{b[0]},{b[1]},{b[2]},{b[2]},{b[3]},1" for i, b in enumerate(wave_bars())]
    rows += ["bad,row", "9,1,1,2,1,1,1,1"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_bars(p)) == 90
    out = compare([str(p)])
    assert set(out) == {"none", "fixed_5bps", "fixed_10bps", "range_0.1", "impact_0.01", "impact_0.1"}
    assert out["none"]["extra_cost_vs_first"] == 0.0
    assert out["fixed_10bps"]["extra_cost_vs_first"] > out["fixed_5bps"]["extra_cost_vs_first"] > 0
    assert main([str(p), "--notional", "500"]) == 0
    assert "none" in json.loads(capsys.readouterr().out)
