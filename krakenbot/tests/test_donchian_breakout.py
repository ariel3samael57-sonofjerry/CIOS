"""Tests for krakenbot/evolve/donchian_breakout.py (jobs #5363/#5413/#4940, paper only)."""

import json

import pytest

from krakenbot.evolve.donchian_breakout import (
    breakouts,
    donchian,
    evaluate,
    forward_returns,
    load_hlc,
    main,
    width_pct,
)


def test_channel_uses_only_prior_bars():
    highs = [10, 11, 12, 13, 50]
    lows = [9, 8, 7, 6, 5]
    up, lo, mid = donchian(highs, lows, 3)
    assert up[:3] == [None, None, None]
    assert up[3] == 12 and lo[3] == 7 and mid[3] == 9.5   # bars 0..2 only
    assert up[4] == 13 and lo[4] == 6                     # bar 4's own 50 is not in its channel


def test_breakout_signals_and_no_self_breakout():
    highs = [10, 10, 10, 10, 12, 10]
    lows = [9, 9, 9, 9, 9, 7]
    closes = [9.5, 9.5, 9.5, 9.5, 11.5, 8.0]
    assert breakouts(highs, lows, closes, 3) == [0, 0, 0, 0, 1, -1]
    # close equal to the band is not a breakout
    assert breakouts([10, 10, 10, 10], [9, 9, 9, 9], [9.5, 9.5, 9.5, 10.0], 3)[3] == 0


def test_width_pct():
    up, lo, mid = donchian([10, 12, 11, 11], [8, 9, 9, 9], 3)
    w = width_pct(up, lo, mid)
    assert w[:3] == [None, None, None]
    assert w[3] == pytest.approx((12 - 8) / 10)


def test_validation():
    with pytest.raises(ValueError):
        donchian([1], [1], 0)
    with pytest.raises(ValueError):
        donchian([1, 2], [1], 1)
    with pytest.raises(ValueError):
        breakouts([1], [1], [1, 2], 1)
    with pytest.raises(ValueError):
        forward_returns([1.0], [0], 0)


def test_forward_returns_split_by_side_and_skip_tail():
    closes = [100.0, 110.0, 100.0, 90.0, 100.0]
    sig = [1, 0, -1, 0, 1]
    fr = forward_returns(closes, sig, 1)
    assert fr["long_n"] == 1 and fr["long_mean"] == pytest.approx(0.10)   # index 4 has no forward bar
    assert fr["short_n"] == 1 and fr["short_mean"] == pytest.approx(-0.10)
    assert forward_returns(closes, [0] * 5, 1)["long_mean"] is None


def csv_rows(closes):
    return ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c + 0.5},{c - 0.5},{c},{c},1,1" for i, c in enumerate(closes)]


def test_load_hlc_and_evaluate_and_cli(tmp_path, capsys):
    closes = [100.0] * 30 + [100 + i for i in range(1, 31)]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(csv_rows(closes) + ["bad,row", "9,1,1,0,1,1,1,1"]))
    _h, _lo, c = load_hlc(p)
    assert len(c) == 60
    out = evaluate([str(p)], 10, 4)
    assert out["long_n"] > 0 and out["long_mean"] > 0          # steady uptrend: breakouts keep rising
    assert out["short_n"] == 0
    assert main([str(p), "--period", "10", "--horizon", "4"]) == 0
    assert json.loads(capsys.readouterr().out)["period"] == 10
