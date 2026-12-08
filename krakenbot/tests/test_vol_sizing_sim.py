"""Tests for krakenbot/evolve/vol_sizing_sim.py (jobs #6037/#5490, paper only)."""

import json

import pytest

from krakenbot.evolve.vol_sizing_sim import (
    Trade,
    compare,
    invvol_fraction,
    load_bars,
    main,
    replay,
    run,
    sma_trades,
)


def bars_from(closes, spread=0.5):
    return [(float(i), c + spread, c - spread, c) for i, c in enumerate(closes)]


def wave():
    # decline, rally (cross up), decline (cross down): one clean trade
    return [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]


def test_invvol_fraction_shrinks_with_volatility_and_caps():
    assert invvol_fraction(0.005, risk=0.005) == 1.0
    assert invvol_fraction(0.01, risk=0.005) == pytest.approx(0.5)
    assert invvol_fraction(0.05, risk=0.005) == pytest.approx(0.1)
    assert invvol_fraction(0.0) == 1.0
    assert invvol_fraction(0.001, risk=0.005, max_f=0.5) == 0.5
    with pytest.raises(ValueError):
        invvol_fraction(0.01, risk=0)


def test_replay_math():
    ts = [Trade(1, 0.10, 0.01), Trade(2, -0.20, 0.01)]
    r = replay(ts, [0.5, 0.5])
    assert r["final_equity"] == pytest.approx(1.05 * 0.90)
    assert r["max_drawdown"] == pytest.approx(0.10)
    assert r["worst_trade"] == pytest.approx(-0.10)


def test_replay_validation():
    with pytest.raises(ValueError):
        replay([Trade(1, 0.1, 0.01)], [])
    with pytest.raises(ValueError):
        replay([Trade(1, 0.1, 0.01)], [1.5])


def test_sma_trades_finds_the_wave_trade_with_atr():
    ts = sma_trades(bars_from(wave()), 3, 8, atr_period=5, fee=0.0)
    assert len(ts) >= 1
    assert all(t.atr_pct > 0 for t in ts)
    assert any(t.ret > 0 for t in ts)


def test_sma_trades_applies_fee():
    free = sma_trades(bars_from(wave()), 3, 8, 5, fee=0.0)
    paid = sma_trades(bars_from(wave()), 3, 8, 5, fee=0.01)
    assert [t.ret for t in paid] < [t.ret for t in free]


def test_sma_trades_bad_args():
    with pytest.raises(ValueError):
        sma_trades(bars_from(wave()), 8, 3)


def test_compare_equal_average_exposure_and_vol_effect():
    calm = [Trade(i, 0.01, 0.005) for i in range(10)]
    wild = [Trade(100 + i, -0.08, 0.05) for i in range(10)]  # big losses in high-vol regime
    out = compare(calm + wild, risk=0.005)
    assert out["fixed"]["trades"] == out["invvol"]["trades"] == 20
    assert out["invvol"]["max_drawdown"] < out["fixed"]["max_drawdown"]
    assert out["invvol"]["final_equity"] > out["fixed"]["final_equity"]
    with pytest.raises(ValueError):
        compare([])


def test_load_bars_skips_bad_rows(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("ts,open,high,low,close,vwap,volume,count\n1,1,2,1,1.5,1,1,1\nx,1,2,1,1.5,1,1,1\n2,1,1,2,1.5,1,1,1\n")
    assert load_bars(p) == [(1.0, 2.0, 1.0, 1.5)]


def test_run_and_cli(tmp_path, capsys):
    p = tmp_path / "a.csv"
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c + 0.5},{c - 0.5},{c},{c},1,1" for i, c in enumerate(wave())]
    p.write_text("\n".join(rows))
    assert run([str(p)], 3, 8)["trades"] >= 0
    assert main([str(p), "--fast", "3", "--slow", "8"]) == 0
    assert "trades" in json.loads(capsys.readouterr().out)
