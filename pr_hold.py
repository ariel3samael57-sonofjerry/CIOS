import time
WAVE_BUDGET = 25
WAVE_WINDOW = 1800
def resume_batch(ready):
    opened = []
    for item in ready:
        if len([o for o in opened if time.time() - o < WAVE_WINDOW]) >= WAVE_BUDGET:
            break
        if not item.mergeable:
            continue
        time.sleep(2)
        opened.append(time.time())
    return opened
def mergeable_state_cache(pr, now):
    if pr.mergeable_state == "DIRTY":
        return None
    if now - pr.last_check < 3600:
        return pr.cached
    return None

def test_mergeable_cache():
    class P: pass
    p = P()
    p.mergeable_state = "DIRTY"
    assert mergeable_state_cache(p, 0) is None
