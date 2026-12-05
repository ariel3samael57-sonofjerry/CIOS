def filter_signals(signals):
    drop = {'macd','rvol','ema_cross'}
    return [s for s in signals if s.get('flag') not in drop]
