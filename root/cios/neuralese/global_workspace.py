"""Global workspace (shadow, CN-7 audited)."""
SLOTS = 16
_ws = [None] * SLOTS
_audit = []
def publish(slot, msg, src):
    if 0 <= slot < SLOTS:
        _ws[slot] = (src, msg)
        _audit.append(("CN7", src, msg))
def broadcast():
    for s in _ws:
        if s: yield s
def get_audit(): return list(_audit)
