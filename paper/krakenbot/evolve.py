def ichimoku_filter(tenkan, kijun, span_a, span_b, close):
    if close > max(span_a, span_b) and tenkan > kijun:
        return "long"
    if close < min(span_a, span_b) and tenkan < kijun:
        return "short"
    return "neutral"

def evolve_paper(ohlcv):
    # paper-only, no live
    return ichimoku_filter(ohlcv["tenkan"], ohlcv["kijun"],
                           ohlcv["span_a"], ohlcv["span_b"],
                           ohlcv["close"])
