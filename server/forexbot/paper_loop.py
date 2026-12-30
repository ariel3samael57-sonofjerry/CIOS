"""Forex paper-trading loop (hourly).

Paper only. Reads live H4 prices from OANDA (read-only GETs), evaluates the
strategy named in state/strategy.json (strategy_family) on the 7 majors,
and simulates paper trades locally.
Never sends an order to OANDA. If the OANDA API is down (maintenance), it
logs that and exits gracefully without trading (stale candles are never
used to open a new position).

State:
  state/paper-state.json       — cash, positions, trade history
  state/paper-trades.jsonl     — one JSON line per closed paper trade
  /root/cios/state/forexbot-paper-stats.json — stats (Kraken format)
"""

import calendar
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper_guard import PaperGuard
from oanda_client import OandaReadOnlyClient
import strategy as strat
import maintenance_guard
import event_guard

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
PAPER_STATE = os.path.join(STATE, 'paper-state.json')
TRADES_LOG = os.path.join(STATE, 'paper-trades.jsonl')
CACHE = os.path.join(STATE, 'candles-cache.json')
STATS_PATH = '/root/cios/state/forexbot-paper-stats.json'
START_CASH = 100000.0
UNITS = 10000


def now_iso():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def load_paper_state():
    if os.path.exists(PAPER_STATE):
        with open(PAPER_STATE) as f:
            return json.load(f)
    return {'cash': START_CASH, 'start_cash': START_CASH, 'positions': {},
            'last_exit': {},
            'trades': 0, 'wins': 0, 'realized': 0.0, 'fees': 0.0,
            'created': now_iso()}


def save_paper_state(st):
    with open(PAPER_STATE, 'w') as f:
        json.dump(st, f, indent=1)


def load_cache():
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            return json.load(f)
    return {}


def save_cache(cache):
    with open(CACHE, 'w') as f:
        json.dump(cache, f)


def check_exit(pos, px):
    if 'stop' not in pos or 'target' not in pos:
        return None
    direction = pos['direction']
    stop = pos['stop']
    target = pos['target']
    if stop is None or target is None:
        return None
    if direction > 0:
        if px <= stop:
            return 'stop'
        if px >= target:
            return 'target'
    else:
        if px >= stop:
            return 'stop'
        if px <= target:
            return 'target'
    return None


def trail_candles(client, pair, pos):
    """Complete H1 candles that started after the hour the position was opened,
    as [(time, high, low)] in time order (read-only GET)."""
    et = (pos.get('entry_time') or '')[:19]
    try:
        age_h = (time.time() - calendar.timegm(time.strptime(et, '%Y-%m-%dT%H:%M:%S'))) / 3600.0
    except (ValueError, OverflowError):
        age_h = 500.0
    count = max(10, min(5000, int(age_h) + 8))
    d = client.candles(pair, granularity='H1', count=count, price='M')
    cutoff = et[:13] + ':00:00'
    return [(c['time'][:19], float(c['mid']['h']), float(c['mid']['l']))
            for c in d.get('candles', [])
            if c.get('complete') and c['time'][:19] > cutoff]


def can_open(pair, sig, st):
    last = st.get('last_exit', {}).get(pair)
    if last and last.get('direction') == sig and last.get('reason') in ('stop', 'target', 'trail_lock'):
        return False
    return True


def correlation_guard_ok(pair, sig, st, cfg):
    """True if opening (pair, sig) keeps same-direction USD exposure under the cap.
    Counts open positions (excluding the pair being opened, whose old position
    is being replaced) whose USD direction matches the new trade. Blocks a 5th
    same-direction USD position when the cap (default 4) is reached."""
    cap = cfg.get('max_same_direction_usd', 4)
    new_usd = strat.usd_direction(pair, sig)
    if new_usd == 0:
        return True
    count = 0
    for p, po in st['positions'].items():
        if p == pair:
            continue
        if strat.usd_direction(p, po['direction']) == new_usd:
            count += 1
    return count < cap


