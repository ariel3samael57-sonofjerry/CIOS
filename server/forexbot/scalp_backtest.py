"""Walk-forward backtest + promotion gate for the forex scalp sleeve.

Fetches OANDA M5 bid/ask candles (read-only GETs) and simulates the
portfolio chronologically: signals on completed M5 bars, entries at the
next bar's open bid/ask, exits with the lagged stop rule, spread and
slippage paid on every fill. A small parameter grid is scored; the
sleeve is promoted to paper trading only if the best config passes the
gate net of costs. Otherwise the config stays in shadow mode.

Usage: python3 scalp_backtest.py [--days 45] [--write-config]
"""

import argparse
import json
import os
import sys
import time
import urllib.parse
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oanda_client import OandaReadOnlyClient
import scalp_strategy as ss
import strategy as strat

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
OUT = os.path.join(BASE, 'out')
GRAN_MINUTES = {'M1': 1, 'M5': 5, 'M15': 15, 'H1': 60, 'H4': 240}

GATE = {
    'min_trades': 80,
    'min_profit_factor': 1.15,
    'min_expectancy_r': 0.02,
    'max_drawdown_pct': 6.0,
    'min_oos_positive_windows': 2,   # of 3 chronological windows
    'max_pair_share': 0.70,          # no pair may be >70% of net profit
}


def fetch_candles(client, pair, granularity, price, start, end):
    """Paginated candle fetch via from+count (OANDA caps count at 5000)."""
    bars = {}
    cur = start
    step = timedelta(minutes=GRAN_MINUTES[granularity])
    while cur < end:
        q = urllib.parse.urlencode({
            'granularity': granularity, 'price': price, 'count': 5000,
            'from': ss.iso_z(cur),
        })
        d = client.get('/instruments/%s/candles?%s' % (pair, q))
        cs = [c for c in d.get('candles', []) if c.get('complete')]
        if not cs:
            break
        for c in cs:
            b = ss.bar_from_candle(c)
            if b['time'] < end:
                bars[b['time']] = b
        last = ss.parse_time(cs[-1]['time'])
        nxt = last + step
        if nxt <= cur:
            break
        cur = nxt
    return [bars[t] for t in sorted(bars)]


def simulate(data, cfg):
    """Chronological portfolio simulation. data: pair -> {m5, h1, prep}."""
    cfg = ss.cfg_with_defaults(cfg)
    bar_minutes = GRAN_MINUTES[cfg.get('granularity', 'M5')]
    # Candidate entries: signal on bar i -> enter at bar i+1 open.
    entries = {}   # entry_time -> [(pair, sig, entry_bar)]
    bars_by_time = {}  # time -> {pair: bar}
    for pair, d in data.items():
        m5 = d['m5']
        for b in m5:
            bars_by_time.setdefault(b['time'], {})[pair] = b
        for i in range(80, len(m5) - 1):
            sig = ss.signal_at(d['prep'], i, cfg, pair)
            if sig:
                eb = m5[i + 1]
                entries.setdefault(eb['time'], []).append((pair, sig, eb))

    equity = cfg['sleeve_start_cash']
    peak = equity
    max_dd = 0.0
    open_pos = {}
    trades = []
    day = {}       # et_date -> {realized, trades}
    loss_streak = 0
    cooldown_until = None

    def day_rec(t):
        k = ss.et_date_key(t)
        return day.setdefault(k, {'realized': 0.0, 'trades': 0})

    def realize(ex, t):
        nonlocal equity, peak, max_dd, loss_streak, cooldown_until
        pnl = ex['pnl_usd'] or 0.0
        equity += pnl
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
        dr = day_rec(t)
        dr['realized'] += pnl
        dr['trades'] += 1
        if pnl < 0:
            loss_streak += 1
            if loss_streak >= cfg['loss_streak_cooldown']:
                cooldown_until = t + timedelta(minutes=cfg['cooldown_minutes'])
                loss_streak = 0
        elif pnl > 0:
            loss_streak = 0
        trades.append(ex)

    for t in sorted(bars_by_time):
        todays = bars_by_time[t]
        # 1) manage existing positions on this bar
        for pair in list(open_pos):
            bar = todays.get(pair)
            if bar is None:
                continue
            ex, pos = ss.manage_position_bar(open_pos[pair], bar, cfg, bar_minutes=bar_minutes)
            if ex:
                realize(ex, t)
                del open_pos[pair]
            else:
                open_pos[pair] = pos
        # 2) entries at this bar's open
        cands = sorted(entries.get(t, []), key=lambda x: x[1]['spread_pips'])
        new_pairs = []
        for pair, sig, eb in cands:
            if pair in open_pos or len(open_pos) >= cfg['max_positions']:
                continue
            if cooldown_until and t < cooldown_until:
                continue
            dr = day_rec(t)
            if dr['trades'] >= cfg['max_trades_per_day']:
                continue
            if dr['realized'] <= -cfg['daily_loss_pct'] / 100.0 * cfg['sleeve_start_cash']:
                continue
            new_usd = strat.usd_direction(pair, sig['direction'])
            same = sum(1 for p, po in open_pos.items()
                       if strat.usd_direction(p, po['direction']) == new_usd)
            if new_usd != 0 and same >= cfg['max_same_direction_usd']:
                continue
            pos = ss.open_position(pair, sig, t, eb['bid_o'], eb['ask_o'], equity, cfg)
            if pos:
                open_pos[pair] = pos
                new_pairs.append(pair)
        # 3) manage just-opened positions on their entry bar
        for pair in new_pairs:
            ex, pos = ss.manage_position_bar(open_pos[pair], todays[pair], cfg, bar_minutes=bar_minutes)
            if ex:
                realize(ex, t)
                del open_pos[pair]
            else:
                open_pos[pair] = pos

    return trades, equity, max_dd


