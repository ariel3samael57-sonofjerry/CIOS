UNIVERSE_LIMIT = 15

def get_universe(paper=False):
    limit = 40 if paper else UNIVERSE_LIMIT
    # USD-spot exclusions + 1h rank cache unchanged
    if limit != UNIVERSE_LIMIT:
        journal("UNIVERSE_RESIZED", {"limit": limit})
    return limit