def open_position(st, pair, sig, px, closes, highs, lows, cfg, prices):
    """Open a position with ATR stop/target and risk sizing. Returns True if opened."""
    held, reason = maintenance_guard.entries_held()
    if held:
        print('paper-loop: MAINTENANCE_HOLD %s %s' % (pair, reason))
        return False
    paused, ev = event_guard.entry_paused(pair)
    if paused:
        print('paper-loop: EVENT_GUARD %s %s' % (pair, ev['slug']))
        return False
    if not can_open(pair, sig, st):
        return False
    if not correlation_guard_ok(pair, sig, st, cfg):
        return False
    atr_period = cfg.get('atr_period', 14)
    stop_mult = cfg.get('atr_stop_mult', 1.5)
    target_mult = cfg.get('atr_target_mult', 3.0)
    atr_vals = strat.atr(highs, lows, closes, atr_period)
    atr_value = atr_vals[-1] if atr_vals else None
    stop, target = strat.stop_target(px, sig, atr_value, stop_mult, target_mult)
    units = cfg.get('units_per_trade', UNITS)
    if 'risk_pct' in cfg:
        equity = st['cash']
        for p, po in st['positions'].items():
            pr = prices.get(p)
            if pr is not None:
                u = strat.usd_pnl(p, po['units'], po['entry'], pr, po['direction'])
                if u is not None:
                    equity += u
        ru = strat.risk_units(pair, equity, cfg['risk_pct'], atr_value, px, stop_mult, cfg.get('max_units_per_trade', 500000))
        if ru > 0:
            units = ru
    # Margin-available check (2026-12-04, job #1931): live OANDA would
    # reject entries beyond available margin; paper must too.
    leverage = float(cfg.get('leverage', 50.0))
    margin_cap = float(cfg.get('margin_util_cap', 0.80))
    equity_now = st['cash']
    margin_used = 0.0
    for p2, po2 in st['positions'].items():
        pr2 = prices.get(p2, po2['entry'])
        u2 = strat.usd_pnl(p2, po2['units'], po2['entry'], pr2, po2['direction'])
        if u2 is not None:
            equity_now += u2
        notional2 = po2['units'] * (pr2 if not p2.startswith('USD_') else 1.0)
        margin_used += notional2 / leverage
    notional_new = units * (px if not pair.startswith('USD_') else 1.0)
    margin_new = notional_new / leverage
    if equity_now > 0 and (margin_used + margin_new) / equity_now > margin_cap:
        print('paper-loop: MARGIN_REJECTED %s util=%.3f cap=%.2f' % (
            pair, (margin_used + margin_new) / equity_now, margin_cap))
        return False
    pos = {'direction': sig, 'entry': px,
           'entry_time': now_iso(), 'units': units}
    if atr_value is not None:
        pos['stop'] = stop
        pos['target'] = target
        pos['atr'] = atr_value
    st['positions'][pair] = pos
    return True


def write_stats(st, prices):
    """Write stats in the Kraken paper-stats format for the daily summary / X draft."""
    unreal = 0.0
    open_pos = []
    leaderboard = {}
    for pair, pos in st['positions'].items():
        px = prices.get(pair)
        if px is None:
            continue
        u = strat.usd_pnl(pair, pos['units'], pos['entry'], px, pos['direction'])
        if u is None:
            continue
        unreal += u
        open_pos.append({'pair': pair, 'qty': pos['units'],
                         'entry': pos['entry'], 'mark': px,
                         'cost': pos['units'] * pos['entry'],
                         'unrealized': round(u, 2)})
        leaderboard[pair] = round(u, 2)
    equity = st['cash'] + unreal
    # Peak-equity tracking for the digest (2026-12-02): persisted in the
    # paper state so the give-back from peak is always visible.
    peak_equity = max(float(st.get('peak_equity') or equity), equity)
    st['peak_equity'] = round(peak_equity, 2)
    stats = {
        'source': 'forexbot-paper-loop',
        'source_path': PAPER_STATE,
        'taken': now_iso(),
        'copied': now_iso(),
        'paper_only': True,
        'live_trading': False,
        'cash': round(st['cash'], 2),
        'start_cash': st['start_cash'],
        'fees': round(st.get('fees', 0.0), 2),
        'realized': round(st['realized'], 2),
        'unrealized': round(unreal, 2),
        'equity': round(equity, 2),
        'peak_equity': round(peak_equity, 2),
        'drawdown_from_peak': round(equity - peak_equity, 2),
        'pnl_vs_start': round(equity - st['start_cash'], 2),
        'trades': st['trades'],
        'wins': st['wins'],
        'win_rate': round(100.0 * st['wins'] / st['trades'], 1) if st['trades'] else 0.0,
        'open_positions': open_pos,
        'updated': now_iso(),
        'leaderboard': leaderboard,
        'leaderboard_taken': now_iso(),
        'shadows': [],
        'shadows_taken': now_iso(),
        'bot': 'forexbot',
    }
    with open(STATS_PATH, 'w') as f:
        json.dump(stats, f, indent=1)
    return stats


