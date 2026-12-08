"""Paper-only vol targeting (stdlib only)."""
import math


def position_size(capital: float, realized_vol: float, target_vol: float = 0.15) -> float:
    """Return paper position under vol constraint."""
    if realized_vol <= 0 or capital <= 0:
        return 0.0
    scale = min(target_vol / realized_vol, 1.0)
    return capital * scale


def clamp_to_paper(paper_equity: float, size: float) -> float:
    """Ensure no live exposure."""
    return max(0.0, min(size, paper_equity * 0.95))
