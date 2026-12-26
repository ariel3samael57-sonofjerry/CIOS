"""Long-history walk-forward PROOF for the forex paper ATR trailing profit lock.

Why: the evolve exit-policy gate (forexbot-evolve.py::_exit_policy_gate) replays
the lock on only ~400 H4 bars (~66 days) and picks the best cell on that same
window. This module adds the independent proof Ariel asked for ("I want it live
in paper after proven", 2026-12-02 02:23 ET): the SAME lock logic
(strategy.trail_decision, atr_trail_mult / atr_trail_arm_mult) is replayed over
~3 years of OANDA H4 history (read-only prices) with and without the lock,
walk-forward, and promotion needs BOTH gates. Paper only, never live.

The replay mirrors paper_loop.py: signals from the incumbent strategy, ATR
stop/target on closes, flip exits at the close, can_open block after
stop/target/trail_lock, risk sizing, spread on close. The lock is evaluated on
candle extremes and fills at the trailed stop (same assumption as
exit_replay.py; optimistic intra-bar ordering is a known caveat).

PROOF BAR - ALL must hold:
  B1  >= 3 out-of-sample (anchored walk-forward) windows and >= 40 OOS trades
  B2  OOS net P&L with the lock  >  without it
  B3  OOS max drawdown with the lock  <=  without it
  B4  lock net >= baseline net in >= 60% of OOS windows
  B5  stress: with 2x spread, full-history net with the lock still >= baseline
  B6  robustness: >= 75% of the neighbouring grid cells beat the baseline net
  B7  existing forexbot tests pass            B8  PaperGuard OK
  B9  same cell passes on 2 consecutive evolve runs >= 2.5 h apart
The lock is replayed with the lagged H1 rule the live loop uses
(strategy.trail_replay): a candle's extreme only raises the stop for LATER
candles, H1 candles are walked in order inside each H4 candle. The evolve
exit-policy gate's own 400-bar replay (same-candle rule) is recorded for
reference only; it can no longer enable the lock by itself.
Parameters for each OOS window are selected on data BEFORE it only.
If the lock is enabled and the bar fails twice in a row it is switched off.
"""

import json
import math
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as strat

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
LONG_CACHE = os.path.join(STATE, 'candles-long.json')
GATE_PATH = os.path.join(STATE, 'lock-proof-gate.json')
STRATEGY_PATH = os.path.join(STATE, 'strategy.json')
BOARD_DIR = '/root/cios/collab'
BACKUP_DIR = '/root/cios/backups'
UNITS = 10000            # paper_loop.UNITS (spread cost basis, kept as-is)
START_EQUITY = 100000.0
LONG_COUNT = 5000
MAX_CACHE_AGE_S = 20 * 3600
TM_GRID = (0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0)
AM_GRID = (0.5, 1.0, 1.5)
GRID = [(tm, am) for tm in TM_GRID for am in AM_GRID]
N_FOLDS = 6              # segment 0 = train only; 1..5 = OOS windows
MIN_STREAK_GAP_S = 2.5 * 3600
CONSECUTIVE_PASSES = 2
BAR = {'min_oos_windows': 3, 'min_oos_trades': 40,
       'min_windows_not_worse_frac': 0.6, 'min_neighbors_better_frac': 0.75}


# ---------------------------------------------------------------- utils
def now_iso():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def et_stamp(fmt='%Y%m%d-%H%M%S'):
    """Current America/New_York time (the box clock may be UTC)."""
    try:
        from zoneinfo import ZoneInfo
        from datetime import datetime
        return datetime.now(ZoneInfo('America/New_York')).strftime(fmt)
    except Exception:
        return time.strftime(fmt, time.gmtime(time.time() - 5 * 3600))


def _epoch(iso):
    try:
        return time.mktime(time.strptime(iso[:19], '%Y-%m-%dT%H:%M:%S')) - time.timezone
    except Exception:
        return 0.0


def _atomic_write(path, obj):
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