def main():
    PaperGuard().check()
    cfg = strat.load_config()
    pairs = cfg['pairs']
    client = OandaReadOnlyClient()
    st = load_paper_state()
    cache = load_cache()
    prices = {}
    api_ok = True
    api_error = None
    for pair in pairs:
        try:
            d = client.candles(pair, granularity='H4', count=400, price='M')
            candles = [c for c in d.get('candles', []) if c.get('complete')]
            closes = [float(c['mid']['c']) for c in candles]
            if len(closes) < 60:
                raise RuntimeError('too few candles (%d)' % len(closes))
            ohlc = {'open': [float(c['mid']['o']) for c in candles],
                    'high': [float(c['mid']['h']) for c in candles],
                    'low': [float(c['mid']['l']) for c in candles],
                    'close': closes,
                    'pair': [pair] * len(closes)}
            # 'closes' is kept: the evolve loop reads cache[pair]['closes'].
            cache[pair] = {'closes': closes, 'ohlc': ohlc,
                           'fetched': now_iso()}
            prices[pair] = closes[-1]
        except Exception as e:
            api_ok = False
            api_error = str(e)[:200]
            print('paper-loop: %s candles unavailable (%s); no new position on %s' % (pair, api_error, pair))
    save_cache(cache)
    actions = []
    if api_ok:
        for pair in pairs:
            closes = cache[pair]['closes']
            ohlc = cache[pair].get('ohlc') or {
                'close': closes, 'pair': [pair] * len(closes)}
            highs = ohlc.get('high') or []
            lows = ohlc.get('low') or []
            sig = strat.signal_ohlc(ohlc, cfg)
            if sig == 0:
                continue
            px = closes[-1]
            pos = st['positions'].get(pair)
            if pos is None:
                if open_position(st, pair, sig, px, closes, highs, lows, cfg, prices):
                    actions.append('OPEN %s %s @ %.5f' % (pair, 'LONG' if sig > 0 else 'SHORT', px))
            elif pos['direction'] != sig:
                # close old, realise P&L, open new
                pnl_usd = strat.usd_pnl(pair, pos['units'], pos['entry'], px, pos['direction'])
                pnl_pips = strat.pips_pnl(pair, pos['entry'], px, pos['direction'])
                # spread cost on close
                spread_usd = pos['units'] * cfg.get('spread_pips', 1.5) * strat.pip(pair)
                if pair.startswith('USD_'):
                    spread_usd = spread_usd / px
                net_usd = (pnl_usd if pnl_usd is not None else 0.0) - spread_usd
                st['cash'] += net_usd
                st['realized'] += net_usd
                st['fees'] += spread_usd
                st['trades'] += 1
                win = (pnl_pips - cfg.get('spread_pips', 1.5)) > 0
                if win:
                    st['wins'] += 1
                rec = {'pair': pair, 'direction': pos['direction'], 'entry': pos['entry'],
                       'exit': px, 'exit_time': now_iso(), 'pips': round(pnl_pips, 1),
                       'pips_net': round(pnl_pips - cfg.get('spread_pips', 1.5), 1),
                       'usd_net': round(net_usd, 2), 'win': win,
                       'exit_reason': 'flip',
                       'stop': pos.get('stop'), 'target': pos.get('target')}
                st.setdefault('last_exit', {})[pair] = {'direction': pos['direction'], 'reason': 'flip', 'time': now_iso()}
                with open(TRADES_LOG, 'a') as f:
                    f.write(json.dumps(rec) + '\n')
                actions.append('CLOSE %s %s @ %.5f pips_net=%.1f usd_net=%.2f win=%s' % (
                    pair, 'LONG' if pos['direction'] > 0 else 'SHORT', px, rec['pips_net'], net_usd, win))
                if open_position(st, pair, sig, px, closes, highs, lows, cfg, prices):
                    actions.append('OPEN %s %s @ %.5f' % (pair, 'LONG' if sig > 0 else 'SHORT', px))
            else:
                # HOLD path: backfill stop/target for legacy positions, then check ATR exits
                if 'stop' not in pos or 'target' not in pos:
                    atr_period = cfg.get('atr_period', 14)
                    stop_mult = cfg.get('atr_stop_mult', 1.5)
                    target_mult = cfg.get('atr_target_mult', 3.0)
                    atr_vals = strat.atr(highs, lows, closes, atr_period)
                    atr_value = atr_vals[-1] if atr_vals else None
                    if atr_value is not None:
                        stop, target = strat.stop_target(pos['entry'], pos['direction'], atr_value, stop_mult, target_mult)
                        pos['stop'] = stop
                        pos['target'] = target
                        pos['atr'] = atr_value
                # ATR trailing profit lock (2026-12-02): inert while
                # atr_trail_mult is 0/absent in strategy.json. Enabled only by
                # the evolve exit-policy gate AFTER lock_proof.py's walk-forward
                # proof passes twice (paper only). Replayed from the entry over
                # H1 candles in order with the lagged rule (a candle's extreme
                # only raises the stop for LATER candles; strategy.trail_replay),
                # so it is stateless/idempotent and matches the proof.
                trail_stop_hit = None
                if cfg.get('atr_trail_mult'):
                    try:
                        _r = strat.trail_replay(
                            pos, trail_candles(client, pair, pos), cfg,
                            check_from=cfg.get('atr_trail_enabled_at'))
                        pos['peak_px'] = _r['peak_px']
                        if _r['trail_stop'] is not None:
                            pos['trail_stop'] = _r['trail_stop']
                        if _r['crossed']:
                            trail_stop_hit = _r['exit_px']
                    except Exception as e:  # never block the loop; retry next hour
                        print('paper-loop: trail check skipped for %s (%s)' % (pair, str(e)[:100]))
                reason = 'trail_lock' if trail_stop_hit is not None else check_exit(pos, px)
                if reason in ('stop', 'target', 'trail_lock'):
                    if reason == 'trail_lock':
                        px = trail_stop_hit
                    pnl_usd = strat.usd_pnl(pair, pos['units'], pos['entry'], px, pos['direction'])
                    pnl_pips = strat.pips_pnl(pair, pos['entry'], px, pos['direction'])
                    spread_usd = pos['units'] * cfg.get('spread_pips', 1.5) * strat.pip(pair)
                    if pair.startswith('USD_'):
                        spread_usd = spread_usd / px
                    net_usd = (pnl_usd if pnl_usd is not None else 0.0) - spread_usd
                    st['cash'] += net_usd
                    st['realized'] += net_usd
                    st['fees'] += spread_usd
                    st['trades'] += 1
                    win = (pnl_pips - cfg.get('spread_pips', 1.5)) > 0
                    if win:
                        st['wins'] += 1
                    rec = {'pair': pair, 'direction': pos['direction'], 'entry': pos['entry'],
                           'exit': px, 'exit_time': now_iso(), 'pips': round(pnl_pips, 1),
                           'pips_net': round(pnl_pips - cfg.get('spread_pips', 1.5), 1),
                           'usd_net': round(net_usd, 2), 'win': win,
                           'exit_reason': reason, 'stop': pos.get('stop'), 'target': pos.get('target')}
                    st.setdefault('last_exit', {})[pair] = {'direction': pos['direction'], 'reason': reason, 'time': now_iso()}
                    with open(TRADES_LOG, 'a') as f:
                        f.write(json.dumps(rec) + '\n')
                    actions.append('CLOSE %s %s @ %.5f %s pips_net=%.1f usd_net=%.2f win=%s' % (
                        pair, 'LONG' if pos['direction'] > 0 else 'SHORT', px, reason, rec['pips_net'], net_usd, win))
                    if pair in st['positions']:
                        del st['positions'][pair]
    save_paper_state(st)
    stats = write_stats(st, prices)
    print('paper-loop: api_ok=%s actions=%d equity=%.2f cash=%.2f trades=%d wins=%d open=%d' % (
        api_ok, len(actions), stats['equity'], stats['cash'], stats['trades'], stats['wins'], len(stats['open_positions'])))
    for a in actions:
        print('  ', a)
    if not api_ok:
        print('paper-loop: API unavailable (%s); state unchanged, will retry next run' % api_error)
    return 0


if __name__ == '__main__':
    sys.exit(main())
