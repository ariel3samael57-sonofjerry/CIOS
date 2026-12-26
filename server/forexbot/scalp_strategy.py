"""Forex scalping sleeve for forexbot (paper only).

Design (2026-12-02, Adam: "Can we program the bots to also scalp on forex?"):
a separate, cost-aware M5 scalping sleeve alongside the H4 trend book.

- Data: OANDA read-only GET candles, price=MBA (mid/bid/ask), so every
  backtest and paper fill pays the real spread. No orders are ever sent;
  fills are simulated locally like the main paper loop.
- Trend filter: H1 EMA20/50. Entries only in the H1 trend direction.
- Triggers (M5): (a) pullback to EMA9 that turns back through the prior
  bar's extreme, (b) breakout of the prior 8-bar range with tick-volume
  confirmation. RSI(14) band + RSI(2) pullback depth filter both.
- Risk: separate sleeve equity, 0.2% risk per scalp, ATR-based stop with
  a spread floor, 1.3-1.7R target, breakeven at +0.8R, ATR trail after
  +1.2R, 45-minute time stop, session-end flatten, daily loss stop,
  loss-streak cooldown, max 3 concurrent, same-direction USD cap 2.
- Sessions (ET, Mon-Fri): London open, NY morning, NY afternoon windows.
  Entries are rejected on wide spreads, thin ATR (no room after costs),
  or news-spike ATR. Exits use a lagged rule (a bar's adverse extreme is
  tested only against stops set by earlier bars), same discipline as the
  H4 trailing lock.

Promotion is gated by scalp_backtest.py: the sleeve trades paper
positions only if a walk-forward backtest passes net of spread+slippage;
otherwise it runs in shadow (signals logged, nothing opened).
"""

import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat

ET = ZoneInfo('America/New_York')

DEFAULT_CFG = {
    'enabled': False,
    'mode': 'shadow',               # 'shadow' logs signals; 'paper' opens paper positions
    'pairs': ['EUR_USD', 'GBP_USD', 'USD_JPY', 'USD_CHF', 'AUD_USD', 'USD_CAD', 'NZD_USD'],
    'setup': 'both',                # 'pullback' | 'breakout' | 'reversion' | 'both' | 'all'
    'granularity': 'M5',            # signal-bar granularity ('M5' | 'M15')
    'stop_atr_mult': 0.9,
    'target_r': 1.5,
    'min_stop_buffer_pips': 1.0,    # stop must clear spread + this buffer
    'max_stop_pips': 18.0,
    'max_spread_frac': 0.18,        # spread may be at most 18% of target distance
    'min_atr_spread_mult': 3.0,     # ATR must be >= 3x spread (room after costs)
    'news_atr_mult': 2.2,           # skip when ATR > 2.2x its 50-bar median (news spike)
    'spread_caps_pips': {
        'EUR_USD': 1.3, 'GBP_USD': 2.0, 'USD_JPY': 1.6, 'USD_CHF': 2.2,
        'AUD_USD': 1.8, 'USD_CAD': 2.0, 'NZD_USD': 2.5,
    },
    'session_windows': [['03:00', '05:30'], ['07:30', '11:30'], ['13:00', '15:30']],
    'risk_pct': 0.2,                # % of sleeve equity risked per scalp
    'sleeve_start_cash': 10000.0,
    'max_units': 250000,
    'max_positions': 3,
    'max_same_direction_usd': 2,
    'max_trades_per_day': 24,
    'daily_loss_pct': 1.0,          # stop opening after -1% sleeve equity on the ET day
    'loss_streak_cooldown': 3,      # consecutive losses that trigger a cooldown
    'cooldown_minutes': 60,
    'max_hold_bars': 9,             # M5 bars (45 min) in backtest terms
    'max_hold_minutes': 45,         # live M1 replay time stop
    'be_trigger_r': 0.8,
    'be_lock_r': 0.1,
    'trail_trigger_r': 1.2,
    'trail_atr_mult': 0.6,
    'slippage_pips': 0.2,
}


def cfg_with_defaults(cfg):
    out = dict(DEFAULT_CFG)
    out.update(cfg or {})
    return out


