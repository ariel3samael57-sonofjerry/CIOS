"""Tests for krakenbot/evolve/linreg_slope.py (jobs #4661/#5130, paper only)."""

import json

import pytest

from krakenbot.evolve.linreg_slope import (
    forward_check,
    linreg,
    main,
    slope_filter,
    slope_series,
)


def test_linreg_exact_line():
    s, a, r2 = linreg([3.0, 5.0, 7.0, 9.0])
    assert s == pytest.approx(2.0) and a == pytest.approx(3.0) and r2 == pytest.approx(1.0)


def test_linreg_flat_has_zero_slope_and_r2():
    assert linreg([4.0] * 5) == (0.0, 4.0, 0.0)


def test_linreg_noise_has_low_r2():
    assert linreg([1, 3, 1, 3, 1, 3, 1, 3])[2] < 0.1


def test_linreg_needs_two_points():
    with pytest.raises(ValueError):
        linreg([1.0])


def test_slope_series_relative_and_warmup():
    out = slope_series([100.0 + i for i in range(30)], window=10)
    assert out[0] is None and out[8] is None
    r2 = out[-1][1]
    assert r2 == pytest.approx(1.0)


def test_slope_series_scale_invariant():
    a = slope_series([100.0 + i for i in range(30)], 10)[-1][0]
    b = slope_series([1000.0 + 10 * i for i in range(30)], 10)[-1][0]
    assert a == pytest.approx(b)


def test_filter_passes_clean_uptrend_not_downtrend_or_chop():
    up = [100.0 * 1.003 ** i for i in range(40)]
    down = [100.0 * 0.997 ** i for i in range(40)]
    chop = [100.0 + (i % 2) for i in range(40)]
    assert slope_filter(up)[-1] and not slope_filter(down)[-1] and not slope_filter(chop)[-1]


def test_window_validation():
    with pytest.raises(ValueError):
        slope_series([1.0, 2.0, 3.0], window=2)


def _csv(tmp_path, closes):
    p = tmp_path / "x.csv"
    lines = ["ts,open,high,low,close,vwap,volume,count"]
    lines += [f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(closes)]
    p.write_text("\n".join(lines) + "\n")
    return str(p)


def test_forward_check_on_trending_file(tmp_path, capsys):
    path = _csv(tmp_path, [100.0 * 1.003 ** i for i in range(80)])
    r = forward_check([path], horizon=4)
    assert r["filter_on"]["bars"] > 0 and r["filter_on"]["mean_fwd"] > 0
    assert main([path, "--horizon", "4"]) == 0
    assert json.loads(capsys.readouterr().out)["files"] == 1
