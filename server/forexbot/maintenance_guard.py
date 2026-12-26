"""OANDA maintenance entry guard (paper-only).

Holds NEW paper entries during armed OANDA maintenance windows and after
a window ends until the post-window health check releases the hold.
Exits, position management, strategy parameters and safety guards are
never touched by this module.

Armed windows live in state/maintenance-guard.json:
  {"windows": [{"label": ..., "start_utc": ..., "end_utc": ...,
                "snapshot_taken": bool, "released_utc": null|iso,
                "finding": ...}]}

entries_held() returns (True, reason) inside a window, and after a
window while released_utc is still null (awaiting health check). A
missing guard file means no hold. A corrupt guard file fails open with
a loud warning rather than bricking entries forever; the health check
is the release path and alerts on mismatch, so a corrupt file would
surface there.
"""
import json
import os
from datetime import datetime, timezone

STATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state')
GUARD_PATH = os.environ.get('MAINT_GUARD_PATH') or os.path.join(
    STATE_DIR, 'maintenance-guard.json')


def _parse(ts):
    return datetime.fromisoformat(str(ts).replace('Z', '+00:00'))


def now_iso():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def load_guard(path=None):
    with open(path or GUARD_PATH) as f:
        return json.load(f)


def save_guard(g, path=None):
    p = path or GUARD_PATH
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(g, f, indent=1)
    os.replace(tmp, p)


def entries_held(now=None, path=None):
    """Return (held: bool, reason: str) for new paper entries."""
    p = path or GUARD_PATH
    if not os.path.exists(p):
        return (False, '')
    try:
        g = load_guard(p)
    except Exception as e:
        print('maintenance-guard: WARNING guard file unreadable (%s); '
              'failing open' % str(e)[:80])
        return (False, '')
    now = now or datetime.now(timezone.utc)
    for w in g.get('windows', []):
        try:
            start = _parse(w['start_utc'])
            end = _parse(w['end_utc'])
        except Exception:
            continue
        label = w.get('label', 'maintenance')
        if start <= now < end:
            return (True, 'maintenance_window:%s' % label)
        if now >= end and not w.get('released_utc'):
            return (True, 'awaiting_health_check:%s' % label)
    return (False, '')


def active_window(now=None, path=None):
    """Window dict covering now, or the most recent ended unreleased one."""
    p = path or GUARD_PATH
    if not os.path.exists(p):
        return None
    try:
        g = load_guard(p)
    except Exception:
        return None
    now = now or datetime.now(timezone.utc)
    pending = None
    for w in g.get('windows', []):
        try:
            start = _parse(w['start_utc'])
            end = _parse(w['end_utc'])
        except Exception:
            continue
        if start <= now < end:
            return w
        if now >= end and not w.get('released_utc'):
            pending = w
    return pending


def release(label, path=None):
    """Mark a window released by the health check. Returns True if found."""
    p = path or GUARD_PATH
    g = load_guard(p)
    for w in g.get('windows', []):
        if w.get('label') == label:
            w['released_utc'] = now_iso()
            save_guard(g, p)
            return True
    return False