def parse_time(s):
    """OANDA RFC3339 (nanosecond precision) -> aware UTC datetime (seconds)."""
    if isinstance(s, datetime):
        return s if s.tzinfo else s.replace(tzinfo=timezone.utc)
    base = str(s)[:19]
    return datetime.strptime(base, '%Y-%m-%dT%H:%M:%S').replace(tzinfo=timezone.utc)


def iso_z(dt):
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def et_of(dt):
    return parse_time(dt).astimezone(ET)


def session_ok(dt, cfg):
    """True inside a configured ET session window, Mon-Fri."""
    et = et_of(dt)
    if et.weekday() >= 5:
        return False
    t = et.strftime('%H:%M')
    for start, end in cfg.get('session_windows', []):
        if start <= t < end:
            return True
    return False


def et_date_key(dt):
    return et_of(dt).strftime('%Y-%m-%d')


def pip(pair):
    return strat.pip(pair)


def spread_pips(pair, bid, ask):
    if bid is None or ask is None:
        return None
    return (float(ask) - float(bid)) / pip(pair)


def ema(vals, n):
    return strat.ema(vals, n)


def rsi(vals, n):
    out = [None] * len(vals)
    if len(vals) <= n:
        return out
    gains, losses = [], []
    for i in range(1, len(vals)):
        d = vals[i] - vals[i - 1]
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
    avg_g = sum(gains[:n]) / n
    avg_l = sum(losses[:n]) / n
    out[n] = 100.0 if avg_l == 0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    for i in range(n + 1, len(vals)):
        avg_g = (avg_g * (n - 1) + gains[i - 1]) / n
        avg_l = (avg_l * (n - 1) + losses[i - 1]) / n
        out[i] = 100.0 if avg_l == 0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    return out


def median(vals):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return None
    m = len(v) // 2
    return v[m] if len(v) % 2 else 0.5 * (v[m - 1] + v[m])


def bar_from_candle(c):
    """OANDA MBA candle -> flat bar dict (completed candles only upstream)."""
    mid, bid, ask = c.get('mid', {}), c.get('bid', {}), c.get('ask', {})
    return {
        'time': parse_time(c['time']),
        'time_iso': c['time'][:19] + 'Z',
        'o': float(mid['o']), 'h': float(mid['h']), 'l': float(mid['l']), 'c': float(mid['c']),
        'bid_o': float(bid['o']), 'bid_h': float(bid['h']), 'bid_l': float(bid['l']), 'bid_c': float(bid['c']),
        'ask_o': float(ask['o']), 'ask_h': float(ask['h']), 'ask_l': float(ask['l']), 'ask_c': float(ask['c']),
        'volume': float(c.get('volume') or 0),
    }


def h1_trend_series(h1_bars, m5_bars, bar_minutes=5):
    """H1 EMA20/50 trend (+1/-1/0) as of each signal bar's close.

    An H1 bar starting at T completes at T+1h; only completed H1 bars
    (end <= signal-bar close) count, so there is no lookahead."""
    closes = [b['c'] for b in h1_bars]
    ends = [b['time'] + timedelta(hours=1) for b in h1_bars]
    e20 = ema(closes, 20)
    e50 = ema(closes, 50)
    out = []
    j = -1
    for b in m5_bars:
        close_t = b['time'] + timedelta(minutes=bar_minutes)
        while j + 1 < len(ends) and ends[j + 1] <= close_t:
            j += 1
        if j < 50:
            out.append(0)
        else:
            out.append(1 if e20[j] > e50[j] else (-1 if e20[j] < e50[j] else 0))
    return out


def prepare(m5_bars, h1_bars, bar_minutes=5):
    """Precompute indicator arrays aligned to the signal bars (O(n) once)."""
    closes = [b['c'] for b in m5_bars]
    highs = [b['h'] for b in m5_bars]
    lows = [b['l'] for b in m5_bars]
    vols = [b['volume'] for b in m5_bars]
    atr14 = strat.atr(highs, lows, closes, 14)
    return {
        'bars': m5_bars, 'bar_minutes': bar_minutes,
        'closes': closes, 'highs': highs, 'lows': lows, 'vols': vols,
        'ema9': ema(closes, 9), 'ema21': ema(closes, 21),
        'rsi2': rsi(closes, 2), 'rsi14': rsi(closes, 14),
        'atr14': atr14,
        'trend': h1_trend_series(h1_bars, m5_bars, bar_minutes),
    }


