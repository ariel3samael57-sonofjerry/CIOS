def roc(values, period):
    result = [None] * period
    for i in range(period, len(values)):
        prev = values[i - period]
        result.append((values[i] - prev) / prev * 100.0 if prev != 0 else None)
    return result

def roc_signals(values, period):
    r = roc(values, period)
    signals = []
    prev = None
    for curr in r:
        if curr is None or prev is None:
            signals.append(0)
        elif prev <= 0 < curr:
            signals.append(1)
        elif prev >= 0 > curr:
            signals.append(-1)
        else:
            signals.append(0)
        prev = curr
    return signals
