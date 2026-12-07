import math

def stochastic_k(highs, lows, closes, period):
    if len(highs) != len(lows) or len(lows) != len(closes):
        raise ValueError("Length mismatch")
    
    k_values = [None] * (len(highs) - period)
    for i in range(period, len(highs)):
        high_window = highs[i-period:i]
        low_window = lows[i-period:i]
        close = closes[i]
        
        max_high = max(high_window)
        min_low = min(low_window)
        
        if max_high == min_low:
            k = 50.0
        else:
            k = 100 * (close - min_low) / (max_high - min_low)
        
        k_values.append(k)
    
    return k_values

def stochastic_signals(highs, lows, closes, period, lo=20, hi=80):
    k_values = stochastic_k(highs, lows, closes, period)
    signals = []
    
    for i in range(1, len(k_values)):
        if k_values[i] > k_values[i-1] and k_values[i] < lo:
            signals.append(1)
        elif k_values[i] < k_values[i-1] and k_values[i] > hi:
            signals.append(-1)
        else:
            signals.append(0)
    
    return signals

if __name__ == "__main__":
    highs = [10, 11, 12]
    lows = [9, 9, 9]
    closes = [10, 10, 11]
    period = 3
    
    k = stochastic_k(highs, lows, closes, period)
    signals = stochastic_signals(highs, lows, closes, period)
    
    assert abs(k[-1] - 66.66666666666667) < 1e-9, "k[-1] should be approximately 66.66666666666667"
    assert k[-1] == 50.0, "flat window should result in k[-1] being 50.0"
    assert len(k) == len(signals), "length of k and signals should match"
    
    print("PASS")
