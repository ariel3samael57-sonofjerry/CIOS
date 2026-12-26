"""Tests for PaperGuard. Run: python3 test_paperguard.py"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper_guard import PaperGuard, PaperGuardError


def write_env(path, text):
    with open(path, 'w') as f:
        f.write(text)


def expect_block(text, label):
    with tempfile.NamedTemporaryFile('w', delete=False) as tf:
        tf.write(text)
        p = tf.name
    try:
        PaperGuard(p).check()
        print('FAIL: %s was NOT blocked' % label)
        return False
    except PaperGuardError as e:
        print('PASS: %s blocked (%s)' % (label, e))
        return True
    finally:
        os.unlink(p)


def expect_allow(text, label):
    with tempfile.NamedTemporaryFile('w', delete=False) as tf:
        tf.write(text)
        p = tf.name
    try:
        PaperGuard(p).check()
        print('PASS: %s allowed' % label)
        return True
    except PaperGuardError as e:
        print('FAIL: %s blocked unexpectedly (%s)' % (label, e))
        return False
    finally:
        os.unlink(p)


ok = True
ok &= expect_allow('OANDA_API_KEY=x\nOANDA_ENV=live_READONLY_prices_only\nLIVE_TRADING=false\nOANDA_ORDERS_ALLOWED=false\n', 'read-only live (Option B)')
ok &= expect_allow('OANDA_API_KEY=x\nOANDA_ENV=practice\nLIVE_TRADING=false\nOANDA_ORDERS_ALLOWED=false\n', 'practice')
ok &= expect_block('OANDA_API_KEY=x\nOANDA_ENV=live\nLIVE_TRADING=true\nOANDA_ORDERS_ALLOWED=false\n', 'LIVE_TRADING=true')
ok &= expect_block('OANDA_API_KEY=x\nOANDA_ENV=live_READONLY_prices_only\nLIVE_TRADING=false\nOANDA_ORDERS_ALLOWED=true\n', 'OANDA_ORDERS_ALLOWED=true')
ok &= expect_block('OANDA_API_KEY=x\nOANDA_ENV=live\nLIVE_TRADING=false\nOANDA_ORDERS_ALLOWED=false\n', 'live env without read-only')
# non-GET blocked
try:
    PaperGuard().assert_get_only('POST')
    print('FAIL: POST was NOT blocked')
    ok = False
except PaperGuardError as e:
    print('PASS: POST blocked (%s)' % e)
try:
    PaperGuard().assert_get_only('DELETE')
    print('FAIL: DELETE was NOT blocked')
    ok = False
except PaperGuardError as e:
    print('PASS: DELETE blocked (%s)' % e)
PaperGuard().assert_get_only('GET')
print('PASS: GET allowed')
print('ALL PASS' if ok else 'SOME FAILED')
sys.exit(0 if ok else 1)
