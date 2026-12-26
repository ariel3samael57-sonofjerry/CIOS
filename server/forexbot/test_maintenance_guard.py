"""Dry-run proof for the OANDA maintenance entry guard.

Proves: synthetic entry attempt inside the window is held on the main
book and stock arm paths; outside the window (and after release) the
same attempt proceeds. Uses a temp guard file only -- real ledgers and
the real guard file are untouched.
"""
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maintenance_guard as mg

FAILS = []


def check(name, cond):
    print('%s: %s' % ('PASS' if cond else 'FAIL', name))
    if not cond:
        FAILS.append(name)


def dt(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00'))


def main():
    tmp = tempfile.mkdtemp(prefix='maintguard-test-')
    gp = os.path.join(tmp, 'maintenance-guard.json')
    g = {'windows': [{'label': 'oanda-2026-12-11',
                      'start_utc': '2026-12-11T22:00:00Z',
                      'end_utc': '2026-12-12T00:00:00Z',
                      'snapshot_taken': True, 'released_utc': None,
                      'finding': 'cannot_be_ruled_out'}]}
    mg.save_guard(g, gp)

    held, reason = mg.entries_held(now=dt('2026-12-11T23:00:00Z'), path=gp)
    check('in-window held', held and 'maintenance_window' in reason)
    held, _ = mg.entries_held(now=dt('2026-12-11T21:59:00Z'), path=gp)
    check('before window not held', not held)
    held, reason = mg.entries_held(now=dt('2026-12-12T01:00:00Z'), path=gp)
    check('after window awaiting health check held',
          held and 'awaiting_health_check' in reason)
    check('release works', mg.release('oanda-2026-12-11', path=gp))
    held, _ = mg.entries_held(now=dt('2026-12-12T01:00:00Z'), path=gp)
    check('after release not held', not held)

    # Main-book entry path: synthetic open_position attempt.
    os.environ['MAINT_GUARD_PATH'] = gp
    g = mg.load_guard(gp)
    g['windows'][0]['released_utc'] = None
    # Window covering "now" for the live entry-path call.
    now = datetime.now(timezone.utc)
    from datetime import timedelta
    g['windows'][0]['start_utc'] = (now - timedelta(hours=1)).strftime(
        '%Y-%m-%dT%H:%M:%SZ')
    g['windows'][0]['end_utc'] = (now + timedelta(hours=1)).strftime(
        '%Y-%m-%dT%H:%M:%SZ')
    mg.save_guard(g, gp)
    mg.GUARD_PATH = gp

    import paper_loop
    import strategy as strat
    cfg = strat.load_config()
    closes = [1.1000 + 0.0004 * ((i * 7) % 5) for i in range(60)]
    highs = [c + 0.0012 for c in closes]
    lows = [c - 0.0012 for c in closes]
    prices = {'EUR_USD': closes[-1]}
    st = {'cash': 100000.0, 'positions': {}, 'trades': 0, 'wins': 0,
          'realized': 0.0, 'fees': 0.0, 'start_cash': 100000.0}
    opened = paper_loop.open_position(st, 'EUR_USD', 1, closes[-1],
                                      closes, highs, lows, cfg, prices)
    check('main book entry held in window',
          opened is False and st['positions'] == {})

    g = mg.load_guard(gp)
    g['windows'][0]['end_utc'] = (now - timedelta(minutes=5)).strftime(
        '%Y-%m-%dT%H:%M:%SZ')
    g['windows'][0]['released_utc'] = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    mg.save_guard(g, gp)
    opened = paper_loop.open_position(st, 'EUR_USD', 1, closes[-1],
                                      closes, highs, lows, cfg, prices)
    check('main book entry proceeds after release',
          opened is True and 'EUR_USD' in st['positions'])

    # Stock arm entry path.
    g = mg.load_guard(gp)
    g['windows'][0]['start_utc'] = (now - timedelta(hours=1)).strftime(
        '%Y-%m-%dT%H:%M:%SZ')
    g['windows'][0]['end_utc'] = (now + timedelta(hours=1)).strftime(
        '%Y-%m-%dT%H:%M:%SZ')
    g['windows'][0]['released_utc'] = None
    mg.save_guard(g, gp)
    import stock_loop
    scfg = stock_loop.load_cfg()
    sst = {'cash': 100000.0, 'positions': {}, 'trades': 0, 'wins': 0,
           'realized': 0.0, 'fees': 0.0}
    scloses = [200.0 + 0.4 * ((i * 3) % 4) for i in range(60)]
    shighs = [c + 1.0 for c in scloses]
    slows = [c - 1.0 for c in scloses]
    opened, why = stock_loop.open_position(
        sst, 'NVDA', scloses[-1], shighs, slows, scloses, scfg,
        {'NVDA': scloses[-1]}, {})
    check('stock arm entry held in window',
          opened is False and why == 'maintenance_hold'
          and sst['positions'] == {})

    print('RESULT: %s (%d failures)' % (
        'ALL PASS' if not FAILS else 'FAILURES', len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
