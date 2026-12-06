"""Yield scanner for evolve scheduling (paper-only)."""


def rank_candidates(candidates):
    """Return ranked list by yield score."""
    return sorted(candidates, key=lambda c: c.get("yield", 0), reverse=True)


# TODO: integrate with scheduler per design
