"""Paper-only vol targeting (stdlib)."""
def position_size(target_vol: float, realized_vol: float, capital: float) -> float:
    if realized_vol <= 0:
        return 0.0
    return min((target_vol / realized_vol) * capital, capital)
def paper_only() -> bool:
    return True
