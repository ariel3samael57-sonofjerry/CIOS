"""Tests for krakenbot/trailing_stop_variants.py (job #4660, paper only)."""

import json

import pytest

from krakenbot.trailing_stop_variants import (
    Variant,
    atr_series,
    compare,
    load_csv,
    main,
    net_return,
    pooled,
    run_trade,
)


def bars(rows):
    o = [r[0] for r in rows]
    h = [r[1] for r in rows]
    lo = [r[2] for r in rows]
    c = [r[3] for r in rows]
    return o, h, lo, c


def _run(rows, v, fee=0.0):
    o, h, lo, c = bars(rows)
    return run_trade(o, h, lo, c, atr_series(h, lo, c, v.atr_period), 0, v, fee)


def test_variant_validation():
    with pytest.raises(ValueError):
        Variant("x", "nope")
    with pytest.raises(ValueError):
        Variant("x", "fixed", pct=0)
    with pytest.raises(ValueError):
        Variant("x", "atr", atr_mult=0)
    with pytest.raises(ValueError):
        Variant("x", "breakeven", arm_pct=0)


def test_fixed_stop_fills_at_stop_price():
    rows = [(100, 100, 100, 100), (100, 101, 99.5, 100.5), (100.5, 100.6, 97.0, 98)]
    e = _run(rows, Variant("f", "fixed", pct=0.02, max_bars=10))
    # stop after bar 1 = 101 * 0.98 = 98.98; bar 2 low 97 <= stop, open above
    assert (e.index, e.reason) == (2, "stop")
    assert e.price == pytest.approx(98.98)


def test_gap_down_fills_at_open():
    rows = [(100, 100, 100, 100), (95, 96, 94, 95)]
    e = _run(rows, Variant("f", "fixed", pct=0.02, max_bars=10))
    assert (e.index, e.price, e.reason) == (1, 95, "stop")


def test_bar_high_does_not_lift_stop_within_same_bar():
    # Bar 1 spikes to 110 and falls to 99: with the stop at 98 it must NOT exit,
    # and the spike only lifts the stop for bar 2 (110 * 0.98 = 107.8).
    rows = [(100, 100, 100, 100), (100, 110, 99, 99), (99, 99.5, 98.5, 99)]
    e = _run(rows, Variant("f", "fixed", pct=0.02, max_bars=10))
    assert (e.index, e.reason) == (2, "stop")
    assert e.price == pytest.approx(99.0)  # gap: opened below 107.8, fill at open


def test_time_exit_and_end_of_data():
    rows = [(100, 100.2, 99.9, 100)] * 6
    assert _run(rows, Variant("h", "hold", max_bars=3)).reason == "time"
    e = _run(rows, Variant("h", "hold", max_bars=50))
    assert (e.index, e.reason) == (5, "end")


def test_breakeven_arms_then_protects_entry():
    rows = [(100, 100, 100, 100), (100, 101.5, 100, 101), (101, 101.2, 99.9, 100)]
    e = _run(rows, Variant("b", "breakeven", pct=0.05, arm_pct=0.01, max_bars=10))
    # armed after bar 1 (+1.5 %) -> stop at entry 100; bar 2 low 99.9 touches it.
    assert (e.index, e.reason) == (2, "stop")
    assert e.price == pytest.approx(100.0)


def test_atr_series_and_chandelier():
    h = [10 + i * 0.1 for i in range(30)]
    lo = [x - 1.0 for x in h]
    c = [x - 0.5 for x in h]
    a = atr_series(h, lo, c, 14)
    assert a[12] is None and a[13] == pytest.approx(1.0, abs=0.2)
    o = c[:]
    e = run_trade(o, h, lo, c, a, 20, Variant("a", "atr", atr_mult=3.0, max_bars=5), 0.0)
    assert e.reason == "time"  # steady uptrend never touches the chandelier


def test_net_return_fees():
    assert net_return(100, 100, 0.0) == 0.0
    assert net_return(100, 100, 0.01) < -0.019
    assert net_return(100, 110, 0.0) == pytest.approx(0.10)


def test_compare_same_entries_and_validation():
    rows = [(100 + i * 0.01,) * 4 for i in range(400)]
    o, h, lo, c = bars(rows)
    res = compare(o, h, lo, c, [Variant("a", "hold", max_bars=10),
                                Variant("b", "fixed", pct=0.5, max_bars=10)], every=50)
    assert res["a"]["trades"] == res["b"]["trades"] == len(range(50, 399, 50))
    assert res["a"]["mean_net_return"] == pytest.approx(res["b"]["mean_net_return"])
    with pytest.raises(ValueError):
        compare(o, h, lo, c[:-1], [Variant("a", "hold")])


def test_load_csv_skips_bad_rows_and_cli(tmp_path, capsys):
    p = tmp_path / "X_15.csv"
    lines = ["ts,open,high,low,close,vwap,volume,count"]
    px = 1.0
    for i in range(300):
        lines.append(f"{i},{px},{px * 1.001},{px * 0.999},{px * 1.0002},0,1,1")
        px *= 1.0002
    lines.append("300,bad,1,1,1,0,1,1")
    lines.append("301,1,0.5,2,1,0,1,1")  # high < low
    p.write_text("\n".join(lines))
    assert len(load_csv(p)[3]) == 300
    assert main([str(p), "--every", "50"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["files"] == 1 and "atr-3x" in out["variants"]
    assert pooled([p], every=50)["variants"]["hold-96"]["trades"] > 0