def signal_at(prep, i, cfg, pair):
    """Scalp signal on completed M5 bar i. Returns dict or None.

    Entry is at the NEXT bar's open (backtest) / current bid-ask (live);
    this function only decides direction and distances."""
    cfg = cfg_with_defaults(cfg)
    bars = prep['bars']
    if i < 80 or i >= len(bars):
        return None
    bar = bars[i]
    close_t = bar['time'] + timedelta(minutes=prep.get('bar_minutes', 5))
    if not session_ok(close_t, cfg):
        return None
    trend = prep['trend'][i]
    if trend == 0:
        return None
    atr_v = prep['atr14'][i]
    if atr_v is None or atr_v <= 0:
        return None
    p = pip(pair)
    sp = spread_pips(pair, bar['bid_c'], bar['ask_c'])
    if sp is None or sp <= 0:
        return None
    cap = (cfg.get('spread_caps_pips') or {}).get(pair, 2.0)
    if sp > cap:
        return None
    atr_pips = atr_v / p
    if atr_pips < cfg['min_atr_spread_mult'] * sp:
        return None
    med_atr = median(prep['atr14'][max(0, i - 49):i + 1])
    if med_atr and atr_v > cfg['news_atr_mult'] * med_atr:
        return None
    if (bar['h'] - bar['l']) > 3.0 * atr_v:
        return None

    closes, highs, lows = prep['closes'], prep['highs'], prep['lows']
    e9, e21 = prep['ema9'], prep['ema21']
    r2, r14 = prep['rsi2'], prep['rsi14']
    if r2[i] is None or r14[i] is None or r2[i - 1] is None:
        return None
    setup_cfg = cfg.get('setup', 'both')
    direction, setup = 0, None

    if trend > 0 and e9[i] > e21[i]:
        pullback = (
            closes[i] > e9[i]
            and closes[i - 1] <= e9[i - 1] + 0.35 * atr_v
            and closes[i] > highs[i - 1]
            and (r2[i] < 45 or r2[i - 1] < 20)
            and r2[i] > r2[i - 1]
            and 45 <= r14[i] <= 72
        )
        breakout = (
            closes[i] > max(highs[i - 8:i]) + 0.05 * atr_v
            and 52 <= r14[i] <= 78
            and prep['vols'][i] >= 1.15 * (median(prep['vols'][i - 20:i]) or 0)
        )
        # Trend-filtered mean reversion: oversold dip inside an uptrend,
        # RSI(2) turning back up — buy the snap back toward EMA9.
        reversion = (
            closes[i] < e9[i] - 0.5 * atr_v
            and r2[i] < 10 and r2[i] > r2[i - 1]
            and closes[i] > lows[i - 1]
            and 40 <= r14[i] <= 65
        )
        if setup_cfg in ('pullback', 'both', 'all') and pullback:
            direction, setup = 1, 'pullback'
        elif setup_cfg in ('breakout', 'both', 'all') and breakout:
            direction, setup = 1, 'breakout'
        elif setup_cfg in ('reversion', 'all') and reversion:
            direction, setup = 1, 'reversion'
    elif trend < 0 and e9[i] < e21[i]:
        pullback = (
            closes[i] < e9[i]
            and closes[i - 1] >= e9[i - 1] - 0.35 * atr_v
            and closes[i] < lows[i - 1]
            and (r2[i] > 55 or r2[i - 1] > 80)
            and r2[i] < r2[i - 1]
            and 28 <= r14[i] <= 55
        )
        breakout = (
            closes[i] < min(lows[i - 8:i]) - 0.05 * atr_v
            and 22 <= r14[i] <= 48
            and prep['vols'][i] >= 1.15 * (median(prep['vols'][i - 20:i]) or 0)
        )
        reversion = (
            closes[i] > e9[i] + 0.5 * atr_v
            and r2[i] > 90 and r2[i] < r2[i - 1]
            and closes[i] < highs[i - 1]
            and 35 <= r14[i] <= 60
        )
        if setup_cfg in ('pullback', 'both', 'all') and pullback:
            direction, setup = -1, 'pullback'
        elif setup_cfg in ('breakout', 'both', 'all') and breakout:
            direction, setup = -1, 'breakout'
        elif setup_cfg in ('reversion', 'all') and reversion:
            direction, setup = -1, 'reversion'
    if direction == 0:
        return None

    stop_dist = max(cfg['stop_atr_mult'] * atr_v, (sp + cfg['min_stop_buffer_pips']) * p)
    if stop_dist / p > cfg['max_stop_pips']:
        return None
    target_dist = stop_dist * cfg['target_r']
    if sp > cfg['max_spread_frac'] * (target_dist / p):
        return None
    return {
        'direction': direction, 'setup': setup,
        'atr': atr_v, 'stop_dist': stop_dist, 'target_dist': target_dist,
        'spread_pips': round(sp, 3), 'atr_pips': round(atr_pips, 2),
        'signal_time': iso_z(close_t), 'ref_price': closes[i],
    }


