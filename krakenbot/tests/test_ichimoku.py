"""Tests for krakenbot/evolve/ichimoku.py (job #5842, paper only)."""

import json

import pytest

from krakenbot.evolve.ichimoku import (
    cloud_state,
    ichimoku,
    ichimoku_trade_returns,
    load_hlc,
    main,
)


def line(n, start=100.0, step=1.0):
    c = [start + step * i for i in range(n)]
    return [x + 0.5 for x in c], [x - 0.5 for x in c], c


def test_tenkan_kijun_midpoints():
    h, l, c = line(40)
    ich = ichimoku(h, l, c)
    assert ich["tenkan"][7] is None and ich["tenkan"][8] is not None
    assert ich["tenkan"][8] == pytest.approx((max(h[0:9]) + min(l[0:9])) / 2)
    assert ich["kijun"][25] == pytest.approx((max(h[0:26]) + min(l[0:26])) / 2)


def test_cloud_is_shifted_so_no_lookahead():
    h, l, c = line(120)
    ich = ichimoku(h, l, c)
    # span_a visible at bar i equals the Tenkan/Kijun average computed at bar i-26
    i = 90
    assert ich["span_a"][i] == pytest.approx((ich["tenkan"][i - 26] + ich["kijun"][i - 26]) / 2)
    assert ich["span_a"][25] is None and ich["span_b"][26 + 50] is None
    assert ich["span_b"][26 + 51] is not None


def test_chikou_is_future_close_at_plot_bar():
    h, l, c = line(60)
    assert ichimoku(h, l, c)["chikou"][10] == c[36]
    assert ichimoku(h, l, c)["chikou"][-1] is None


def test_series_changing_in_future_does_not_change_past():
    h, l, c = line(120)
    a = ichimoku(h, l, c)
    h2, l2, c2 = list(h), list(l), list(c)
    h2[-1] += 50
    l2[-1] += 50
    c2[-1] += 50
    b = ichimoku(h2, l2, c2)
    for key in ("tenkan", "kijun", "span_a", "span_b"):
        assert a[key][:-1] == b[key][:-1]


@pytest.mark.parametrize("price,a,b,expected", [(10, 5, 8, 1), (3, 5, 8, -1), (6, 5, 8, 0), (6, None, 8, 0)])
def test_cloud_state(price, a, b, expected):
    assert cloud_state(price, a, b) == expected


def test_parameter_and_length_validation():
    h, l, c = line(60)
    with pytest.raises(ValueError):
        ichimoku(h, l, c[:-1])
    with pytest.raises(ValueError):
        ichimoku(h, l, c, tenkan=30, kijun=26)


def swing():
    h0, l0, c0 = line(80, 100.0, -0.2)
    h1, l1, c1 = line(80, 84.0, 1.5)
    h2, l2, c2 = line(80, 204.0, -2.0)
    return h0 + h1 + h2, l0 + l1 + l2, c0 + c1 + c2


def test_trade_made_in_uptrend_swing():
    h, l, c = swing()
    rets = ichimoku_trade_returns(h, l, c, fee=0.0)
    assert len(rets) >= 1 and rets[0] > 0


def test_fee_lowers_return():
    h, l, c = swing()
    assert ichimoku_trade_returns(h, l, c, 0.01)[0] < ichimoku_trade_returns(h, l, c, 0.0)[0]


def test_load_and_cli(tmp_path, capsys):
    h, l, c = swing()
    p = tmp_path / "x.csv"
    rows = ["ts,open,high,low,close,vwap,volume,count"]
    rows += [f"{i},{cl},{hi},{lo},{cl},{cl},1,1" for i, (hi, lo, cl) in enumerate(zip(h, l, c))]
    rows.append("bad,row")
    p.write_text("\n".join(rows) + "\n")
    assert len(load_hlc(str(p))[0]) == len(c)
    assert main([str(p)]) == 0
    assert json.loads(capsys.readouterr().out)["files"] == 1