# ---------------------------------------------------------------- data
def fetch_history(pairs, force=False):
    """Long H4 history via the read-only OANDA client (GET only). Cached 20 h."""
    if not force and os.path.exists(LONG_CACHE):
        try:
            c = json.load(open(LONG_CACHE))
            if time.time() - _epoch(c.get('fetched', '')) < MAX_CACHE_AGE_S \
                    and all(p in c.get('pairs', {}) for p in pairs):
                return c
        except Exception:
            pass
    from oanda_client import OandaReadOnlyClient
    client = OandaReadOnlyClient()
    out = {'fetched': now_iso(), 'pairs': {}}
    for pair in pairs:
        d = client.candles(pair, granularity='H4', count=LONG_COUNT, price='M')
        cs = [c for c in d.get('candles', []) if c.get('complete')]
        out['pairs'][pair] = {
            'times': [c['time'] for c in cs],
            'open': [float(c['mid']['o']) for c in cs],
            'high': [float(c['mid']['h']) for c in cs],
            'low': [float(c['mid']['l']) for c in cs],
            'close': [float(c['mid']['c']) for c in cs]}
    _atomic_write(LONG_CACHE, out)
    return out


H1_CACHE = os.path.join(STATE, 'candles-h1-long.json')
H1_START = '2023-09-14T00:00:00Z'


def fetch_h1(pairs, force=False):
    """H1 history (high/low only) used to resolve the intra-bar order of a
    trailing stop inside each H4 candle. Incremental, read-only GETs, cached."""
    data = {'fetched': '', 'pairs': {}}
    if os.path.exists(H1_CACHE):
        try:
            data = json.load(open(H1_CACHE))
        except Exception:
            data = {'fetched': '', 'pairs': {}}
    if not force and data.get('fetched') and \
            time.time() - _epoch(data['fetched']) < MAX_CACHE_AGE_S and \
            all(p in data.get('pairs', {}) for p in pairs):
        return data
    from oanda_client import OandaReadOnlyClient
    client = OandaReadOnlyClient()
    for pair in pairs:
        d = data['pairs'].setdefault(pair, {'times': [], 'high': [], 'low': []})
        frm = (d['times'][-1][:19] + 'Z') if d['times'] else H1_START
        for _ in range(12):
            r = client.get('/instruments/%s/candles?granularity=H1&price=M&count=5000&from=%s'
                           % (pair, frm))
            cs = [c for c in r.get('candles', []) if c.get('complete')]
            cs = [c for c in cs if not d['times'] or c['time'][:19] > d['times'][-1][:19]]
            if not cs:
                break
            for c in cs:
                d['times'].append(c['time'][:19] + 'Z')
                d['high'].append(float(c['mid']['h']))
                d['low'].append(float(c['mid']['l']))
            frm = d['times'][-1]
            if len(cs) < 4000:
                break
    data['fetched'] = now_iso()
    _atomic_write(H1_CACHE, data)
    return data


# ------------------------------------------------------------- signals
def signal_series(ohlc, cfg):
    """Per-bar signal series (+1/-1/0) for the configured strategy."""
    closes = ohlc['close']
    family = cfg.get('strategy_family') or 'ema_cross'
    params = cfg.get('strategy_params') or {}
    fast = params.get('fast', cfg.get('fast_ema', 12))
    slow = params.get('slow', cfg.get('slow_ema', 26))
    n = len(closes)
    if family != 'ema_cross':
        try:
            _cios = os.path.dirname(BASE)
            if _cios not in sys.path:
                sys.path.insert(0, _cios)
            from botlib import strategies as _s
            if family == 'composite':
                fns = [(_s.make_strategy(c['family'], **c['params']), c.get('weight', 1.0))
                       for c in cfg.get('strategy_components') or []]
                fn = _s.composite_strategy('composite', fns)
            else:
                fn = _s.make_strategy(family, **params)
            ser = fn({'open': ohlc['open'], 'high': ohlc['high'], 'low': ohlc['low'],
                      'close': closes, 'pair': [ohlc.get('pair', '')] * n})
            if ser and len(ser) == n:
                return [1 if v > 0 else (-1 if v < 0 else 0) for v in ser]
        except Exception:
            pass
    ef, es = strat.ema(closes, fast), strat.ema(closes, slow)
    return [0 if i < slow + 1 else (1 if ef[i] > es[i] else -1) for i in range(n)]


