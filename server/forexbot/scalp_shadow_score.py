"""Grade scalp signals against real M1 bid/ask and compare paper vs shadow.

Reads state/scalp-signals.jsonl (every signal the paper loop saw, with its
taken/skipped decision; fix #1940 deployed live 2026-12-05) plus the legacy
state/scalp-shadow.jsonl. For each signal whose outcome window has fully
elapsed, replays M1 bid/ask bars (OANDA MBA candles) from the signal time
with the same lagged-stop exit logic the paper loop uses, producing the
shadow (hypothetical) outcome net of spread+slippage. Taken signals are
joined to their actual paper trade so paper fills and shadow fills sit
side by side.

Outcomes land in state/scalp-shadow-outcomes.jsonl; the cumulative
comparison (graded count, paper/shadow nets, W/L, disagreements, per-ET-
session table, zero-signal streak) lands in state/scalp-grading-state.json
and is merged into the scalp stats file under 'grading' (plus the legacy
'shadow_outcomes' summary). Each run appends one line to
out/scalp-grading.log.

Runs weekdays 16:35 ET via cron (after the last session window).
Paper only; OANDA read-only GETs. Grading never changes strategy settings,
guards, or positions.
"""

import argparse
import json
import os
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper_guard import PaperGuard
from oanda_client import OandaReadOnlyClient
import scalp_strategy as ss

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
CONFIG_PATH = os.path.join(STATE, 'scalp-config.json')
SIGNALS_LOG = os.path.join(STATE, 'scalp-signals.jsonl')
SHADOW_LOG = os.path.join(STATE, 'scalp-shadow.jsonl')
TRADES_LOG = os.path.join(STATE, 'scalp-paper-trades.jsonl')
OUTCOMES_LOG = os.path.join(STATE, 'scalp-shadow-outcomes.jsonl')
SCORED_PATH = os.path.join(STATE, 'scalp-shadow-scored.json')
GRADING_STATE = os.path.join(STATE, 'scalp-grading-state.json')
GRADING_LOG = os.path.join(BASE, 'out', 'scalp-grading.log')
STATS_PATH = '/root/cios/state/forexbot-scalp-stats.json'
LOGGING_FIX_SINCE = '2026-12-05'  # ET date the #1940 live fix deployed


def load_cfg():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f:
            return ss.cfg_with_defaults(json.load(f))
    return ss.cfg_with_defaults({})


def read_jsonl(path):
    out = []
    if os.path.exists(path):
        with open(path) as f:
            out = [json.loads(line) for line in f if line.strip()]
    return out


def load_signals(signals_log=SIGNALS_LOG, shadow_log=SHADOW_LOG):
    """All distinct signals, keyed (pair, signal_time).

    A taken record wins over a skipped record for the same bar (the loop
    logs skipped first if a transient guard blocks, then taken on retry).
    Legacy shadow-log records (no decision field) count as skipped.
    """
    by_key = {}
    for rec in read_jsonl(shadow_log):
        rec = dict(rec)
        rec.setdefault('decision', 'skipped')
        rec.setdefault('reason', 'shadow_mode')
        rec.setdefault('source', 'legacy_shadow_log')
        by_key['%s|%s' % (rec.get('pair'), rec.get('signal_time'))] = rec
    for rec in read_jsonl(signals_log):
        key = '%s|%s' % (rec.get('pair'), rec.get('signal_time'))
        prev = by_key.get(key)
        if prev is None or rec.get('decision') == 'taken' or prev.get('decision') != 'taken':
            by_key[key] = rec
    return sorted(by_key.values(), key=lambda r: (r.get('signal_time') or '', r.get('pair') or ''))


def match_trade(sig, trades, bar_minutes=15):
    """Paper trade opened from this signal: same pair, entry inside the
    signal bar's window. The loop re-evaluates a skipped signal every
    5 minutes until the next bar, so entry can lag signal_time by up to
    one bar (e.g. NZD_USD 2026-12-03: signal 14:45Z, entry 14:55Z)."""
    t0 = ss.parse_time(sig['signal_time'])
    best = None
    for tr in trades:
        if tr.get('pair') != sig.get('pair'):
            continue
        dt = (ss.parse_time(tr['entry_time']) - t0).total_seconds()
        if 0 <= dt < bar_minutes * 60 and (best is None or dt < best[0]):
            best = (dt, tr)
    return best[1] if best else None