def scalp_units(pair, equity, risk_pct, stop_dist, entry, max_units=250000):
    if equity <= 0 or stop_dist <= 0 or entry <= 0:
        return 0
    if pair.endswith('_USD'):
        per_unit = stop_dist
    elif pair.startswith('USD_'):
        per_unit = stop_dist / entry
    else:
        return 0
    units = int((equity * risk_pct / 100.0) / per_unit)
    units = min(units, int(max_units))
    return units if units >= 1000 else 0


def open_position(pair, sig, entry_time, bid_px, ask_px, equity, cfg):
    """Open a paper scalp at bid/ask (long pays ask, short receives bid)."""
    cfg = cfg_with_defaults(cfg)
    direction = sig['direction']
    slip = cfg['slippage_pips'] * pip(pair)
    entry = (ask_px + slip) if direction > 0 else (bid_px - slip)
    stop_dist = sig['stop_dist']
    units = scalp_units(pair, equity, cfg['risk_pct'], stop_dist, entry, cfg['max_units'])
    if units <= 0:
        return None
    return {
        'pair': pair, 'direction': direction, 'entry': entry,
        'entry_time': iso_z(parse_time(entry_time)), 'units': units,
        'atr': sig['atr'], 'stop_dist': stop_dist,
        'initial_stop': entry - direction * stop_dist,
        'stop': entry - direction * stop_dist,
        'target': entry + direction * sig['target_dist'],
        'peak': entry, 'trail_stop': None, 'be_done': False,
        'bars_held': 0, 'setup': sig.get('setup'),
        'spread_pips': sig.get('spread_pips'),
    }


def _ratchet(direction, old, new):
    if new is None:
        return old
    if old is None:
        return new
    return max(old, new) if direction > 0 else min(old, new)


def _exit_record(pos, bar, exit_px, reason, bar_minutes):
    direction = pos['direction']
    pnl = strat.usd_pnl(pos['pair'], pos['units'], pos['entry'], exit_px, direction)
    r_mult = direction * (exit_px - pos['entry']) / pos['stop_dist'] if pos['stop_dist'] else 0.0
    return {
        'pair': pos['pair'], 'direction': direction, 'setup': pos.get('setup'),
        'entry_time': pos['entry_time'],
        'exit_time': iso_z(bar['time'] + timedelta(minutes=bar_minutes)),
        'entry': pos['entry'], 'exit': exit_px, 'units': pos['units'],
        'reason': reason, 'pnl_usd': round(pnl, 2) if pnl is not None else None,
        'pips': round(direction * (exit_px - pos['entry']) / pip(pos['pair']), 2),
        'r_multiple': round(r_mult, 3),
        'spread_pips': pos.get('spread_pips'),
        'bars_held': pos.get('bars_held', 0) + 1,
    }


