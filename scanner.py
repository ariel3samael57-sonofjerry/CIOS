UNIVERSE_LIMIT = 15
# paper-only override 40-50 when flag set; same USD-spot exclusions + 1h rank cache
def _journal_resize(old, new):
    print(f"UNIVERSE_RESIZED {old}->{new}")
if paper_flag and UNIVERSE_LIMIT < 40:
    old = UNIVERSE_LIMIT
    UNIVERSE_LIMIT = 45
    _journal_resize(old, UNIVERSE_LIMIT)
