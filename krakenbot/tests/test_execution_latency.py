"""Tests for krakenbot/evolve/execution_latency.py (jobs #5479/#4920/#6224, paper only)."""

import json

import pytest

from krakenbot.evolve.execution_latency import (
    compare,
    fill_price,
    load_bars,
    main,
    signals,
    trade_returns,
)

BARS = [(10.0, 11.0), (12.0, 13.0), (14.0, 15.0), (16.0, 17.0)]  # open, close


def test_fill_price_rules():
    assert fill_price(BARS, 1, 0) == 13.0          # same-bar close
    assert fill_price(BARS, 1, 1) == 14.0          # next bar open
    assert fill_price(BARS, 1, 2) == 16.0
    assert fill_price(BARS, 2, 5) == 17.0          # beyond the end -> last close
    with pytest.raises(ValueError):
        fill_price(BARS, 1, -1)


def wave_bars():
    closes = [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]
    # open = previous close, so a delayed open fill is the prior bar's close
    return [((closes[i - 1] if i else closes[0]), float(c)) for i, c in enumerate(closes)]


def test_signals_and_validation():
    closes = [b[1] for b in wave_bars()]
    pairs = signals(closes, 3, 8)
    assert pairs and all(i < j for i, j in pairs)
    with pytest.raises(ValueError):
        signals(closes, 8, 3)


def test_delay_changes_fills_and_hand_computed_trade():
    bars = wave_bars()
    r0 = trade_returns(bars, 0, 3, 8, fee=0.0)
    r1 = trade_returns(bars, 1, 3, 8, fee=0.0)
    assert r0 and r1
    i, j = signals([b[1] for b in bars], 3, 8)[0]
    assert r0[0] == pytest.approx(bars[j][1] / bars[i][1] - 1)
    assert r1[0] == pytest.approx(bars[j + 1][0] / bars[i + 1][0] - 1 if j + 1 < len(bars) else 0.0)
    # in this synthetic series open == previous close, so delay 1 equals delay 0 shifted one bar: delay 2 differs
    r2 = trade_returns(bars, 2, 3, 8, fee=0.0)
    assert r2[0] == pytest.approx(bars[j + 2][0] / bars[i + 2][0] - 1)
    assert r2[0] != pytest.approx(r0[0])


def test_fee_lowers_returns():
    bars = wave_bars()
    assert trade_returns(bars, 1, 3, 8, 0.01)[0] < trade_returns(bars, 1, 3, 8, 0.0)[0]


def test_load_bars_compare_and_cli(tmp_path, capsys):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{o},{max(o, c)},{min(o, c)},{c},{c},1,1" for i, (o, c) in enumerate(wave_bars())] + ["bad,row"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_bars(p)) == 90
    out = compare([str(p)], (0, 1, 2))
    assert set(out) == {"delay_0", "delay_1", "delay_2"}
    assert out["delay_0"]["latency_cost"] == 0.0
    assert main([str(p)]) == 0
    assert "delay_4" in json.loads(capsys.readouterr().out)