def fetch_m1_range(client, pair, start, end):
    q = urllib.parse.urlencode({
        'granularity': 'M1', 'price': 'MBA', 'count': 5000,
        'from': ss.iso_z(start),
    })
    d = client.get('/instruments/%s/candles?%s' % (pair, q))
    bars = [ss.bar_from_candle(c) for c in d.get('candles', []) if c.get('complete')]
    return [b for b in bars if start <= b['time'] < end]


def score_signal(client, sig, cfg):
    """Hypothetical (shadow) outcome of one signal on real M1 bid/ask."""
    pair = sig['pair']
    t0 = ss.parse_time(sig['signal_time'])
    window_min = int(cfg.get('max_hold_minutes', 45)) + 30
    bars = fetch_m1_range(client, pair, t0, t0 + timedelta(minutes=window_min))
    if len(bars) < 5:
        return None  # not enough data yet; retry next run
    first = bars[0]
    pos = ss.open_position(pair, sig, first['time'], first['bid_o'], first['ask_o'],
                           cfg['sleeve_start_cash'], cfg)
    if pos is None:
        return {'pair': pair, 'signal_time': sig['signal_time'], 'scored': True,
                'outcome': 'skipped_units', 'pnl_usd': 0.0, 'r_multiple': 0.0}
    ex, _ = ss.replay_position(pos, bars, cfg, bar_minutes=1)
    if ex is None:
        last = bars[-1]
        exit_px = last['bid_c'] if pos['direction'] > 0 else last['ask_c']
        slip = cfg['slippage_pips'] * ss.pip(pair)
        exit_px = exit_px - slip if pos['direction'] > 0 else exit_px + slip
        ex = ss._exit_record(pos, last, exit_px, 'window_end_mark', 1)
    return {
        'pair': pair, 'signal_time': sig['signal_time'], 'scored': True,
        'direction': sig['direction'], 'setup': sig.get('setup'),
        'outcome': ex['reason'], 'exit_time': ex['exit_time'],
        'entry': ex['entry'], 'exit': ex['exit'], 'units': ex['units'],
        'pnl_usd': ex['pnl_usd'], 'pips': ex['pips'],
        'r_multiple': ex['r_multiple'], 'spread_pips': sig.get('spread_pips'),
        'scored_at': ss.iso_z(datetime.now(timezone.utc)),
    }


def enrich(out, sig, trades, bar_minutes=15):
    """Attach the paper decision/outcome and flag paper-vs-shadow divergence."""
    tr = match_trade(sig, trades, bar_minutes)
    decision = sig.get('decision') or ('taken' if tr else 'skipped')
    out = dict(out)
    out['paper_decision'] = decision
    out['paper_reason'] = sig.get('reason')
    out['signal_source'] = sig.get('source')
    out['paper_pnl_usd'] = tr.get('pnl_usd') if tr else None
    out['paper_r'] = tr.get('r_multiple') if tr else None
    out['paper_entry'] = tr.get('entry') if tr else None
    out['paper_exit_reason'] = tr.get('reason') if tr else None
    sp = out.get('pnl_usd') or 0.0
    kind = None
    if out.get('outcome') not in ('skipped_units', 'expired_no_data'):
        if decision == 'taken' and tr is not None:
            pp = tr.get('pnl_usd') or 0.0
            if (sp > 0) != (pp > 0) or abs(sp - pp) > 5.0:
                kind = 'fill_divergence'
        elif decision != 'taken':
            kind = 'missed_winner' if sp > 0 else ('avoided_loser' if sp < 0 else None)
    out['disagreement'] = kind
    return out


def summarize(outcomes):
    scored = [o for o in outcomes if o.get('scored') and o.get('outcome') != 'skipped_units']
    n = len(scored)
    wins = [o for o in scored if (o.get('pnl_usd') or 0) > 0]
    return {
        'signals_scored': n,
        'hypothetical_net_usd': round(sum(o.get('pnl_usd') or 0 for o in scored), 2),
        'win_rate_pct': round(100.0 * len(wins) / n, 1) if n else 0.0,
        'expectancy_r': round(sum(o.get('r_multiple') or 0 for o in scored) / n, 4) if n else 0.0,
        'exit_reasons': {r: sum(1 for o in scored if o['outcome'] == r)
                         for r in sorted(set(o['outcome'] for o in scored))},
        'updated': ss.iso_z(datetime.now(timezone.utc)),
    }


