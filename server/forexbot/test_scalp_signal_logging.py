"""Tests for scalp signal logging (#1940 live fix, 2026-12-05).

Run as a script: python3 test_scalp_signal_logging.py
Covers log_signal dedupe/upgrade semantics and write_stats preservation
of scorer-owned blocks. Uses temp files only; no market data, no state.
"""

import json
import os
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scalp_loop as sl
import scalp_strategy as ss

SIG = {'direction': -1, 'setup': 'breakout', 'atr': 0.0012,
       'stop_dist': 0.00216, 'target_dist': 0.002808,
       'spread_pips': 1.4, 'atr_pips': 12.0,
       'signal_time': '2026-12-07T14:15:00Z', 'ref_price': 1.2963}


def main():
    tmp = tempfile.mkdtemp(prefix='scalp-log-test-')
    log = os.path.join(tmp, 'signals.jsonl')
    sl.SIGNALS_LOG = log
    st = {}
    t = datetime(2026, 12, 7, 14, 15, 2, tzinfo=timezone.utc)

    # skipped first (spread), duplicate skipped suppressed, taken upgrades
    assert sl.log_signal(st, t, 'GBP_USD', SIG, 'skipped', 'live_spread_over_cap')
    assert not sl.log_signal(st, t, 'GBP_USD', SIG, 'skipped', 'live_spread_over_cap')
    assert sl.log_signal(st, t, 'GBP_USD', SIG, 'taken', 'opened')
    assert not sl.log_signal(st, t, 'GBP_USD', SIG, 'skipped', 'position_open')
    # new signal bar logs fresh
    sig2 = dict(SIG, signal_time='2026-12-07T14:30:00Z')
    assert sl.log_signal(st, t, 'GBP_USD', sig2, 'skipped', 'max_positions')
    # other pair independent
    assert sl.log_signal(st, t, 'EUR_USD', SIG, 'skipped', 'cooldown')

    recs = [json.loads(l) for l in open(log)]
    assert len(recs) == 4, recs
    assert recs[0]['decision'] == 'skipped' and recs[0]['reason'] == 'live_spread_over_cap'
    assert recs[1]['decision'] == 'taken' and recs[1]['pair'] == 'GBP_USD'
    for r in recs:
        for k in ('pair', 'signal_time', 'decision', 'reason', 'direction', 'setup'):
            assert k in r, (k, r)

    # write_stats preserves scorer blocks across heartbeats
    stats_path = os.path.join(tmp, 'stats.json')
    sl.STATS_PATH = stats_path
    with open(stats_path, 'w') as f:
        json.dump({'shadow_outcomes': {'signals_scored': 3},
                   'grading': {'graded_signals': 3}}, f)
    cfg = ss.cfg_with_defaults({'mode': 'paper', 'enabled': True})
    st2 = {'cash': 9873.04, 'start_cash': 10000.0, 'positions': {},
           'trades': 8, 'wins': 1, 'realized': -126.96, 'peak_equity': 10000.0}
    out = sl.write_stats(st2, cfg, {}, mode_note='heartbeat')
    assert out['shadow_outcomes']['signals_scored'] == 3
    assert out['grading']['graded_signals'] == 3
    assert out['paper_only'] is True and out['live_trading'] is False

    print('test_scalp_signal_logging: ALL PASS (%d log records)' % len(recs))


if __name__ == '__main__':
    main()
