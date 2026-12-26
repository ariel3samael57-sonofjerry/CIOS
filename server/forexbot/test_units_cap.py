"""Tests for the units_per_trade hard cap (stdlib only). Run: python3 test_units_cap.py"""

import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location(
    "forexbot_self_dev",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "forexbot-self-dev.py"))
sd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sd)


def test_cap_constant():
    assert sd.MAX_UNITS_PER_TRADE == 500000
    print('PASS cap constant is 500000')


def test_rejects_oversize():
    ok, why = sd.sizing_cap_check({'params': {'units_per_trade': 600000}})
    assert ok is False, ok
    assert 'exceeds hard cap' in why, why
    ok, why = sd.sizing_cap_check({'params': {'units_per_trade': 500001}})
    assert ok is False
    print('PASS rejects oversize')


def test_allows_at_and_under_cap():
    ok, _ = sd.sizing_cap_check({'params': {'units_per_trade': 500000}})
    assert ok is True
    ok, _ = sd.sizing_cap_check({'params': {'units_per_trade': 100000}})
    assert ok is True
    ok, _ = sd.sizing_cap_check({'params': {'units_per_trade': 5000}})
    assert ok is True
    print('PASS allows at and under cap')


def test_no_units_param_passes():
    ok, _ = sd.sizing_cap_check({'params': {'fast_ema': 20}})
    assert ok is True
    ok, _ = sd.sizing_cap_check({'params': {}})
    assert ok is True
    ok, _ = sd.sizing_cap_check({})
    assert ok is True
    print('PASS no units param passes')


def test_rejects_non_positive():
    ok, _ = sd.sizing_cap_check({'params': {'units_per_trade': 0}})
    assert ok is False
    ok, _ = sd.sizing_cap_check({'params': {'units_per_trade': -100}})
    assert ok is False
    print('PASS rejects non-positive')


if __name__ == '__main__':
    ok = True
    for fn in [test_cap_constant, test_rejects_oversize, test_allows_at_and_under_cap,
               test_no_units_param_passes, test_rejects_non_positive]:
        try:
            fn()
        except Exception as e:
            print('FAIL', fn.__name__, e)
            ok = False
    print('ALL PASS' if ok else 'SOME FAILED')
    sys.exit(0 if ok else 1)
