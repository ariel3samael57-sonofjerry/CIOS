"""Forex scalp paper loop (every 5 minutes via cron).

Paper only. OANDA read-only GETs; fills simulated locally. Two modes:
- shadow: evaluate M5 scalp signals and log them; open nothing.
- paper:  run the separate $10k scalp sleeve (own state/ledger) under
  the risk guards in scalp_strategy.DEFAULT_CFG. Mode is set by
  scalp_backtest.py's gate in state/scalp-config.json.

Outside session windows with no open positions the loop writes a
heartbeat and exits without API calls. Open positions are managed by
stateless M1 replay from entry (lagged stop rule), so a missed run
cannot corrupt the trail state.

State:
  state/scalp-paper-state.json   sleeve cash/positions/day counters
  state/scalp-paper-trades.jsonl closed scalp trades
  state/scalp-shadow.jsonl       shadow-mode signals
  /root/cios/state/forexbot-scalp-stats.json  digest stats
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper_guard import PaperGuard
from oanda_client import OandaReadOnlyClient
import scalp_strategy as ss
import strategy as strat
import maintenance_guard
import event_guard

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
CONFIG_PATH = os.path.join(STATE, 'scalp-config.json')
PAPER_STATE = os.path.join(STATE, 'scalp-paper-state.json')
TRADES_LOG = os.path.join(STATE, 'scalp-paper-trades.jsonl')
SHADOW_LOG = os.path.join(STATE, 'scalp-shadow.jsonl')
SIGNALS_LOG = os.path.join(STATE, 'scalp-signals.jsonl')
STATS_PATH = '/root/cios/state/forexbot-scalp-stats.json'


def now_dt():
    return datetime.now(timezone.utc)


def load_cfg():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f:
            return ss.cfg_with_defaults(json.load(f))
    return ss.cfg_with_defaults({})


def load_state(cfg):
    if os.path.exists(PAPER_STATE):
        with open(PAPER_STATE) as f:
            return json.load(f)
    return {'cash': cfg['sleeve_start_cash'], 'start_cash': cfg['sleeve_start_cash'],
            'positions': {}, 'trades': 0, 'wins': 0, 'realized': 0.0,
            'created': ss.iso_z(now_dt()), 'day': {}, 'loss_streak': 0,
            'cooldown_until': None, 'peak_equity': cfg['sleeve_start_cash']}


def save_state(st):
    with open(PAPER_STATE, 'w') as f:
        json.dump(st, f, indent=1)


def append_jsonl(path, rec):
    with open(path, 'a') as f:
        f.write(json.dumps(rec) + '\n')


def log_signal(st, t, pair, sig, decision, reason, mode='paper', source='live_loop'):
    """Record one scalp signal with its taken/skipped decision.

    Logging only (fix #1940, deployed live 2026-12-05): never affects
    entries, exits, sizing, or guards. One record per (pair, signal bar):
    a skipped record is upgraded by a later taken record for the same bar
    (e.g. spread falls back under cap); graders prefer the taken record.
    """
    logged = st.setdefault('logged_signals', {})
    key = sig['signal_time']
    prev = logged.get(pair)
    if prev == key + '|taken' or prev == key + '|' + decision:
        return False
    rec = {'at': ss.iso_z(t), 'pair': pair, 'signal_time': key,
           'direction': sig['direction'], 'setup': sig.get('setup'),
           'atr': sig.get('atr'), 'stop_dist': sig.get('stop_dist'),
           'target_dist': sig.get('target_dist'),
           'spread_pips': sig.get('spread_pips'),
           'ref_price': sig.get('ref_price'),
           'decision': decision, 'reason': reason,
           'mode': mode, 'source': source}
    append_jsonl(SIGNALS_LOG, rec)
    logged[pair] = key + '|' + decision
    return True


def fetch_bars(client, pair, granularity, count):
    d = client.candles(pair, granularity=granularity, count=count, price='MBA')
    return [ss.bar_from_candle(c) for c in d.get('candles', []) if c.get('complete')]


def day_rec(st, t):
    k = ss.et_date_key(t)
    return st.setdefault('day', {}).setdefault(k, {'realized': 0.0, 'trades': 0})


def write_stats(st, cfg, marks, mode_note=''):
    unreal = 0.0
    open_pos = []
    for pair, pos in st['positions'].items():
        px = marks.get(pair)
        if px is None:
            continue
        u = strat.usd_pnl(pair, pos['units'], pos['entry'], px, pos['direction'])
        if u is None:
            continue
        unreal += u
        open_pos.append({'pair': pair, 'direction': pos['direction'], 'units': pos['units'],
                         'entry': pos['entry'], 'mark': px, 'unrealized': round(u, 2),
                         'stop': pos['stop'], 'target': pos['target'],
                         'setup': pos.get('setup'), 'entry_time': pos['entry_time']})
    equity = st['cash'] + unreal
    st['peak_equity'] = round(max(float(st.get('peak_equity') or equity), equity), 2)
    stats = {
        'source': 'forexbot-scalp-loop', 'paper_only': True, 'live_trading': False,
        'mode': cfg.get('mode', 'shadow'), 'enabled': bool(cfg.get('enabled')),
        'cash': round(st['cash'], 2), 'start_cash': st['start_cash'],
        'realized': round(st['realized'], 2), 'unrealized': round(unreal, 2),
        'equity': round(equity, 2), 'peak_equity': st['peak_equity'],
        'drawdown_from_peak': round(equity - st['peak_equity'], 2),
        'trades': st['trades'], 'wins': st['wins'],
        'win_rate': round(100.0 * st['wins'] / st['trades'], 1) if st['trades'] else 0.0,
        'open_positions': open_pos, 'updated': ss.iso_z(now_dt()),
        'session_active': ss.session_ok(now_dt(), cfg), 'note': mode_note,
        'config': {k: cfg.get(k) for k in ('setup', 'stop_atr_mult', 'target_r', 'risk_pct')},
    }
    # Preserve scorer-owned blocks: the heartbeat must not clobber the
    # shadow grading summary merged in by scalp_shadow_score.py (#1940).
    if os.path.exists(STATS_PATH):
        try:
            with open(STATS_PATH) as f:
                prev_stats = json.load(f)
            for k in ('shadow_outcomes', 'grading'):
                if k in prev_stats:
                    stats[k] = prev_stats[k]
        except Exception:
            pass
    with open(STATS_PATH, 'w') as f:
        json.dump(stats, f, indent=1)
    return stats


def manage_open_positions(client, st, cfg):
    """M1 replay from entry for each open scalp. Returns marks {pair: mid}."""
    marks = {}
    for pair in list(st['positions']):
        pos = st['positions'][pair]
        age_min = (now_dt() - ss.parse_time(pos['entry_time'])).total_seconds() / 60.0
        count = int(max(30, min(5000, age_min + 10)))
        try:
            m1 = fetch_bars(client, pair, 'M1', count)
        except Exception as e:
            print('scalp-loop: %s M1 unavailable (%s); position held' % (pair, str(e)[:120]))
            continue
        if m1:
            marks[pair] = m1[-1]['c']
        ex, updated = ss.replay_position(pos, m1, cfg, bar_minutes=1)
        if ex:
            pnl = ex['pnl_usd'] or 0.0
            st['cash'] += pnl
            st['realized'] += pnl
            st['trades'] += 1
            if pnl > 0:
                st['wins'] += 1
                st['loss_streak'] = 0
            elif pnl < 0:
                st['loss_streak'] = st.get('loss_streak', 0) + 1
                if st['loss_streak'] >= cfg['loss_streak_cooldown']:
                    st['cooldown_until'] = ss.iso_z(now_dt() + timedelta(minutes=cfg['cooldown_minutes']))
                    st['loss_streak'] = 0
            dr = day_rec(st, ss.parse_time(ex['exit_time']))
            dr['realized'] += pnl
            dr['trades'] += 1
            append_jsonl(TRADES_LOG, ex)
            del st['positions'][pair]
            print('scalp-loop: closed %s %s pnl=$%.2f (%.2fR)' % (pair, ex['reason'], pnl, ex['r_multiple']))
        else:
            st['positions'][pair] = updated
    return marks


GRAN_MINUTES = {'M5': 5, 'M15': 15}


def evaluate_signals(client, cfg):
    """Per-pair latest signal-bar signal (or None) + diagnostic line."""
    gran = cfg.get('granularity', 'M5')
    out = {}
    for pair in cfg['pairs']:
        try:
            m5 = fetch_bars(client, pair, gran, 320)
            h1 = fetch_bars(client, pair, 'H1', 160)
        except Exception as e:
            out[pair] = (None, 'data unavailable: %s' % str(e)[:100])
            continue
        if len(m5) < 100:
            out[pair] = (None, 'too few %s bars (%d)' % (gran, len(m5)))
            continue
        prep = ss.prepare(m5, h1, GRAN_MINUTES.get(gran, 5))
        sig = ss.signal_at(prep, len(m5) - 1, cfg, pair)
        last = m5[-1]
        sp = ss.spread_pips(pair, last['bid_c'], last['ask_c'])
        diag = 'spread=%.2fp trend=%+d atr=%.1fp' % (
            sp or -1, prep['trend'][-1],
            (prep['atr14'][-1] / ss.pip(pair)) if prep['atr14'][-1] else -1)
        out[pair] = (sig, diag)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true',
                    help='fetch + evaluate + print; write no state, open nothing')
    args = ap.parse_args()

    PaperGuard().check()
    cfg = load_cfg()
    st = load_state(cfg)
    t = now_dt()
    in_session = ss.session_ok(t, cfg)

    if not args.dry_run and not st['positions'] and not in_session:
        write_stats(st, cfg, {}, mode_note='outside session; heartbeat only')
        print('scalp-loop: outside session (%s ET); heartbeat only' % ss.et_of(t).strftime('%H:%M'))
        return

    client = OandaReadOnlyClient()
    marks = {}
    if st['positions'] and not args.dry_run:
        marks = manage_open_positions(client, st, cfg)

    sigs = evaluate_signals(client, cfg)
    for pair, (sig, diag) in sigs.items():
        print('scalp-loop: %s %s %s' % (pair, diag,
              ('SIGNAL dir=%+d %s stop=%.1fp target=%.1fp' % (
                  sig['direction'], sig['setup'],
                  sig['stop_dist'] / ss.pip(pair), sig['target_dist'] / ss.pip(pair)))
              if sig else 'no signal'))

    if args.dry_run:
        print('scalp-loop: dry-run; mode=%s enabled=%s session=%s' % (cfg['mode'], cfg['enabled'], in_session))
        return

    if cfg.get('mode') == 'shadow' or not cfg.get('enabled'):
        seen = st.setdefault('last_signal', {})
        logged = 0
        for pair, (sig, diag) in sigs.items():
            if sig and seen.get(pair) != sig['signal_time']:
                append_jsonl(SHADOW_LOG, {'at': ss.iso_z(t), 'pair': pair, **sig})
                log_signal(st, t, pair, sig, 'skipped',
                           'shadow_mode' if cfg.get('mode') == 'shadow' else 'disabled',
                           mode=cfg.get('mode', 'shadow'))
                seen[pair] = sig['signal_time']
                logged += 1
        save_state(st)
        write_stats(st, cfg, marks, mode_note='shadow: signals logged, nothing opened')
        print('scalp-loop: shadow mode; %d new signal(s) logged' % logged)
        return

    # paper mode: open new scalps under guards
    equity = st['cash']
    for pair, pos in st['positions'].items():
        px = marks.get(pair)
        if px is not None:
            u = strat.usd_pnl(pair, pos['units'], pos['entry'], px, pos['direction'])
            if u is not None:
                equity += u
    dr = day_rec(st, t)
    cooldown = st.get('cooldown_until')
    in_cooldown = bool(cooldown and t < ss.parse_time(cooldown))
    daily_stopped = dr['realized'] <= -cfg['daily_loss_pct'] / 100.0 * cfg['sleeve_start_cash']
    opened = 0
    maint_held, maint_reason = maintenance_guard.entries_held()
    seen = st.setdefault('last_signal', {})
    for pair, (sig, diag) in sorted(sigs.items(), key=lambda kv: (kv[1][0] or {}).get('spread_pips', 99)):
        if not sig:
            continue
        if pair in st['positions']:
            log_signal(st, t, pair, sig, 'skipped', 'position_open')
            continue
        if seen.get(pair) == sig['signal_time']:
            continue  # already acted on this signal bar (taken already logged)
        if maint_held:
            log_signal(st, t, pair, sig, 'skipped', 'maintenance_hold')
            continue
        paused, ev = event_guard.entry_paused(pair, t)
        if paused:
            log_signal(st, t, pair, sig, 'skipped',
                       'event_guard_' + ev['slug'])
            continue
        if len(st['positions']) >= cfg['max_positions']:
            log_signal(st, t, pair, sig, 'skipped', 'max_positions')
            continue
        if in_cooldown:
            log_signal(st, t, pair, sig, 'skipped', 'loss_streak_cooldown')
            continue
        if daily_stopped:
            log_signal(st, t, pair, sig, 'skipped', 'daily_loss_stop')
            continue
        if dr['trades'] + opened >= cfg['max_trades_per_day']:
            log_signal(st, t, pair, sig, 'skipped', 'max_trades_per_day')
            continue
        new_usd = strat.usd_direction(pair, sig['direction'])
        same = sum(1 for p, po in st['positions'].items()
                   if strat.usd_direction(p, po['direction']) == new_usd)
        if new_usd != 0 and same >= cfg['max_same_direction_usd']:
            log_signal(st, t, pair, sig, 'skipped', 'same_direction_cap')
            continue
        try:
            m1 = fetch_bars(client, pair, 'M1', 5)
            bid_px, ask_px = m1[-1]['bid_c'], m1[-1]['ask_c']
            marks[pair] = m1[-1]['c']
        except Exception as e:
            print('scalp-loop: %s entry pricing unavailable (%s); skipped' % (pair, str(e)[:100]))
            log_signal(st, t, pair, sig, 'skipped', 'pricing_unavailable')
            continue
        live_spread = ss.spread_pips(pair, bid_px, ask_px)
        if live_spread is None or live_spread > (cfg.get('spread_caps_pips') or {}).get(pair, 2.0):
            print('scalp-loop: %s live spread %.2fp over cap; skipped' % (pair, live_spread or -1))
            log_signal(st, t, pair, sig, 'skipped', 'live_spread_over_cap')
            continue
        pos = ss.open_position(pair, sig, t, bid_px, ask_px, equity, cfg)
        if not pos:
            log_signal(st, t, pair, sig, 'skipped', 'units_zero')
        if pos:
            st['positions'][pair] = pos
            seen[pair] = sig['signal_time']
            log_signal(st, t, pair, sig, 'taken', 'opened')
            opened += 1
            print('scalp-loop: opened %s dir=%+d units=%d entry=%.5f stop=%.5f target=%.5f (%s)'
                  % (pair, pos['direction'], pos['units'], pos['entry'], pos['stop'], pos['target'], pos['setup']))
    save_state(st)
    write_stats(st, cfg, marks)
    print('scalp-loop: paper mode; opened=%d open=%d equity=$%.2f' % (opened, len(st['positions']), equity))


if __name__ == '__main__':
    main()
