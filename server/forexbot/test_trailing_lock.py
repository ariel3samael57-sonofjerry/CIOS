"""Tests for the ATR trailing profit lock (2026-12-02). Run: python3 test_trailing_lock.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat
import paper_loop as ploop
import exit_replay

CFG_ON = {'atr_trail_mult': 0.5, 'atr_trail_arm_mult': 0.5}
CFG_OFF = {'atr_trail_mult': 0.0, 'atr_trail_arm_mult': 0.5}


def test_disabled_never_arms_or_crosses():
    assert strat.trail_stop_px(-1, 100.0, 90.0, 2.0, 0.0, 0.5) is None
    assert strat.trail_stop_px(-1, 100.0, 90.0, 2.0, None, 0.5) is None
    pos = {'direction': -1, 'entry': 100.0, 'atr': 2.0}
    peak, stop, crossed = strat.trail_decision(pos, 130.0, 90.0, CFG_OFF)
    assert crossed is False and stop is None
    peak, stop, crossed = strat.trail_decision(pos, 130.0, 90.0, {})
    assert crossed is False
    print('PASS disabled')


def test_arm_threshold():
    # Short entry 100, ATR 2: favourable move 0.5 (0.25 ATR) < arm 0.5 ATR -> no stop.
    assert strat.trail_stop_px(-1, 100.0, 99.5, 2.0, 0.5, 0.5) is None
    # Move 1.5 (0.75 ATR) arms: stop = 98.5 + 0.5*2 = 99.5.
    assert abs(strat.trail_stop_px(-1, 100.0, 98.5, 2.0, 0.5, 0.5) - 99.5) < 1e-9
    # Long mirror.
    assert strat.trail_stop_px(1, 100.0, 100.5, 2.0, 0.5, 0.5) is None
    assert abs(strat.trail_stop_px(1, 100.0, 101.5, 2.0, 0.5, 0.5) - 100.5) < 1e-9
    print('PASS arm threshold')


def test_ratchet_never_loosens():
    # Short: stop only falls. New stop above old is clamped to old.
    assert strat.trail_ratchet(-1, 99.5, 100.5) == 99.5
    assert strat.trail_ratchet(-1, 99.5, 98.0) == 98.0
    # Long: stop only rises.
    assert strat.trail_ratchet(1, 100.5, 99.5) == 100.5
    assert strat.trail_ratchet(1, 100.5, 102.0) == 102.0
    # Peak tracking is monotone favourable.
    assert strat.trail_peak_update(-1, 99.0, 105.0, 98.0) == 98.0
    assert strat.trail_peak_update(-1, 98.0, 105.0, 99.5) == 98.0
    assert strat.trail_peak_update(1, 101.0, 103.0, 95.0) == 103.0
    assert strat.trail_peak_update(1, 103.0, 102.0, 95.0) == 103.0
    # Decision-level: after arming, an adverse candle cannot loosen the stop.
    pos = {'direction': -1, 'entry': 100.0, 'atr': 2.0, 'peak_px': 98.0,
           'trail_stop': 99.0}
    peak, stop, crossed = strat.trail_decision(pos, 98.8, 98.6, CFG_ON)
    assert peak == 98.0 and stop == 99.0 and crossed is False
    print('PASS ratchet')


def test_crossed():
    assert strat.trail_crossed(-1, 99.5, 99.6, 98.0) is True
    assert strat.trail_crossed(-1, 99.5, 99.4, 98.0) is False
    assert strat.trail_crossed(1, 100.5, 102.0, 100.4) is True
    assert strat.trail_crossed(1, 100.5, 102.0, 100.6) is False
    assert strat.trail_crossed(-1, None, 200.0, 0.0) is False
    print('PASS crossed')


def test_aud_20261201_counterfactual():
    # Real AUD_USD short: entry 0.66294, ATR 0.002118 (2026-12-01 18:08Z).
    pos = {'direction': -1, 'entry': 0.66294, 'atr': 0.002117954817938297}
    # Candle 22:00Z: high 0.66347 low 0.66224 -> move 0.33 ATR, not armed.
    peak, stop, crossed = strat.trail_decision(pos, 0.66347, 0.66224, CFG_ON)
    assert stop is None and crossed is False
    pos['peak_px'] = peak
    # Candle 02:00Z: high 0.66282 low 0.66067 -> arms, stop 0.66173, crossed.
    peak, stop, crossed = strat.trail_decision(pos, 0.66282, 0.66067, CFG_ON)
    assert abs(stop - 0.661729) < 1e-6, stop
    assert crossed is True
    print('PASS aud counterfactual')


def test_can_open_blocks_after_trail_lock():
    st = {'last_exit': {'AUD_USD': {'direction': -1, 'reason': 'trail_lock'}}}
    assert ploop.can_open('AUD_USD', -1, st) is False
    assert ploop.can_open('AUD_USD', 1, st) is True
    print('PASS can_open trail_lock')


def _synthetic_ohlc():
    # 40 bars: flat 100, run up to 110, give back to 100. Long signals throughout
    # after bar 20 so the fixed ATR target (entry+3*ATR) is the incumbent exit.
    closes, highs, lows = [], [], []
    path = [100.0] * 20 + [101.0, 102.0, 103.0, 104.0, 105.0, 106.0, 107.0,
                            108.0, 109.0, 110.0, 108.0, 106.0, 104.0, 102.0,
                            100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
    for c in path:
        closes.append(c)
        highs.append(c + 0.4)
        lows.append(c - 0.4)
    signals = [0] * 20 + [1] * 20
    return {'close': closes, 'high': highs, 'low': lows}, signals


def test_replay_disabled_matches_incumbent():
    ohlc, signals = _synthetic_ohlc()
    base = {'atr_period': 14, 'atr_stop_mult': 1.5, 'atr_target_mult': 3.0,
            'spread_pips': 1.5}
    off = exit_replay.replay_metrics({'EUR_USD': ohlc}, {'EUR_USD': signals},
                                     dict(base, atr_trail_mult=0.0))
    missing = exit_replay.replay_metrics({'EUR_USD': ohlc}, {'EUR_USD': signals},
                                         dict(base))
    assert off == missing, (off, missing)
    assert off['exit_reasons'].get('trail_lock', 0) == 0
    print('PASS replay disabled identical')


def test_replay_trail_lock_exits_on_giveback():
    ohlc, signals = _synthetic_ohlc()
    base = {'atr_period': 14, 'atr_stop_mult': 1.5, 'atr_target_mult': 3.0,
            'spread_pips': 1.5}
    off = exit_replay.replay_metrics({'EUR_USD': ohlc}, {'EUR_USD': signals},
                                     dict(base, atr_trail_mult=0.0))
    # With the incumbent 3*ATR target, the target fires before a k=2.0
    # trail can cross on this path: the lock must do no harm (identical
    # outcome), proving precedence does not degrade the incumbent exit.
    on = exit_replay.replay_metrics({'EUR_USD': ohlc}, {'EUR_USD': signals},
                                    dict(base, atr_trail_mult=2.0,
                                         atr_trail_arm_mult=0.5))
    assert on['pips_net'] == off['pips_net'], (on, off)
    print('PASS replay trail_lock no-harm vs target', on, off)


def test_replay_trail_lock_saves_giveback_without_target():
    # Unreachable target (20x ATR) so the incumbent rides the full
    # give-back to the end; the lock must exit on the way down and keep
    # a profit the incumbent loses.
    ohlc, signals = _synthetic_ohlc()
    base = {'atr_period': 14, 'atr_stop_mult': 1.5, 'atr_target_mult': 20.0,
            'spread_pips': 1.5}
    off = exit_replay.replay_metrics({'EUR_USD': ohlc}, {'EUR_USD': signals},
                                     dict(base, atr_trail_mult=0.0))
    on = exit_replay.replay_metrics({'EUR_USD': ohlc}, {'EUR_USD': signals},
                                    dict(base, atr_trail_mult=0.5,
                                         atr_trail_arm_mult=0.5))
    assert on['exit_reasons'].get('trail_lock', 0) >= 1, on
    assert on['pips_net'] > off['pips_net'] + 20, (on, off)
    print('PASS replay trail_lock saves giveback', on, off)


if __name__ == '__main__':
    test_disabled_never_arms_or_crosses()
    test_arm_threshold()
    test_ratchet_never_loosens()
    test_crossed()
    test_aud_20261201_counterfactual()
    test_can_open_blocks_after_trail_lock()
    test_replay_disabled_matches_incumbent()
    test_replay_trail_lock_exits_on_giveback()
    test_replay_trail_lock_saves_giveback_without_target()
    print('ALL PASS')
