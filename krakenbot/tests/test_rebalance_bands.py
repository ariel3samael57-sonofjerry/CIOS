"""Tests for krakenbot/evolve/rebalance_bands.py (jobs #5988/#6194, paper only)."""

import json

import pytest

from krakenbot.evolve.rebalance_bands import load_closes, main, simulate, sweep


def test_validation():
    for bad in ({"target": 0}, {"target": 1}, {"band": -0.1}, {"fee": -1}):
        with pytest.raises(ValueError):
            simulate([1.0, 2.0], **bad)
    with pytest.raises(ValueError):
        simulate([1.0])
    with pytest.raises(ValueError):
        simulate([1.0, 0.0])


def test_no_rebalance_within_band_equals_buy_and_hold():
    closes = [100.0, 101.0, 99.0, 102.0]            # weight stays within 5 points of 50%
    r = simulate(closes, target=0.5, band=0.2, fee=0.0026)
    assert r["rebalances"] == 0 and r["fees"] == 0.0
    assert r["final_value"] == pytest.approx(r["never_rebalance_value"])
    assert simulate([100.0, 200.0], band=float("inf"))["rebalances"] == 0


def test_rebalance_conserves_value_without_fee_and_resets_weight():
    # asset doubles: weight goes 0.5 -> 0.667; value 1.5; a zero-fee rebalance keeps value 1.5
    r = simulate([100.0, 200.0], target=0.5, band=0.05, fee=0.0)
    assert r["rebalances"] == 1
    assert r["final_value"] == pytest.approx(1.5)
    assert r["never_rebalance_value"] == pytest.approx(1.5)


def test_fee_accounting_matches_hand_computation():
    # value 1.5, weight 2/3 -> sell (2/3 - 1/2) * 1.5 = 0.25 notional, fee 1% of 0.25 = 0.0025
    r = simulate([100.0, 200.0], target=0.5, band=0.05, fee=0.01)
    assert r["fees"] == pytest.approx(0.0025)
    assert r["final_value"] == pytest.approx(1.5 - 0.0025)


def test_buy_side_rebalance_after_a_drop():
    # asset halves: weight 0.5 -> 0.333; value 0.75; rebalance buys (0.5 - 1/3) * 0.75 = 0.125
    r = simulate([100.0, 50.0], target=0.5, band=0.05, fee=0.0)
    assert r["rebalances"] == 1 and r["final_value"] == pytest.approx(0.75)
    r2 = simulate([100.0, 50.0], target=0.5, band=0.05, fee=0.01)
    assert r2["fees"] == pytest.approx(0.00125)
    assert r2["final_value"] == pytest.approx(0.75 - 0.00125)


def test_tighter_band_means_more_rebalances_and_fees():
    closes = [100 + 10 * ((i % 4) - 1.5) for i in range(80)]
    a = simulate(closes, band=0.0)
    b = simulate(closes, band=0.05)
    c = simulate(closes, band=0.30)
    assert a["rebalances"] >= b["rebalances"] >= c["rebalances"]
    assert a["fees"] >= b["fees"] >= c["fees"]


def test_load_sweep_and_cli(tmp_path, capsys):
    closes = [100 + 10 * ((i % 6) - 2.5) for i in range(80)]
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(closes)] + ["bad,row"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_closes(p)) == 80
    out = sweep([str(p)])
    assert set(out) == {"0", "0.02", "0.05", "0.1", "0.2", "inf"}
    assert out["inf"]["mean_rebalances"] == 0
    assert out["0"]["mean_rebalances"] >= out["0.2"]["mean_rebalances"]
    assert main([str(p), "--target", "0.6"]) == 0
    assert "inf" in json.loads(capsys.readouterr().out)