# ----------------------------------------------------------- simulator
def sim_pair(pair, d, sigs, atrs, cfg, lock, spread_mult=1.0, mode='h1', h1=None):
    """Replay one pair. lock = None or (atr_trail_mult, atr_trail_arm_mult).
    mode: 'same_bar' = trail_decision on each H4 candle (stop raised by a
    candle's own high is tested against that same candle's low: pessimistic);
    'lagged' = a candle's low is tested only against the stop from EARLIER
    candles (optimistic); 'h1' = walk the 4 H1 candles inside each H4 candle
    in order with the lagged rule (best estimate of a real trailing stop).
    Returns (trades, curve); curve[i] = cumulative USD P&L marked at bar i."""
    close, high, low = d['close'], d['high'], d['low']
    n = len(close)
    stop_mult = cfg.get('atr_stop_mult', 1.5)
    target_mult = cfg.get('atr_target_mult', 3.0)
    risk_pct = cfg.get('risk_pct')
    max_units = cfg.get('max_units_per_trade', 500000)
    spread_pips = cfg.get('spread_pips', 1.5) * spread_mult
    tcfg = {'atr_trail_mult': lock[0], 'atr_trail_arm_mult': lock[1]} if lock else {}
    start = max(59, cfg.get('atr_period', 14), 55)
    pos, last_exit, cum = None, None, 0.0
    trades, curve = [], [0.0] * n

    def close_pos(i, reason, px):
        nonlocal cum, pos, last_exit
        gross = strat.usd_pnl(pair, pos['units'], pos['entry'], px, pos['direction']) or 0.0
        sp = UNITS * spread_pips * strat.pip(pair)
        if pair.startswith('USD_'):
            sp = sp / px
        net = gross - sp
        cum += net
        trades.append({'pair': pair, 'i0': pos['i0'], 'i1': i, 'reason': reason, 'net': net})
        last_exit = (pos['direction'], reason)
        pos = None

    def open_pos(i, sig):
        nonlocal pos
        if last_exit and last_exit[0] == sig and last_exit[1] in ('stop', 'target', 'trail_lock'):
            return
        a = atrs[i]
        if a is None:
            return
        stop, target = strat.stop_target(close[i], sig, a, stop_mult, target_mult)
        units = cfg.get('units_per_trade', UNITS)
        if risk_pct is not None:
            ru = strat.risk_units(pair, START_EQUITY, risk_pct, a, close[i], stop_mult, max_units)
            if ru > 0:
                units = ru
        pos = {'direction': sig, 'entry': close[i], 'units': units, 'stop': stop,
               'target': target, 'atr': a, 'peak_px': close[i], 'i0': i}

    for i in range(n):
        if i < start:
            continue
        sig = sigs[i]
        if sig != 0:
            px = close[i]
            if pos is None:
                open_pos(i, sig)
            elif pos['direction'] != sig:
                close_pos(i, 'flip', px)
                open_pos(i, sig)
            else:
                crossed, xpx = False, None
                if tcfg:
                    if mode == 'same_bar':
                        peak, tstop, crossed = strat.trail_decision(pos, high[i], low[i], tcfg)
                        pos['peak_px'] = peak
                        if tstop is not None:
                            pos['trail_stop'] = tstop
                        xpx = pos.get('trail_stop')
                    else:
                        seq = h1[0][i] if (mode == 'h1' and h1 is not None and h1[0][i]) \
                            else [(high[i], low[i])]
                        for hh, ll in seq:
                            old = pos.get('trail_stop')
                            if old is not None and ((ll <= old) if pos['direction'] > 0 else (hh >= old)):
                                crossed, xpx = True, strat.trail_fill(pos['direction'], old, hh, ll)
                                break
                            peak, tstop, _ = strat.trail_decision(pos, hh, ll, tcfg)
                            pos['peak_px'] = peak
                            if tstop is not None:
                                pos['trail_stop'] = tstop
                if crossed:
                    close_pos(i, 'trail_lock', xpx)
                else:
                    dr = pos['direction']
                    if dr > 0:
                        r = 'stop' if px <= pos['stop'] else ('target' if px >= pos['target'] else None)
                    else:
                        r = 'stop' if px >= pos['stop'] else ('target' if px <= pos['target'] else None)
                    if r:
                        close_pos(i, r, px)
        mtm = 0.0
        if pos is not None:
            mtm = strat.usd_pnl(pair, pos['units'], pos['entry'], close[i], pos['direction']) or 0.0
        curve[i] = cum + mtm
    return trades, curve


