"""Tests for the lagged H1 trailing-lock replay, the walk-forward proof gate and
its paper-loop integration (stdlib only). Run: python3 test_lock_proof_gate.py
Paper only; no network, no OANDA, no real state files touched."""

import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat
import paper_loop as ploop
import lock_proof as lp

CFG = {'atr_trail_mult': 1.0, 'atr_trail_arm_mult': 0.5}


def _pos(d=1, entry=100.0, atr=2.0):
    return {'direction': d, 'entry': entry, 'atr': atr, 'entry_time': '2026-12-01T18:08:38Z', 'units': 1000}


def _c(i, hi, lo):
    return ('2026-12-01T%02d:00:00' % (19 + i) if i < 5 else '2026-12-02T%02d:00:00' % (i - 5), hi, lo)


def test_same_candle_never_stops_itself():
    # one candle spikes +10 then falls back through the stop it would raise: lagged rule must NOT exit
    r = strat.trail_replay(_pos(), [_c(0, 110.0, 99.0)], CFG)
    assert r['crossed'] is False and r['peak_px'] == 110.0 and r['trail_stop'] == 108.0
    # the legacy same-candle rule would have exited here (documented difference)
    _, _, crossed = strat.trail_decision(_pos(), 110.0, 99.0, CFG)
    assert crossed is True
    print('PASS lagged vs same-candle')


def test_later_candle_crosses_at_stop_and_gap_fills_at_extreme():
    cands = [_c(0, 110.0, 108.5), _c(1, 109.0, 107.0)]          # 2nd candle's low <= 108 stop
    r = strat.trail_replay(_pos(), cands, CFG)
    assert r['crossed'] and r['exit_px'] == 108.0 and r['exit_time'] == cands[1][0]
    gap = [_c(0, 110.0, 108.5), _c(1, 107.5, 106.0)]            # whole candle below stop: fill at its high
    r = strat.trail_replay(_pos(), gap, CFG)
    assert r['crossed'] and r['exit_px'] == 107.5
    s = strat.trail_replay(_pos(-1, 100.0), [_c(0, 101.0, 90.0), _c(1, 92.5, 91.0)], CFG)
    assert s['crossed'] and s['exit_px'] == 92.0 and s['trail_stop'] == 92.0
    print('PASS crossing and fills')


def test_arm_disabled_and_check_from():
    assert strat.trail_replay(_pos(), [_c(0, 100.5, 99.0), _c(1, 100.2, 90.0)], CFG)['crossed'] is False  # never armed (0.5 < 1.0)
    assert strat.trail_replay(_pos(), [_c(0, 120, 90), _c(1, 80, 70)], {'atr_trail_mult': 0.0})['crossed'] is False
    cands = [_c(0, 110.0, 108.5), _c(1, 109.0, 107.0)]
    assert strat.trail_replay(_pos(), cands, CFG, check_from='2026-12-02T00:00:00Z')['crossed'] is False  # crossing pre-dates enable
    assert strat.trail_replay(_pos(), cands, CFG, check_from='2026-12-01T00:00:00Z')['crossed'] is True
    r1 = strat.trail_replay(_pos(), cands, CFG)
    r2 = strat.trail_replay(_pos(), cands, CFG)
    assert r1 == r2                                                                     # stateless / idempotent
    print('PASS arm/disabled/check_from/idempotent')


