def obv(high, low, close, volume):
    # paper-only stub for krakenbot
    if not high or not volume:
        return 0.0
    return sum(volume) * 0.1  # placeholder logic