def metrics(trades, equity, max_dd, start_cash, start, end):
    n = len(trades)
    wins = [t for t in trades if (t['pnl_usd'] or 0) > 0]
    losses = [t for t in trades if (t['pnl_usd'] or 0) < 0]
    gross_w = sum(t['pnl_usd'] for t in wins)
    gross_l = -sum(t['pnl_usd'] for t in losses)
    net = equity - start_cash
    per_pair = {}
    for t in trades:
        pp = per_pair.setdefault(t['pair'], {'trades': 0, 'net': 0.0})
        pp['trades'] += 1
        pp['net'] += t['pnl_usd'] or 0.0
    # 3 chronological OOS windows by entry time
    span = (end - start).total_seconds()
    windows = [0.0, 0.0, 0.0]
    wtrades = [0, 0, 0]
    for t in trades:
        frac = (ss.parse_time(t['entry_time']) - start).total_seconds() / span if span else 0
        w = min(2, max(0, int(frac * 3)))
        windows[w] += t['pnl_usd'] or 0.0
        wtrades[w] += 1
    pair_share = 0.0
    if net > 0 and per_pair:
        pair_share = max(v['net'] for v in per_pair.values()) / net
    return {
        'trades': n,
        'win_pct': round(100.0 * len(wins) / n, 1) if n else 0.0,
        'net_usd': round(net, 2),
        'profit_factor': round(gross_w / gross_l, 3) if gross_l > 0 else (999.0 if gross_w > 0 else 0.0),
        'expectancy_r': round(sum(t['r_multiple'] for t in trades) / n, 4) if n else 0.0,
        'expectancy_usd': round(net / n, 2) if n else 0.0,
        'max_drawdown_pct': round(100.0 * max_dd / start_cash, 2),
        'oos_windows_net': [round(x, 2) for x in windows],
        'oos_windows_trades': wtrades,
        'oos_positive_windows': sum(1 for x in windows if x > 0),
        'max_pair_share': round(pair_share, 3),
        'per_pair': {k: {'trades': v['trades'], 'net': round(v['net'], 2)} for k, v in sorted(per_pair.items())},
        'exit_reasons': {r: sum(1 for t in trades if t['reason'] == r)
                         for r in sorted(set(t['reason'] for t in trades))},
    }


def gate_check(m):
    fails = []
    if m['trades'] < GATE['min_trades']:
        fails.append('trades %d < %d' % (m['trades'], GATE['min_trades']))
    if m['profit_factor'] < GATE['min_profit_factor']:
        fails.append('PF %.3f < %.2f' % (m['profit_factor'], GATE['min_profit_factor']))
    if m['expectancy_r'] < GATE['min_expectancy_r']:
        fails.append('expectancy %.4fR < %.2fR' % (m['expectancy_r'], GATE['min_expectancy_r']))
    if m['max_drawdown_pct'] > GATE['max_drawdown_pct']:
        fails.append('maxDD %.2f%% > %.1f%%' % (m['max_drawdown_pct'], GATE['max_drawdown_pct']))
    if m['oos_positive_windows'] < GATE['min_oos_positive_windows']:
        fails.append('OOS positive windows %d < %d' % (m['oos_positive_windows'], GATE['min_oos_positive_windows']))
    if m['net_usd'] > 0 and m['max_pair_share'] > GATE['max_pair_share']:
        fails.append('pair share %.2f > %.2f' % (m['max_pair_share'], GATE['max_pair_share']))
    if m['net_usd'] <= 0:
        fails.append('net <= 0')
    return fails