def _series(vals):
    t = ['2026-01-%02dT%02d:00:00.000000000Z' % (1 + i // 6, (i % 6) * 4) for i in range(len(vals))]
    return {'times': t, 'open': vals, 'high': [v + 0.002 for v in vals], 'low': [v - 0.002 for v in vals], 'close': vals}


def test_sim_lock_beats_baseline_on_round_trip():
    up = [1.0 + 0.0004 * i for i in range(120)]
    peak = up[-1]
    down = [peak - 0.0015 * i for i in range(1, 12)] + [peak - 0.0165 - 0.00002 * i for i in range(60)]
    vals = [1.0] * 70 + up + down
    cfg = {'pairs': ['EUR_USD'], 'strategy_family': 'ema_cross', 'strategy_params': {'fast': 20, 'slow': 50},
           'atr_period': 14, 'atr_stop_mult': 1.5, 'atr_target_mult': 30.0, 'risk_pct': 1.0,
           'max_units_per_trade': 500000, 'spread_pips': 1.5}
    hist = {'pairs': {'EUR_USD': _series(vals)}, 'mode': 'lagged'}
    lp._SIG_CACHE.clear()
    base_tr, _, base_c = lp.run_all(hist, cfg, None)
    lk_tr, _, lk_c = lp.run_all(hist, cfg, (3.0, 0.5))
    assert any(t['reason'] == 'trail_lock' for t in lk_tr) and not any(t['reason'] == 'trail_lock' for t in base_tr)
    assert sum(t['net'] for t in lk_tr) > sum(t['net'] for t in base_tr)
    assert lp.max_dd(lk_c) <= lp.max_dd(base_c)
    print('PASS sim')


def test_max_dd():
    assert lp.max_dd([0, 5, 3, 8, 2, 9]) == 6 and lp.max_dd([]) == 0.0
    print('PASS max_dd')


def _res(passed=True, params=None):
    return {'replay_pass': passed, 'checks': {}, 'final_params': params or {'atr_trail_mult': 0.5, 'atr_trail_arm_mult': 0.5}}


def test_decide_streak_enable_revert():
    now = 1_800_000_000.0
    iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))
    off = {'atr_trail_mult': 0.0}
    u, a = lp.decide(_res(), None, off, True, True, now)
    assert u['pass'] and u['streak'] == 1 and a is None
    prev = dict(u, at=iso(now))
    u2, a2 = lp.decide(_res(), prev, off, True, True, now + 3600)          # too soon to count
    assert u2['streak'] == 1 and a2 is None and u2['keep_at']
    u3, a3 = lp.decide(_res(), prev, off, True, True, now + 3 * 3600)      # second pass -> enable
    assert u3['streak'] == 2 and a3 == 'enable'
    u4, a4 = lp.decide(_res(), prev, off, False, True, now + 3 * 3600)     # tests fail -> blocked
    assert not u4['pass'] and a4 is None and u4['streak'] == 0
    u5, a5 = lp.decide(_res(params={'atr_trail_mult': 1.0, 'atr_trail_arm_mult': 0.5}), prev, off, True, True, now + 3 * 3600)
    assert u5['streak'] == 1 and a5 is None                                # new cell restarts streak
    on = {'atr_trail_mult': 0.5, 'atr_trail_arm_mult': 0.5}
    f1, fa1 = lp.decide(_res(False), None, on, True, True, now)
    assert fa1 is None and f1['fail_streak'] == 1
    f2, fa2 = lp.decide(_res(False), dict(f1, at=iso(now)), on, True, True, now + 3 * 3600)
    assert fa2 == 'revert'
    p1, pa = lp.decide(_res(), dict(u, at=iso(now)), on, True, True, now + 3 * 3600)
    assert pa is None
    print('PASS decide')


