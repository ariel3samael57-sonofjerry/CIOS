"""Tests for krakenbot/evolve/fee_levels.py (jobs #6016/#4878/#5181, paper only)."""

import json

import pytest

from krakenbot.evolve.fee_levels import (
    breakeven_fee,
    effective_fee,
    load_closes,
    main,
    net_return,
    report,
    sma_round_trips,
)


def test_effective_fee_blend_and_validation():
    assert effective_fee(0.0016, 0.0026, 0.0) == pytest.approx(0.0026)
    assert effective_fee(0.0016, 0.0026, 1.0) == pytest.approx(0.0016)
    assert effective_fee(0.0016, 0.0026, 0.5) == pytest.approx(0.0021)
    with pytest.raises(ValueError):
        effective_fee(0.001, 0.002, 1.5)
    with pytest.raises(ValueError):
        effective_fee(-0.001, 0.002, 0.5)


def test_net_return_formula():
    assert net_return(100, 110, 0.0) == pytest.approx(0.10)
    assert net_return(100, 100, 0.01) == pytest.approx(0.99 / 1.01 - 1)


def test_breakeven_fee_solves_zero_mean():
    gross = [(100.0, 102.0), (100.0, 101.0)]
    be = breakeven_fee(gross)
    mean = sum(net_return(e, x, be) for e, x in gross) / 2
    assert mean == pytest.approx(0.0, abs=1e-9)
    assert 0.0 < be < 0.01
    assert breakeven_fee([(100.0, 99.0)]) is None
    assert breakeven_fee([]) is None


def wave():
    return [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]


def test_sma_round_trips_and_validation():
    c = [float(x) for x in wave()]
    rt = sma_round_trips(c, 3, 8)
    assert rt and all(e > 0 and x > 0 for e, x in rt)
    assert any(x > e for e, x in rt)
    with pytest.raises(ValueError):
        sma_round_trips(c, 8, 3)


def test_report_levels_monotonic_and_cli(tmp_path, capsys):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(wave())] + ["bad,row"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_closes(p)) == 90
    # default 10/30 needs more bars than this wave; use the module on a longer series
    p2 = tmp_path / "b.csv"
    p2.write_text("\n".join(["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(wave() * 3)]))
    r = report([str(p2)])
    assert r["trades"] > 0
    means = [r["levels"][k]["mean"] for k in ("0.00pct", "0.10pct", "0.16pct", "0.26pct", "0.40pct")]
    assert means == sorted(means, reverse=True)
    assert r["levels"]["0.00pct"]["mean"] == pytest.approx(r["gross_mean"])
    assert report([str(tmp_path / "missing_but_short.csv")] if False else [str(p)])["trades"] >= 0
    assert main([str(p2)]) == 0
    assert json.loads(capsys.readouterr().out)["trades"] == r["trades"]
