"""Post-window health check for the OANDA maintenance guard.

After the window: reconnect (spaced retries), compare OANDA account
state, open trades, prices and bot positions against the pre-window
snapshot. Match -> release the entry hold + report. Mismatch or
unreachable -> keep entries held, alert, exit 1. Existing positions
are never traded to force a match.

--preview: run the same comparisons against current live state
(snapshot taken in-memory now) without touching the guard; used to
prove the check before the window.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maintenance_guard as mg
import maintenance_common as mc

RETRY_DELAYS_SEC = [0, 600, 600, 600]  # spaced reconnect attempts


def compare(snap, cur):
    """Return (matched: bool, checks: dict). State/match reporting only."""
    checks = {}
    so, co = snap.get('oanda') or {}, cur.get('oanda') or {}
    checks['api_reachable'] = bool(co.get('reachable'))
    sa, ca = so.get('account') or {}, co.get('account') or {}
    checks['open_trade_count_match'] = (
        sa.get('open_trade_count') == ca.get('open_trade_count'))
    checks['open_position_count_match'] = (
        sa.get('open_position_count') == ca.get('open_position_count'))
    checks['pending_order_count_match'] = (
        sa.get('pending_order_count') == ca.get('pending_order_count'))
    st = sorted((t.get('instrument'), str(t.get('units')))
                for t in so.get('open_trades') or [])
    ct = sorted((t.get('instrument'), str(t.get('units')))
                for t in co.get('open_trades') or [])
    checks['open_trades_match'] = (st == ct)
    sb, cb = snap.get('bot') or {}, cur.get('bot') or {}
    bot_match = True
    bot_detail = {}
    for book in sb:
        sp = (sb.get(book) or {}).get('positions') or {}
        cp = (cb.get(book) or {}).get('positions') or {}
        same = (sp == cp)
        bot_detail[book] = 'match' if same else 'MISMATCH'
        bot_match = bot_match and same
    checks['bot_positions_match'] = bot_match
    checks['bot_positions_detail'] = bot_detail
    sp_prices = so.get('prices') or {}
    cp_prices = co.get('prices') or {}
    priced = [p for p in sp_prices
              if (cp_prices.get(p) or {}).get('bid') is not None
              and (cp_prices.get(p) or {}).get('ask') is not None]
    checks['prices_present'] = (len(priced) == len(sp_prices)
                                and len(sp_prices) > 0)
    sane = True
    deltas = {}
    for p in priced:
        try:
            bid = float(cp_prices[p]['bid'])
            ask = float(cp_prices[p]['ask'])
            sbid = float(sp_prices[p]['bid'])
            if not (0 < bid < ask):
                sane = False
            if sbid:
                deltas[p] = round(100.0 * (bid - sbid) / sbid, 3)
        except Exception:
            sane = False
    checks['prices_sane'] = sane
    checks['price_delta_pct_vs_snapshot'] = deltas
    matched = all(checks[k] for k in (
        'api_reachable', 'open_trade_count_match',
        'open_position_count_match', 'pending_order_count_match',
        'open_trades_match', 'bot_positions_match', 'prices_present',
        'prices_sane'))
    return matched, checks


def run_preview():
    snap = mc.collect_snapshot()
    cur = mc.collect_snapshot()
    matched, checks = compare(snap, cur)
    report = {'mode': 'preview', 'ran_utc': mc.now_iso(),
              'matched': matched, 'checks': checks,
              'note': 'preview only; guard untouched'}
    path = os.path.join(mc.STATE_DIR, 'maintenance-healthcheck-preview.json')
    with open(path, 'w') as f:
        json.dump(report, f, indent=1)
    print('maintenance-healthcheck PREVIEW: matched=%s checks=%s' % (
        matched, json.dumps(checks)[:600]))
    return 0 if matched else 1


def run_check():
    w = mg.active_window()
    if w is None:
        print('maintenance-healthcheck: no pending window; no-op')
        return 0
    label = w['label']
    if w.get('released_utc'):
        print('maintenance-healthcheck: %s already released; no-op' % label)
        return 0
    snap_path = w.get('snapshot_path') or os.path.join(
        mc.STATE_DIR, 'maintenance-snapshot-%s.json' % label)
    try:
        with open(snap_path) as f:
            snap = json.load(f)
    except Exception as e:
        print('maintenance-healthcheck: snapshot missing (%s); '
              'entries stay held' % str(e)[:80])
        mc.tg_notify('OANDA maintenance guard: health check for %s '
                     'cannot run -- pre-window snapshot missing. '
                     'Entries remain held.' % label)
        return 1
    matched, checks = False, {}
    for i, delay in enumerate(RETRY_DELAYS_SEC):
        if delay:
            time.sleep(delay)
        try:
            cur = mc.collect_snapshot()
            matched, checks = compare(snap, cur)
        except Exception as e:
            checks = {'error': str(e)[:160]}
            matched = False
        print('maintenance-healthcheck: attempt %d matched=%s' % (
            i + 1, matched))
        if matched:
            break
    report = {'mode': 'post_window', 'window_label': label,
              'ran_utc': mc.now_iso(), 'matched': matched,
              'checks': checks, 'snapshot': snap_path}
    path = os.path.join(mc.STATE_DIR,
                        'maintenance-healthcheck-%s.json' % label)
    with open(path, 'w') as f:
        json.dump(report, f, indent=1)
    if matched:
        mg.release(label)
        print('maintenance-healthcheck: MATCH -- entry hold released '
              'for %s' % label)
        mc.tg_notify('OANDA maintenance guard: post-window health check '
                     'PASSED for %s. Account state, positions and '
                     'prices match the pre-window snapshot. Paper '
                     'entry hold released.' % label)
        return 0
    print('maintenance-healthcheck: MISMATCH -- entries stay held: %s' %
          json.dumps(checks)[:600])
    mc.tg_notify('OANDA maintenance guard: post-window health check '
                 'MISMATCH for %s. Paper entries remain HELD. '
                 'Detail in maintenance-healthcheck report on server.'
                 % label)
    return 1


def main():
    if '--preview' in sys.argv:
        return run_preview()
    return run_check()


if __name__ == '__main__':
    sys.exit(main())
