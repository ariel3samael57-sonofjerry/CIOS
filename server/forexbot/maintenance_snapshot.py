"""Pre-window snapshot for the OANDA Dec 11 maintenance guard.

Runs 30 min before the window (16:30 ET). Records bot positions +
OANDA account state/prices (state only, no secrets), performs the one
permitted pre-window recheck of OANDA's planned-maintenance page, and
marks the guard window snapshot_taken. No-op when no armed window
starts within the next 3 hours.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maintenance_guard as mg
import maintenance_common as mc


def main():
    g = mg.load_guard()
    now = datetime.now(timezone.utc)
    target = None
    for w in g.get('windows', []):
        start = mg._parse(w['start_utc'])
        if timedelta(0) <= (start - now) <= timedelta(hours=3) \
                and not w.get('snapshot_taken'):
            target = w
            break
    if target is None:
        print('maintenance-snapshot: no armed window starting within 3h; no-op')
        return 0
    snap = mc.collect_snapshot()
    snap['recheck'] = mc.recheck_maintenance_page()
    snap['window_label'] = target['label']
    path = os.path.join(mc.STATE_DIR,
                        'maintenance-snapshot-%s.json' % target['label'])
    with open(path, 'w') as f:
        json.dump(snap, f, indent=1)
    target['snapshot_taken'] = True
    target['snapshot_path'] = path
    mg.save_guard(g)
    n_pos = sum(len(b.get('positions') or {})
                for b in snap['bot'].values() if isinstance(b, dict))
    print('maintenance-snapshot: %s written; bot open positions=%d; '
          'oanda reachable=%s; recheck mentions_dec_11=%s' % (
              path, n_pos, snap['oanda'].get('reachable'),
              snap['recheck'].get('mentions_dec_11')))
    mc.tg_notify('OANDA maintenance guard: pre-window snapshot taken for '
                 '%s (bot open positions: %d). Entry hold arms at window '
                 'start.' % (target['label'], n_pos))
    return 0


if __name__ == '__main__':
    sys.exit(main())