def _h1_slices(hist, pair):
    """Per H4 bar index: the ordered (high, low) of its H1 candles, wrapped as
    a 1-tuple-compatible pair (seqs, seqs). None when no H1 data is attached."""
    h1 = (hist.get('h1') or {}).get('pairs', {}).get(pair)
    if not h1:
        return None
    cache = hist.setdefault('_h1_cache', {})
    if pair not in cache:
        t4 = hist['pairs'][pair]['times']
        th = h1['times']
        n, j, out = len(t4), 0, []
        for i in range(n):
            start = t4[i][:19] + 'Z'
            end = t4[i + 1][:19] + 'Z' if i + 1 < n else '9999'
            while j < len(th) and th[j] < start:
                j += 1
            k, seq = j, []
            while k < len(th) and th[k] < end and k - j < 8:
                seq.append((h1['high'][k], h1['low'][k]))
                k += 1
            out.append(seq)
        cache[pair] = (out, out)
    return cache[pair]


_SIG_CACHE = {}


def run_all(hist, cfg, lock, spread_mult=1.0, mode=None):
    """Simulate every pair -> (trades, timeline, total_curve)."""
    mode = mode or hist.get('mode') or 'h1'
    pairs = [p for p in cfg['pairs'] if p in hist['pairs']]
    times = sorted(set(t for p in pairs for t in hist['pairs'][p]['times']))
    tidx = {t: i for i, t in enumerate(times)}
    total = [0.0] * len(times)
    trades = []
    for p in pairs:
        d = hist['pairs'][p]
        key = (id(hist), len(d['close']), p, json.dumps(cfg.get('strategy_params'), sort_keys=True),
               cfg.get('strategy_family'), cfg.get('atr_period', 14))
        if key not in _SIG_CACHE:
            if len(_SIG_CACHE) > 64:
                _SIG_CACHE.clear()
            sigs = signal_series(dict(d, pair=p), cfg)
            av = strat.atr(d['high'], d['low'], d['close'], cfg.get('atr_period', 14))
            _SIG_CACHE[key] = (sigs, av)
        sigs, av = _SIG_CACHE[key]
        h1 = _h1_slices(hist, p) if (mode == 'h1' and lock) else None
        if mode == 'h1' and lock and h1 is None:
            mode_p = 'lagged'   # no H1 data for this pair: fall back to the optimistic rule
        else:
            mode_p = mode
        tr, curve = sim_pair(p, d, sigs, av, cfg, lock, spread_mult, mode_p, h1)
        for t in tr:
            t['t1'] = tidx[d['times'][t['i1']]]
        trades.extend(tr)
        last, j, pt = 0.0, 0, d['times']
        for k, t in enumerate(times):
            while j < len(pt) and pt[j] <= t:
                last = curve[j]
                j += 1
            total[k] += last
    return trades, times, total


def max_dd(curve):
    peak, dd = -1e18, 0.0
    for v in curve:
        peak = max(peak, v)
        dd = max(dd, peak - v)
    return dd


def window_bounds(n, folds=N_FOLDS, warm=60):
    seg = (n - warm) // folds
    return [(warm + k * seg, warm + (k + 1) * seg if k < folds - 1 else n) for k in range(folds)]


