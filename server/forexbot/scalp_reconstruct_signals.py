"""Reconstruct Dec 3-4, 2026 scalp signals by deterministic replay.

The pre-fix paper loop never logged signals (fix #1940 merged doc-only),
so the Dec 3-4 sessions have trades but no signal record. signal_at() is
deterministic on completed candles, and the live loop evaluated the last
320 M15 bars + last 160 H1 bars each run. This tool replays exactly that
window discipline over historical OANDA MBA candles, recovers every signal
the loop saw, marks taken/skipped by matching the real trade log, and
appends records (source='reconstructed_replay') to state/scalp-signals.jsonl
so the shadow scorer can grade them against real M1 bid/ask.

Read-only market data; writes only the signals log. Paper only.
"""

import json
import os
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper_guard import PaperGuard
from oanda_client import OandaReadOnlyClient
import scalp_strategy as ss

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
CONFIG_PATH = os.path.join(STATE, 'scalp-config.json')
SIGNALS_LOG = os.path.join(STATE, 'scalp-signals.jsonl')
TRADES_LOG = os.path.join(STATE, 'scalp-paper-trades.jsonl')
RANGE_START = datetime(2026, 12, 3, tzinfo=timezone.utc)
RANGE_END = datetime(2026, 12, 5, tzinfo=timezone.utc)
FETCH_FROM = '2026-12-01T00:00:00Z'
H1_FROM = '2026-11-27T00:00:00Z'
GRAN_MINUTES = {'M5': 5, 'M15': 15}


def fetch_range(client, pair, gran, frm):
    q = urllib.parse.urlencode({'granularity': gran, 'price': 'MBA',
                                'count': 5000, 'from': frm})
    d = client.get('/instruments/%s/candles?%s' % (pair, q))
    return [ss.bar_from_candle(c) for c in d.get('candles', []) if c.get('complete')]


def main():
    PaperGuard().check()
    with open(CONFIG_PATH) as f:
        cfg = ss.cfg_with_defaults(json.load(f))
    gran = cfg.get('granularity', 'M15')
    bar_min = GRAN_MINUTES.get(gran, 15)
    trades = []
    if os.path.exists(TRADES_LOG):
        with open(TRADES_LOG) as f:
            trades = [json.loads(l) for l in f if l.strip()]
    existing = set()
    if os.path.exists(SIGNALS_LOG):
        with open(SIGNALS_LOG) as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    existing.add('%s|%s' % (r.get('pair'), r.get('signal_time')))
    client = OandaReadOnlyClient()
    now_iso = ss.iso_z(datetime.now(timezone.utc))
    found, appended, matched_trades = [], 0, set()
    for pair in cfg['pairs']:
        bars = fetch_range(client, pair, gran, FETCH_FROM)
        h1 = fetch_range(client, pair, 'H1', H1_FROM)
        print('%s: %d %s bars, %d H1 bars' % (pair, len(bars), gran, len(h1)))
        for i, bar in enumerate(bars):
            close_t = bar['time'] + timedelta(minutes=bar_min)
            if not (RANGE_START <= close_t < RANGE_END):
                continue
            window = bars[max(0, i - 319):i + 1]
            if len(window) < 100:
                continue
            h1w = [h for h in h1 if h['time'] + timedelta(hours=1) <= close_t][-160:]
            prep = ss.prepare(window, h1w, bar_min)
            sig = ss.signal_at(prep, len(window) - 1, cfg, pair)
            if not sig:
                continue
            tr = None
            t0 = ss.parse_time(sig['signal_time'])
            for k, t in enumerate(trades):
                if t['pair'] != pair:
                    continue
                dt = (ss.parse_time(t['entry_time']) - t0).total_seconds()
                if 0 <= dt < bar_min * 60:
                    tr = t
                    matched_trades.add(k)
                    break
            rec = {'at': now_iso, 'pair': pair, 'signal_time': sig['signal_time'],
                   'direction': sig['direction'], 'setup': sig.get('setup'),
                   'atr': sig.get('atr'), 'stop_dist': sig.get('stop_dist'),
                   'target_dist': sig.get('target_dist'),
                   'spread_pips': sig.get('spread_pips'),
                   'ref_price': sig.get('ref_price'),
                   'decision': 'taken' if tr else 'skipped',
                   'reason': ('reconstructed: trade match' if tr else
                              'reconstructed: not taken (live reason not recorded pre-fix)'),
                   'mode': 'paper', 'source': 'reconstructed_replay'}
            found.append(rec)
            key = '%s|%s' % (pair, sig['signal_time'])
            if key not in existing:
                with open(SIGNALS_LOG, 'a') as f:
                    f.write(json.dumps(rec) + '\n')
                existing.add(key)
                appended += 1
    print('reconstructed signals: %d (appended %d new)' % (len(found), appended))
    for r in found:
        print('  %s %s dir=%+d %s %s' % (r['signal_time'], r['pair'], r['direction'],
                                         r['setup'], r['decision']))
    unmatched = [t for k, t in enumerate(trades) if k not in matched_trades]
    print('paper trades matched to a reconstructed signal: %d/%d'
          % (len(matched_trades), len(trades)))
    for t in unmatched:
        print('  UNMATCHED trade: %s %s dir=%+d' % (t['entry_time'], t['pair'], t['direction']))


if __name__ == '__main__':
    main()
