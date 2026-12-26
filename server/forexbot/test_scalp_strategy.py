"""Tests for the forex scalp sleeve. Run: python3 test_scalp_strategy.py"""

import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scalp_strategy as ss

CFG = ss.cfg_with_defaults({})


def mk_bar(t, mid_o, mid_h, mid_l, mid_c, spread_pips=1.0, pair='EUR_USD', vol=500):
    half = spread_pips * ss.pip(pair) / 2.0
    return {
        'time': t, 'time_iso': ss.iso_z(t),
        'o': mid_o, 'h': mid_h, 'l': mid_l, 'c': mid_c,
        'bid_o': mid_o - half, 'bid_h': mid_h - half, 'bid_l': mid_l - half, 'bid_c': mid_c - half,
        'ask_o': mid_o + half, 'ask_h': mid_h + half, 'ask_l': mid_l + half, 'ask_c': mid_c + half,
        'volume': vol,
    }


def test_session():
    # 2026-12-02 14:00Z = 09:00 ET (NY morning window) -> ok
    assert ss.session_ok(datetime(2026, 12, 2, 14, 0, tzinfo=timezone.utc), CFG)
    # 2026-12-03 01:30Z = 20:30 ET -> outside
    assert not ss.session_ok(datetime(2026, 12, 3, 1, 30, tzinfo=timezone.utc), CFG)
    # Saturday 14:00Z -> outside
    assert not ss.session_ok(datetime(2026, 12, 5, 14, 0, tzinfo=timezone.utc), CFG)
    print('PASS session filter')


def test_units_and_costs():
    # $10k sleeve, 0.2% risk = $20; 10-pip stop on EUR_USD -> 20,000 units
    u = ss.scalp_units('EUR_USD', 10000, 0.2, 0.0010, 1.1000)
    assert u == 20000, u
    # USD_JPY: per-unit loss = stop/entry
    u2 = ss.scalp_units('USD_JPY', 10000, 0.2, 0.10, 150.0)
    assert 29999 <= u2 <= 30000, u2  # int truncation of 30000.0 float
    # Round trip at unchanged mid must LOSE spread + 2x slippage (cost honesty)
    sig = {'direction': 1, 'setup': 'pullback', 'atr': 0.0010,
           'stop_dist': 0.0010, 'target_dist': 0.0015, 'spread_pips': 1.0}
    pos = ss.open_position('EUR_USD', sig, datetime(2026, 12, 2, 14, 0, tzinfo=timezone.utc),
                           1.09995, 1.10005, 10000, CFG)
    assert pos is not None and pos['entry'] > 1.10005  # paid ask + slippage
    bar = mk_bar(datetime(2026, 12, 2, 14, 5, tzinfo=timezone.utc),
                 1.1000, 1.1002, 1.0998, 1.1000, spread_pips=1.0)
    ex, _ = ss.manage_position_bar(dict(pos), bar, CFG, bar_minutes=5)
    assert ex is None  # no exit inside the range
    # Force a time-stop exit at unchanged mid: pnl must be negative (costs)
    cfg2 = ss.cfg_with_defaults({'max_hold_bars': 1})
    ex2, _ = ss.manage_position_bar(dict(pos), bar, cfg2, bar_minutes=5)
    assert ex2 and ex2['reason'] == 'time_stop' and ex2['pnl_usd'] < 0, ex2
    print('PASS units sizing + spread/slippage costs')


def test_stop_target_trail():
    sig = {'direction': 1, 'setup': 'breakout', 'atr': 0.0010,
           'stop_dist': 0.0010, 'target_dist': 0.0015, 'spread_pips': 1.0}
    pos = ss.open_position('EUR_USD', sig, datetime(2026, 12, 2, 14, 0, tzinfo=timezone.utc),
                           1.09995, 1.10005, 10000, CFG)
    entry = pos['entry']
    # Bar that runs +1.3R favourable but does not hit target (1.5R): trail arms
    b1 = mk_bar(datetime(2026, 12, 2, 14, 5, tzinfo=timezone.utc),
                entry, entry + 0.0013, entry + 0.0002, entry + 0.0012, spread_pips=1.0)
    ex, pos2 = ss.manage_position_bar(dict(pos), b1, CFG, bar_minutes=5)
    assert ex is None and pos2['be_done'] and pos2['trail_stop'] is not None, (ex, pos2)
    assert pos2['stop'] > entry  # stop ratcheted into profit
    # Next bar falls through the trailed stop -> trail_lock exit, still profitable
    b2 = mk_bar(datetime(2026, 12, 2, 14, 10, tzinfo=timezone.utc),
                entry + 0.0012, entry + 0.0012, entry + 0.0001, entry + 0.0002, spread_pips=1.0)
    ex2, _ = ss.manage_position_bar(pos2, b2, CFG, bar_minutes=5)
    assert ex2 and ex2['reason'] == 'trail_lock' and ex2['pnl_usd'] > 0, ex2
    # Straight stop-out
    b3 = mk_bar(datetime(2026, 12, 2, 14, 5, tzinfo=timezone.utc),
                entry, entry + 0.0001, entry - 0.0012, entry - 0.0011, spread_pips=1.0)
    ex3, _ = ss.manage_position_bar(dict(pos), b3, CFG, bar_minutes=5)
    assert ex3 and ex3['reason'] == 'stop' and ex3['r_multiple'] < -0.9, ex3
    print('PASS stop/target/breakeven/trail exits')