class _FakeClient:
    """Canned H4 + H1 candles, no network. h1_fail raises on H1 requests."""
    def __init__(self, h4_closes, h1, h1_fail=False):
        self.h4, self.h1, self.h1_fail = h4_closes, h1, h1_fail

    def candles(self, pair, granularity='H4', count=400, price='M'):
        if granularity == 'H1':
            if self.h1_fail:
                raise RuntimeError('h1 down')
            return {'candles': [{'complete': True, 'time': t + '.000000000Z',
                                 'mid': {'o': '0', 'h': str(h), 'l': str(l), 'c': '0'}} for t, h, l in self.h1]}
        cs = []
        for i, c in enumerate(self.h4):
            cs.append({'complete': True, 'time': '2026-11-%02dT%02d:00:00.000000000Z' % (1 + i // 6, (i % 6) * 4),
                       'mid': {'o': str(c), 'h': str(c + 0.0005), 'l': str(c - 0.0005), 'c': str(c)}})
        return {'candles': cs}


def _run_loop(tmp, trail, h1, h1_fail=False, enabled_at=None):
    closes = [1.0 + 0.0004 * i for i in range(120)]            # EMA stays long
    cfg = {'pairs': ['EUR_USD'], 'strategy_family': 'ema_cross', 'strategy_params': {'fast': 20, 'slow': 50},
           'fast_ema': 20, 'slow_ema': 50, 'spread_pips': 1.5, 'atr_period': 14, 'atr_stop_mult': 1.5,
           'atr_target_mult': 30.0, 'risk_pct': 1.0, 'max_units_per_trade': 500000, 'max_same_direction_usd': 4,
           'atr_trail_mult': trail, 'atr_trail_arm_mult': 0.5}
    if enabled_at:
        cfg['atr_trail_enabled_at'] = enabled_at
    entry = 1.0
    st = {'cash': 100000.0, 'start_cash': 100000.0, 'trades': 0, 'wins': 0, 'realized': 0.0, 'fees': 0.0,
          'last_exit': {}, 'positions': {'EUR_USD': {'direction': 1, 'entry': entry, 'units': 100000,
                                                     'entry_time': '2026-12-01T00:05:00Z', 'stop': entry - 0.5,
                                                     'target': entry + 5.0, 'atr': 0.004}}}
    paths = {k: os.path.join(tmp, k) for k in ('state.json', 'trades.jsonl', 'cache.json', 'stats.json')}
    json.dump(st, open(paths['state.json'], 'w'))
    saved = {k: getattr(ploop, k) for k in ('PAPER_STATE', 'TRADES_LOG', 'CACHE', 'STATS_PATH', 'PaperGuard',
                                            'OandaReadOnlyClient')}
    saved_cfg = strat.load_config
    try:
        ploop.PAPER_STATE, ploop.TRADES_LOG = paths['state.json'], paths['trades.jsonl']
        ploop.CACHE, ploop.STATS_PATH = paths['cache.json'], paths['stats.json']
        ploop.PaperGuard = lambda: type('G', (), {'check': lambda self: None})()
        ploop.OandaReadOnlyClient = lambda: _FakeClient(closes, h1, h1_fail)
        strat.load_config = lambda: cfg
        ploop.main()
    finally:
        for k, v in saved.items():
            setattr(ploop, k, v)
        strat.load_config = saved_cfg
    out = json.load(open(paths['state.json']))
    trades = [json.loads(l) for l in open(paths['trades.jsonl'])] if os.path.exists(paths['trades.jsonl']) else []
    return out, trades, json.load(open(paths['stats.json']))


# entry 1.0, ATR 0.004: arm at +0.002; trail 1.0 ATR => stop = peak - 0.004
H1 = [('2026-12-01T01:00:00', 1.010, 1.000), ('2026-12-01T02:00:00', 1.030, 1.012),   # peak 1.030 -> stop 1.026
      ('2026-12-01T03:00:00', 1.028, 1.020)]                                           # low 1.020 <= 1.026 -> exit 1.026


def test_loop_trail_exit_at_stop_price():
    with tempfile.TemporaryDirectory() as d:
        st, trades, stats = _run_loop(d, 1.0, H1)
    assert 'EUR_USD' not in st['positions'], st['positions']
    assert trades and trades[-1]['exit_reason'] == 'trail_lock' and abs(trades[-1]['exit'] - 1.026) < 1e-9
    assert trades[-1]['usd_net'] > 0
    print('PASS loop trail exit')


def test_loop_disabled_untouched_and_h1_failure_skips():
    with tempfile.TemporaryDirectory() as d:
        st, trades, _ = _run_loop(d, 0.0, H1)
    assert 'EUR_USD' in st['positions'] and not trades
    with tempfile.TemporaryDirectory() as d:
        st, trades, _ = _run_loop(d, 1.0, H1, h1_fail=True)
    assert 'EUR_USD' in st['positions'] and not trades          # fail safe: skipped, retried next hour
    with tempfile.TemporaryDirectory() as d:                    # crossing happened before the lock was enabled
        st, trades, _ = _run_loop(d, 1.0, H1, enabled_at='2026-12-01T12:00:00Z')
    assert 'EUR_USD' in st['positions'] and not trades
    print('PASS loop disabled / H1 failure / enable-time')


def test_stats_have_peak_equity():
    with tempfile.TemporaryDirectory() as d:
        st, trades, stats = _run_loop(d, 0.0, H1)
    assert stats['peak_equity'] >= stats['equity'] and 'drawdown_from_peak' in stats
    print('PASS peak equity in stats')


if __name__ == '__main__':
    ok = True
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                import traceback
                traceback.print_exc()
                print('FAIL', name, e)
                ok = False
    print('ALL PASS' if ok else 'SOME FAILED')
    sys.exit(0 if ok else 1)