def seg_stats(res, lo, hi):
    trades, _, curve = res
    tr = [t for t in trades if lo <= t['t1'] < hi]
    base = curve[lo - 1] if lo > 0 else 0.0
    inc = [curve[k] - (curve[k - 1] if k else 0.0) for k in range(lo, hi)]
    return {'net': (curve[hi - 1] - base) if hi > lo else 0.0,
            'dd': max_dd([v - base for v in curve[lo:hi]]), 'n': len(tr), 'inc': inc}


def score(net, dd):
    return net - 0.5 * dd


def _cum(inc):
    s, out = 0.0, []
    for v in inc:
        s += v
        out.append(s)
    return out


# ---------------------------------------------------------------- gate
def evaluate(hist, cfg, grid=None):
    t0 = time.time()
    grid = list(grid or GRID)
    base_res = run_all(hist, cfg, None)
    times = base_res[1]
    n = len(times)
    res_by = {cell: run_all(hist, cfg, cell) for cell in grid}
    bounds = window_bounds(n)
    windows, lock_inc, base_inc = [], [], []
    for k in range(1, N_FOLDS):
        lo, hi = bounds[k]
        tr_lo = bounds[0][0]
        bs = seg_stats(base_res, tr_lo, lo)
        best, best_sc = None, score(bs['net'], bs['dd'])
        for cell, res in res_by.items():
            st = seg_stats(res, tr_lo, lo)
            sc = score(st['net'], st['dd'])
            if sc > best_sc:
                best, best_sc = cell, sc
        ob = seg_stats(base_res, lo, hi)
        ol = seg_stats(res_by[best], lo, hi) if best else ob
        windows.append({'window': k, 'from': times[lo][:10], 'to': times[hi - 1][:10],
                        'selected': list(best) if best else None,
                        'base_net': round(ob['net'], 2), 'lock_net': round(ol['net'], 2),
                        'base_dd': round(ob['dd'], 2), 'lock_dd': round(ol['dd'], 2),
                        'trades': ol['n']})
        lock_inc.extend(ol['inc'])
        base_inc.extend(ob['inc'])
    oos_b = sum(w['base_net'] for w in windows)
    oos_l = sum(w['lock_net'] for w in windows)
    dd_b, dd_l = max_dd(_cum(base_inc)), max_dd(_cum(lock_inc))
    oos_tr = sum(w['trades'] for w in windows)
    not_worse = sum(1 for w in windows if w['lock_net'] >= w['base_net'])
    tr_lo = bounds[0][0]
    fb = seg_stats(base_res, tr_lo, n)
    final, fsc = None, score(fb['net'], fb['dd'])
    for cell, res in res_by.items():
        st = seg_stats(res, tr_lo, n)
        sc = score(st['net'], st['dd'])
        if sc > fsc:
            final, fsc = cell, sc
    out = {'at': now_iso(), 'bars': n, 'first_bar': times[0][:10], 'last_bar': times[-1][:10],
           'pairs': len(hist['pairs']),
           'baseline_full': {'net': round(fb['net'], 2), 'dd': round(fb['dd'], 2), 'trades': fb['n']},
           'windows': windows,
           'oos': {'base_net': round(oos_b, 2), 'lock_net': round(oos_l, 2),
                   'base_dd': round(dd_b, 2), 'lock_dd': round(dd_l, 2), 'trades': oos_tr,
                   'windows_not_worse': not_worse, 'n_windows': len(windows)},
           'final_params': None, 'checks': {}}
    chk = out['checks']
    chk['B1_windows_and_trades'] = (len(windows) >= BAR['min_oos_windows']
                                    and oos_tr >= BAR['min_oos_trades'])
    chk['B2_oos_net_better'] = oos_l > oos_b
    chk['B3_oos_dd_not_worse'] = dd_l <= dd_b
    chk['B4_windows_not_worse'] = (len(windows) > 0 and not_worse >=
                                   math.ceil(BAR['min_windows_not_worse_frac'] * len(windows)))
    if final:
        out['final_params'] = {'atr_trail_mult': final[0], 'atr_trail_arm_mult': final[1]}
        ff = seg_stats(res_by[final], tr_lo, n)
        out['final_full'] = {'net': round(ff['net'], 2), 'dd': round(ff['dd'], 2), 'trades': ff['n']}
        b2, l2 = run_all(hist, cfg, None, 2.0), run_all(hist, cfg, final, 2.0)
        sb2, sl2 = seg_stats(b2, tr_lo, n), seg_stats(l2, tr_lo, n)
        out['stress_2x_spread'] = {'base_net': round(sb2['net'], 2), 'lock_net': round(sl2['net'], 2)}
        chk['B5_cost_stress'] = sl2['net'] >= sb2['net']
        ti, ai = TM_GRID.index(final[0]), AM_GRID.index(final[1])
        nb = []
        for dt in (-1, 0, 1):
            for da in (-1, 0, 1):
                if (dt, da) != (0, 0) and 0 <= ti + dt < len(TM_GRID) and 0 <= ai + da < len(AM_GRID):
                    nb.append((TM_GRID[ti + dt], AM_GRID[ai + da]))
        nb = [c for c in nb if c in res_by]
        better = [c for c in nb if seg_stats(res_by[c], tr_lo, n)['net'] > fb['net']]
        out['neighbors'] = {'cells': len(nb), 'better_than_baseline': len(better)}
        chk['B6_robust_neighbors'] = (len(nb) > 0 and
                                      len(better) / len(nb) >= BAR['min_neighbors_better_frac'])
    else:
        chk['B5_cost_stress'] = False
        chk['B6_robust_neighbors'] = False
        out['note'] = 'no grid cell beat the baseline on the full history'
    out['grid_full_net'] = {'%s/%s' % c: round(seg_stats(r, tr_lo, n)['net'], 2) for c, r in res_by.items()}
    out['replay_pass'] = all(chk.values())
    out['runtime_s'] = round(time.time() - t0, 1)
    return out


