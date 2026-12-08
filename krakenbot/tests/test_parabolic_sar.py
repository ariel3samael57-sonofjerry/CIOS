"""Tests for krakenbot/evolve/parabolic_sar.py (jobs #5403/#2537, paper only)."""

import json

import pytest

from krakenbot.evolve.parabolic_sar import load_hlc, main, psar, psar_trade_returns


def trend(n, start=100.0, step=1.0):
    c = [start + step * i for i in range(n)]
    return [x + 0.5 for x in c], [x - 0.5 for x in c], c


def test_uptrend_sar_stays_below_lows_and_rises():
    h, l, _ = trend(30)
    out = psar(h, l)
    assert all(t == 1 for _, t in out)
    assert all(sar <= lo for (sar, _), lo in zip(out, l))
    sars = [s for s, _ in out]
    assert sars == sorted(sars)


def test_downtrend_flips_to_minus_one():
    h, l, _ = trend(30, step=-1.0)
    out = psar(h, l)
    assert out[-1][1] == -1 and out[-1][0] >= h[-1]


def test_reversal_flips_trend():
    h1, l1, _ = trend(20)
    h2, l2, _ = trend(20, start=119.0, step=-2.0)
    out = psar(h1 + h2, l1 + l2)
    assert out[19][1] == 1 and out[-1][1] == -1


def test_acceleration_is_capped():
    h, l, _ = trend(200)
    out = psar(h, l, af_start=0.02, af_step=0.02, af_max=0.2)
    gaps = [lo - s for (s, _), lo in zip(out, l)]
    assert max(gaps[100:]) <= max(gaps[:100]) * 3  # no runaway: SAR keeps trailing close


@pytest.mark.parametrize("kw", [{"af_start": 0.0}, {"af_start": 0.5, "af_max": 0.2}])
def test_bad_af(kw):
    h, l, _ = trend(5)
    with pytest.raises(ValueError):
        psar(h, l, **kw)


def test_length_validation():
    with pytest.raises(ValueError):
        psar([1.0, 2.0], [1.0])
    with pytest.raises(ValueError):
        psar([1.0], [1.0])


def swing(down_step=-3.0):
    """Down, then up, then down again: one complete long trade."""
    h0, l0, c0 = trend(20, start=100.0, step=-1.0)
    h1, l1, c1 = trend(30, start=80.0, step=2.0)
    h2, l2, c2 = trend(30, start=138.0, step=down_step)
    return h0 + h1 + h2, l0 + l1 + l2, c0 + c1 + c2


def test_trade_on_down_up_down_is_positive_before_fees():
    h, l, c = swing()
    rets = psar_trade_returns(h, l, c, fee=0.0)
    assert len(rets) == 1 and rets[0] > 0


def test_fee_lowers_return():
    h, l, c = swing()
    a = psar_trade_returns(h, l, c, fee=0.0)
    b = psar_trade_returns(h, l, c, fee=0.01)
    assert a and b and b[0] < a[0]


def _csv(tmp_path):
    h1, l1, c1 = trend(30)
    h2, l2, c2 = trend(30, start=129.0, step=-1.5)
    p = tmp_path / "x.csv"
    rows = ["ts,open,high,low,close,vwap,volume,count"]
    for i, (hi, lo, cl) in enumerate(zip(h1 + h2, l1 + l2, c1 + c2)):
        rows.append(f"{i},{cl},{hi},{lo},{cl},{cl},1,1")
    rows.append("bad,row")
    p.write_text("\n".join(rows) + "\n")
    return str(p)


def test_load_and_cli(tmp_path, capsys):
    path = _csv(tmp_path)
    h, l, c = load_hlc(path)
    assert len(h) == len(l) == len(c) == 60
    assert main([path]) == 0
    assert json.loads(capsys.readouterr().out)["files"] == 1
