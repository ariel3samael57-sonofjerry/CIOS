"""Tests for krakenbot/evolve/hull_ma.py (jobs #4666/#4972, paper only)."""

import json

import pytest

from krakenbot.evolve.hull_ma import compare, hma, hma_trade_returns, main, wma


def test_wma_weights_newest_most():
    assert wma([1, 2, 3], 3)[-1] == pytest.approx((1 * 1 + 2 * 2 + 3 * 3) / 6)
    assert wma([1, 2, 3], 3)[:2] == [None, None]


def test_wma_of_constant_is_constant():
    assert wma([5.0] * 6, 4)[-1] == pytest.approx(5.0)


def test_wma_rejects_bad_period():
    with pytest.raises(ValueError):
        wma([1, 2], 0)


def test_hma_constant_series():
    out = hma([7.0] * 40, 16)
    assert out[-1] == pytest.approx(7.0)


def test_hma_warmup_is_none_then_defined():
    out = hma(list(range(60)), 16)
    assert out[0] is None and out[-1] is not None
    assert len(out) == 60


def test_hma_lags_less_than_sma_on_a_ramp():
    ramp = [float(i) for i in range(100)]
    h = hma(ramp, 20)[-1]
    sma20 = sum(ramp[-20:]) / 20
    assert abs(ramp[-1] - h) < abs(ramp[-1] - sma20)


def test_hma_rejects_small_period():
    with pytest.raises(ValueError):
        hma([1.0, 2.0], 1)


def test_crossover_trade_on_up_then_down():
    closes = [10.0] * 40 + [10 + i for i in range(1, 40)] + [49 - 2 * i for i in range(40)]
    rets = hma_trade_returns(closes, 5, 20, fee=0.0)
    assert len(rets) >= 1
    assert rets[0] > 0


def test_fast_must_be_below_slow():
    with pytest.raises(ValueError):
        hma_trade_returns([1.0] * 50, 20, 10)


def _csv(tmp_path, closes, name="x.csv"):
    p = tmp_path / name
    lines = ["ts,open,high,low,close,vwap,volume,count"]
    lines += [f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(closes)]
    p.write_text("\n".join(lines) + "\n")
    return str(p)


def test_compare_and_cli(tmp_path, capsys):
    closes = [10.0] * 40 + [10 + i for i in range(1, 40)] + [49 - 2 * i for i in range(40)]
    path = _csv(tmp_path, closes)
    r = compare([path], 5, 20)
    assert r["sma"]["trades"] >= 1 and r["hma"]["trades"] >= 1
    assert main([path, "--fast", "5", "--slow", "20"]) == 0
    assert json.loads(capsys.readouterr().out)["files"] == 1
