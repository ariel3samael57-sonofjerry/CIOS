"""Job #2582: ADX filter extension for paper regime code."""

import pathlib
import random
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot.regime_adx import AdxRegimeFilter, AdxState, wilder_adx
from krakenbot.strategies import Signal


def trend(n=80, step=1.0, seed=0):
    rng = random.Random(seed)
    c, h, lo = [], [], []
    p = 100.0
    for _ in range(n):
        p += step + rng.gauss(0, 0.2)
        c.append(p)
        h.append(p + 0.5)
        lo.append(p - 0.5)
    return h, lo, c


def chop(n=80, seed=0):
    rng = random.Random(seed)
    c = [100 + rng.uniform(-1, 1) for _ in range(n)]
    return [x + 0.8 for x in c], [x - 0.8 for x in c], c


def test_warmup_alignment():
    h, lo, c = trend(40)
    pdi, _mdi, adx = wilder_adx(h, lo, c, 14)
    assert pdi[13] is None and pdi[14] is not None
    assert adx[26] is None and adx[27] is not None


def test_uptrend_high_adx_plus_di_leads():
    h, lo, c = trend()
    pdi, mdi, adx = wilder_adx(h, lo, c)
    assert adx[-1] > 40
    assert pdi[-1] > mdi[-1]
    hd, ld, cd = trend(step=-1.0)
    pdi, mdi, adx = wilder_adx(hd, ld, cd)
    assert adx[-1] > 40
    assert mdi[-1] > pdi[-1]


def test_chop_low_adx():
    h, lo, c = chop()
    _, _, adx = wilder_adx(h, lo, c)
    assert adx[-1] < 25


def test_flat_series_no_division_error():
    _, _, adx = wilder_adx([1.0] * 40, [1.0] * 40, [1.0] * 40)
    assert adx[-1] == 0.0


def longs(n=2):
    return [Signal(name=f"s{i}", direction=1) for i in range(n)]


def test_filter_allows_long_in_uptrend_only():
    f = AdxRegimeFilter()
    assert f.filter_with_ohlc(longs(), *trend()) == 1
    assert f.filter_with_ohlc(longs(), *chop()) is None
    assert f.filter_with_ohlc(longs(), *trend(step=-1.0)) is None  # DI disagrees
    assert f.filter_with_ohlc(longs(1), *trend()) is None  # confluence < 2
    shorts = [Signal(name=f"s{i}", direction=-1) for i in range(2)]
    assert f.filter_with_ohlc(shorts, *trend(step=-1.0)) == -1


def test_warmup_fails_closed():
    assert AdxRegimeFilter().filter_with_ohlc(longs(), *trend(20)) is None


def test_hysteresis():
    f = AdxRegimeFilter(enter_adx=25, exit_adx=20)
    # A strong trend that fades into chop: trending, then not.
    h1, l1, c1 = trend(60)
    h2, l2, c2 = chop(60, seed=3)
    off = c1[-1] - 100
    rs = f.regime_series(h1 + [x + off for x in h2], l1 + [x + off for x in l2], c1 + [x + off for x in c2])
    flags = [s.trending for s in rs]
    adx = [s.adx for s in rs]
    assert flags[59] is True
    assert flags[-1] is False
    # Hysteresis: while ADX sits between exit and enter, the prior regime holds.
    for i in range(1, len(rs)):
        a = adx[i]
        if a is not None and adx[i - 1] is not None and f.exit_adx <= a < f.enter_adx:
            assert flags[i] == flags[i - 1]


def test_allows_rules():
    f = AdxRegimeFilter(require_rising=True)
    st = AdxState(adx=30, plus_di=30, minus_di=10, trending=True, rising=False)
    assert not f.allows(st, 1)
    st = AdxState(adx=30, plus_di=30, minus_di=10, trending=True, rising=True)
    assert f.allows(st, 1)
    assert not f.allows(st, -1)


def test_validation():
    with pytest.raises(ValueError):
        AdxRegimeFilter(enter_adx=20, exit_adx=25)
    with pytest.raises(ValueError):
        wilder_adx([1, 2], [1], [1, 2])