def run_tests():
    """B7: run the forexbot test files as scripts (each exits 0 on pass).
    test_stock_loop (stock bot) is not part of the forex gate."""
    files = sorted(f for f in os.listdir(BASE) if f.startswith('test_') and f.endswith('.py')
                   and f not in ('test_stock_loop.py',))
    bad = []
    for f in files:
        try:
            r = subprocess.run(['nice', '-n', '10', sys.executable, f], cwd=BASE,
                               capture_output=True, timeout=300, text=True)
            if r.returncode != 0:
                bad.append(f)
        except Exception:
            bad.append(f)
    return (not bad), {'files': len(files), 'failed': bad}


def _paperguard_ok():
    try:
        from paper_guard import PaperGuard
        PaperGuard().check()
        return True
    except Exception:
        return False


def current_lock(cfg):
    tm = float(cfg.get('atr_trail_mult') or 0.0)
    return {'enabled': tm > 0, 'atr_trail_mult': tm,
            'atr_trail_arm_mult': float(cfg.get('atr_trail_arm_mult') or 0.5)}


def decide(result, prev, cfg, tests_ok, guard_ok, now=None):
    """Streak + enable/update/revert decision. Pure (testable).
    Returns (gate_updates, action) with action None/'enable'/'update'/'revert'."""
    now = now or time.time()
    cur = current_lock(cfg)
    params = result.get('final_params')
    cell = (params['atr_trail_mult'], params['atr_trail_arm_mult']) if params else None
    chk = result['checks']
    chk['B7_tests_pass'] = bool(tests_ok)
    chk['B8_paperguard_ok'] = bool(guard_ok)
    prev = prev or {}
    passed = bool(result['replay_pass'] and tests_ok and guard_ok)
    streak = int(prev.get('streak') or 0)
    prev_at = _epoch(prev['at']) if prev.get('at') else 0.0
    same = bool(prev.get('pass') and prev.get('params') == params)
    keep_at = False
    if passed:
        if same:
            if now - prev_at >= MIN_STREAK_GAP_S:
                streak += 1
            else:
                keep_at = True
        else:
            streak = 1
    else:
        streak = 0
    fail_streak = 0 if passed else int(prev.get('fail_streak') or 0) + 1
    action = None
    if passed and streak >= CONSECUTIVE_PASSES:
        if not cur['enabled']:
            action = 'enable'
        elif cell != (cur['atr_trail_mult'], cur['atr_trail_arm_mult']):
            action = 'update'
    if cur['enabled'] and not passed and fail_streak >= 2:
        action = 'revert'
    return {'pass': passed, 'streak': streak, 'fail_streak': fail_streak,
            'params': params, 'keep_at': keep_at}, action


