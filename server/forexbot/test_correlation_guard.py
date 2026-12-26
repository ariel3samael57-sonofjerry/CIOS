"""Tests for the correlation guard (stdlib only). Run: python3 test_correlation_guard.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat
import paper_loop as ploop


def test_usd_direction():
    # xxx_USD long = short USD; USD_xxx long = long USD
    assert strat.usd_direction('EUR_USD', 1) == -1
    assert strat.usd_direction('EUR_USD', -1) == 1
    assert strat.usd_direction('GBP_USD', 1) == -1
    assert strat.usd_direction('AUD_USD', -1) == 1
    assert strat.usd_direction('NZD_USD', 1) == -1
    assert strat.usd_direction('USD_JPY', 1) == 1
    assert strat.usd_direction('USD_JPY', -1) == -1
    assert strat.usd_direction('USD_CHF', 1) == 1
    assert strat.usd_direction('USD_CAD', -1) == -1
    assert strat.usd_direction('EUR_JPY', 1) == 0
    print('PASS usd_direction')


def _st(positions):
    return {'positions': positions, 'last_exit': {}}


def test_guard_blocks_fifth():
    cfg = {'max_same_direction_usd': 4}
    # 4 open positions already long USD: EUR_USD short, GBP_USD short, USD_JPY long, USD_CAD long
    pos = {
        'EUR_USD': {'direction': -1},
        'GBP_USD': {'direction': -1},
        'USD_JPY': {'direction': 1},
        'USD_CAD': {'direction': 1},
    }
    st = _st(pos)
    # a 5th long-USD trade (AUD_USD short) must be blocked
    assert ploop.correlation_guard_ok('AUD_USD', -1, st, cfg) is False
    # a short-USD trade (AUD_USD long) is fine
    assert ploop.correlation_guard_ok('AUD_USD', 1, st, cfg) is True
    print('PASS guard blocks fifth')


def test_guard_allows_under_cap():
    cfg = {'max_same_direction_usd': 4}
    pos = {
        'EUR_USD': {'direction': -1},
        'GBP_USD': {'direction': -1},
        'USD_JPY': {'direction': 1},
    }
    st = _st(pos)
    # only 3 long-USD, a 4th is allowed
    assert ploop.correlation_guard_ok('AUD_USD', -1, st, cfg) is True
    print('PASS guard allows under cap')


def test_guard_ignores_pair_being_opened():
    cfg = {'max_same_direction_usd': 4}
    # pair being reopened after a flip: its old (opposite-direction) position must not count
    pos = {
        'EUR_USD': {'direction': 1},   # being flipped to short (long USD)
        'GBP_USD': {'direction': -1},
        'USD_JPY': {'direction': 1},
        'USD_CAD': {'direction': 1},
    }
    st = _st(pos)
    # 3 other long-USD positions; EUR_USD flip to short is the 4th -> allowed
    assert ploop.correlation_guard_ok('EUR_USD', -1, st, cfg) is True
    print('PASS guard ignores pair being opened')


def test_guard_default_cap():
    # no max_same_direction_usd in cfg -> default 4
    cfg = {}
    pos = {p: {'direction': -1} for p in ['EUR_USD', 'GBP_USD', 'AUD_USD', 'NZD_USD']}
    st = _st(pos)
    assert ploop.correlation_guard_ok('USD_JPY', 1, st, cfg) is False
    print('PASS guard default cap')


if __name__ == '__main__':
    ok = True
    for fn in [test_usd_direction, test_guard_blocks_fifth, test_guard_allows_under_cap,
               test_guard_ignores_pair_being_opened, test_guard_default_cap]:
        try:
            fn()
        except Exception as e:
            print('FAIL', fn.__name__, e)
            ok = False
    print('ALL PASS' if ok else 'SOME FAILED')
    sys.exit(0 if ok else 1)
