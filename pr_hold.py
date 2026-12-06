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
