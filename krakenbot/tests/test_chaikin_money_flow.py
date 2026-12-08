"""Tests for krakenbot/evolve/chaikin_money_flow.py (jobs #5421/#5237/#4922, paper only)."""

import json

import pytest

from krakenbot.evolve.chaikin_money_flow import (
    cmf,
    evaluate,
    load_hlcv,
    main,
    money_flow_multiplier,
)


def test_multiplier_extremes_and_flat_bar():
    assert money_flow_multiplier(10, 0, 10) == 1.0
    assert money_flow_multiplier(10, 0, 0) == -1.0
    assert money_flow_multiplier(10, 0, 5) == 0.0
    assert money_flow_multiplier(5, 5, 5) == 0.0
    assert money_flow_multiplier(10, 0, 7.5) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        money_flow_multiplier(1, 2, 1.5)


def test_cmf_hand_computed():
    h = [10, 10, 10]
    lo = [0, 0, 0]
    c = [10, 0, 7.5]      # multipliers 1, -1, 0.5
    v = [100, 50, 200]
    out = cmf(h, lo, c, v, 3)
    assert out[:2] == [None, None]
    assert out[2] == pytest.approx((100 - 50 + 100) / 350)
    out2 = cmf(h, lo, c, v, 2)
    assert out2[1] == pytest.approx((100 - 50) / 150)
    assert out2[2] == pytest.approx((-50 + 100) / 250)


def test_cmf_bounds_and_zero_volume_window():
    h, lo = [10] * 6, [0] * 6
    c = [10, 0, 10, 0, 5, 7]
    v = [1, 2, 3, 4, 5, 6]
    assert all(-1.0 <= x <= 1.0 for x in cmf(h, lo, c, v, 3) if x is not None)
    assert cmf([1, 1], [0, 0], [1, 1], [0, 0], 2)[1] is None


def test_cmf_validation():
    with pytest.raises(ValueError):
        cmf([1], [0], [1], [1], 0)
    with pytest.raises(ValueError):
        cmf([1, 2], [0], [1], [1], 1)
    with pytest.raises(ValueError):
        cmf([1], [0], [1], [-1], 1)


def csv_rows(closes):
    return ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c + 1},{c - 1},{c + 0.9},{c},{10 + i % 3},1" for i, c in enumerate(closes)]


def test_load_and_evaluate_and_cli(tmp_path, capsys):
    p = tmp_path / "a.csv"
    p.write_text("\n".join(csv_rows([100 + i for i in range(60)]) + ["bad,row"]))
    _h, _lo, c, v = load_hlcv(p)
    assert len(c) == 60 and len(v) == 60
    out = evaluate([str(p)], 10, 0.1, 4)
    assert out["high_n"] > 0 and out["low_n"] == 0
    assert out["high_n"] + out["low_n"] <= out["all_n"]
    assert out["high_mean"] > 0  # every bar closes near its high in a rising series
    assert main([str(p), "--period", "10", "--horizon", "4"]) == 0
    assert json.loads(capsys.readouterr().out)["period"] == 10
    with pytest.raises(ValueError):
        evaluate([str(p)], horizon=0)