def _agg(rows, pnl_key='pnl_usd', r_key='r_multiple'):
    wins = [r for r in rows if (r.get(pnl_key) or 0) > 0]
    losses = [r for r in rows if (r.get(pnl_key) or 0) < 0]
    return {
        'n': len(rows), 'wins': len(wins), 'losses': len(losses),
        'net_usd': round(sum(r.get(pnl_key) or 0 for r in rows), 2),
        'net_r': round(sum(r.get(r_key) or 0 for r in rows), 3),
        'expectancy_r': round(sum(r.get(r_key) or 0 for r in rows) / len(rows), 4) if rows else 0.0,
    }


def build_grading_state(signals, outcomes, trades):
    graded = [o for o in outcomes if o.get('scored')
              and o.get('outcome') not in ('skipped_units', 'expired_no_data')]
    taken = [o for o in graded if o.get('paper_decision') == 'taken']
    skipped = [o for o in graded if o.get('paper_decision') != 'taken']
    sessions = {}
    for sig in signals:
        d = ss.et_date_key(ss.parse_time(sig['signal_time']))
        s = sessions.setdefault(d, {'signals': 0, 'taken': 0, 'skipped': 0, 'graded': 0,
                                    'paper_net_usd': 0.0, 'shadow_net_usd': 0.0})
        s['signals'] += 1
        s['taken' if sig.get('decision') == 'taken' else 'skipped'] += 1
    for o in graded:
        d = ss.et_date_key(ss.parse_time(o['signal_time']))
        s = sessions.setdefault(d, {'signals': 0, 'taken': 0, 'skipped': 0, 'graded': 0,
                                    'paper_net_usd': 0.0, 'shadow_net_usd': 0.0})
        s['graded'] += 1
        s['shadow_net_usd'] = round(s['shadow_net_usd'] + (o.get('pnl_usd') or 0), 2)
    for tr in trades:
        d = ss.et_date_key(ss.parse_time(tr['entry_time']))
        s = sessions.setdefault(d, {'signals': 0, 'taken': 0, 'skipped': 0, 'graded': 0,
                                    'paper_net_usd': 0.0, 'shadow_net_usd': 0.0})
        s['paper_net_usd'] = round(s['paper_net_usd'] + (tr.get('pnl_usd') or 0), 2)
    # Zero-signal streak: completed weekday ET sessions since the logging
    # fix with no logged signals, counting back from the last completed one.
    today_et = ss.et_of(datetime.now(timezone.utc)).date()
    streak = 0
    d = today_et - timedelta(days=1)
    fix_since = datetime.strptime(LOGGING_FIX_SINCE, '%Y-%m-%d').date()
    while d >= fix_since:
        if d.weekday() < 5:
            if sessions.get(d.isoformat(), {}).get('signals', 0) == 0:
                streak += 1
            else:
                break
        d -= timedelta(days=1)
    disagreements = [
        {'pair': o['pair'], 'signal_time': o['signal_time'], 'kind': o['disagreement'],
         'shadow_pnl_usd': o.get('pnl_usd'), 'paper_pnl_usd': o.get('paper_pnl_usd'),
         'paper_reason': o.get('paper_reason')}
        for o in graded if o.get('disagreement')]
    return {
        'updated': ss.iso_z(datetime.now(timezone.utc)),
        'logging_fix_since': LOGGING_FIX_SINCE,
        'signals_total': len(signals),
        'graded_signals': len(graded),
        'paper': _agg(trades),
        'shadow_all': _agg(graded),
        'shadow_taken_subset': _agg(taken),
        'shadow_skipped_subset': _agg(skipped),
        'sessions': dict(sorted(sessions.items())),
        'zero_signal_streak': streak,
        'disagreements': disagreements,
        'data_source': 'OANDA M1 bid/ask (MBA) candles, live API read-only',
        'paper_only': True,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shadow-log', default=SHADOW_LOG)
    ap.add_argument('--signals-log', default=SIGNALS_LOG)
    ap.add_argument('--outcomes-log', default=OUTCOMES_LOG)
    ap.add_argument('--scored-path', default=SCORED_PATH)
    args = ap.parse_args()

    # Holiday guard (2026-12-26 wiring fix): closed ET sessions suppress
    # grading entirely; unscored signals grade on the next open session.
    # 2026-12-31 early close grades normally. Env var can only ADD
    # suppression (test hook), never remove it.
    et_today = datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d')
    if et_today in ('2026-12-25', '2027-01-01') or \
            os.environ.get('FOREX_HOLIDAY_GUARD_DATE') in ('2026-12-25', '2027-01-01'):
        print('shadow-score: closed session %s ET, grading suppressed' % et_today)
        return
    PaperGuard().check()
    cfg = load_cfg()
    signals = load_signals(args.signals_log, args.shadow_log)
    trades = read_jsonl(TRADES_LOG)
    scored_keys = set()
    if os.path.exists(args.scored_path):
        with open(args.scored_path) as f:
            scored_keys = set(json.load(f))
    outcomes = read_jsonl(args.outcomes_log)
    # Refresh paper-side fields on already-scored outcomes (decision join
    # may have arrived after scoring); shadow numbers stay as graded.
    sig_by_key = {'%s|%s' % (s.get('pair'), s.get('signal_time')): s for s in signals}
    bar_minutes = {'M5': 5, 'M15': 15}.get(cfg.get('granularity', 'M15'), 15)
    outcomes = [enrich(o, sig_by_key['%s|%s' % (o.get('pair'), o.get('signal_time'))], trades, bar_minutes)
                if '%s|%s' % (o.get('pair'), o.get('signal_time')) in sig_by_key else o
                for o in outcomes]

    now = datetime.now(timezone.utc)
    window_min = int(cfg.get('max_hold_minutes', 45)) + 30
    client = OandaReadOnlyClient()
    new = 0
    for sig in signals:
        key = '%s|%s' % (sig.get('pair'), sig.get('signal_time'))
        if key in scored_keys:
            continue
        t0 = ss.parse_time(sig['signal_time'])
        if now < t0 + timedelta(minutes=window_min):
            continue
        try:
            out = score_signal(client, sig, cfg)
        except Exception as e:
            print('shadow-score: %s %s failed (%s); will retry' % (sig.get('pair'), key, str(e)[:100]))
            continue
        if out is None:
            if now > t0 + timedelta(days=3):
                out = {'pair': sig.get('pair'), 'signal_time': sig.get('signal_time'),
                       'scored': True, 'outcome': 'expired_no_data', 'pnl_usd': 0.0, 'r_multiple': 0.0}
            else:
                continue
        out = enrich(out, sig, trades, bar_minutes)
        outcomes.append(out)
        scored_keys.add(key)
        with open(args.outcomes_log, 'a') as f:
            f.write(json.dumps(out) + '\n')
        new += 1
        print('shadow-score: %s %s -> %s $%.2f (%.2fR) paper=%s%s' % (
            out['pair'], out['signal_time'], out['outcome'], out.get('pnl_usd') or 0,
            out.get('r_multiple') or 0, out.get('paper_decision'),
            (' [' + out['disagreement'] + ']') if out.get('disagreement') else ''))

    with open(args.scored_path, 'w') as f:
        json.dump(sorted(scored_keys), f)
    summary = summarize(outcomes)
    summary['signals_total'] = len(signals)
    grading = build_grading_state(signals, outcomes, trades)
    with open(GRADING_STATE, 'w') as f:
        json.dump(grading, f, indent=1)
    if os.path.exists(STATS_PATH) and args.signals_log == SIGNALS_LOG:
        with open(STATS_PATH) as f:
            stats = json.load(f)
        stats['shadow_outcomes'] = summary
        stats['grading'] = grading
        with open(STATS_PATH, 'w') as f:
            json.dump(stats, f, indent=1)
    os.makedirs(os.path.dirname(GRADING_LOG), exist_ok=True)
    with open(GRADING_LOG, 'a') as f:
        f.write('%s new=%d graded=%d paper_net=$%.2f shadow_net=$%.2f zero_streak=%d\n' % (
            grading['updated'], new, grading['graded_signals'],
            grading['paper']['net_usd'], grading['shadow_all']['net_usd'],
            grading['zero_signal_streak']))
    print('shadow-score: %d new outcome(s); summary=%s' % (new, json.dumps(summary)))
    print('grading: graded=%d paper=%s shadow=%s zero_streak=%d' % (
        grading['graded_signals'], json.dumps(grading['paper']),
        json.dumps(grading['shadow_all']), grading['zero_signal_streak']))


if __name__ == '__main__':
    main()