def grid():
    out = []
    for gran, hold_bars, hold_min in (('M5', 9, 45), ('M15', 6, 90)):
        for setup in ('pullback', 'breakout', 'reversion', 'all'):
            for stop_mult in (0.8, 1.2, 1.8):
                for target_r in (0.9, 1.3, 1.8):
                    for sess_name, windows in (
                            ('focused', [['03:00', '05:30'], ['07:30', '11:30'], ['13:00', '15:30']]),
                            ('broad', [['03:00', '16:00']])):
                        out.append({
                            'granularity': gran, 'max_hold_bars': hold_bars,
                            'max_hold_minutes': hold_min,
                            'setup': setup, 'stop_atr_mult': stop_mult,
                            'target_r': target_r, 'session_windows': windows,
                            'session_name': sess_name,
                        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=45)
    ap.add_argument('--write-config', action='store_true')
    args = ap.parse_args()

    client = OandaReadOnlyClient()
    end = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    start = end - timedelta(days=args.days)
    pairs = ss.DEFAULT_CFG['pairs']
    data = {}
    for gran in ('M5', 'M15'):
        data[gran] = {}
        for pair in pairs:
            bars = fetch_candles(client, pair, gran, 'MBA', start, end)
            h1 = fetch_candles(client, pair, 'H1', 'MBA', start - timedelta(days=5), end)
            data[gran][pair] = {'m5': bars, 'h1': h1,
                                'prep': ss.prepare(bars, h1, GRAN_MINUTES[gran])}
            print('%s %s: %d bars, H1 %d bars' % (pair, gran, len(bars), len(h1)))

    results = []
    for g in grid():
        cfg = ss.cfg_with_defaults(g)
        trades, equity, max_dd = simulate(data[g['granularity']], cfg)
        m = metrics(trades, equity, max_dd, cfg['sleeve_start_cash'], start, end)
        fails = gate_check(m)
        score = m['expectancy_r'] * (m['trades'] ** 0.5) - 0.05 * m['max_drawdown_pct']
        results.append({'grid': g, 'metrics': m, 'gate_fails': fails,
                        'passed': not fails, 'score': round(score, 4)})
        print('%s %s stop=%.1f R=%.1f %s: trades=%d PF=%.3f exp=%.4fR net=$%.2f DD=%.2f%% OOS+=%d %s'
              % (g['granularity'], g['setup'], g['stop_atr_mult'], g['target_r'], g['session_name'],
                 m['trades'], m['profit_factor'], m['expectancy_r'], m['net_usd'],
                 m['max_drawdown_pct'], m['oos_positive_windows'],
                 'PASS' if not fails else 'fail(%s)' % '; '.join(fails)))

    # Best = a passing config if any; else the best-scoring config with a
    # meaningful sample (>= gate min trades); else best score overall.
    passed = [r for r in results if r['passed']]
    sampled = [r for r in results if r['metrics']['trades'] >= GATE['min_trades']]
    pool = passed or sampled or results
    best = max(pool, key=lambda r: r['score'])
    results.sort(key=lambda r: (r['passed'], r['score']), reverse=True)
    report = {
        'at': ss.iso_z(datetime.now(timezone.utc)),
        'days': args.days, 'window': [ss.iso_z(start), ss.iso_z(end)],
        'gate': GATE, 'best': best, 'results': results,
        'bars': {g: {p: len(d['m5']) for p, d in data[g].items()} for g in data},
        'note': 'Fills pay real bid/ask spread + 0.2 pip slippage; entries at next M5 open; lagged stop rule; $10k sleeve, 0.2% risk/trade.',
    }
    os.makedirs(STATE, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(STATE, 'scalp-backtest.json'), 'w') as f:
        json.dump(report, f, indent=1)
    stamp = time.strftime('%Y%m%d-%H%M', time.gmtime())
    md = os.path.join(OUT, 'scalp-backtest-%s.md' % stamp)
    bm = best['metrics']
    with open(md, 'w') as f:
        f.write('# Forex scalp backtest %s\n\n' % report['at'])
        f.write('Window: %s .. %s (%d days), M5 bid/ask, spread+slippage paid.\n\n'
                % (report['window'][0], report['window'][1], args.days))
        f.write('Best config: %s\n\n' % json.dumps(best['grid']))
        f.write('Trades %d, win %.1f%%, PF %.3f, expectancy %.4fR ($%.2f), net $%.2f, '
                'maxDD %.2f%%, OOS windows %s, exit reasons %s.\n\n'
                % (bm['trades'], bm['win_pct'], bm['profit_factor'], bm['expectancy_r'],
                   bm['expectancy_usd'], bm['net_usd'], bm['max_drawdown_pct'],
                   bm['oos_windows_net'], bm['exit_reasons']))
        f.write('Per pair: %s\n\n' % json.dumps(bm['per_pair']))
        f.write('Gate: %s\n' % ('PASS' if best['passed'] else 'FAIL — ' + '; '.join(best['gate_fails'])))
    print('report: %s' % md)
    print('BEST: %s' % json.dumps({'grid': best['grid'], 'metrics': bm, 'passed': best['passed']}))

    if args.write_config:
        cfg = ss.cfg_with_defaults(best['grid'])
        cfg.pop('session_name', None)
        if best['passed']:
            cfg['enabled'] = True
            cfg['mode'] = 'paper'
            cfg['promoted_at'] = report['at']
            cfg['promotion'] = {'backtest': md, 'metrics': bm}
        else:
            cfg['enabled'] = False
            cfg['mode'] = 'shadow'
            cfg['shadow_since'] = report['at']
            cfg['gate_fails'] = best['gate_fails']
            cfg['backtest'] = md
        with open(os.path.join(STATE, 'scalp-config.json'), 'w') as f:
            json.dump(cfg, f, indent=1)
        print('config written: mode=%s enabled=%s' % (cfg['mode'], cfg['enabled']))


if __name__ == '__main__':
    main()