def write_board(kind, gate):
    os.makedirs(BOARD_DIR, exist_ok=True)
    name = 'forex-profit-lock-%s-%s-ET.md' % (kind, et_stamp())
    o, p = gate.get('oos', {}), gate.get('params')
    lines = [
        '# Forex ATR trailing profit lock %s (%s ET) - paper only' % (kind.upper(), et_stamp('%Y-%m-%d %H:%M')),
        '',
        'Set automatically by the evolve gate + lock_proof.py walk-forward proof, per Ariel '
        '2026-12-02 02:23 ET ("I want it live in paper after proven"). Applies to THIS lock only. '
        'Paper only; no live path touched.', '',
        'Params: %s' % json.dumps(p),
        'Proof bar: B1 >=3 OOS windows & >=40 OOS trades; B2 OOS net > no-lock; B3 OOS max drawdown <= no-lock; '
        'B4 lock >= no-lock in >=60% of windows; B5 2x-spread stress; B6 >=75% neighbour cells beat no-lock; '
        'B7 tests pass; B8 PaperGuard; B9 same cell passes 2 runs >=2.5h apart.',
        'Evidence: %s bars %s..%s | OOS net lock $%s vs none $%s | OOS max DD lock $%s vs none $%s | '
        'windows not worse %s/%s | OOS trades %s' % (
            gate.get('bars'), gate.get('first_bar'), gate.get('last_bar'), o.get('lock_net'), o.get('base_net'),
            o.get('lock_dd'), o.get('base_dd'), o.get('windows_not_worse'), o.get('n_windows'), o.get('trades')),
        'Checks: %s' % json.dumps(gate.get('checks')),
        'Auto-revert: switched off after 2 consecutive failed gate runs. Manual: set atr_trail_mult to 0 in '
        'forexbot/state/strategy.json.', '']
    try:
        with open(os.path.join(BOARD_DIR, name), 'w') as f:
            f.write('\n'.join(lines))
    except OSError:
        pass
    return name


def apply_action(action, params):
    """Atomically edit strategy.json (fresh read, backup first). Paper only."""
    cfg = json.load(open(STRATEGY_PATH))
    bdir = os.path.join(BACKUP_DIR, et_stamp() + '-ET-forex-profit-lock-apply')
    os.makedirs(bdir, exist_ok=True)
    _atomic_write(os.path.join(bdir, 'strategy.json'), cfg)
    if action in ('enable', 'update'):
        cfg['atr_trail_mult'] = params['atr_trail_mult']
        cfg['atr_trail_arm_mult'] = params['atr_trail_arm_mult']
        if action == 'enable' or not cfg.get('atr_trail_enabled_at'):
            cfg['atr_trail_enabled_at'] = now_iso()
        cfg['atr_trail_updated_at'] = now_iso()
        cfg['atr_trail_enabled_by'] = 'lock_proof gate (Ariel 2026-12-02 02:23 ET)'
        cfg.pop('atr_trail_reverted_at', None)
    elif action == 'revert':
        cfg['atr_trail_mult'] = 0.0
        cfg['atr_trail_reverted_at'] = now_iso()
    _atomic_write(STRATEGY_PATH, cfg)


