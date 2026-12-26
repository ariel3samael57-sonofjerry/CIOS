"""Tests for ATR stops Variant C (stdlib only). Run: python3 test_atr_stops.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat
import paper_loop as ploop


def test_atr():
    h = [1.1, 1.2, 1.15, 1.3, 1.25]
    l = [1.0, 1.05, 1.0, 1.1, 1.05]
    c = [1.05, 1.1, 1.05, 1.2, 1.1]
    a = strat.atr(h, l, c, 3)
    assert len(a) == 5
    assert a[0] is None
    assert a[1] is None
    # TRs: 0.10, 0.15, 0.15 -> first ATR = 0.40/3
    assert abs(a[2] - 0.4 / 3) < 1e-9
    assert abs(a[3] - ((0.4 / 3) * 2 + 0.25) / 3) < 1e-9
    print('PASS atr')


def test_stop_target():
    s, t = strat.stop_target(1.2, 1, 0.1, 1.5, 3.0)
    assert abs(s - 1.05) < 1e-9 and abs(t - 1.5) < 1e-9
    s, t = strat.stop_target(1.2, -1, 0.1, 1.5, 3.0)
    assert abs(s - 1.35) < 1e-9 and abs(t - 0.9) < 1e-9
    print('PASS stop_target')


def test_risk_units():
    # EUR_USD: risk $1000, stop 1.5*0.01=0.015 USD/unit -> 1000/0.015 = 66666
    u = strat.risk_units('EUR_USD', 100000, 1.0, 0.01, 1.1, 1.5, 500000)
    assert u == 66666, u
    # USD_JPY: stop 1.5*0.1/110 = 0.0013636 USD/unit -> 1000/0.0013636 = 733333, capped at 500000
    u = strat.risk_units('USD_JPY', 100000, 1.0, 0.1, 110.0, 1.5, 500000)
    assert u == 500000, u
    u = strat.risk_units('USD_JPY', 100000, 1.0, 0.1, 110.0, 1.5, 1000000)
    assert u == 733333, u
    assert strat.risk_units('EUR_USD', 100000, 1.0, 0.01, 1.1, 1.5, 1000) == 1000
    assert strat.risk_units('EUR_USD', 100000, 1.0, None, 1.1) == 0
    print('PASS risk_units')


def test_check_exit():
    assert ploop.check_exit({'direction': 1, 'stop': 1.0, 'target': 1.5}, 0.99) == 'stop'
    assert ploop.check_exit({'direction': 1, 'stop': 1.0, 'target': 1.5}, 1.6) == 'target'
    assert ploop.check_exit({'direction': -1, 'stop': 1.5, 'target': 1.0}, 1.6) == 'stop'
    assert ploop.check_exit({'direction': -1, 'stop': 1.5, 'target': 1.0}, 0.9) == 'target'
    assert ploop.check_exit({'direction': 1, 'stop': 1.0, 'target': 1.5}, 1.2) is None
    assert ploop.check_exit({'direction': 1}, 1.2) is None
    print('PASS check_exit')


def test_can_open():
    st = {'last_exit': {'EUR_USD': {'direction': 1, 'reason': 'stop', 'time': ''}}}
    assert ploop.can_open('EUR_USD', 1, st) is False
    assert ploop.can_open('EUR_USD', -1, st) is True
    st = {'last_exit': {'EUR_USD': {'direction': 1, 'reason': 'target', 'time': ''}}}
    assert ploop.can_open('EUR_USD', 1, st) is False
    st = {'last_exit': {'EUR_USD': {'direction': 1, 'reason': 'flip', 'time': ''}}}
    assert ploop.can_open('EUR_USD', 1, st) is True
    assert ploop.can_open('EUR_USD', 1, {'last_exit': {}}) is True
    print('PASS can_open')


if __name__ == '__main__':
    ok = True
    for fn in [test_atr, test_stop_target, test_risk_units, test_check_exit, test_can_open]:
        try:
            fn()
        except Exception as e:
            print('FAIL', fn.__name__, e)
            ok = False
    print('ALL PASS' if ok else 'SOME FAILED')
    sys.exit(0 if ok else 1)