def test_signal_breakout_and_spread_reject():
    # Crafted prep arrays: uptrend, last bar breaks the 8-bar high.
    n = 100
    t0 = datetime(2026, 12, 2, 8, 0, tzinfo=timezone.utc)  # 03:00 ET; last bar 11:15 ET
    closes = [1.1000 + 0.0002 * i for i in range(n)]
    closes[-1] = closes[-2] + 0.0006  # breakout jump
    highs = [c + 0.0003 for c in closes]
    lows = [c - 0.0003 for c in closes]
    bars = [mk_bar(t0 + timedelta(minutes=5 * i), closes[i], highs[i], lows[i], closes[i],
                   spread_pips=1.0, vol=600 if i == n - 1 else 400) for i in range(n)]
    rsi2 = [50.0] * n
    rsi2[-1], rsi2[-2] = 55.0, 50.0
    prep = {
        'bars': bars, 'closes': closes, 'highs': highs, 'lows': lows,
        'vols': [b['volume'] for b in bars],
        'ema9': [c - 0.0002 for c in closes], 'ema21': [c - 0.0005 for c in closes],
        'rsi2': rsi2, 'rsi14': [60.0] * n, 'atr14': [0.0010] * n,
        'trend': [1] * n,
    }
    sig = ss.signal_at(prep, n - 1, CFG, 'EUR_USD')
    assert sig and sig['direction'] == 1 and sig['setup'] == 'breakout', sig
    assert sig['stop_dist'] >= (sig['spread_pips'] + CFG['min_stop_buffer_pips']) * ss.pip('EUR_USD')
    # Same setup with a blown-out spread on the signal bar -> rejected
    bars2 = list(bars)
    last = dict(bars2[-1])
    last['bid_c'] -= 0.0010
    last['ask_c'] += 0.0010
    bars2[-1] = last
    prep2 = dict(prep, bars=bars2)
    assert ss.signal_at(prep2, n - 1, CFG, 'EUR_USD') is None
    # Against-trend (H1 down) long breakout -> rejected
    prep3 = dict(prep, trend=[-1] * n)
    assert ss.signal_at(prep3, n - 1, CFG, 'EUR_USD') is None
    print('PASS breakout signal + spread/trend rejects')


def test_signal_reversion():
    # Oversold dip inside an uptrend: close well below EMA9, RSI(2) <10 turning up.
    n = 100
    t0 = datetime(2026, 12, 2, 8, 0, tzinfo=timezone.utc)
    closes = [1.1000 + 0.0002 * i for i in range(n)]
    closes[-1] = closes[-2] - 0.0012
    highs = [c + 0.0003 for c in closes]
    lows = [c - 0.0003 for c in closes]
    lows[-2] = closes[-1] - 0.0002  # prior bar wicked lower; last close holds above it
    bars = [mk_bar(t0 + timedelta(minutes=5 * i), closes[i], highs[i], lows[i], closes[i],
                   spread_pips=1.0, vol=400) for i in range(n)]
    rsi2 = [50.0] * n
    rsi2[-1], rsi2[-2] = 6.0, 3.0
    prep = {
        'bars': bars, 'bar_minutes': 5, 'closes': closes, 'highs': highs, 'lows': lows,
        'vols': [400] * n,
        'ema9': [c + 0.0008 for c in closes], 'ema21': [c + 0.0003 for c in closes],
        'rsi2': rsi2, 'rsi14': [50.0] * n, 'atr14': [0.0010] * n,
        'trend': [1] * n,
    }
    # EMA9 above EMA21 (uptrend structure) but close < EMA9 - 0.5*ATR
    prep['ema9'][-1] = closes[-1] + 0.0008
    cfg = ss.cfg_with_defaults({'setup': 'reversion'})
    sig = ss.signal_at(prep, n - 1, cfg, 'EUR_USD')
    assert sig and sig['direction'] == 1 and sig['setup'] == 'reversion', sig
    print('PASS reversion signal')


def test_replay_stateless():
    sig = {'direction': -1, 'setup': 'pullback', 'atr': 0.0010,
           'stop_dist': 0.0010, 'target_dist': 0.0015, 'spread_pips': 1.0}
    t0 = datetime(2026, 12, 2, 14, 0, tzinfo=timezone.utc)
    pos = ss.open_position('EUR_USD', sig, t0, 1.09995, 1.10005, 10000, CFG)
    entry = pos['entry']
    bars = []
    for i in range(1, 12):
        o = entry - 0.0002 * (i - 1)
        c = entry - 0.0002 * i
        bars.append(mk_bar(t0 + timedelta(minutes=i), o, o + 0.0001, c - 0.00005, c,
                           spread_pips=1.0))
    ex, _ = ss.replay_position(pos, bars, CFG, bar_minutes=1)
    assert ex and ex['reason'] in ('target', 'trail_lock') and ex['pnl_usd'] > 0, ex
    print('PASS stateless M1 replay')


if __name__ == '__main__':
    test_session()
    test_units_and_costs()
    test_stop_target_trail()
    test_signal_breakout_and_spread_reject()
    test_signal_reversion()
    test_replay_stateless()
    print('ALL PASS')