def arbitrate(cfg, best, passed_cells, rec, hist=None, apply=True, tests=True):
    """Called by the evolve exit-policy gate. Returns the (tm, am, metrics)
    to promote, or None. Fails closed: the evolve gate alone can no longer
    enable the lock; this proof must also pass twice. May switch the lock
    off (revert) itself. Writes state/lock-proof-gate.json."""
    if hist is None:
        try:
            hist = fetch_history(cfg['pairs'])
        except Exception as e:
            print('lock-proof: history fetch failed (%s); no change' % str(e)[:100])
            try:
                hist = json.load(open(LONG_CACHE))
            except Exception:
                return None
    try:
        hist['h1'] = fetch_h1(cfg['pairs'])
        hist['mode'] = 'h1'
    except Exception as e:
        hist['mode'] = 'lagged'
        print('lock-proof: H1 fetch failed (%s); using lagged H4 replay' % str(e)[:100])
    res = evaluate(hist, cfg)
    res['replay_mode'] = hist['mode']
    try:
        prev = json.load(open(GATE_PATH))
    except Exception:
        prev = None
    tests_ok, tinfo = run_tests() if tests else (True, {'skipped': True})
    res['tests'] = tinfo
    upd, action = decide(res, prev, cfg, tests_ok, _paperguard_ok())
    gate = dict(res)
    gate.update({k: upd[k] for k in ('pass', 'streak', 'fail_streak', 'params')})
    if upd['keep_at'] and prev:
        gate['at'] = prev['at']
    gate['action'] = action
    gate['evolve_400bar_gate_cells_passed'] = sorted([list(c) for c in (passed_cells or ())])
    promote = None
    if action in ('enable', 'update') and apply:
        cell = (upd['params']['atr_trail_mult'], upd['params']['atr_trail_arm_mult'])
        apply_action(action, upd['params'])            # backup + atomic write of strategy.json
        cfg.clear()
        cfg.update(json.load(open(STRATEGY_PATH)))    # keep the caller's in-memory cfg in sync
        promote = (cell[0], cell[1], (passed_cells or {}).get(cell) or
                   {'pips_net': 0.0, 'note': 'long-history proof gate; not the 400-bar pick'})
        gate['enabled_at'] = cfg.get('atr_trail_enabled_at')
    elif action == 'revert' and apply and cfg.get('atr_trail_override_exempt'):
        # Adam override exemption (2026-12-02): proof keeps reporting, but
        # it does not switch off a lock Adam turned on by explicit override.
        action = 'revert_exempt'
        gate['action'] = action
        gate['revert_exempt_at'] = now_iso()
        print('trail override exempt: lock_proof fail noted, lock stays on (Adam override)')
    elif action == 'revert' and apply:
        apply_action('revert', {})
        cfg.clear()
        cfg.update(json.load(open(STRATEGY_PATH)))
        gate['reverted_at'] = now_iso()
    _atomic_write(GATE_PATH, gate)
    if promote:
        # evolve writes strategy.json itself; record enable time + board note too
        gate['board_note'] = write_board(action, gate)
        _atomic_write(GATE_PATH, gate)
    elif action == 'revert_exempt':
        gate['board_note'] = write_board('revert_exempt', gate)
        _atomic_write(GATE_PATH, gate)
    elif action == 'revert':
        gate['board_note'] = write_board('revert', gate)
        _atomic_write(GATE_PATH, gate)
    rec['lock_proof'] = {'pass': gate['pass'], 'streak': gate['streak'], 'action': action,
                         'params': gate['params'], 'oos': gate['oos'], 'checks': gate['checks']}
    print('lock-proof: replay_pass=%s pass=%s streak=%s params=%s action=%s | OOS net lock/none=%s/%s DD=%s/%s' % (
        res['replay_pass'], gate['pass'], gate['streak'], gate['params'], action,
        res['oos']['lock_net'], res['oos']['base_net'], res['oos']['lock_dd'], res['oos']['base_dd']))
    return promote


def main(argv):
    """Dry-run CLI: evaluate and print; never edits strategy.json."""
    cfg = json.load(open(STRATEGY_PATH))
    hist = json.load(open(LONG_CACHE)) if '--cached' in argv else fetch_history(cfg['pairs'])
    hist['h1'] = json.load(open(H1_CACHE)) if '--cached' in argv else fetch_h1(cfg['pairs'])
    hist['mode'] = 'h1'
    res = evaluate(hist, cfg)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
