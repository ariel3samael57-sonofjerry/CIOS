"""Tests for krakenbot/evolve/partial_profit.py (jobs #5114/#4767/#5798, paper only)."""

import json

import pytest

from krakenbot.evolve.partial_profit import (
    Rule,
    entries,
    load_bars,
    main,
    run_trade,
    summarise,
    trades,
)


def bar(o, h, lo, c):
    return (o, h, lo, c)


FEE0 = 0.0


def test_rule_validation():
    for bad in ({"frac": 1.0}, {"frac": -0.1}, {"target": 0}, {"trail": 0}, {"trail": 1}, {"max_bars": 0}):
        with pytest.raises(ValueError):
            Rule("x", **bad)


def test_no_scale_exits_at_trailing_stop():
    bars = [bar(100, 100, 100, 100), bar(100, 105, 100, 104), bar(104, 105, 100, 101)]
    # entry 100, bar1 high 105 -> stop 105*(0.98)=102.9 applies to bar2; bar2 low 100 <= stop -> fill at 102.9
    j, r = run_trade(bars, 0, Rule("n", frac=0.0, trail=0.02), FEE0)
    assert j == 2 and r == pytest.approx(0.029)


def test_scale_out_blends_target_and_stop_fill():
    bars = [bar(100, 100, 100, 100), bar(100, 102.5, 100, 102), bar(102, 103, 99, 100)]
    # target 2% = 102 hit in bar1 (first leg at 102). Break-even stop >= 100; bar2 low 99 -> stop
    # is max(102.5*0.98=100.45, entry 100) = 100.45, fill 100.45
    j, r = run_trade(bars, 0, Rule("s", target=0.02, frac=0.5, trail=0.02), FEE0)
    assert j == 2
    assert r == pytest.approx(0.5 * 0.02 + 0.5 * 0.0045, abs=1e-9)


def test_gap_down_fills_at_open_not_stop():
    bars = [bar(100, 100, 100, 100), bar(100, 104, 100, 104), bar(95, 96, 94, 95)]
    j, r = run_trade(bars, 0, Rule("g", frac=0.0, trail=0.02), FEE0)
    assert j == 2 and r == pytest.approx(-0.05)


def test_stop_wins_over_target_in_same_bar():
    bars = [bar(100, 100, 100, 100), bar(100, 103, 97, 100)]
    # initial stop = 100*0.98 = 98; bar1 low 97 touches the stop and the target (102) was also hit
    j, r = run_trade(bars, 0, Rule("w", target=0.02, frac=0.5, trail=0.02), FEE0)
    assert j == 1 and r == pytest.approx(-0.02)


def test_target_gap_up_fills_at_open():
    bars = [bar(100, 100, 100, 100), bar(104, 105, 104, 105), bar(105, 105, 100, 100)]
    j, r = run_trade(bars, 0, Rule("u", target=0.02, frac=0.5, trail=0.02, max_bars=5), FEE0)
    assert j == 2
    assert r == pytest.approx(0.5 * 0.04 + 0.5 * (105 * 0.98 / 100 - 1))


def test_time_exit_at_close():
    bars = [bar(100, 100, 100, 100)] + [bar(100, 100.5, 99.9, 100.2)] * 4
    j, r = run_trade(bars, 0, Rule("t", target=0.5, frac=0.5, trail=0.5, max_bars=3), FEE0)
    assert j == 3 and r == pytest.approx(0.002)


def test_fees_reduce_return():
    bars = [bar(100, 100, 100, 100)] + [bar(100, 100.5, 99.9, 100.2)] * 4
    _, free = run_trade(bars, 0, Rule("t", target=0.5, frac=0.0, trail=0.5, max_bars=3), 0.0)
    _, paid = run_trade(bars, 0, Rule("t", target=0.5, frac=0.0, trail=0.5, max_bars=3), 0.0026)
    assert paid == pytest.approx(free - 0.0052, abs=2e-4)


def test_entries_find_cross_up_and_validate():
    closes = [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)]
    bars = [bar(c, c + 0.5, c - 0.5, c) for c in closes]
    es = entries(bars, 3, 8)
    assert es and all(i > 30 for i in es)
    with pytest.raises(ValueError):
        entries(bars, 8, 3)


def test_trades_are_sequential_and_summary():
    closes = [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]
    bars = [bar(c, c + 0.5, c - 0.5, c) for c in closes]
    rs = trades(bars, Rule("a", target=0.05, frac=0.5, trail=0.05), 3, 8, 0.0)
    assert rs
    s = summarise(rs)
    assert s["trades"] == len(rs) and s["worst"] <= s["mean"] <= s["best"]
    assert summarise([]) == {"trades": 0}


def test_load_bars_and_cli(tmp_path, capsys):
    closes = [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c + 0.5},{c - 0.5},{c},{c},1,1" for i, c in enumerate(closes)] + ["bad,row", "9,1,1,2,1,1,1,1"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_bars(p)) == 90
    assert main([str(p)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert set(out) >= {"no_scale", "half_at_2pct"}
