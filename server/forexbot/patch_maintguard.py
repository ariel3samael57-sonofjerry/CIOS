"""Wire maintenance_guard into the four forex paper entry paths."""
import sys

BASE = '/root/cios/forexbot/'


def patch(fname, pairs):
    path = BASE + fname
    with open(path) as f:
        src = f.read()
    for old, new in pairs:
        if src.count(old) != 1:
            print('PATCH FAIL %s: anchor count %d for %r' % (
                fname, src.count(old), old[:60]))
            sys.exit(1)
        src = src.replace(old, new)
    with open(path, 'w') as f:
        f.write(src)
    print('patched %s' % fname)


patch('paper_loop.py', [
    ("import strategy as strat\n",
     "import strategy as strat\nimport maintenance_guard\n"),
    ('''def open_position(st, pair, sig, px, closes, highs, lows, cfg, prices):
    """Open a position with ATR stop/target and risk sizing. Returns True if opened."""
    if not can_open(pair, sig, st):''',
     '''def open_position(st, pair, sig, px, closes, highs, lows, cfg, prices):
    """Open a position with ATR stop/target and risk sizing. Returns True if opened."""
    held, reason = maintenance_guard.entries_held()
    if held:
        print('paper-loop: MAINTENANCE_HOLD %s %s' % (pair, reason))
        return False
    if not can_open(pair, sig, st):'''),
])

patch('scalp_loop.py', [
    ("import strategy as strat\n",
     "import strategy as strat\nimport maintenance_guard\n"),
    ('''    opened = 0
    seen = st.setdefault('last_signal', {})''',
     '''    opened = 0
    maint_held, maint_reason = maintenance_guard.entries_held()
    seen = st.setdefault('last_signal', {})'''),
    ('''        if seen.get(pair) == sig['signal_time']:
            continue  # already acted on this signal bar (taken already logged)''',
     '''        if seen.get(pair) == sig['signal_time']:
            continue  # already acted on this signal bar (taken already logged)
        if maint_held:
            log_signal(st, t, pair, sig, 'skipped', 'maintenance_hold')
            continue'''),
])

patch('shadow_sleeve.py', [
    ("import strategy as strat  # noqa: E402\n",
     "import strategy as strat  # noqa: E402\nimport maintenance_guard  # noqa: E402\n"),
    ('''    # Mirror main-book entries at 3% sizing.
    for pair, mpos in main_st.get("positions", {}).items():
        if pair in st["positions"]:
            continue''',
     '''    # Mirror main-book entries at 3% sizing.
    maint_held, maint_reason = maintenance_guard.entries_held()
    for pair, mpos in main_st.get("positions", {}).items():
        if pair in st["positions"]:
            continue
        if maint_held:
            record_rejection(pair, "maintenance_hold", maint_reason)
            actions.append("REJECT %s maintenance_hold" % pair)
            continue'''),
])

patch('stock_loop.py', [
    ("import strategy as strat\n",
     "import strategy as strat\nimport maintenance_guard\n"),
    ('''def open_position(st, pair, px, highs, lows, closes, cfg, prices, fx_positions):
    atr_vals = strat.atr(''',
     '''def open_position(st, pair, px, highs, lows, closes, cfg, prices, fx_positions):
    held, reason = maintenance_guard.entries_held()
    if held:
        return False, "maintenance_hold"
    atr_vals = strat.atr('''),
])

print('ALL PATCHES OK')
