"""Tests for krakenbot/evolve/momentum_rank.py (jobs #6091/#5894, paper only)."""

import json

import pytest

from krakenbot.evolve.momentum_rank import compare, load_panel, main, simulate


def panel(n=60):
    up = [100 * (1.01 ** i) for i in range(n)]       # steady winner
    flat = [100.0] * n
    down = [100 * (0.99 ** i) for i in range(n)]     # steady loser
    return {"UP": up, "FLAT": flat, "DOWN": down}


def test_validation():
    with pytest.raises(ValueError):
        simulate({})
    with pytest.raises(ValueError):
        simulate(panel(), lookback=0)
    with pytest.raises(ValueError):
        simulate(panel(10), lookback=8, hold=5)   # no full period fits


def test_momentum_picks_winner_and_beats_equal_weight():
    r = simulate(panel(), lookback=5, hold=5, top_n=1, fee=0.0)
    assert r["pairs"] == 3 and r["periods"] >= 5
    assert r["mean_period"] == pytest.approx(1.01 ** 5 - 1)          # always holds UP
    assert r["mean_excess"] > 0 and r["periods_beating_bench"] == r["periods"]
    assert r["total"] > r["bench_total"]


def test_reversal_picks_loser_and_lags():
    m = simulate(panel(), lookback=5, hold=5, top_n=1, fee=0.0)
    v = simulate(panel(), lookback=5, hold=5, top_n=1, fee=0.0, reverse=True)
    assert v["mean_period"] == pytest.approx(0.99 ** 5 - 1)
    assert v["mean_period"] < m["mean_period"]
    assert v["mean_excess"] < 0


def test_fee_charged_on_first_buy_and_on_turnover_only():
    free = simulate(panel(), lookback=5, hold=5, top_n=1, fee=0.0)
    paid = simulate(panel(), lookback=5, hold=5, top_n=1, fee=0.01)
    assert paid["total"] < free["total"]
    # same asset every period: only the first period pays the full buy (turnover 1.0 -> 1% of notional);
    # later periods only rebalance the tiny drift back to 100%, which is zero here (single holding)
    assert free["mean_period"] - paid["mean_period"] == pytest.approx(0.01 / free["periods"], rel=1e-6)


def test_top_n_clamped_and_equal_universe_matches_benchmark():
    r = simulate(panel(), lookback=5, hold=5, top_n=10, fee=0.0)   # top_n > pairs: holds everything
    assert r["mean_excess"] == pytest.approx(0.0, abs=1e-12)


def write(path, closes, start=1000):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{start + 900 * i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(closes)]
    path.write_text("\n".join(rows))


def test_load_panel_aligns_ffills_and_drops_short_pairs(tmp_path):
    p = panel(40)
    write(tmp_path / "UP.csv", p["UP"])
    write(tmp_path / "DOWN.csv", p["DOWN"])
    # gappy pair: drop every 10th bar (still >= 90% coverage), ffilled
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{1000 + 900 * i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(p["FLAT"]) if i % 10 != 5]
    (tmp_path / "FLAT.csv").write_text("\n".join(rows))
    write(tmp_path / "SHORT.csv", p["UP"][:10])                   # covers 25% of the grid -> dropped
    write(tmp_path / "LATE.csv", p["UP"][5:], start=1000 + 900 * 5)   # misses the first timestamp -> dropped
    grid, pan = load_panel(sorted(tmp_path.glob("*.csv")))
    assert grid[0] == 1000
    assert len(grid) == 40 and set(pan) == {"UP", "DOWN", "FLAT"}
    assert all(len(c) == 40 for c in pan.values())
    assert pan["FLAT"][5] == 100.0


def test_compare_and_cli(tmp_path, capsys):
    p = panel(80)
    for k, v in p.items():
        write(tmp_path / f"{k}.csv", v)
    files = [str(f) for f in sorted(tmp_path.glob("*.csv"))]
    out = compare(files, 5, 5, 1)
    assert set(out) == {"momentum", "reversal"}
    assert out["momentum"]["total"] > out["reversal"]["total"]
    assert main([*files, "--lookback", "5", "--hold", "5", "--top-n", "1"]) == 0
    assert "momentum" in json.loads(capsys.readouterr().out)
