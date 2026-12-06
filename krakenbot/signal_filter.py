def filter_entry(atr_pct, volatility_regime):
    if atr_pct < 0.003:
        return False
    if volatility_regime < 0.5:
        return False
    return True