def manage_position_bar(pos, bar, cfg, bar_minutes=5):
    """Advance one bar. Returns (exit_record or None, updated_pos).

    Lagged ordering: gap-at-open first, then the bar's adverse extreme
    against the stop set by EARLIER bars (stop wins ties over target),
    then target, then peak/breakeven/trail updates for later bars, then
    time/session exits at the close."""
    cfg = cfg_with_defaults(cfg)
    direction = pos['direction']
    slip = cfg['slippage_pips'] * pip(pos['pair'])
    stop, target = pos['stop'], pos['target']
    trail_active = pos.get('trail_stop') is not None and stop == pos.get('trail_stop')

    if direction > 0:
        if bar['bid_o'] <= stop:
            return _exit_record(pos, bar, bar['bid_o'] - slip,
                                'trail_lock' if trail_active else 'stop', bar_minutes), pos
        if bar['bid_o'] >= target:
            return _exit_record(pos, bar, bar['bid_o'] - slip, 'target', bar_minutes), pos
        if bar['bid_l'] <= stop:
            return _exit_record(pos, bar, stop - slip,
                                'trail_lock' if trail_active else 'stop', bar_minutes), pos
        if bar['bid_h'] >= target:
            return _exit_record(pos, bar, target - slip, 'target', bar_minutes), pos
        pos['peak'] = max(pos['peak'], bar['bid_h'])
    else:
        if bar['ask_o'] >= stop:
            return _exit_record(pos, bar, bar['ask_o'] + slip,
                                'trail_lock' if trail_active else 'stop', bar_minutes), pos
        if bar['ask_o'] <= target:
            return _exit_record(pos, bar, bar['ask_o'] + slip, 'target', bar_minutes), pos
        if bar['ask_h'] >= stop:
            return _exit_record(pos, bar, stop + slip,
                                'trail_lock' if trail_active else 'stop', bar_minutes), pos
        if bar['ask_l'] <= target:
            return _exit_record(pos, bar, target + slip, 'target', bar_minutes), pos
        pos['peak'] = min(pos['peak'], bar['ask_l'])

    fav = direction * (pos['peak'] - pos['entry'])
    r_dist = pos['stop_dist']
    if not pos.get('be_done') and fav >= cfg['be_trigger_r'] * r_dist:
        be_stop = pos['entry'] + direction * cfg['be_lock_r'] * r_dist
        pos['stop'] = _ratchet(direction, pos['stop'], be_stop)
        pos['be_done'] = True
    if fav >= cfg['trail_trigger_r'] * r_dist:
        trail = pos['peak'] - direction * cfg['trail_atr_mult'] * pos['atr']
        pos['trail_stop'] = _ratchet(direction, pos.get('trail_stop'), trail)
        pos['stop'] = _ratchet(direction, pos['stop'], pos['trail_stop'])

    pos['bars_held'] = pos.get('bars_held', 0) + 1
    bar_end = bar['time'] + timedelta(minutes=bar_minutes)
    held_minutes = (bar_end - parse_time(pos['entry_time'])).total_seconds() / 60.0
    close_px = bar['bid_c'] if direction > 0 else bar['ask_c']
    close_px = close_px - slip if direction > 0 else close_px + slip
    if bar_minutes >= 5 and pos['bars_held'] >= cfg['max_hold_bars']:
        return _exit_record(pos, bar, close_px, 'time_stop', bar_minutes), pos
    if bar_minutes < 5 and held_minutes >= cfg['max_hold_minutes']:
        return _exit_record(pos, bar, close_px, 'time_stop', bar_minutes), pos
    if not session_ok(bar_end, cfg):
        return _exit_record(pos, bar, close_px, 'session_end', bar_minutes), pos
    return None, pos


def replay_position(pos, bars, cfg, bar_minutes=1):
    """Stateless replay from entry over later bars. Returns (exit or None, pos)."""
    pos = dict(pos)
    pos['bars_held'] = 0
    pos['peak'] = pos['entry']
    pos['trail_stop'] = None
    pos['be_done'] = False
    pos['stop'] = pos['initial_stop']
    entry_t = parse_time(pos['entry_time'])
    for bar in bars:
        if bar['time'] < entry_t:
            continue
        ex, pos = manage_position_bar(pos, bar, cfg, bar_minutes=bar_minutes)
        if ex:
            return ex, pos
    return None, pos
