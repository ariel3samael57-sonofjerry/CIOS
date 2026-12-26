"""Forex self-dev loop (every 6h: 00:30, 06:30, 12:30, 18:30 ET).

Parity with krakenbot-self-dev, paper only:
  1. Decision-feedback cycle: read the paper trades/stats, compute feedback
     (win rate, per-pair P&L, drawdown), and queue improvement jobs.
  2. Pick the highest-impact pending job and attempt a patch.
  3. Validate the patch (denylist + host gate + dry-run) and, if it passes,
     promote it in PAPER ONLY and record it. The paper loop reads
     state/strategy.json fresh each run, so a promoted parameter change takes
     effect on the next hourly loop (no service to restart).

Patch classes:
  - PARAMETER change (safe, done locally): only keys in PARAM_ALLOWLIST in
    state/strategy.json (fast_ema, slow_ema, units_per_trade, spread_pips).
    Validated by denylist + a dry-run of the paper loop.
  - CODE change: NOT patched locally. The job is queued for the CIOS queue
    (written to out/queued-jobs/) so a bigger model can implement it.

Denylist (hard): never touch oanda.env, any key, paper_guard.py, the Kraken
bot, queue.db, or any live-trading flag. Never place an order.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper_guard import PaperGuard

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
OUT = os.path.join(BASE, 'out')
STRATEGY_PATH = os.path.join(STATE, 'strategy.json')
PAPER_STATE = os.path.join(STATE, 'paper-state.json')
JOBS_PATH = os.path.join(STATE, 'improvement-jobs.json')
QUEUED_DIR = os.path.join(OUT, 'queued-jobs')

PARAM_ALLOWLIST = {'fast_ema', 'slow_ema', 'units_per_trade', 'spread_pips'}
# Hard cap on position sizing (job #877, max aggression 1% risk).
# The self-dev loop may never set units_per_trade above this via its local-patch
# path. 1% risk sizing reaches ~282k-426k units/pair, so the cap sits above it.
# Any sizing above the cap, or any leverage change, must go through the evolve
# validation gate and Adam's approval. The live risk sizing in paper_loop.py
# (risk_units) enforces the same cap via cfg max_units_per_trade.
MAX_UNITS_PER_TRADE = 500000
DENYLIST_SUBSTRINGS = ('oanda.env', 'key', 'token', 'secret', 'live_trading',
                       'LIVE_TRADING', 'ORDERS_ALLOWED', 'krakenbot', 'queue.db',
                       'paper_guard', 'PaperGuard')


def now_iso():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def load_json(path, default):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default


def save_json(path, obj):
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1)


def seed_jobs():
    """Seed the initial improvement jobs from the backtest findings."""
    jobs = load_json(JOBS_PATH, [])
    if jobs:
        return jobs
    jobs = [
        {'id': 'fx-1', 'title': 'Try slower EMAs (20/50) on H4 to cut whipsaw',
         'kind': 'parameter', 'params': {'fast_ema': 20, 'slow_ema': 50},
         'impact': 0.35, 'status': 'pending', 'created': now_iso(),
         'reason': 'EMA12/26 win rate is only 29.8%; slower EMAs cross less often.'},
        {'id': 'fx-2', 'title': 'Add ATR-based stop/target (1.5x/3x) to the strategy',
         'kind': 'code', 'impact': 0.4, 'status': 'pending', 'created': now_iso(),
         'reason': 'Defined risk/reward should cut the whipsaw losses; needs code, not just params.'},
        {'id': 'fx-3', 'title': 'Expand paper trading to liquid crosses (EUR_JPY, GBP_JPY)',
         'kind': 'code', 'impact': 0.3, 'status': 'pending', 'created': now_iso(),
         'reason': 'Cross-pair backtest was inconclusive (API maintenance); needs a clean backtest first.'},
        {'id': 'fx-4', 'title': 'Reduce units on losing pairs (GBP_USD, USD_CHF)',
         'kind': 'parameter', 'params': {'units_per_trade': 5000},
         'impact': 0.2, 'status': 'pending', 'created': now_iso(),
         'reason': 'GBP_USD and USD_CHF were negative in the backtest; smaller size limits the drag.'},
    ]
    save_json(JOBS_PATH, jobs)
    return jobs


TRADES_LOG = os.path.join(STATE, 'paper-trades.jsonl')


def load_closed_trades():
    """Full closed-trade records from paper-trades.jsonl (for winner/loser
    analysis). Each record carries pair, direction, entry, exit, exit_time,
    pips_net, usd_net, win, exit_reason, stop, target."""
    trades = []
    if os.path.exists(TRADES_LOG):
        try:
            with open(TRADES_LOG) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        trades.append(json.loads(line))
                    except ValueError:
                        continue
        except OSError:
            pass
    return trades


def analyze_closed_trades(trades, existing_ids):
    """Winner-vs-loser analysis at high aggression (job #878).
    Identifies what distinguishes winners from losers -- by pair, by exit
    reason, by time of day, by ATR regime -- and returns new improvement
    jobs (kind 'code', status 'pending'). Only queues a finding once
    (deduplicated by job id against existing_ids). Needs >=3 trades in a
    bucket before it calls the bucket a loser, to avoid noise."""
    new_jobs = []

    def _add(jid, title, impact, reason):
        if jid in existing_ids:
            return
        existing_ids.add(jid)
        new_jobs.append({'id': jid, 'title': title, 'kind': 'code',
                         'impact': impact, 'status': 'pending',
                         'created': now_iso(), 'reason': reason})

    if len(trades) < 3:
        return new_jobs
    # --- per-pair: consistent losers ---
    by_pair = {}
    for t in trades:
        by_pair.setdefault(t.get('pair'), []).append(t)
    for pair, ts in sorted(by_pair.items()):
        if not pair or len(ts) < 3:
            continue
        wr = 100.0 * sum(1 for t in ts if t.get('win')) / len(ts)
        net = sum(t.get('pips_net', 0.0) for t in ts)
        if wr < 30.0 or net < -50.0:
            _add('fx-an-%s' % pair,
                 'Pair %s is a consistent loser (%d trades, %.0f%% win, %.1f pips net) - review' % (pair, len(ts), wr, net),
                 0.35,
                 'Pair %s: %d closed trades, %.0f%% win rate, %.1f pips net; losers outnumber winners, review the pair filter or EMA settings.' % (pair, len(ts), wr, net))
    # --- exit reason: stop-outs dominating means entries are poor ---
    reasons = {}
    for t in trades:
        reasons[t.get('exit_reason') or 'unknown'] = reasons.get(t.get('exit_reason') or 'unknown', 0) + 1
    n_stop = reasons.get('stop', 0)
    wr_all = 100.0 * sum(1 for t in trades if t.get('win')) / len(trades)
    if n_stop > len(trades) / 2 and wr_all < 40.0:
        _add('fx-an-stop',
             'Stop-outs dominate (%d/%d closed trades) with %.0f%% win rate - review entry filter or stop placement' % (n_stop, len(trades), wr_all),
             0.4,
             '%d of %d closed trades exited on the stop (%.0f%% win rate overall); entries are poor or stops too tight at 1%% risk.' % (n_stop, len(trades), wr_all))
    # --- time of day: a 6h window that never wins ---
    by_hour = {}
    for t in trades:
        ts = t.get('exit_time') or ''
        try:
            hour = int(ts[11:13])
        except (ValueError, IndexError, TypeError):
            continue
        by_hour.setdefault(hour // 6, []).append(t)
    for window, ts in sorted(by_hour.items()):
        if len(ts) < 3:
            continue
        wr = 100.0 * sum(1 for t in ts if t.get('win')) / len(ts)
        if wr == 0.0:
            _add('fx-an-hour-%d' % window,
                 'Trades exiting %02d:00-%02d:00 UTC never win (%d trades) - review time-of-day filter' % (window * 6, window * 6 + 6, len(ts)),
                 0.25,
                 '%d closed trades exiting %02d:00-%02d:00 UTC, 0%% win rate; consider a time-of-day filter.' % (len(ts), window * 6, window * 6 + 6))
    # --- ATR regime: derive ATR from the stop distance (stop = 1.5x ATR) ---
    with_atr = []
    for t in trades:
        try:
            entry = float(t.get('entry'))
            stop = float(t.get('stop'))
        except (TypeError, ValueError):
            continue
        atr = abs(entry - stop) / 1.5
        if atr > 0:
            with_atr.append((atr, t))
    if len(with_atr) >= 6:
        atrs = sorted(a for a, _ in with_atr)
        med = atrs[len(atrs) // 2]
        hi = [t for a, t in with_atr if a >= med]
        lo = [t for a, t in with_atr if a < med]
        if len(hi) >= 3 and len(lo) >= 3:
            wr_hi = 100.0 * sum(1 for t in hi if t.get('win')) / len(hi)
            wr_lo = 100.0 * sum(1 for t in lo if t.get('win')) / len(lo)
            if wr_hi + 20.0 < wr_lo:
                _add('fx-an-atr',
                     'High-ATR regimes lose (%.0f%% win) vs low-ATR (%.0f%% win) - consider a volatility filter' % (wr_hi, wr_lo),
                     0.3,
                     'Trades in high-ATR regimes win %.0f%% vs %.0f%% in low-ATR regimes (median ATR split); a volatility filter may improve perception at 1%% risk.' % (wr_hi, wr_lo))
    return new_jobs


def feedback_cycle():
    """Consume paper-trade feedback and queue new improvement jobs."""
    st = load_json(PAPER_STATE, {})
    jobs = load_json(JOBS_PATH, [])
    new_jobs = []
    if st.get('trades', 0) >= 5:
        wr = 100.0 * st.get('wins', 0) / st['trades']
        if wr < 30.0:
            jid = 'fx-fb-%d' % st['trades']
            if not any(j['id'] == jid for j in jobs):
                new_jobs.append({'id': jid,
                                 'title': 'Win rate %.1f%% over %d paper trades — review strategy' % (wr, st['trades']),
                                 'kind': 'code', 'impact': 0.45, 'status': 'pending',
                                 'created': now_iso(),
                                 'reason': 'Live paper win rate below 30%%; strategy may need a filter.'})
    # Winner/loser analysis (job #878): what distinguishes winners from
    # losers at 1% risk, fed back as improvement jobs. Never blocks the cycle.
    try:
        trades = load_closed_trades()
        seen = {j.get('id') for j in jobs} | {j.get('id') for j in new_jobs}
        new_jobs.extend(analyze_closed_trades(trades, seen))
    except Exception:
        pass
    if new_jobs:
        jobs.extend(new_jobs)
        save_json(JOBS_PATH, jobs)
    return new_jobs


def denylist_check(job):
    """Host-gate: the patch must only touch allowlisted strategy params."""
    for k in job.get('params', {}):
        if k not in PARAM_ALLOWLIST:
            return False, 'param %r not in allowlist' % k
    blob = json.dumps(job)
    for bad in DENYLIST_SUBSTRINGS:
        if bad in blob:
            return False, 'denylist hit: %r' % bad
    return True, 'ok'


def sizing_cap_check(job):
    """Risk gate: units_per_trade may never exceed MAX_UNITS_PER_TRADE
    via the self-dev local-patch path. Returns (True, 'ok') or
    (False, reason)."""
    units = (job.get('params') or {}).get('units_per_trade')
    if units is None:
        return True, 'ok'
    try:
        units = int(units)
    except (TypeError, ValueError):
        return False, 'units_per_trade %r is not an integer' % (units,)
    if units > MAX_UNITS_PER_TRADE:
        return False, 'units_per_trade %d exceeds hard cap %d' % (units, MAX_UNITS_PER_TRADE)
    if units <= 0:
        return False, 'units_per_trade %d is not positive' % units
    return True, 'ok'


def main():
    PaperGuard().check()
    os.makedirs(QUEUED_DIR, exist_ok=True)
    jobs = seed_jobs()
    new_fb = feedback_cycle()
    jobs = load_json(JOBS_PATH, [])
    pending = [j for j in jobs if j.get('status') == 'pending']
    pending.sort(key=lambda j: -j.get('impact', 0))
    report_lines = ['# forexbot-self-dev %s' % now_iso(),
                    '', 'feedback jobs queued: %d' % len(new_fb)]
    if not pending:
        report_lines.append('no pending improvement jobs')
    else:
        job = pending[0]
        report_lines.append('picked job %s: %s (impact %.2f, kind %s)' % (
            job['id'], job['title'], job.get('impact', 0), job.get('kind')))
        if job.get('kind') == 'parameter':
            ok, why = denylist_check(job)
            if not ok:
                job['status'] = 'blocked'
                job['block_reason'] = why
                report_lines.append('DENYLIST/HOST-GATE refused: %s' % why)
            else:
                ok, why = sizing_cap_check(job)
                if not ok:
                    job['status'] = 'blocked'
                    job['block_reason'] = why
                    report_lines.append('SIZING-CAP refused: %s' % why)
                else:
                    cfg = load_json(STRATEGY_PATH, {})
                    old = {k: cfg.get(k) for k in job['params']}
                    old_params = dict(cfg.get('strategy_params') or {})
                    cfg.update(job['params'])
                    # Keep strategy_params in sync when the current family
                    # is ema_cross (strategy.json holds both the legacy
                    # fast_ema/slow_ema keys and strategy_params).
                    if cfg.get('strategy_family') in (None, 'ema_cross'):
                        sp = dict(cfg.get('strategy_params') or {})
                        if 'fast_ema' in job['params']:
                            sp['fast'] = job['params']['fast_ema']
                        if 'slow_ema' in job['params']:
                            sp['slow'] = job['params']['slow_ema']
                        cfg['strategy_params'] = sp
                    # validate: config parses and strategy signal still computes
                    # (dispatch the CURRENT strategy, whatever family it is).
                    save_json(STRATEGY_PATH, cfg)
                    import strategy as strat
                    closes = [1.0 + 0.001 * i for i in range(60)]
                    ohlc = {'open': [c - 0.0002 for c in closes],
                            'high': [c + 0.0003 for c in closes],
                            'low': [c - 0.0003 for c in closes],
                            'close': closes, 'pair': ['EUR_USD'] * 60}
                    sig = strat.signal_ohlc(ohlc, cfg)
                    if sig not in (1, -1):
                        # roll back
                        cfg.update(old)
                        cfg['strategy_params'] = old_params
                        save_json(STRATEGY_PATH, cfg)
                        job['status'] = 'failed'
                        job['block_reason'] = 'dry-run signal invalid'
                        report_lines.append('DRY-RUN failed; rolled back')
                    else:
                        job['status'] = 'done'
                        job['promoted'] = {'old': old, 'new': dict(job['params']), 'at': now_iso()}
                        report_lines.append('PROMOTED (paper only): %s -> %s; takes effect on next hourly paper loop' % (old, job['params']))
        else:
            # code job: queue for the CIOS queue (bigger model), do not patch locally
            qpath = os.path.join(QUEUED_DIR, '%s.json' % job['id'])
            save_json(qpath, job)
            job['status'] = 'queued'
            job['queued_path'] = qpath
            report_lines.append('CODE job queued for CIOS queue (not patched locally): %s' % qpath)
    save_json(JOBS_PATH, jobs)
    today = time.strftime('%Y-%m-%d', time.gmtime())
    os.makedirs(os.path.join(OUT, 'self-dev'), exist_ok=True)
    with open(os.path.join(OUT, 'self-dev', today + '.md'), 'a') as f:
        f.write('\n'.join(report_lines) + '\n\n')
    print('\n'.join(report_lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
